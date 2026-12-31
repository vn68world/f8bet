# -*- coding: utf-8 -*-
from pathlib import Path
from html import escape
from html import unescape
import json
import re
from article_source import load_article
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit, urlunsplit, parse_qsl, urlencode
import unicodedata

ROOT = Path(__file__).parent
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)

pages = [
 ('index.html','Trang Chủ','F8BET – Cổng trò chơi trực tuyến, hướng dẫn và thông tin thương hiệu','Khám phá các danh mục trò chơi, hướng dẫn sử dụng và thông tin thương hiệu F8BET. Tìm hiểu cách tiếp cận giải trí trực tuyến có trách nhiệm.','home'),
 ('game-bai.html','Game Bài','Game Bài F8BET – Khám phá trò chơi bài trực tuyến','Tìm hiểu danh mục game bài F8BET, cách đọc luật, chọn bàn chơi và lưu ý quản lý thời gian khi giải trí trực tuyến.','cards'),
 ('no-hu.html','Nổ Hũ','Nổ Hũ F8BET – Thông tin danh mục trò chơi slot','Khám phá thông tin về trò chơi nổ hũ, cách tìm hiểu luật chơi, tính năng và các lưu ý an toàn tại F8BET.','slots'),
 ('da-ga.html','Đá Gà','Đá Gà F8BET – Thông tin và hướng dẫn tham khảo','Tìm hiểu chuyên mục đá gà F8BET, các nội dung tham khảo, quy tắc truy cập và lời nhắc chơi có trách nhiệm.','arena'),
 ('the-thao.html','Thể Thao','Thể Thao F8BET – Theo dõi danh mục thể thao','Khám phá chuyên mục thể thao F8BET, cách đọc thông tin sự kiện và sử dụng các tính năng một cách chủ động.','sports'),
 ('xo-so.html','Xổ Số','Xổ Số F8BET – Hướng dẫn tìm hiểu danh mục','Tìm hiểu danh mục xổ số F8BET, cách tham khảo thông tin và những nguyên tắc cần biết trước khi tham gia.','lottery'),
 ('huong-dan.html','Hướng Dẫn','Hướng Dẫn F8BET – Bắt đầu và sử dụng website','Hướng dẫn truy cập, tìm danh mục, bảo vệ tài khoản và liên hệ hỗ trợ trên website F8BET.','guide'),
 ('gioi-thieu.html','Giới Thiệu F8BET','Giới Thiệu F8BET – Tổng quan thương hiệu và website','Tìm hiểu về F8BET, cấu trúc website, danh mục nội dung và nguyên tắc cung cấp thông tin minh bạch.','about'),
 ('choi-co-trach-nhiem.html','Chơi Có Trách Nhiệm','Chơi Có Trách Nhiệm – Nguyên tắc giải trí an toàn | F8BET','F8BET khuyến khích người dùng xem giải trí là hoạt động có giới hạn, quản lý thời gian và chi tiêu, đồng thời tìm hỗ trợ khi cần.','responsible'),
 ('mien-trach-nhiem.html','Miễn Trách Nhiệm','Miễn Trách Nhiệm | F8BET','Phạm vi thông tin tham khảo, giới hạn trách nhiệm và lưu ý khi sử dụng website F8BET.','disclaimer'),
 ('quyen-rieng-tu.html','Quyền Riêng Tư','Quyền Riêng Tư | F8BET','Tìm hiểu nguyên tắc quyền riêng tư, dữ liệu kỹ thuật, mục đích sử dụng và lựa chọn của người truy cập F8BET.','privacy'),
 ('cau-hoi-thuong-gap.html','Câu Hỏi Thường Gặp','Câu Hỏi Thường Gặp về F8BET – Hướng dẫn nhanh','Giải đáp câu hỏi thường gặp về website F8BET, danh mục nội dung, quyền riêng tư, an toàn tài khoản và chơi có trách nhiệm.','faq'),
 ('no-hu-than-tai.html','Nổ Hũ Thần Tài','Nổ Hũ Thần Tài F8BET – Thông tin và hướng dẫn','Tìm hiểu thông tin tham khảo về Nổ Hũ Thần Tài, cách đọc luật chơi và các lưu ý giải trí có trách nhiệm.','slots'),
 ('luat-choi-baccarat.html','Luật Chơi Baccarat','Luật Chơi Baccarat: Quy Tắc Chia Bài, Tính Điểm Và Rút Bài','Tìm hiểu cách chia bài Baccarat, cách tính điểm, Natural và quy tắc rút lá thứ ba theo Punto Banco.','cards'),
 ('bao-mat-tai-khoan.html','Bảo mật tài khoản','Bảo mật tài khoản: Những điểm cần biết về mật khẩu riêng','Mật khẩu riêng và phương thức khôi phục giúp bảo vệ tài khoản. Xem cách nhận biết yêu cầu đăng nhập bất thường và xử lý khi thông tin có dấu hiệu bị lộ.','guide'),
]
article_docs = {
 'index.html':'f8bet', 'game-bai.html':'game-bai', 'no-hu.html':'no-hu',
 'da-ga.html':'da-ga', 'the-thao.html':'the-thao', 'xo-so.html':'xo-so',
 'huong-dan.html':'huong-dan', 'gioi-thieu.html':'gioi-thieu',
 'choi-co-trach-nhiem.html':'choi-co-trach-nhiem',
 'mien-trach-nhiem.html':'mien-trach-nhiem',
 'quyen-rieng-tu.html':'quyen-rieng-tu', 'cau-hoi-thuong-gap.html':'cau-hoi-thuong-gap'
 , 'no-hu-than-tai.html':'no-hu-than-tai', 'luat-choi-baccarat.html':'luat-choi-baccarat',
 'bao-mat-tai-khoan.html':'01-bao-mat-tai-khoan'
}
updated_dates = {
 'index.html':'2026-03-31',
 'game-bai.html':'2026-04-28',
 'no-hu.html':'2026-06-02',
 'da-ga.html':'2026-08-13',
 'the-thao.html':'2026-07-20',
 'xo-so.html':'2026-09-09',
 'huong-dan.html':'2026-09-25',
 'gioi-thieu.html':'2026-10-12',
 'choi-co-trach-nhiem.html':'2026-10-27',
 'mien-trach-nhiem.html':'2026-11-06',
 'quyen-rieng-tu.html':'2026-11-23',
 'cau-hoi-thuong-gap.html':'2026-12-03',
 'no-hu-than-tai.html':'2026-12-11',
 'luat-choi-baccarat.html':'2026-12-17',
 'bao-mat-tai-khoan.html':'2026-12-31',
}
nav = [('index.html','F8BET'),('game-bai.html','GAME BÀI'),('no-hu.html','Nổ Hũ'),('da-ga.html','ĐÁ GÀ'),('the-thao.html','THỂ THAO'),('xo-so.html','XỔ SỐ'),('huong-dan.html','Hướng dẫn')]
footer_links = [('gioi-thieu.html','Giới Thiệu F8BET'),('choi-co-trach-nhiem.html','Chơi Có Trách Nhiệm'),('mien-trach-nhiem.html','Miễn Trách Nhiệm'),('quyen-rieng-tu.html','Quyền Riêng Tư'),('cau-hoi-thuong-gap.html','Câu Hỏi Thường Gặp')]
category_cards = [
 ('game-bai.html','category-game-bai.webp','Game Bài','Khám phá danh mục Game Bài F8BET'),
 ('xo-so.html','category-xo-so.webp','Xổ Số','Khám phá danh mục Xổ Số F8BET'),
 ('the-thao.html','category-the-thao.webp','Thể Thao','Khám phá danh mục Thể Thao F8BET'),
 ('no-hu.html','category-no-hu.webp','Nổ Hũ','Khám phá danh mục Nổ Hũ F8BET'),
 ('da-ga.html','category-da-ga.webp','Đá Gà','Khám phá danh mục Đá Gà F8BET'),
]


def route_path_for_file(filename):
    if filename == 'index.html':
        return '/'
    slug = filename[:-5]
    return f'/{slug}/'


