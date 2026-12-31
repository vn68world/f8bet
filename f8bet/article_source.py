"""Read the supplied DOCX article drafts and render their body as static HTML."""
from __future__ import annotations

from html import escape, unescape
from pathlib import Path
import re
import unicodedata
from zipfile import ZipFile
import xml.etree.ElementTree as ET

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
VAL = f"{{{W}}}val"


def _paragraph_text(node) -> str:
    return "".join(t.text or "" for t in node.findall(".//w:t", NS)).strip()


def _paragraph_style(node) -> str:
    style = node.find("w:pPr/w:pStyle", NS)
    return style.get(VAL, "Normal") if style is not None else "Normal"


def _relationships(archive):
    path = "word/_rels/document.xml.rels"
    if path not in archive.namelist():
        return {}
    root = ET.fromstring(archive.read(path))
    rel_ns = "{http://schemas.openxmlformats.org/package/2006/relationships}"
    return {
        rel.get("Id"): rel.get("Target", "")
        for rel in root.findall(f"{rel_ns}Relationship")
        if rel.get("Type", "").endswith("/hyperlink")
    }


def _numbering_map(archive):
    path = "word/numbering.xml"
    if path not in archive.namelist():
        return {}
    root = ET.fromstring(archive.read(path))
    abstracts = {}
    for abstract in root.findall("w:abstractNum", NS):
        abstract_id = abstract.get(f"{{{W}}}abstractNumId")
        abstracts[abstract_id] = {}
        for level in abstract.findall("w:lvl", NS):
            ilvl = level.get(f"{{{W}}}ilvl", "0")
            fmt = level.find("w:numFmt", NS)
            abstracts[abstract_id][ilvl] = fmt.get(VAL, "decimal") if fmt is not None else "decimal"
    result = {}
    for num in root.findall("w:num", NS):
        num_id = num.get(f"{{{W}}}numId")
        abstract = num.find("w:abstractNumId", NS)
        result[num_id] = abstracts.get(abstract.get(VAL), {}) if abstract is not None else {}
    return result


def _enabled(node):
    if node is None:
        return False
    return node.get(VAL, "1").casefold() not in {"0", "false", "off", "none"}


def _run_html(run):
    chunks = []
    for child in list(run):
        if child.tag == f"{{{W}}}t":
            chunks.append(escape(child.text or ""))
        elif child.tag == f"{{{W}}}tab":
            chunks.append(" &#9;")
        elif child.tag == f"{{{W}}}br":
            chunks.append("<br>")
        elif child.tag == f"{{{W}}}noBreakHyphen":
            chunks.append("&#8209;")
    value = "".join(chunks)
    props = run.find("w:rPr", NS)
    if props is not None:
        underline = props.find("w:u", NS)
        if underline is not None and underline.get(VAL, "single") != "none":
            value = f"<u>{value}</u>"
        if _enabled(props.find("w:i", NS)) or _enabled(props.find("w:iCs", NS)):
            value = f"<em>{value}</em>"
        if _enabled(props.find("w:b", NS)) or _enabled(props.find("w:bCs", NS)):
            value = f"<strong>{value}</strong>"
    return value


def _inline_html(paragraph, relationships):
    output = []
    rel_id = f"{{http://schemas.openxmlformats.org/officeDocument/2006/relationships}}id"
    for child in list(paragraph):
        if child.tag == f"{{{W}}}r":
            output.append(_run_html(child))
        elif child.tag == f"{{{W}}}hyperlink":
            text = "".join(_run_html(run) for run in child.findall("w:r", NS))
            target = relationships.get(child.get(rel_id), "")
            if target.startswith(("https://", "http://", "mailto:")):
                if unescape(re.sub(r"<[^>]+>", "", text)).strip():
                    output.append(f'<a href="{escape(target, quote=True)}" rel="noopener noreferrer">{text}</a>')
                else:
                    output.append(text)
            else:
                output.append(text)
        elif child.tag.endswith("}smartTag") or child.tag.endswith("}sdt"):
            output.append("".join(_run_html(run) for run in child.findall(".//w:r", NS)))
    return "".join(output)


