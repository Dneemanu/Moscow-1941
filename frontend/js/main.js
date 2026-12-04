document.addEventListener('DOMContentLoaded', () => {
  const currentPage = (document.body.dataset.page || '').toLowerCase();
  const current = currentPage === 'event' ? 'history' : currentPage;
  document.querySelectorAll('.site-nav a').forEach(anchor => {
    const file = (anchor.getAttribute('href') || '').split('/').pop().replace('.html', '');
    if (file === current) anchor.setAttribute('aria-current', 'page');
  });
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.getElementById('main-navigation');
  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') !== 'true';
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
      nav.classList.toggle('is-open', open);
    });
    nav.querySelectorAll('a').forEach(anchor => anchor.addEventListener('click', () => {
      toggle.setAttribute('aria-expanded', 'false');
      toggle.setAttribute('aria-label', 'Открыть меню');
      nav.classList.remove('is-open');
    }));
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape') {
        toggle.setAttribute('aria-expanded', 'false');
        toggle.setAttribute('aria-label', 'Открыть меню');
        nav.classList.remove('is-open');
      }
    });
  }
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', event => {
      const target = document.querySelector(anchor.getAttribute('href'));
      if (target) {
        event.preventDefault();
        target.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
      }
    });
  });
});