def normalize_slug(value):
    value = unicodedata.normalize('NFKD', value.replace('đ', 'd').replace('Đ', 'D'))
    return ''.join(char for char in value if not unicodedata.combining(char)).lower()


route_by_slug = {normalize_slug(filename[:-5]): route_path_for_file(filename) for filename, *_ in pages if filename != 'index.html'}


def normalize_internal_links(content):
    def replace(match):
        raw_href = match.group(1)
        parsed = urlsplit(raw_href)
        if parsed.netloc.lower() not in {'f8betgame.co.com', 'www.f8betgame.co.com'}:
            return match.group(0)
        slug = unquote(parsed.path).strip('/')
        if slug in {'', 'index.html', 'index'}:
            return 'href="/"'
        if slug.endswith('.html'):
            slug = slug[:-5]
        clean_route = route_by_slug.get(normalize_slug(slug))
        return f'href="{clean_route}"' if clean_route else match.group(0)
    return re.sub(r'href="(https?://[^\"]+)"', replace, content, flags=re.I)


def remove_unavailable_internal_links(content):
    # The supplied page set has no terms-and-conditions page, so keep its
    # wording while avoiding links to an unpublished route.
    pattern = r'<a\b(?=[^>]*href="https://f8betgame\.co\.com/dieu-khoan-va-dieu-kien/")[^>]*>(.*?)</a>'
    return re.sub(pattern, r'\1', content, flags=re.I | re.S)


def clean_article_links(content):
    # Remove tracking parameters while preserving other query parameters.
    def clean_href(match):
        raw = unescape(match.group(1))
        parsed = urlsplit(raw)
        query = parse_qsl(parsed.query, keep_blank_values=True)
        filtered = [(key, value) for key, value in query
                    if not (key.lower() == 'utm_source' and value.lower() == 'chatgpt.com')]
        if filtered == query:
            return match.group(0)
        clean = urlunsplit((parsed.scheme, parsed.netloc, parsed.path,
                            urlencode(filtered), parsed.fragment))
        return 'href="' + escape(clean, quote=True) + '"'
    content = re.sub(r'href="([^"]+)"', clean_href, content, flags=re.I)
    # The linked article is unpublished. Keep the explanation on this page.
    content = re.sub(
        r'Để xem thêm các ví dụ về cách tính điểm, bạn có thể tham khảo mục\s*'
        r'<a\b(?=[^>]*href="https?://(?:www\.)?f8betgame\.co\.com/cach-tinh-diem-baccarat/?(?:[?#][^"]*)?")[^>]*>.*?</a>\.',
        'Bảng trên tóm tắt giá trị điểm của từng lá bài.',
        content, flags=re.I | re.S,
    )
    return content


category_markup = '<section class="category-shortcuts" aria-label="Danh mục F8BET"><button class="category-carousel-button category-carousel-prev" type="button" aria-label="Cuộn danh mục sang trái"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 18-6-6 6-6"/></svg></button><div class="category-card-viewport"><div class="category-card-grid">'+''.join(
    f'<a class="category-card-link" href="{route_path_for_file(href)}" aria-label="{escape(label)} F8BET"><img loading="lazy" src="assets/{filename}" alt="{escape(subject)}" title="{escape(subject)}" data-subject="{escape(subject)}"></a>'
    for href, filename, label, subject in category_cards
)+'</div></div><button class="category-carousel-button category-carousel-next" type="button" aria-label="Cuộn danh mục sang phải"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg></button></section>'

colors = {'home':'#83dfff','cards':'#ffd36f','slots':'#ff9ed0','arena':'#ffa17a','sports':'#9ee9b0','lottery':'#d8b8ff','guide':'#9ed7ff','about':'#ffd36f','responsible':'#9ee9b0','disclaimer':'#b8d9ff','privacy':'#b8d9ff','faq':'#ffd36f'}
names = {'home':'Biển ánh sáng F8BET','cards':'Bàn bài chiến lược','slots':'Kho báu sắc màu','arena':'Đấu trường truyền thống','sports':'Sân chơi thể thao','lottery':'Vòng quay may mắn','guide':'Hướng dẫn bắt đầu','about':'Không gian F8BET','responsible':'Cân bằng giải trí','disclaimer':'Thông tin minh bạch','privacy':'Bảo vệ riêng tư','faq':'Trung tâm trợ giúp'}
for _,_,_,_,key in pages:
    label, color = names[key], colors[key]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 650" role="img"><defs><linearGradient id="g" x2="1" y2="1"><stop stop-color="#092342"/><stop offset="1" stop-color="#145b85"/></linearGradient><radialGradient id="r"><stop stop-color="{color}" stop-opacity=".85"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs><rect width="1200" height="650" rx="36" fill="url(#g)"/><circle cx="870" cy="260" r="330" fill="url(#r)"/><path d="M0 500 Q160 420 320 500T640 500T960 500T1280 500V700H0Z" fill="#63d9ef" opacity=".18"/><path d="M0 550 Q160 470 320 550T640 550T960 550T1280 550" fill="none" stroke="#8beaff" stroke-width="5" opacity=".65"/><circle cx="895" cy="275" r="132" fill="none" stroke="{color}" stroke-width="3" opacity=".45"/><circle cx="895" cy="275" r="104" fill="none" stroke="#fff0b0" stroke-width="2" opacity=".6"/><path d="M820 290l75-104 75 104-75 75z" fill="{color}" opacity=".18" stroke="{color}" stroke-width="3"/><text x="76" y="290" fill="#f5f8fa" font-family="Arial,sans-serif" font-size="58" font-weight="700">{escape(label)}</text><text x="80" y="350" fill="#a9dced" font-family="Arial,sans-serif" font-size="25">F8BET • TRẢI NGHIỆM CÓ TRÁCH NHIỆM</text><path d="M80 390h180" stroke="{color}" stroke-width="5" stroke-linecap="round"/></svg>'''
    (ASSETS / f'{key}.svg').write_text(svg, encoding='utf-8')

(ASSETS / 'gift.svg').write_text('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 110"><defs><linearGradient id="b" x2="1" y2="1"><stop stop-color="#9beaff"/><stop offset="1" stop-color="#2885ff"/></linearGradient><linearGradient id="r"><stop stop-color="#fff0a3"/><stop offset="1" stop-color="#ffb41f"/></linearGradient><filter id="s"><feDropShadow dx="0" dy="4" stdDeviation="3" flood-color="#114b9a" flood-opacity=".35"/></filter></defs><g filter="url(#s)" stroke="#eafaff" stroke-width="2"><path fill="url(#b)" d="M15 43h70v53H15z"/><path fill="#4caaff" d="M10 34h80v17H10z"/><path fill="url(#r)" d="M43 34h14v62H43z"/><path fill="url(#r)" d="M10 36h80v10H10z"/><path d="M49 35C15 31 22 5 39 13c10 5 11 20 11 22Zm2 0c34-4 27-30 10-22-10 5-11 20-10 22Z" fill="url(#r)"/></g><path d="m88 8 3 8 8 3-8 3-3 8-3-8-8-3 8-3z" fill="#fff2a1"/><circle cx="13" cy="19" r="3" fill="#fff"/></svg>''', encoding='utf-8')

def links(items, cls=''):
    return ''.join(f'<a class="{cls}" href="{route_path_for_file(href)}">{escape(label)}</a>' for href,label in items)