def _list_info(paragraph, numbering):
    num_pr = paragraph.find("w:pPr/w:numPr", NS)
    if num_pr is None:
        return None
    num_id = num_pr.find("w:numId", NS)
    level = num_pr.find("w:ilvl", NS)
    num_value = num_id.get(VAL, "") if num_id is not None else ""
    level_value = level.get(VAL, "0") if level is not None else "0"
    fmt = numbering.get(num_value, {}).get(level_value, "decimal")
    return ("ul" if fmt in {"bullet", "none"} else "ol", level_value)


def _is_blockquote(paragraph, style, quote_styles, blog_article=False):
    if style.startswith("Heading") or paragraph.find("w:pPr/w:numPr", NS) is not None:
        return False
    if style in quote_styles or re.match(r"^>\s+\S", _paragraph_text(paragraph)):
        return True
    # The two blog drafts use a left inset for standalone callouts.
    # Right-only indents are ordinary prose, and hanging indents are lists.
    # Preserve the explicitly requested plain closing paragraph in the Thần Tài draft.
    if not blog_article or style != "Normal":
        return False
    indent = paragraph.find("w:pPr/w:ind", NS)
    if indent is None:
        return False
    def amount(name):
        try:
            return int(indent.get(f"{{{W}}}{name}", "0"))
        except ValueError:
            return 0
    return max(amount("left"), amount("start")) > 0 and amount("hanging") == 0 and amount("firstLine") == 0

def _before_body_paragraphs(body, marker_index):
    result = []
    for child in list(body)[:marker_index]:
        result.extend(child.findall(".//w:p", NS) if child.tag.endswith("}tbl") else ([child] if child.tag.endswith("}p") else []))
    return [(_paragraph_text(p), p) for p in result if _paragraph_text(p)]


def _body_start(body):
    for i, child in enumerate(list(body)):
        if child.tag.endswith("}p") and "正文" in _paragraph_text(child) and "-" in _paragraph_text(child):
            return i
    raise ValueError("DOCX does not contain the expected 正文 divider")


def _frontmatter_value(paragraphs, label_pattern):
    for i, (text, _) in enumerate(paragraphs):
        if re.search(label_pattern, text, re.I):
            value = re.sub(label_pattern, "", text, count=1, flags=re.I).strip(" ：:")
            if value and not re.fullmatch(r"[\d\s字符字]+", value):
                return value
            for next_text, _ in paragraphs[i + 1:i + 5]:
                next_text = next_text.strip()
                if next_text and not re.fullmatch(r"[\d\s字符字]+", next_text) and not re.search(r"^(?:[1-9]、|图片|推荐位置|主题|Title|ALT|文件名|名称|属性|推荐内容)", next_text, re.I):
                    return next_text
    return ""


def _field(group, names):
    pattern = re.compile(r"^(?:" + "|".join(names) + r")\s*[：:]?\s*(.*)$", re.I)
    for i, text in enumerate(group):
        match = pattern.match(text.strip())
        if not match:
            continue
        value = match.group(1).strip()
        if value and not re.fullmatch(r"[\d\s字符字（）()]+", value):
            return _clean_field(value)
        for following in group[i + 1:i + 4]:
            following = following.strip()
            if following and not re.fullmatch(r"[\d\s字符字（）()]+", following) and not re.match(r"^(?:推荐位置|主题|Title|ALT|文件名|名称|属性|推荐内容)", following, re.I):
                return _clean_field(following)
    return ""


def _clean_field(value):
    value = re.sub(r"[（(]\s*\d+\s*字符\s*[）)]", "", value)
    value = re.sub(r"\s*\d+\s*字符\s*$", "", value)
    return value.strip()


def _image_specs(paragraphs, assets_dir):
    texts = [text for text, _ in paragraphs]
    found = []
    for i, text in enumerate(texts):
        match = re.search(r"([A-Za-z0-9_-]+\.webp)", text, re.I)
        if not match:
            continue
        previous = max((idx for idx, item in found), default=-1)
        group_start = previous + 1
        image_heading = max((j for j in range(group_start, i) if re.match(r"图片\s*0?\d+", texts[j], re.I)), default=group_start)
        group = texts[image_heading:i + 1]
        filename = match.group(1)
        spec = {
            "filename": filename,
            "subject": _field(group, ["主题"]) or filename.rsplit(".", 1)[0].replace("-", " "),
            "title": _field(group, ["Title", "TITLE", "标题"]) or filename.rsplit(".", 1)[0].replace("-", " "),
            "alt": _field(group, ["ALT", "Alt", "替代文本"]) or _field(group, ["主题"]) or filename.rsplit(".", 1)[0].replace("-", " "),
            "position": next((x for x in group if "推荐位置" in x), ""),
        }
        if (assets_dir / filename).exists():
            found.append((i, spec))
    return [spec for _, spec in found]


