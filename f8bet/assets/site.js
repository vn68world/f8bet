(() => {
  // Reveal a FAQ when a table-of-contents link targets it.
  const revealFaq = (hash) => {
    if (!hash || hash === '#') return;
    let id;
    try { id = decodeURIComponent(hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (target?.matches('details.faq-item')) target.open = true;
  };
  revealFaq(window.location.hash);
  window.addEventListener('hashchange', () => revealFaq(window.location.hash));
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href^="#"]');
    if (link) revealFaq(link.hash);
  });
  const siteheader = document.querySelector('.site-header');
  const navband = document.querySelector('.nav-band');
  const spacer = document.querySelector('.header-spacer');
  const backtotop = document.querySelector('.back-to-top');
  const mobilelayout = window.matchMedia('(max-width: 760px)');
  let stickymode = mobilelayout.matches ? 'mobile' : 'desktop';
  let stickystart = 0;
  const measurestickystart = () => {
    if (!siteheader || !navband) return;
    stickymode = mobilelayout.matches ? 'mobile' : 'desktop';
    siteheader.classList.remove('is-floating');
    navband.classList.remove('is-floating');
    if (spacer) spacer.style.height = '0px';
    stickystart = siteheader.getBoundingClientRect().bottom + window.scrollY;
  };
  const updatescrollcontrols = () => {
    const currentmode = mobilelayout.matches ? 'mobile' : 'desktop';
    if (currentmode !== stickymode) measurestickystart();
    const currentscrolly = window.scrollY;
    const active = currentscrolly >= stickystart && stickystart > 0;
    if (siteheader && navband) {
      siteheader.classList.toggle('is-floating', active);
      navband.classList.remove('is-floating');
      if (spacer) spacer.style.height = active ? `${siteheader.offsetHeight}px` : '0px';
    }
    if (backtotop) backtotop.classList.toggle('is-visible', currentscrolly > 300);
  };
  if (siteheader && navband) {
    measurestickystart();
    window.addEventListener('scroll', updatescrollcontrols, { passive: true });
    const refreshstickycontrols = () => {
      measurestickystart();
      updatescrollcontrols();
    };
    window.addEventListener('resize', refreshstickycontrols);
    mobilelayout.addEventListener?.('change', refreshstickycontrols);
    updatescrollcontrols();
  }
  backtotop?.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  document.querySelectorAll('.category-shortcuts').forEach((section) => {
    const viewport = section.querySelector('.category-card-viewport');
    const cards = section.querySelector('.category-card-grid');
    const previous = section.querySelector('.category-carousel-prev');
    const next = section.querySelector('.category-carousel-next');
    if (!viewport || !cards || !previous || !next) return;
    const updatebuttons = () => {
      const maxscroll = viewport.scrollWidth - viewport.clientWidth;
      previous.disabled = viewport.scrollLeft <= 2;
      next.disabled = viewport.scrollLeft >= maxscroll - 2;
    };
    const scrollonecard = (direction) => {
      const firstcard = cards.querySelector('.category-card-link');
      const gap = Number.parseFloat(getComputedStyle(cards).columnGap) || 0;
      const step = (firstcard?.getBoundingClientRect().width || viewport.clientWidth / 3) + gap;
      viewport.scrollBy({ left: direction * step, behavior: 'smooth' });
    };
    previous.addEventListener('click', () => scrollonecard(-1));
    next.addEventListener('click', () => scrollonecard(1));
    viewport.addEventListener('scroll', updatebuttons, { passive: true });
    window.addEventListener('resize', updatebuttons);
    updatebuttons();
  });

  document.querySelectorAll('.latest-blog').forEach((section) => {
    const viewport = section.querySelector('.latest-blog-viewport');
    const controls = section.querySelector('.latest-blog-controls');
    const previous = section.querySelector('.latest-blog-prev');
    const next = section.querySelector('.latest-blog-next');
    const card = section.querySelector('.latest-blog-card');
    if (!viewport || !controls || !previous || !next || !card) return;
    const update = () => {
      const max = Math.max(0, viewport.scrollWidth - viewport.clientWidth);
      controls.hidden = max <= 2;
      previous.disabled = viewport.scrollLeft <= 2;
      next.disabled = viewport.scrollLeft >= max - 2;
    };
    const move = (direction) => {
      const gap = parseFloat(getComputedStyle(card.parentElement).columnGap) || 0;
      const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      viewport.scrollBy({left: direction * (card.getBoundingClientRect().width + gap), behavior: reduced ? 'auto' : 'smooth'});
    };
    previous.addEventListener('click', () => move(-1));
    next.addEventListener('click', () => move(1));
    viewport.addEventListener('scroll', update, {passive: true});
    window.addEventListener('resize', update);
    update();
  });

  const rain = document.querySelector('.gift-rain');
  const reducemotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (rain && !reducemotion) {
    const count = window.matchMedia('(max-width: 600px)').matches ? 6 : 10;
    for (let i = 0; i < count; i += 1) {
      const gift = document.createElement('span');
      gift.className = 'falling-gift';
      gift.style.setProperty('--left', `${Math.random() * 96 + 2}%`);
      const drift = Math.round(Math.random() * 48 - 24);
      gift.style.setProperty('--duration', `${8.5 + Math.random() * 6.5}s`);
      gift.style.setProperty('--delay', `${-Math.random() * 15}s`);
      gift.style.setProperty('--drift-one', `${drift}px`);
      gift.style.setProperty('--drift-two', `${Math.round(Math.random() * 56 - 28)}px`);
      gift.style.setProperty('--drift-three', `${Math.round(Math.random() * 44 - 22)}px`);
      gift.style.setProperty('--size', `${32 + Math.random() * 26}px`);
      gift.style.setProperty('--opacity', `${0.72 + Math.random() * 0.25}`);
      gift.style.setProperty('--hue', `${Math.round(Math.random() * 76 - 38)}deg`);
      gift.style.setProperty('--tilt-one', `${Math.round(Math.random() * 28 - 14)}deg`);
      gift.style.setProperty('--tilt-two', `${Math.round(Math.random() * 34 - 17)}deg`);
      gift.style.setProperty('--tilt-three', `${Math.round(Math.random() * 20 - 10)}deg`);
      rain.append(gift);
    }
  }

  const button = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.main-nav');
  if (!button || !nav) return;
  button.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    button.setAttribute('aria-expanded', String(open));
    button.setAttribute('aria-label', open ? 'Đóng menu' : 'Mở menu');
  });
  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) {
      nav.classList.remove('open');
      button.setAttribute('aria-expanded', 'false');
      button.setAttribute('aria-label', 'Mở menu');
    }
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && nav.classList.contains('open')) {
      nav.classList.remove('open');
      button.setAttribute('aria-expanded', 'false');
      button.focus();
    }
  });
})();