nav_icons = {
 'index.html':'<svg viewBox="0 0 24 24"><path d="m3 11 9-8 9 8v10h-6v-7H9v7H3z"/></svg>',
 'game-bai.html':'<svg viewBox="0 0 24 24"><rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><rect x="13" y="13" width="8" height="8" rx="2"/></svg>',
 'no-hu.html':'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/><path d="M12 1v3M12 20v3M1 12h3m16 0h3"/></svg>',
 'da-ga.html':'<svg viewBox="0 0 24 24"><path d="M5 20c0-4 1-7 4-9l-1-3 3 1 2-3 2 1 1 4 3 2-2 2 1 5H5z"/><path d="M10 5c-1-3 3-4 4-2l2 2M8 20l-1 2m7-2 1 2"/></svg>',
 'the-thao.html':'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="m12 7 3 2-1 4h-4L9 9zm-3 2-3-1m8 5 2 4m-6-4-3 4m9-8 3-1"/></svg>',
 'xo-so.html':'<svg viewBox="0 0 24 24"><circle cx="7" cy="8" r="4"/><circle cx="17" cy="8" r="4"/><circle cx="12" cy="17" r="4"/><path d="M6 8h2m8 0h2m-7 9h2"/></svg>',
 'huong-dan.html':'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.6 2.6 0 1 1 4.5 1.8c-1.2 1.1-2 1.4-2 3M12 17.5v.1"/></svg>'
}
nav_labels = {'index.html':'TRANG CHỦ','game-bai.html':'GAME BÀI','no-hu.html':'NỔ HŨ','da-ga.html':'ĐÁ GÀ','the-thao.html':'THỂ THAO','xo-so.html':'XỔ SỐ','huong-dan.html':'HƯỚNG DẪN'}
nav_markup = ''.join(f'<a href="{route_path_for_file(href)}"><span class="nav-icon" aria-hidden="true">{nav_icons[href]}</span><span>{nav_labels[href]}</span></a>' for href,_ in nav)
header = '<header class="site-header"><div class="header-top"><div class="header-top-inner"><a class="brand" href="/" aria-label="F8BET Trang chủ"><img class="brand-logo" src="assets/f8bet-logo.webp" alt="F8BET" title="F8BET" data-subject="Logo thương hiệu F8BET"><span class="brand-copy"><small>GIẢI TRÍ CÓ TRÁCH NHIỆM</small></span></a><div class="header-actions" aria-label="Tài khoản"><a class="header-action" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer">Đăng Ký</a><a class="header-action" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer">Đăng Nhập</a></div><button class="menu-toggle" aria-label="Mở menu" aria-expanded="false"><span></span><span></span><span></span></button></div></div><div class="nav-band"><nav class="main-nav" aria-label="Điều hướng chính">'+nav_markup+'</nav></div></header>'
footer = '<footer class="site-footer"><div class="footer-grid"><section><h2 class="footer-brand-heading"><img src="assets/f8bet-logo.webp" alt="F8BET" title="F8BET" data-subject="Logo thương hiệu F8BET"></h2><p>F8BET mang đến hệ thống thông tin về Game Bài, Nổ Hũ, Đá Gà, Thể Thao và Xổ Số. Khám phá đặc điểm từng trò chơi, luật chơi, thuật ngữ phổ biến, thông tin thương hiệu và hướng dẫn F8BET. Nội dung được trình bày rõ ràng, giúp người đọc dễ dàng tra cứu và tìm hiểu.</p></section><section class="footer-menu"><h2>MENU</h2><div class="footer-links">'+links(footer_links)+'</div></section><section class="footer-contact"><h2>LIÊN HỆ</h2><p class="contact-address"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 22s7-6.2 7-13a7 7 0 1 0-14 0c0 6.8 7 13 7 13Zm0-9.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7Z"/></svg><span>Số 05, đường Phạm Hùng, Phường Cầu Giấy, Thành phố Hà Nội, Việt Nam.</span></p><nav class="social-links" aria-label="Mạng xã hội F8BET"><a href="https://www.youtube.com/@F8BETgame-co" target="_blank" rel="noopener noreferrer" aria-label="YouTube F8BET" title="YouTube"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8ZM9.6 15.6V8.4l6.2 3.6-6.2 3.6Z"/></svg></a><a href="https://www.facebook.com/profile.php?id=61595464887373" target="_blank" rel="noopener noreferrer" aria-label="Facebook F8BET" title="Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 21v-8h2.7l.4-3h-3.1V8.1c0-.9.3-1.5 1.6-1.5h1.7V3.9c-.3 0-1.4-.1-2.6-.1-2.6 0-4.4 1.6-4.4 4.5V10H7v3h2.8v8h3.7Z"/></svg></a><a href="https://x.com/gamef8bet" target="_blank" rel="noopener noreferrer" aria-label="X F8BET" title="X (Twitter)"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.9 2h3.3l-7.2 8.2L23.5 22h-6.6l-5.2-7.1L5.5 22H2.2l7.7-8.8L1.5 2h6.7l4.7 6.6zm-1.2 18h1.8L7.4 3.9H5.5z"/></svg></a><a href="https://www.instagram.com/f8betgame/" target="_blank" rel="noopener noreferrer" aria-label="Instagram F8BET" title="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.7" r=".8"/></svg></a></nav><a class="app-download" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer">Tải F8BET App</a></section></div><div class="copyright">© 2026 F8BET. Nội dung chỉ dành cho người đủ tuổi theo quy định địa phương.</div></footer>'
telegram_float = '<a class="telegram-float" href="https://t.me/vn123apps" target="_blank" rel="noopener noreferrer" aria-label="Liên hệ F8BET qua Telegram" title="Liên hệ qua Telegram"><img src="assets/telegram-icon.svg" alt="Biểu tượng Telegram" title="Biểu tượng Telegram" data-subject="Biểu tượng liên hệ Telegram" aria-hidden="true"></a>'

def faq_plain_text(value):
    return unescape(re.sub(r'<[^>]+>', '', value)).strip()

def faq_accordion(content, all_sections=False):
    pairs = []
    # Heading text generated from DOCX is plain escaped text. Keep it bounded
    # to one heading so a missing answer paragraph cannot swallow later FAQs.
    answer_pattern = r'(<p\b[^>]*>.*?</p>|<blockquote\b[^>]*>.*?</blockquote>)'
    question_pattern = re.compile(r'<h3\b([^>]*)>([^<]*)</h3>\s*'+answer_pattern, re.S | re.I)
    bold_question_pattern = re.compile(r'<p\b[^>]*>\s*<strong\b[^>]*>([^<]*)</strong>\s*</p>\s*'+answer_pattern, re.S | re.I)
    sections = re.split(r'(<h2\b[^>]*>.*?</h2>)', content, flags=re.S | re.I)
    in_faq_section = False
    for index, section in enumerate(sections):
        if re.match(r'<h2\b', section, re.I):
            heading = faq_plain_text(section)
            in_faq_section = all_sections or bool(re.search(r'câu hỏi thường gặp|hỏi đáp|\bfaq\b', heading, re.I))
            continue
        if not in_faq_section:
            continue
        def replace(match):
            heading_attrs, question_html, answer_html = match.groups()
            id_match = re.search(r'\bid="([^"]+)"', heading_attrs)
            id_attr = ' id="' + id_match.group(1) + '"' if id_match else '' 
            question = faq_plain_text(question_html)
            answer = faq_plain_text(answer_html)
            pairs.append({'@type': 'Question', 'name': question, 'acceptedAnswer': {'@type': 'Answer', 'text': answer}})
            return '<details class="faq-item"'+id_attr+'><summary><span>'+question_html+'</span></summary><div class="faq-answer">'+answer_html+'</div></details>'
        section = question_pattern.sub(replace, section)
        def replace_bold_question(match):
            question_html, answer_html = match.groups()
            question = faq_plain_text(question_html)
            answer = faq_plain_text(answer_html)
            pairs.append({'@type': 'Question', 'name': question, 'acceptedAnswer': {'@type': 'Answer', 'text': answer}})
            return '<details class="faq-item"><summary><span>'+question_html+'</span></summary><div class="faq-answer">'+answer_html+'</div></details>'
        sections[index] = bold_question_pattern.sub(replace_bold_question, section)
    return ''.join(sections), pairs


