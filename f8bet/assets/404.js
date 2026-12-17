(() => {
  const button = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.main-nav');
  const top = document.querySelector('.back-to-top');
  const closeMenu = () => {
    if (!button || !nav) return;
    nav.classList.remove('open');
    button.setAttribute('aria-expanded', 'false');
    button.setAttribute('aria-label', 'Mở menu');
  };
  if (button && nav) {
    button.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      button.setAttribute('aria-expanded', String(open));
      button.setAttribute('aria-label', open ? 'Đóng menu' : 'Mở menu');
    });
    nav.addEventListener('click', event => {
      if (event.target.closest('a')) closeMenu();
    });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && nav.classList.contains('open')) {
        closeMenu();
        button.focus();
      }
    });
  }
  if (top) {
    const updateTop = () => top.classList.toggle('is-visible', window.scrollY > 300);
    window.addEventListener('scroll', updateTop, { passive: true });
    top.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'auto' }));
    updateTop();
  }
})();