def _norm(value):
    value = unicodedata.normalize("NFD", value.casefold())
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", "", value)


def _paragraph_html(paragraph, style, is_home, relationships, quote_styles, blog_article=False):
    text = _paragraph_text(paragraph)
    if style.startswith("Heading"):
        level = int(re.search(r"\d+", style).group())
        headline = level == 1
        if level == 1:
            level = 1
        else:
            level = min(level, 3)
        rendered_text = (f'<b class="section-title-line section-title-line--left" aria-hidden="true"></b>'
                         f'<span class="section-title-main">{escape(text)}</span>'
                         f'<b class="section-title-line section-title-line--right" aria-hidden="true"></b>') if headline else escape(text)
        title_class = ' class="section-title section-title-center"' if headline else ""
        return f"<h{level}{title_class}>{rendered_text}</h{level}>"
    if not text:
        return ""
    content = _inline_html(paragraph, relationships)
    if _is_blockquote(paragraph, style, quote_styles, blog_article):
        if re.match(r"^>\s+\S", text):
            content = re.sub(r"^((?:<(?:strong|em|u)>)*?)&gt;\s*", r"\1", content, count=1)
        return f"<blockquote><p>{content}</p></blockquote>"
    return f"<p>{content}</p>"


def _table_html(table, relationships):
    rows = []
    for row in table.findall("w:tr", NS):
        cells = []
        for cell in row.findall("w:tc", NS):
            paragraphs = [p for p in cell.findall("w:p", NS) if _paragraph_text(p)]
            content = "<br>".join(_inline_html(p, relationships) for p in paragraphs)
            cells.append(content)
        if any(cells):
            rows.append(cells)
    if not rows:
        return ""
    out = ['<div class="table-scroll"><table class="content-table"><tbody>']
    for ridx, row in enumerate(rows):
        out.append("<tr>")
        for cell in row:
            tag = "th" if ridx == 0 else "td"
            out.append(f"<{tag}>{cell}</{tag}>")
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def _load_security_article(body, assets_dir, docx_path, relationships, quote_styles):
    """Read the Vietnamese publication notes following this article's body."""
    paragraphs = [p for p in body.findall("w:p", NS) if _paragraph_text(p)]
    end = next(i for i, p in enumerate(paragraphs)
               if _paragraph_text(p) == "Thông tin xuất bản dự kiến")
    article, notes = paragraphs[:end], paragraphs[end:]
    note_text = [_paragraph_text(p) for p in notes]
    def field(label):
        pattern = re.compile(r"^" + label + r"(?:\s*\([^)]*\))?\s*[—–-]\s*(.+)$", re.I)
        return next((m.group(1).strip() for t in note_text if (m := pattern.match(t))), "")
    specs = []
    for i, text in enumerate(note_text):
        if not re.fullmatch(r"Hình \d+\s*[—–-]\s*Bản đề xuất", text, re.I):
            continue
        group = note_text[i+1:i+7]
        def image_field(label):
            pattern = re.compile(r"^" + label + r"(?:\s*\([^)]*\))?\s*[—–-]\s*(.+)$", re.I)
            return next((m.group(1).strip() for t in group if (m := pattern.match(t))), "")
        filename = image_field("Tên tệp")
        path = docx_path.stem + "/" + filename
        if not filename or not (assets_dir / path).is_file():
            raise ValueError(f"Missing article image: {path}")
        specs.append({"filename": path, "subject": image_field("Chủ đề"),
                      "title": image_field("Title"), "alt": image_field("ALT dự kiến"),
                      "position": image_field("Vị trí")})
    # Match the document's placement notes to the corresponding section headings.
    anchors = {
        "mật khẩu riêng": "Mật khẩu riêng và cách lưu giữ an toàn",
        "xác thực bổ sung": "Xác thực nhiều yếu tố giúp bảo vệ tài khoản ra sao",
        "xử lý thông tin bị lộ": "Cách xử lý khi nghi ngờ thông tin đăng nhập bị lộ",
    }
    parts = []
    placed = set()
    in_faq = False
    heading = ""
    in_mfa = False
    mfa_subheadings = {
        "Xác thực nhiều yếu tố bổ sung": "Xác thực nhiều yếu tố hoạt động như thế nào",
        "Trước khi đổi điện thoại": "Chuyển phương thức xác thực khi đổi thiết bị",
        "Khi xem một yêu cầu xác thực": "Kiểm tra yêu cầu xác thực bất thường",
        "Với email khôi phục": "Bảo vệ email khôi phục",
    }
    added_mfa_headings = set()
    merged_recovery_note = False
    for p in article:
        text = _paragraph_text(p)
        style = _paragraph_style(p)
        if text.startswith("Nếu trình quản lý đề xuất đổi mật khẩu đã xuất hiện trong một vụ lộ dữ liệu"):
            parts.append(
                "<blockquote><p>"
                "Nếu trình quản lý cảnh báo mật khẩu bị lộ, hãy đổi mật khẩu trên trang chính thức đã xác minh. "
                "Không gửi mật khẩu cũ cho người khác. Trên thiết bị dùng chung, hãy đăng xuất và kiểm tra tính năng tự lưu. "
                "Chỉ ghi tên dịch vụ và trạng thái đã đổi, không ghi mật khẩu."
                "</p></blockquote>"
            )
            continue
        if text.startswith("Nếu không còn quyền truy cập, tìm quy trình khôi phục"):
            continue
        if text.startswith("Xem thêm F8BET không đăng nhập được khi thông báo lỗi"):
            previous = next((_paragraph_text(item) for item in article
                             if _paragraph_text(item).startswith("Nếu không còn quyền truy cập, tìm quy trình khôi phục")), "")
            if not previous:
                raise ValueError("Missing recovery note to merge")
            parts.append("<blockquote><p>" + escape(previous + " " + text) + "</p></blockquote>")
            merged_recovery_note = True
            continue
        if style == "Heading1" and not heading:
            heading = text
        if style == "Heading2":
            in_faq = text.casefold().startswith("câu hỏi thường gặp")
            in_mfa = text == "Xác thực nhiều yếu tố giúp bảo vệ tài khoản ra sao"
        elif in_mfa:
            for prefix, subheading in mfa_subheadings.items():
                if text.startswith(prefix) and prefix not in added_mfa_headings:
                    parts.append("<h3>" + escape(subheading) + "</h3>")
                    added_mfa_headings.add(prefix)
        if in_faq and style == "Normal" and text.endswith("?"):
            parts.append("<h3>" + escape(text) + "</h3>")
        else:
            parts.append(_paragraph_html(p, style, False, relationships, quote_styles))
        if style == "Heading2":
            for i, spec in enumerate(specs):
                target = anchors.get(spec["position"].casefold())
                if target == text and i not in placed:
                    parts.append(_figure(spec))
                    placed.add(i)
    if len(placed) != len(specs):
        raise ValueError("An image placement in the security article could not be matched")
    if len(added_mfa_headings) != len(mfa_subheadings):
        raise ValueError("A security article MFA subsection could not be matched")
    if not merged_recovery_note:
        raise ValueError("Security article recovery note could not be merged")
    return {"title": field("Title"), "description": field("Description"),
            "body_html": "".join(parts), "heading": heading, "image_count": len(specs),
            "social_image": specs[0]["filename"] if specs else ""}