class HtmlFormatter(HTMLParser):
    """Format generated HTML with readable block indentation, preserving inline text."""
    block_tags = {
        'html', 'head', 'body', 'header', 'nav', 'main', 'footer', 'div',
        'section', 'article', 'h1', 'h2', 'h3', 'h4', 'p', 'ul', 'ol', 'li',
        'figure', 'figcaption', 'blockquote', 'details', 'summary', 'button', 'script',
        'meta', 'link', 'title'
    }
    void_tags = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
                 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.parts = []
        self.depth = 0
        self.line_open = False

    def _newline(self):
        if self.line_open:
            self.parts.append('\n')
            self.line_open = False

    def _start_line(self):
        if not self.line_open:
            self.parts.append('  ' * self.depth)
            self.line_open = True

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text()
        if tag in self.block_tags:
            self._newline()
            self._start_line()
            self.parts.append(raw)
            self._newline()
            if tag not in self.void_tags:
                self.depth += 1
        else:
            self._start_line()
            self.parts.append(raw)

    def handle_startendtag(self, tag, attrs):
        self._start_line()
        self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        raw = f'</{tag}>'
        if tag in self.block_tags:
            self._newline()
            if tag not in self.void_tags:
                self.depth = max(0, self.depth - 1)
            self._start_line()
            self.parts.append(raw)
            self._newline()
        else:
            self.parts.append(raw)

    def handle_data(self, data):
        if not data.strip() and not self.line_open:
            return
        self._start_line()
        self.parts.append(data)

    def handle_entityref(self, name):
        self.parts.append(f'&{name};')

    def handle_charref(self, name):
        self.parts.append(f'&#{name};')

    def handle_decl(self, decl):
        self._newline()
        self.parts.append(f'<!{decl}>\n')

    def handle_comment(self, data):
        self._newline()
        self._start_line()
        self.parts.append(f'<!--{data}-->')
        self._newline()

    def result(self):
        self._newline()
        return ''.join(self.parts).strip() + '\n'


def format_html_document(markup):
    formatter = HtmlFormatter()
    formatter.feed(markup)
    formatter.close()
    return formatter.result()


def image_dimensions(filename):
    image_path = ASSETS / filename
    if image_path.suffix.lower() == '.svg':
        svg = image_path.read_text(encoding='utf-8')
        view_box = re.search(r'viewBox=["\']\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)\s+([\d.]+)', svg)
        if view_box:
            return round(float(view_box.group(1))), round(float(view_box.group(2)))
    elif image_path.suffix.lower() == '.webp':
        data = image_path.read_bytes()
        offset = 12
        while offset + 8 <= len(data):
            chunk_type = data[offset:offset + 4]
            chunk_size = int.from_bytes(data[offset + 4:offset + 8], 'little')
            chunk = data[offset + 8:offset + 8 + chunk_size]
            if chunk_type == b'VP8X' and len(chunk) >= 10:
                return (1 + int.from_bytes(chunk[4:7], 'little'),
                        1 + int.from_bytes(chunk[7:10], 'little'))
            if chunk_type == b'VP8L' and len(chunk) >= 5 and chunk[0] == 0x2f:
                width = 1 + (((chunk[2] & 0x3f) << 8) | chunk[1])
                height = 1 + (((chunk[4] & 0x0f) << 10) | (chunk[3] << 2) | ((chunk[2] & 0xc0) >> 6))
                return width, height
            if chunk_type == b'VP8 ' and len(chunk) >= 10 and chunk[3:6] == b'\x9d\x01\x2a':
                return (int.from_bytes(chunk[6:8], 'little') & 0x3fff,
                        int.from_bytes(chunk[8:10], 'little') & 0x3fff)
            offset += 8 + chunk_size + (chunk_size & 1)
    return 800, 400

blog_posts = [
    {
        'route': '/bao-mat-tai-khoan/',
        'title': 'Bảo mật tài khoản: Cách bảo vệ thông tin và nhận biết lừa đảo',
        'card_title': 'Bảo mật tài khoản: Cách bảo vệ thông tin và nhận biết lừa đảo',
        'excerpt': 'Tìm hiểu cách dùng mật khẩu riêng, xác thực bổ sung và nhận biết yêu cầu đăng nhập bất thường.',
        'image': '01-bao-mat-tai-khoan/bao-mat-tai-khoan-1.webp',
        'alt': 'Minh họa mật khẩu riêng cho tài khoản và email',
        'image_title': 'Bảo mật tài khoản: Sơ đồ mật khẩu riêng theo từng trường hợp',
        'subject': 'Sơ đồ mật khẩu riêng trong nội dung về Bảo mật tài khoản',
    },
    {
        'route': '/luat-choi-baccarat/',
        'title': 'Luật Chơi Baccarat: Cách Chia Bài, Tính Điểm Và Xác Định Kết Quả',
        'card_title': 'Luật Chơi Baccarat: Cách Chia Bài, Tính Điểm Và Xác Định Kết Quả',
        'excerpt': 'Tìm hiểu cách chia bài, tính điểm và quy tắc rút lá bài thứ ba trong Punto Banco.',
        'image': 'luat-choi-baccarat-chia-bai.webp',
        'alt': 'Hai lá bài đầu tiên được chia cho Player và Banker trong Baccarat',
        'image_title': 'Luật chơi Baccarat: Chia bài cho Player và Banker',
        'subject': 'Ảnh đại diện bài viết Luật Chơi Baccarat',
    },
    {
        'route': '/no-hu-than-tai/',
        'title': 'Nổ Hũ Thần Tài – Chủ Đề Văn Hóa, Biểu Tượng Và Đặc Điểm Thiết Kế',
        'card_title': 'Nổ Hũ Thần Tài – Chủ Đề Văn Hóa, Biểu Tượng Và Đặc Điểm Thiết Kế',
        'excerpt': 'Tìm hiểu ý nghĩa biểu tượng, thiết kế văn hóa và cách tra cứu quy tắc của từng phiên bản.',
        'image': 'no-hu-than-tai-bieu-tuong.webp',
        'alt': 'Nổ Hũ Thần Tài với hình tượng Thần Tài và biểu tượng tài lộc',
        'image_title': 'Nổ Hũ Thần Tài: Hình tượng Thần Tài và biểu tượng tài lộc',
        'subject': 'Ảnh đại diện bài blog Nổ Hũ Thần Tài',
    },
]

def render_blog_card(post, variant, current_route=None):
    image = '<img src="assets/'+post['image']+'" alt="'+escape(post['alt'], quote=True)+'" title="'+escape(post['image_title'], quote=True)+'" data-subject="'+escape(post['subject'], quote=True)+'">'
    if variant == 'recent':
        current = ' aria-current="page"' if post['route'] == current_route else ''
        return '<a class="blog-recent-card" href="'+post['route']+'"'+current+' aria-label="'+escape(post['card_title'], quote=True)+'"><img style="display:block;width:84px;height:70px;max-width:84px;object-fit:cover;flex:none" src="assets/'+post['image']+'" alt="'+escape(post['alt'], quote=True)+'" title="'+escape(post['image_title'], quote=True)+'" data-subject="'+escape(post['subject'], quote=True)+'"><span>'+escape(post['card_title'])+'</span></a>'
    if variant == 'latest':
        return '<a class="latest-blog-card" href="'+post['route']+'">'+image+'<span class="latest-blog-title">'+escape(post['title'])+'</span><span class="latest-blog-excerpt">'+escape(post['excerpt'])+'</span></a>'
    return '<a class="blog-post-card" href="'+post['route']+'" aria-label="Đọc bài '+escape(post['card_title'], quote=True)+'">'+image+'<span class="blog-post-card-title">'+escape(post['card_title'])+'</span><span class="blog-post-card-description">'+escape(post['excerpt'])+'</span><span class="blog-post-card-cta">Đọc bài viết →</span></a>'


def render_latest_blog():
    cards = ''.join(render_blog_card(post, 'latest') for post in blog_posts)
    return ('<section class="latest-blog" aria-labelledby="latest-blog-title">'
            '<h2 id="latest-blog-title">Thông Tin Mới Cập Nhật</h2>'
            '<div class="latest-blog-controls" hidden>'
            '<button type="button" class="latest-blog-prev" aria-label="Bài viết trước" aria-controls="latest-blog-viewport">‹</button>'
            '<button type="button" class="latest-blog-next" aria-label="Bài viết tiếp theo" aria-controls="latest-blog-viewport">›</button></div>'
            '<div class="latest-blog-viewport" id="latest-blog-viewport" tabindex="0" aria-label="Danh sách bài viết mới">'
            '<div class="latest-blog-track">' + cards + '</div></div></section>')


