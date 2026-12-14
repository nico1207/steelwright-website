(() => {
  'use strict';
  const root = document.documentElement;
  root.classList.add('js');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Header: solid once the page scrolls; mobile menu.
  const nav = document.getElementById('nav');
  const onScroll = () => nav.classList.toggle('scrolled', window.scrollY > 40);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  const toggle = document.getElementById('nav-toggle');
  const links = document.getElementById('nav-links');
  const setMenu = (open) => {
    links.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  };
  toggle.addEventListener('click', () => setMenu(!links.classList.contains('open')));
  links.addEventListener('click', (e) => { if (e.target.closest('a')) setMenu(false); });

  // Highlight the nav link of the section in view.
  const navLinks = [...links.querySelectorAll('a')];
  const sections = navLinks.map((a) => document.querySelector(a.getAttribute('href'))).filter(Boolean);
  const spy = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      navLinks.forEach((a) => a.classList.toggle('active', a.getAttribute('href') === '#' + entry.target.id));
    });
  }, { rootMargin: '-45% 0px -50% 0px' });
  sections.forEach((s) => spy.observe(s));

  // Reveal elements as they scroll in.
  const revealer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('in');
      revealer.unobserve(entry.target);
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  document.querySelectorAll('.reveal').forEach((el, i) => {
    el.style.transitionDelay = (i % 4) * 70 + 'ms';
    revealer.observe(el);
  });

  // Looping clips: play only while on screen, never with reduced motion.
  const loops = document.querySelectorAll('video.js-autoplay');
  if (!reduceMotion) {
    const player = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        const v = entry.target;
        if (entry.isIntersecting) {
          if (v.preload === 'none') v.preload = 'auto';
          v.play().catch(() => {});
        } else {
          v.pause();
        }
      });
    }, { threshold: 0.15 });
    loops.forEach((v) => player.observe(v));
  }

  // Gentle parallax on the co-op background.
  const coopImg = document.querySelector('.coop-bg img');
  if (coopImg && !reduceMotion) {
    const coop = coopImg.closest('section');
    const parallax = () => {
      const r = coop.getBoundingClientRect();
      if (r.bottom < 0 || r.top > window.innerHeight) return;
      const p = (r.top + r.height / 2 - window.innerHeight / 2) / window.innerHeight;
      coopImg.style.transform = `translateY(${(-7 + p * 7).toFixed(2)}%)`;
    };
    parallax();
    window.addEventListener('scroll', () => requestAnimationFrame(parallax), { passive: true });
  }

  // Era carousel arrows.
  const track = document.getElementById('eras-track');
  const step = () => (track.querySelector('.era')?.getBoundingClientRect().width || 320) + 24;
  document.querySelector('.js-eras-prev').addEventListener('click', () => track.scrollBy({ left: -step() * 2, behavior: 'smooth' }));
  document.querySelector('.js-eras-next').addEventListener('click', () => track.scrollBy({ left: step() * 2, behavior: 'smooth' }));

  // Dialog helpers: close on button, backdrop click and Escape.
  const wireDialog = (dlg, onClose) => {
    dlg.querySelector('.modal-close').addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('close', onClose);
  };

  // Trailer modal.
  const modal = document.getElementById('trailer-modal');
  const trailer = document.getElementById('trailer-video');
  wireDialog(modal, () => trailer.pause());
  document.querySelectorAll('.js-trailer').forEach((b) => b.addEventListener('click', () => {
    setMenu(false);
    modal.showModal();
    trailer.preload = 'auto';
    trailer.play().catch(() => {});
  }));

  // Screenshot lightbox.
  const lightbox = document.getElementById('lightbox');
  const lbImg = document.getElementById('lightbox-img');
  const shots = [...document.querySelectorAll('#grid .shot')];
  let current = 0;
  const show = (i) => {
    current = (i + shots.length) % shots.length;
    const img = shots[current].querySelector('img');
    lbImg.src = shots[current].dataset.full;
    lbImg.alt = img.alt;
  };
  wireDialog(lightbox, () => shots[current].focus());
  shots.forEach((s, i) => s.addEventListener('click', () => { show(i); lightbox.showModal(); }));
  lightbox.querySelector('.lb-prev').addEventListener('click', () => show(current - 1));
  lightbox.querySelector('.lb-next').addEventListener('click', () => show(current + 1));
  lightbox.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft') show(current - 1);
    if (e.key === 'ArrowRight') show(current + 1);
  });
})();