def load_article(docx_path: Path, assets_dir: Path, is_home: bool = False, fallback_image: str = "f8bet-information-security.webp"):
    with ZipFile(docx_path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
        relationships = _relationships(archive)
        numbering = _numbering_map(archive)
        quote_styles = {"Quote", "IntenseQuote", "Quotation", "BlockText"}
        if "word/styles.xml" in archive.namelist():
            styles = ET.fromstring(archive.read("word/styles.xml"))
            quote_names = {"quote", "intense quote", "quotation", "block text", "trích dẫn", "引用", "明显引用", "加强引用"}
            for item in styles.findall("w:style", NS):
                name = item.find("w:name", NS)
                if name is not None and name.get(VAL, "").casefold() in quote_names:
                    quote_styles.add(item.get(f"{{{W}}}styleId", ""))
    body = root.find(".//w:body", NS)
    if docx_path.stem == "01-bao-mat-tai-khoan":
        return _load_security_article(body, assets_dir, docx_path, relationships, quote_styles)
    marker_index = _body_start(body)
    frontmatter = _before_body_paragraphs(body, marker_index)
    seo_title = _frontmatter_value(frontmatter, r"^\s*3、title(?:【[^】]*】)?\s*[：:]?")
    description = _frontmatter_value(frontmatter, r"^\s*4、description(?:【[^】]*】)?\s*[：:]?")
    specs = _image_specs(frontmatter, assets_dir)

    children = list(body)[marker_index + 1:]
    heading_texts = [_paragraph_text(child) for child in children if child.tag.endswith("}p") and _paragraph_style(child).startswith("Heading")]
    heading1 = next((text for child in children if child.tag.endswith("}p") and _paragraph_style(child) == "Heading1" for text in [_paragraph_text(child)] if text), "")
    assigned = []
    for index, spec in enumerate(specs):
        position = spec["position"]
        target = re.search(r"【([^】]+)】", position)
        spec["anchor"] = target.group(1) if target else ("__first_h1__" if index == 0 or "h1" in position.casefold() else "")
        assigned.append(False)

    # Preserve the writer's headings, paragraphs and genuine Word tables.
    body_parts = []
    seen_h1 = False
    list_tag = None
    for child in children:
        if child.tag.endswith("}p"):
            text = _paragraph_text(child)
            if not text:
                continue
            style = _paragraph_style(child)
            list_info = _list_info(child, numbering)
            if list_info:
                current_tag, level = list_info
                if list_tag != current_tag:
                    if list_tag:
                        body_parts.append(f"</{list_tag}>")
                    list_tag = current_tag
                    body_parts.append(f'<{list_tag} class="doc-list">')
                content = _inline_html(child, relationships)
                body_parts.append(f'<li class="list-level-{int(level)}">{content}</li>')
            else:
                if list_tag:
                    body_parts.append(f"</{list_tag}>")
                    list_tag = None
                body_parts.append(_paragraph_html(child, style, is_home, relationships, quote_styles, docx_path.stem in {"no-hu-than-tai", "luat-choi-baccarat"}))
            if style == "Heading1" and not seen_h1:
                seen_h1 = True
                for i, spec in enumerate(specs):
                    if spec["anchor"] == "__first_h1__":
                        body_parts.append(_figure(spec))
                        assigned[i] = True
            elif style == "Heading2":
                norm_heading = _norm(text)
                for i, spec in enumerate(specs):
                    anchor = spec["anchor"]
                    if assigned[i] or not anchor or anchor == "__first_h1__":
                        continue
                    norm_anchor = _norm(anchor)
                    if norm_anchor and (norm_anchor in norm_heading or norm_heading in norm_anchor):
                        body_parts.append(_figure(spec))
                        assigned[i] = True
        elif child.tag.endswith("}tbl"):
            if list_tag:
                body_parts.append(f"</{list_tag}>")
                list_tag = None
            table_html = _table_html(child, relationships)
            if table_html:
                body_parts.append(table_html)
    if list_tag:
        body_parts.append(f"</{list_tag}>")

    for i, is_assigned in enumerate(assigned):
        if not is_assigned and i < len(specs):
            # Place any unmatched image after the article's first subheading.
            insert_at = next((j + 1 for j, part in enumerate(body_parts) if part.startswith("<h2>")), len(body_parts))
            body_parts.insert(insert_at, _figure(specs[i]))

    return {
        "title": seo_title,
        "description": description,
        "body_html": "".join(body_parts),
        "heading": heading1,
        "image_count": len(specs),
        "social_image": specs[0]["filename"] if specs else fallback_image,
    }


def _figure(spec):
    filename = escape(spec["filename"], quote=True)
    alt = escape(spec["alt"], quote=True)
    title = escape(spec["title"], quote=True)
    subject = escape(spec["subject"], quote=True)
    return f'<figure class="article-image"><img loading="lazy" src="assets/{filename}" alt="{alt}" title="{title}" data-subject="{subject}"><figcaption>{subject}</figcaption></figure>'