for filename, title, seo_title, desc, key in pages:
    home = filename == 'index.html'
    updated_date = updated_dates[filename]
    source_path = ROOT/'articles'/f'{article_docs[filename]}.docx'
    if not source_path.is_file():
        # Published pages remain usable when the private Word drafts are absent.
        if not (ROOT / filename).is_file():
            raise FileNotFoundError(source_path)
        continue
    source_article = load_article(source_path, ASSETS, is_home=home, fallback_image=f'{key}.svg')
    seo_title = source_article['title'] or seo_title
    desc = source_article['description'] or desc
    social_image = source_article['social_image']
    route = route_path_for_file(filename)
    crumb = '' if home else '<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">F8BET</a><span aria-hidden="true">›</span><span>'+escape(title)+'</span></nav>'
    if filename in {'no-hu-than-tai.html', 'luat-choi-baccarat.html', 'bao-mat-tai-khoan.html'}:
        parent_slug, parent_title = {
            'no-hu-than-tai.html': ('no-hu', 'Nổ Hũ F8BET'),
            'luat-choi-baccarat.html': ('game-bai', 'Game Bài F8BET'),
            'bao-mat-tai-khoan.html': ('huong-dan', 'Hướng Dẫn F8BET'),
        }[filename]
        crumb = '<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">F8BET</a><span aria-hidden="true">›</span><a href="/'+parent_slug+'/">'+parent_title+'</a><span aria-hidden="true">›</span><span>'+escape(title)+'</span></nav>'
    banner = '<div class="hero-banner"><img src="assets/f8bet-banner.webp" alt="Banner F8BET với nội dung Cao Thủ Săn Hũ và Bắn Cá Cực Khói" title="Banner khuyến mãi F8BET: Cao Thủ Săn Hũ, Bắn Cá Cực Khói" data-subject="Banner thương hiệu F8BET và trò chơi Bắn Cá, Săn Hũ"></div>' if home else ''
    banner_preload = '<link rel="preload" as="image" href="assets/f8bet-banner.webp" type="image/webp" fetchpriority="high">' if home else ''
    banner = banner.replace('<img src="assets/f8bet-banner.webp"', '<img width="1920" height="660" loading="eager" decoding="async" fetchpriority="high" src="assets/f8bet-banner.webp"') if home else banner
    gift_markup = '<div class="gift-rain" aria-hidden="true"></div>' if home else ''
    gift_styles = '<link rel="stylesheet" href="assets/gift-motion.css">' if home else ''
    update_day, update_month, update_year = updated_date.split('-')[2], updated_date.split('-')[1], updated_date.split('-')[0]
    content = clean_article_links(remove_unavailable_internal_links(normalize_internal_links(source_article['body_html'])))
    if filename == 'quyen-rieng-tu.html':
        content = content.replace(
            '[địa chỉ email hoặc kênh liên hệ thực tế]',
            '<a href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer">Telegram hỗ trợ</a>',
        )
    if filename == 'no-hu-than-tai.html':
        # This DOCX contains visual headings as normal paragraphs rather than
        # Word Heading styles. Promote the known title and section headings so
        # the generated blog page retains its semantic hierarchy and styling.
        blog_headings = {
            'Nổ Hũ Thần Tài – Chủ Đề Văn Hóa, Biểu Tượng Và Đặc Điểm Thiết Kế': 'h1',
            'Nổ Hũ Thần Tài Là Gì? Nguồn Gốc Và Ý Nghĩa Văn Hóa': 'h2',
            'Khái Niệm Trong Nhóm Trò Chơi Slot': 'h3',
            'Ý Nghĩa Thần Tài Trong Đời Sống Văn Hóa Việt Nam': 'h3',
            'Cách Văn Hóa Truyền Thống Được Đưa Vào Giao Diện': 'h3',
            'Các Biểu Tượng Tài Lộc Đặc Trưng Trong Nổ Hũ Thần Tài': 'h2',
            'Hình Tượng Thần Tài Và Các Linh Vật May Mắn': 'h3',
            'Tiền Vàng, Bao Lì Xì Và Ý Nghĩa Văn Hóa': 'h3',
            'Đồng Tiền Vàng, Thỏi Vàng Và Bao Lì Xì': 'h3',
            'Bảng Tóm Tắt Ý Nghĩa Văn Hóa Của Biểu Tượng': 'h3',
            'Đặc Điểm Thiết Kế Hình Ảnh Và Âm Thanh': 'h2',
            'Màu Sắc Chủ Đạo Và Bối Cảnh Á Đông': 'h3',
            'Hiệu Ứng Và Âm Thanh Gợi Không Khí Lễ Hội': 'h3',
            'Cách Phân Biệt Biểu Tượng Văn Hóa Và Quy Tắc Trong Game': 'h2',
            'Biểu Tượng Trang Trí Và Chức Năng Khác Nhau Thế Nào?': 'h3',
            'Kiểm Tra Paytable Và Không Áp Dụng Máy Móc Quy Tắc': 'h3',
            'Nhìn Đúng Về Tính Ngẫu Nhiên Và Chỉ Số Tham Khảo': 'h3',
            'Cách Tra Cứu Thông Tin Nổ Hũ Thần Tài Tại F8BET': 'h2',
            'Kiểm Tra Tên Game, Nhà Phát Hành Và Phiên Bản': 'h3',
            'Tra Cứu Qua Các Danh Mục Trên F8BET': 'h3',
            'Câu Hỏi Thường Gặp Về Nổ Hũ Thần Tài': 'h2',
        }
        for heading, tag in blog_headings.items():
            content = content.replace('<p>'+escape(heading)+'</p>', f'<{tag}>{escape(heading)}</{tag}>', 1)
        # Use the same title markup as the other blog article pages.
        content = re.sub(
            r'<h1>(.*?)</h1>',
            lambda match: '<h1 class="section-title section-title-center"><b class="section-title-line section-title-line--left" aria-hidden="true"></b><span class="section-title-main">'+match.group(1)+'</span><b class="section-title-line section-title-line--right" aria-hidden="true"></b></h1>',
            content, count=1, flags=re.S,
        )
        content = content.replace('<strong><u>Nổ Hũ F8BET</u></strong><strong><u></u></strong>', '<a href="/no-hu/"><strong>Nổ Hũ F8BET</strong></a>')
        content = content.replace('<strong><u>Hướng Dẫn</u></strong><strong><u></u></strong>', '<a href="/huong-dan/"><strong>Hướng Dẫn</strong></a>')
        content = content.replace('<u>Chơi Có Trách Nhiệm</u><u></u>', '<a href="/choi-co-trach-nhiem/"><strong>Chơi Có Trách Nhiệm</strong></a>')
        content = content.replace('UK Gambling Commission có giải thích sự khác biệt giữa hai khái niệm này.', '<a href="https://www.gamblingcommission.gov.uk/" target="_blank" rel="noopener noreferrer">UK Gambling Commission</a> có giải thích sự khác biệt giữa hai khái niệm này.')
        content = re.sub(r'<u>(tín ngưỡng thờ Thần Tài)</u><u></u>', r'<a href="https://vi.wikipedia.org/wiki/Th%E1%BA%A7n_T%C3%A0i">\1</a>', content, count=1)
        faq_header = '<h2>Câu Hỏi Thường Gặp Về Nổ Hũ Thần Tài</h2>'
        if faq_header in content:
            before_faq, faq_content = content.split(faq_header, 1)
            qapair = re.compile(r'<p>([^<]*\?)</p>\s*<p>(.*?)</p>', re.S)
            faq_content = qapair.sub(lambda m: '<details class="faq-item"><summary>'+m.group(1)+'</summary><div class="faq-answer"><p>'+m.group(2)+'</p></div></details>', faq_content)
            content = before_faq + faq_header + faq_content
        toc_items = []
        def add_blog_heading_id(match):
            tag, attrs, heading_html = match.groups()
            heading_text = re.sub(r'<[^>]+>', '', heading_html).strip()
            slug = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', heading_text).encode('ascii', 'ignore').decode().lower()).strip('-')
            if not slug:
                slug = f'blog-section-{len(toc_items) + 1}'
            toc_items.append((tag, heading_text, slug))
            return f'<{tag}{attrs} id="{slug}">{heading_html}</{tag}>'
        content = re.sub(r'<(h[23])([^>]*)>(.*?)</\1>', add_blog_heading_id, content, flags=re.S | re.I)
        toc_rows = []
        for tag, label, slug in toc_items:
            if tag.lower() == 'h2':
                toc_rows.append(f'<li class="blog-toc-mainitem"><a href="#{slug}">{escape(label)}</a></li>')
            else:
                toc_rows.append(f'<li class="blog-toc-subitem"><a href="#{slug}">{escape(label)}</a></li>')
        toc_markup = '<details class="blog-toc"><summary>Mục lục bài viết</summary><nav aria-label="Mục lục bài viết"><ol>'+''.join(toc_rows)+'</ol></nav></details>'
        first_section = re.search(r'<h2\b', content, re.I)
        if first_section and toc_items:
            content = content[:first_section.start()] + toc_markup + content[first_section.start():]
        content = re.sub(
            r'<blockquote>\s*<p>\s*Chẳng hạn, một game Thần Tài có thể hiển thị bốn hũ thưởng, nhưng điều đó không có nghĩa các game cùng chủ đề cũng áp dụng cấu trúc tương tự\.\s*</p>\s*</blockquote>\s*<blockquote>\s*<p>\s*t hợp hình ảnh tài lộc quen thuộc với cách thể hiện riêng của từng <strong>game Slot</strong>\. Hiểu ý nghĩa văn hóa và đối chiếu đúng bảng quy tắc sẽ giúp bạn nhìn nhận chủ đề này chính xác hơn\.\s*</p>\s*</blockquote>',
            '<p><strong>Nổ Hũ Thần Tài</strong> kết hợp hình ảnh tài lộc quen thuộc với cách thể hiện riêng của từng game Slot. Hiểu ý nghĩa văn hóa và đối chiếu đúng bảng quy tắc sẽ giúp bạn nhìn nhận chủ đề này chính xác hơn.</p>',
            content,
            count=1,
        )
    elif filename == 'luat-choi-baccarat.html':
        image_copy = {
            'luat-choi-baccarat-chia-bai.webp': ('Hai lá bài đầu tiên được chia cho Player và Banker trong Baccarat', 'Luật chơi Baccarat: Chia bài cho Player và Banker', 'Minh họa hai lá bài Baccarat được chia ở đầu ván'),
            'luat-choi-baccarat-tinh-diem.webp': ('Minh họa cách tính điểm các lá bài Baccarat theo quy tắc Punto Banco', 'Luật chơi Baccarat: Cách tính điểm', 'Minh họa giá trị và cách tính điểm trong Baccarat'),
            'luat-choi-baccarat-la-bai-thu-ba.webp': ('Minh họa quy tắc rút lá bài thứ ba của Player và Banker trong Baccarat', 'Luật chơi Baccarat: Quy tắc rút lá bài thứ ba', 'Minh họa điều kiện rút lá bài thứ ba trong Baccarat'),
        }
        for image_name, (alt_text, title_text, subject_text) in image_copy.items():
            image_pattern = r'<img\b(?=[^>]*\bsrc="assets/'+re.escape(image_name)+r'")[^>]*>'
            def update_image(match):
                tag = match.group(0)
                for attr, value in [('alt', alt_text), ('title', title_text), ('data-subject', subject_text)]:
                    encoded = escape(value, quote=True)
                    attr_pattern = r'\b'+re.escape(attr)+r'="[^"]*"'
                    if re.search(attr_pattern, tag):
                        tag = re.sub(attr_pattern, attr+'="'+encoded+'"', tag, count=1)
                    else:
                        tag = tag[:-1]+' '+attr+'="'+encoded+'">'
                return tag
            content = re.sub(image_pattern, update_image, content, count=1)
        toc_items = []
        def add_baccarat_heading_id(match):
            tag, attrs, heading_html = match.groups()
            heading_text = unescape(re.sub(r'<[^>]+>', '', heading_html)).strip()
            slug = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', heading_text).encode('ascii', 'ignore').decode().lower()).strip('-')
            if not slug:
                slug = f'baccarat-section-{len(toc_items) + 1}'
            toc_items.append((tag, heading_text, slug))
            return f'<{tag}{attrs} id="{slug}">{heading_html}</{tag}>'
        content = re.sub(r'<(h[23])([^>]*)>(.*?)</\1>', add_baccarat_heading_id, content, flags=re.S | re.I)
        toc_rows = []
        for tag, label, slug in toc_items:
            item_class = 'blog-toc-mainitem' if tag.lower() == 'h2' else 'blog-toc-subitem'
            toc_rows.append(f'<li class="{item_class}"><a href="#{slug}">{escape(label)}</a></li>')
        if toc_rows:
            toc_markup = '<details class="blog-toc"><summary>Mục lục bài viết</summary><nav aria-label="Mục lục bài viết"><ol>'+''.join(toc_rows)+'</ol></nav></details>'
            first_section = re.search(r'<h2\b', content, re.I)
            if first_section:
                content = content[:first_section.start()] + toc_markup + content[first_section.start():]
    if filename == 'no-hu.html':
        content += '<section class="blog-post-links" aria-labelledby="no-hu-blog-title"><h2 id="no-hu-blog-title">Bài viết Nổ Hũ</h2><div class="blog-post-grid">'+render_blog_card(next(post for post in blog_posts if post['route'] == '/no-hu-than-tai/'), 'category')+'</div></section>'
    if filename == 'game-bai.html':
        content += '<section class="blog-post-links" aria-labelledby="game-bai-blog-title"><h2 id="game-bai-blog-title">Bài viết Game Bài</h2><div class="blog-post-grid">'+render_blog_card(next(post for post in blog_posts if post['route'] == '/luat-choi-baccarat/'), 'category')+'</div></section>'
    if filename == 'huong-dan.html':
        post = next(post for post in blog_posts if post['route'] == '/bao-mat-tai-khoan/')
        content += '<section class="blog-post-links" aria-labelledby="huong-dan-blog-title"><h2 id="huong-dan-blog-title">Bài viết Hướng Dẫn</h2><div class="blog-post-grid">'+render_blog_card(post, 'category')+'</div></section>'
    if filename == 'bao-mat-tai-khoan.html':
        toc_items = []
        used_ids = set()
        def add_security_heading_id(match):
            tag, label = match.groups()
            text = faq_plain_text(label)
            base = re.sub(r'[^a-z0-9]+', '-', normalize_slug(text)).strip('-') or 'section'
            slug = base
            suffix = 2
            while slug in used_ids:
                slug = f'{base}-{suffix}'
                suffix += 1
            used_ids.add(slug)
            toc_items.append((tag, text, slug))
            return f'<{tag} id="{slug}">{label}</{tag}>'
        content = re.sub(r'<(h[23])>(.*?)</\1>', add_security_heading_id, content, flags=re.S)
        rows = ''.join('<li class="blog-toc-'+('mainitem' if tag == 'h2' else 'subitem')+'"><a href="#'+slug+'">'+escape(label)+'</a></li>'
                       for tag, label, slug in toc_items)
        toc = '<details class="blog-toc"><summary>Mục lục bài viết</summary><nav aria-label="Mục lục bài viết"><ol>'+rows+'</ol></nav></details>'
        first_section = re.search(r'<h2\b', content)
        if first_section and rows:
            content = content[:first_section.start()] + toc + content[first_section.start():]
        # This referenced article is not part of the published page set.
        content = re.sub(r'<a\b(?=[^>]*href="https://f8betgame\.co\.com/f8bet-khong-dang-nhap-duoc/")[^>]*>(.*?)</a>', r'\1', content, flags=re.S | re.I)
    # Keep any editorial update labels copied from DOCX in sync with this page's
    # configured date so there is only one published freshness date per page.
    content = re.sub(
        r'(cập nhật lần cuối:\s*)\d{1,2}/\d{4}',
        lambda match: match.group(1) + f'{update_day}/{update_month}/{update_year}',
        content,
        flags=re.I,
    )
    content = re.sub(
        r'(cập nhật lần cuối ngày\s*)\d{1,2}/\d{1,2}/\d{4}',
        lambda match: match.group(1) + f'{update_day}/{update_month}/{update_year}',
        content,
        flags=re.I,
    )
    update_stamp = f'<p class="page-updated"><time datetime="{updated_date}">Cập nhật lần cuối: {update_day}/{update_month}/{update_year}</time></p>'
    content = re.sub(r'(</h1>)', r'\1'+update_stamp, content, count=1)
    if filename == 'bao-mat-tai-khoan.html':
        # Keep the update date directly below H1, followed by the lead image.
        lead_image = re.search(
            r'<figure\b[^>]*>(?:(?!</figure>).)*?src="assets/01-bao-mat-tai-khoan/bao-mat-tai-khoan-1\.webp"(?:(?!</figure>).)*?</figure>',
            content, flags=re.S,
        )
        if not lead_image:
            raise ValueError('Security article lead image not found')
        figure = lead_image.group(0).replace('loading="lazy"', 'loading="eager" fetchpriority="high"', 1)
        content = content[:lead_image.start()] + content[lead_image.end():]
        content = content.replace(update_stamp, update_stamp + figure, 1)
    if filename == 'no-hu-than-tai.html':
        blog_figures = [
            ('no-hu-than-tai-bieu-tuong.webp', 'Nổ Hũ Thần Tài với hình tượng Thần Tài và biểu tượng tài lộc', 'Nổ Hũ Thần Tài: Hình tượng Thần Tài và biểu tượng tài lộc', 'Hình ảnh Thần Tài và biểu tượng tài lộc trong bài blog Nổ Hũ Thần Tài'),
            ('no-hu-than-tai-tien-vang-bao-li-xi.webp', 'Tiền vàng, thỏi vàng và bao lì xì trong chủ đề Nổ Hũ Thần Tài', 'Nổ Hũ Thần Tài: Tiền vàng, thỏi vàng và bao lì xì', 'Hình ảnh tiền vàng và bao lì xì theo vị trí ảnh số 2 trong tài liệu'),
            ('no-hu-than-tai-thiet-ke-do-vang.webp', 'Thiết kế đỏ vàng và không khí lễ hội trong Nổ Hũ Thần Tài', 'Nổ Hũ Thần Tài: Thiết kế đỏ vàng và không khí lễ hội', 'Hình ảnh thiết kế đỏ vàng theo vị trí ảnh số 3 trong tài liệu'),
        ]
        first_figure = ''.join('<figure class="article-image"><img loading="lazy" src="assets/'+f+'" alt="'+escape(a, quote=True)+'" title="'+escape(t, quote=True)+'" data-subject="'+escape(sub, quote=True)+'"><figcaption>'+escape(sub)+'</figcaption></figure>' for f,a,t,sub in blog_figures[:1])
        content = content.replace(update_stamp, update_stamp+first_figure, 1)
        for filename_img, alt, title_img, subject in blog_figures[1:]:
            target = 'Các Biểu Tượng Tài Lộc Đặc Trưng Trong Nổ Hũ Thần Tài' if 'tien-vang' in filename_img else 'Cách Phân Biệt Biểu Tượng Văn Hóa Và Quy Tắc Trong Game'
            figure = '<figure class="article-image"><img loading="lazy" src="assets/'+filename_img+'" alt="'+escape(alt, quote=True)+'" title="'+escape(title_img, quote=True)+'" data-subject="'+escape(subject, quote=True)+'"><figcaption>'+escape(subject)+'</figcaption></figure>'
            escaped_target = re.escape(target)
            content, inserted = re.subn(r'(<h2\b[^>]*>\s*'+escaped_target+r'\s*</h2>)', lambda m: m.group(1)+figure, content, count=1, flags=re.I)
    social_img_tag = re.search(
        r'<img\b(?=[^>]*\bsrc="assets/' + re.escape(social_image) + r'")[^>]*>',
        content
    )
    social_alt_match = re.search(r'\balt="([^"]*)"', social_img_tag.group(0)) if social_img_tag else None
    social_alt = escape(unescape(social_alt_match.group(1)), quote=True) if social_alt_match else escape(title, quote=True)
    social_width, social_height = image_dimensions(social_image)
    if key == 'faq':
        content = content.replace('Câu Hỏi Thường Gặp F8BET – Giải Đáp Thông Tin Và Hướng Dẫn Tra Cứu', 'Câu Hỏi Thường Gặp F8BET – Hướng Dẫn Tra Cứu')
    page_schema = {
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        '@id': f'https://f8betgame.co.com{route}#webpage',
        'url': f'https://f8betgame.co.com{route}',
        'name': seo_title,
        'inLanguage': 'vi-VN',
        'dateModified': updated_date,
    }
    schema_objects = [page_schema]
    faq_entities = []
    if key != 'faq':
        content, faq_entities = faq_accordion(content)
    if faq_entities:
        schema_objects.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': faq_entities})
    schema_markup = ''.join(
        '<script type="application/ld+json">'+json.dumps(schema, ensure_ascii=False).replace('</', '<\\/')+'</script>'
        for schema in schema_objects
    )
    canonical_url = f'https://f8betgame.co.com{route}'
    if filename in {'no-hu-than-tai.html', 'luat-choi-baccarat.html', 'bao-mat-tai-khoan.html'}:
        recent_cards = ''.join(render_blog_card(post, 'recent', route) for post in blog_posts)
        page_content = '<div class="blog-detail-layout"><article class="blog-detail-card">'+crumb+'<div class="article-body">'+content+'</div></article><aside class="blog-recent"><h2>BÀI VIẾT MỚI</h2>'+recent_cards+'</aside></div>'
    else:
        page_content = '<div class="content-wrap">'+crumb+'<article class="article-card"><div class="article-body">'+content+'</div></article></div>'
    blog_carousel_markup = render_latest_blog() if home else ''
    html = f'''<!doctype html>
<html lang="vi-VN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(seo_title)}</title><meta name="description" content="{escape(desc)}"><meta name="robots" content="follow, index, max-snippet:-1, max-video-preview:-1, max-image-preview:large"><link rel="canonical" href="{canonical_url}"><meta property="og:locale" content="vi_VN"><meta property="og:site_name" content="F8BET"><meta property="og:type" content="website"><meta property="og:title" content="{escape(seo_title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{canonical_url}"><meta property="og:updated_time" content="{updated_date}"><meta property="og:image" content="https://f8betgame.co.com/assets/{social_image}"><meta property="og:image:secure_url" content="https://f8betgame.co.com/assets/{social_image}"><meta property="og:image:width" content="{social_width}"><meta property="og:image:height" content="{social_height}"><meta property="og:image:alt" content="{social_alt}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(seo_title)}"><meta name="twitter:description" content="{escape(desc)}"><meta name="twitter:image" content="https://f8betgame.co.com/assets/{social_image}"><meta name="twitter:image:alt" content="{social_alt}"><meta name="theme-color" content="#bcecff"><link rel="icon" href="assets/favicon-48x48.webp" type="image/webp" sizes="48x48">{banner_preload}<link rel="stylesheet" href="assets/site.css">{schema_markup}</head><body>{header}<div class="header-spacer" aria-hidden="true"></div>{gift_markup}<main>{banner}{page_content}{category_markup if home else ''}</main>{blog_carousel_markup}{footer}{telegram_float}<button class="back-to-top" type="button" aria-label="Lên đầu trang" title="Lên đầu trang"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 14 6-6 6 6M12 8v12"/></svg></button><script src="assets/site.js" defer></script></body></html>'''
    html = html.replace('</head>', '<link rel="stylesheet" href="assets/article-unframed.css"><link rel="stylesheet" href="assets/header-theme.css">'+gift_styles+'<link rel="stylesheet" href="assets/heading-theme.css"><link rel="stylesheet" href="assets/faq-accordion.css"><link rel="stylesheet" href="assets/category-cards.css"><link rel="stylesheet" href="assets/telegram-contact.css"></head>')
    formatted_html = format_html_document(html)
    file_html = re.sub(
        r'\b(href|src)="assets/',
        lambda match: f'{match.group(1)}="assets/',
        formatted_html,
    )
    (ROOT / filename).write_text(file_html, encoding='utf-8')
    if route != '/':
        # Emit a real directory entry for every clean route. This mirrors the
        # disclaimer page, so hosts that ignore `_redirects` can still serve
        # the content instead of depending only on a 200 rewrite.
        route_page = ROOT / route.strip('/') / 'index.html'
        route_page.parent.mkdir(parents=True, exist_ok=True)
        route_html = re.sub(
            r'\b(href|src)="assets/',
            lambda match: f'{match.group(1)}="../assets/',
            formatted_html,
        )
        route_page.write_text(route_html, encoding='utf-8')

# Refresh shared blog listings on existing pages even when private drafts
# are unavailable. Directory copies use paths relative to their own location.
def refresh_existing_blog_listings():
    latest = render_latest_blog()
    guide_post = next(post for post in blog_posts if post['route'] == '/bao-mat-tai-khoan/')
    guide_section = '<section class="blog-post-links" aria-labelledby="huong-dan-blog-title"><h2 id="huong-dan-blog-title">Bài viết Hướng Dẫn</h2><div class="blog-post-grid">' + render_blog_card(guide_post, 'category') + '</div></section>'
    for slug in ('index', 'huong-dan', 'no-hu-than-tai', 'luat-choi-baccarat', 'bao-mat-tai-khoan'):
        files = [(ROOT / (slug + '.html'), False)]
        if slug != 'index':
            files.append((ROOT / slug / 'index.html', True))
        for path, nested in files:
            html = path.read_text(encoding='utf-8')
            if slug == 'index':
                fragment = latest
                pattern = r'<section\b[^>]*class="latest-blog"[^>]*>.*?</section>'
                html, count = re.subn(pattern, lambda _: fragment, html, count=1, flags=re.S)
                if not count:
                    raise ValueError('Homepage blog section not found')
            elif slug == 'huong-dan':
                fragment = guide_section.replace('src="assets/', 'src="../assets/') if nested else guide_section
                pattern = r'<section\b[^>]*aria-labelledby="huong-dan-blog-title"[^>]*>.*?</section>'
                html, count = re.subn(pattern, lambda _: fragment, html, count=1, flags=re.S)
                if not count:
                    html, count = re.subn(r'(</div>\s*</article>)', lambda m: fragment + m.group(1), html, count=1)
                if not count:
                    raise ValueError('Guide article body not found')
            else:
                cards = ''.join(render_blog_card(post, 'recent', '/' + slug + '/') for post in blog_posts)
                fragment = '<aside class="blog-recent"><h2>BÀI VIẾT MỚI</h2>' + cards + '</aside>'
                if nested:
                    fragment = fragment.replace('src="assets/', 'src="../assets/')
                html, count = re.subn(r'<aside\b[^>]*class="blog-recent"[^>]*>.*?</aside>', lambda _: fragment, html, count=1, flags=re.S)
                if not count:
                    raise ValueError('Blog sidebar not found: ' + slug)
            path.write_text(html, encoding='utf-8')

refresh_existing_blog_listings()

(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://f8betgame.co.com/sitemap.xml\n', encoding='utf-8')
urls = [
    '  <url>\n    <loc>https://f8betgame.co.com'+route_path_for_file(filename)+'</loc>\n    <lastmod>'+updated_dates[filename]+'</lastmod>\n  </url>'
    for filename, *_ in pages
]
(ROOT/'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    +'\n'.join(urls)+'\n</urlset>\n', encoding='utf-8'
)

# Directory index.html files serve the canonical routes directly. Netlify
# normalizes trailing slashes before matching rules, so avoid slash-only rules.
redirects = ['/index.html / 301']
for filename, *_ in pages:
    if filename == 'index.html':
        continue
    redirects.append(f'/{filename} {route_path_for_file(filename)} 301!')
(ROOT/'_redirects').write_text('\n'.join(redirects)+'\n', encoding='utf-8')

# A standalone not-found page for static hosts. Keep it outside the sitemap and
# mark it noindex; the host should serve it with an HTTP 404 response.
not_found_html = f'''<!doctype html>
<html lang="vi-VN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Không tìm thấy trang | F8BET</title>
  <meta name="description" content="Trang bạn tìm kiếm không tồn tại hoặc đã được chuyển. Quay lại trang chủ F8BET để tiếp tục tra cứu.">
  <meta name="robots" content="noindex, follow">
  <meta name="theme-color" content="#bcecff">
  <link rel="icon" href="assets/favicon-48x48.webp" type="image/webp" sizes="48x48">
  <link rel="stylesheet" href="assets/site.css">
  <link rel="stylesheet" href="assets/article-unframed.css">
  <link rel="stylesheet" href="assets/header-theme.css">
  <link rel="stylesheet" href="assets/heading-theme.css">
  <link rel="stylesheet" href="assets/telegram-contact.css">
  <link rel="stylesheet" href="assets/404.css">
</head>
<body>
  {header}
  <div class="header-spacer" aria-hidden="true"></div>
  <main class="not-found-page">
    <section class="not-found-content" aria-labelledby="not-found-title">
      <p class="not-found-code" aria-hidden="true">404</p>
      <h1 id="not-found-title">Không tìm thấy trang</h1>
      <p class="not-found-message">Đường dẫn này có thể đã thay đổi hoặc không còn tồn tại. Bạn có thể quay lại trang chủ để tiếp tục khám phá nội dung F8BET.</p>
      <a class="not-found-home" href="/" aria-label="Quay về trang chủ F8BET">Về trang chủ</a>
    </section>
  </main>
  {footer}
  {telegram_float}
  <button class="back-to-top" type="button" aria-label="Lên đầu trang" title="Lên đầu trang"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 14 6-6 6 6M12 8v12"/></svg></button>
  <script src="/assets/404.js" defer></script>
</body>
</html>
'''
# Embed the resources used by the error page. It may be opened as a local file
# or served for an unknown URL at any depth.
import base64

def embed_404_styles(match):
    css = (ROOT / match.group(1)).read_text(encoding='utf-8')
    return '<style>\n'+css+'\n</style>'

not_found_html = re.sub(
    r'<link rel="stylesheet" href="(assets/[^\"]+\.css)">',
    embed_404_styles, not_found_html,
)
def embed_404_image(match):
    path = ROOT / match.group(2)
    mime = {'.webp': 'image/webp', '.svg': 'image/svg+xml'}.get(path.suffix, 'application/octet-stream')
    encoded = base64.b64encode(path.read_bytes()).decode('ascii')
    return match.group(1)+'="data:'+mime+';base64,'+encoded+'"'

not_found_html = re.sub(r'\b(href|src)="(?:/)?(assets/[^\"]+\.(?:webp|svg))"', embed_404_image, not_found_html)
script = (ROOT / 'assets/404.js').read_text(encoding='utf-8')
local_links = """\nif (location.protocol === 'file:') {
  document.querySelectorAll('a[href^="/"]').forEach(link => {
    const path = link.getAttribute('href');
    if (path === '/') link.href = 'index.html';
    else if (/^\\/[a-z0-9-]+\\/$/.test(path)) link.href = '.' + path + 'index.html';
  });
}
"""
not_found_html = not_found_html.replace('<script src="/assets/404.js" defer></script>', '<script>'+script+local_links+'</script>')
(ROOT/'404.html').write_text(format_html_document(not_found_html), encoding='utf-8')
