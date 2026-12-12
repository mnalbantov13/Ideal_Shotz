/* Ideal Shotz — shared: viewfinder frame, menu, shutter page transitions, cursor, lightbox, footer */
(() => {
  gsap.registerPlugin(ScrollTrigger);
  ScrollTrigger.config({ ignoreMobileResize: true });

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const fine = matchMedia('(hover:hover) and (pointer:fine)').matches;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const page = document.body.dataset.page || '';
  const C = window.CFG, T = C.t, R = C.R, PHONE1 = C.phone1;
  const contact = C.book || 'contact.html';   // on a service page the Book buttons open that service's own form

  /* ---------- injected chrome ---------- */
  document.body.insertAdjacentHTML('afterbegin', `
<canvas id="iris" aria-hidden="true"></canvas>
<div class="hud">
  <i class="hud-c c1"></i><i class="hud-c c2"></i><i class="hud-c c3"></i><i class="hud-c c4"></i>
  <div class="hud-bar"></div>
  <a class="hud-tl" href="index.html" aria-label="Ideal Shotz"><img src="${R}assets/mark.png" alt=""><b>Ideal Shotz</b></a>
  <nav class="hud-nav" aria-label="${T.menu}">${T.nav.slice(1).map(l => { const top = `<a class="${l[2] === page || (l[3] && l[3].some(x => x[0] === page + '.html')) ? 'here' : ''}" href="${l[0]}"${l[3] ? ' aria-haspopup="true"' : ''}>${l[1]}</a>`;
    if (!l[3]) return top;
    const D = l[4] || {}, cur = Math.max(0, l[3].findIndex(x => x[0] === page + '.html'));
    return `<div class="nav-dd">${top}<div class="dd"><div class="dd-in"><div class="dd-wrap">
      <div class="dd-left">
        <div class="dd-head"><p class="label">${D.label || ''}</p><a class="dd-all" href="${l[0]}">${D.all || ''} →</a></div>
        <div class="dd-list">${l[3].map((x, i) => `<a class="dd-a${x[0] === page + '.html' ? ' here' : ''}" href="${x[0]}" data-i="${i}"><i>0${i + 1}</i><b>${x[1]}</b>${x[3] ? `<em>${D.frm || ''} €${x[3]}</em>` : ''}</a>`).join('')}</div>
      </div>
      <div class="dd-right">
        <div class="dd-pic">${l[3].map((x, i) => `<img class="${i === cur ? 'on' : ''}" data-src="${x[2]}" alt="">`).join('')}<s class="k1"></s><s class="k2"></s><s class="k3"></s><s class="k4"></s></div>
        <p class="dd-cap">${l[3][cur][4] || ''}</p>
      </div>
    </div></div></div></div>`; }).join('')}</nav>
  <div class="hud-tr">
    <a class="hud-lang" href="${C.other}" hreflang="${C.lang === 'en' ? 'bg' : 'en'}" aria-label="${C.lang === 'en' ? 'Български' : 'English'}"><span class="${C.lang === 'en' ? 'on' : ''}">EN</span><span class="${C.lang === 'bg' ? 'on' : ''}">BG</span></a>
    <a class="hud-btn hud-book" href="${contact}">${T.book}</a>
    <button class="hud-btn hud-menu" id="menuBtn" type="button" aria-expanded="false" aria-controls="menu"><i></i><span>${T.menu}</span></button>
  </div>
</div>
<div class="menu" id="menu" data-lenis-prevent>
  <nav>${T.nav.map((l, i) => `<a class="m-top${l[2] === page ? ' here' : ''}" href="${l[0]}"><small>0${i + 1}</small>${l[1]}</a>` + (l[3] ? `<div class="m-sub" data-label="${l[1]}">${l[3].map(x => `<a href="${x[0]}"><img src="${x[2]}" alt="" loading="lazy"><span>${x[1]}</span></a>`).join('')}</div>` : '')).join('')}</nav>
  <div class="menu-foot">
    <a href="tel:${PHONE1[1]}">${PHONE1[0]}</a>    <a href="mailto:shotz.ideal@gmail.com">shotz.ideal@gmail.com</a>
    <a href="https://www.instagram.com/ideal_shotz/" target="_blank" rel="noopener noreferrer">Instagram</a>
    <a href="https://www.tiktok.com/@ideal_shotz" target="_blank" rel="noopener noreferrer">TikTok</a>
    <a href="https://www.facebook.com/people/Ideal-Shotz/100067024976977/" target="_blank" rel="noopener noreferrer">Facebook</a>
    <a href="${C.other}">${C.lang === 'en' ? 'Български' : 'English'}</a>
  </div>
</div>
<div class="cursor" aria-hidden="true"><span>${T.view}</span></div>
<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="${T.viewer}">
  <button class="lb-btn lb-close" type="button" aria-label="${T.close}">✕</button>
  <div class="lb-stage"><img alt=""></div>
  <div class="lb-bar"><span class="ttl"></span><span class="num"></span>
    <div class="lb-nav"><button class="lb-btn lb-prev" type="button" aria-label="${T.prev}">←</button><button class="lb-btn lb-next" type="button" aria-label="${T.next}">→</button></div>
  </div>
</div>`);
  const foot = $('[data-foot]');
  if (foot) {
    const bgL = C.lang === 'bg', svc = T.nav.find(l => l[3]), frames = Array.from({ length: 14 }, (_, i) => `<span>${i % 2 ? (20 + (i >> 1)) + 'A' : '▸ ' + (20 + (i >> 1))}</span>` + (i % 5 === 2 ? '<span>IDEAL SHOTZ 400</span>' : '')).join('');
    foot.innerHTML = `
  <div class="f-top">
    <div class="f-brand">
      <img src="${R}assets/mark.png" alt="Ideal Shotz">
      <p>${T.city}</p>
      <a class="btn solid" href="${contact}">${T.book}</a>
    </div>
    <div class="f-col"><h4>${svc[1]}</h4>${svc[3].map(x => `<a href="${x[0]}">${x[1]}</a>`).join('')}</div>
    <div class="f-col"><h4>${bgL ? 'Разгледай' : 'Explore'}</h4>${T.nav.map(l => `<a href="${l[0]}">${l[1]}</a>`).join('')}</div>
    <div class="f-col"><h4>${T.call}</h4><a href="tel:${PHONE1[1]}">${PHONE1[0]}</a><a href="mailto:shotz.ideal@gmail.com">shotz.ideal@gmail.com</a>
      <h4 class="gap">${T.follow}</h4><a href="https://www.instagram.com/ideal_shotz/" target="_blank" rel="noopener noreferrer">Instagram</a><a href="https://www.tiktok.com/@ideal_shotz" target="_blank" rel="noopener noreferrer">TikTok</a><a href="https://www.facebook.com/people/Ideal-Shotz/100067024976977/" target="_blank" rel="noopener noreferrer">Facebook</a></div>
  </div>
  <div class="f-edge" aria-hidden="true"><i></i><div>${frames}</div><i></i></div>
  <div class="f-bot"><small>© ${new Date().getFullYear()} Ideal Shotz. ${T.rights}</small>
    <a href="${C.other}">${bgL ? 'English' : 'Български'}</a>
    <button type="button" class="f-up">${bgL ? 'Нагоре' : 'Back to top'} ↑</button></div>`;
  }

  /* ---------- smooth scroll ---------- */
  const lenis = new Lenis({ lerp: 0.1 });
  lenis.on('scroll', ScrollTrigger.update);
  const hudEl = $('.hud'), solid = () => hudEl.classList.toggle('solid', scrollY > 30);
  lenis.on('scroll', solid); addEventListener('scroll', solid, { passive: true }); solid();
  const up = $('.f-up'); if (up) up.addEventListener('click', () => lenis.scrollTo(0, { duration: 1.6 }));
  gsap.ticker.add(t => lenis.raf(t * 1000));
  gsap.ticker.lagSmoothing(0);
  lenis.stop();
  if (!location.hash) { if ('scrollRestoration' in history) history.scrollRestoration = 'manual'; scrollTo(0, 0); }

  /* ---------- shutter (six blades, like the logo) ---------- */
  const iris = $('#iris'), ictx = iris.getContext('2d');
  const shutter = { open: 0 };
  function drawIris() {
    const w = iris.width, h = iris.height, o = shutter.open;
    ictx.globalCompositeOperation = 'source-over';
    ictx.clearRect(0, 0, w, h);
    if (o >= 1) { iris.style.display = 'none'; return; }
    iris.style.display = 'block';
    ictx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--bg').trim() || '#070606'; ictx.fillRect(0, 0, w, h);
    const n = 6, cx = w / 2, cy = h / 2, R = Math.hypot(w, h) * 0.6 * o, rot = o * 1.1 + 0.3, pts = [];
    for (let i = 0; i < n; i++) { const a = rot + i * Math.PI * 2 / n; pts.push([cx + R * Math.cos(a), cy + R * Math.sin(a)]); }
    if (R > 0.5) {
      ictx.globalCompositeOperation = 'destination-out';
      ictx.beginPath(); pts.forEach((p, i) => i ? ictx.lineTo(p[0], p[1]) : ictx.moveTo(p[0], p[1])); ictx.closePath(); ictx.fill();
      ictx.globalCompositeOperation = 'source-over';
    }
    ictx.strokeStyle = 'rgba(255,255,255,.12)'; ictx.lineWidth = Math.max(1, w / 900);
    const L = Math.hypot(w, h);
    for (let i = 0; i < n; i++) {
      const p = pts[i], q = pts[(i + 1) % n];
      let dx = q[0] - p[0], dy = q[1] - p[1]; const m = Math.hypot(dx, dy);
      if (m < 1) { const a = rot + i * Math.PI * 2 / n + Math.PI * 2 / 3; dx = Math.cos(a); dy = Math.sin(a); } else { dx /= m; dy /= m; }
      ictx.beginPath(); ictx.moveTo(p[0], p[1]); ictx.lineTo(p[0] + dx * L, p[1] + dy * L); ictx.stroke();
    }
  }
  function sizeIris() { const d = Math.min(devicePixelRatio || 1, 2); iris.width = innerWidth * d; iris.height = innerHeight * d; drawIris(); }
  sizeIris(); addEventListener('resize', sizeIris);
  document.documentElement.classList.remove('pre');   // the closed shutter is painted now, so the plain cover from the stylesheet can go
  const shutterTo = (v, dur, ease) => gsap.to(shutter, { open: v, duration: reduced ? 0.01 : dur, ease: ease || 'power3.inOut', onUpdate: drawIris, overwrite: true });

  /* ---------- page transitions: shutter closes, next page opens ---------- */
  let leaving = false;
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a || leaving || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || a.target === '_blank') return;
    const href = a.getAttribute('href');
    if (/^(tel:|mailto:|#)/.test(href)) return;
    const url = new URL(a.href, location.href);
    if (url.origin !== location.origin) return;
    if (url.pathname === location.pathname && url.hash) {         // same page, jump to a section
      e.preventDefault(); closeMenu();
      const t = document.getElementById(url.hash.slice(1)); if (t) lenis.scrollTo(t, { offset: 0, duration: 1.4 });
      return;
    }
    e.preventDefault(); leaving = true;
    shutterTo(0, 0.5, 'power3.in').eventCallback('onComplete', () => { location.href = a.href; });
  });
  addEventListener('pageshow', e => { if (e.persisted) { leaving = false; shutterTo(1, 0.6); } });

  /* ---------- menu ---------- */
  const menu = $('#menu'), menuBtn = $('#menuBtn');
  let menuOpen = false;
  function openMenu() {
    menuOpen = true; menuBtn.setAttribute('aria-expanded', 'true'); document.documentElement.classList.add('menu-open'); $('span', menuBtn).textContent = T.close; lenis.stop();
    gsap.set(menu, { visibility: 'visible' });
    gsap.to(menu, { clipPath: 'circle(150% at 100% 0%)', duration: 0.7, ease: 'power3.inOut' });
    gsap.fromTo('.menu nav > *', { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, stagger: 0.05, delay: 0.2, ease: 'power3.out' });
  }
  function closeMenu() {
    if (!menuOpen) return; menuOpen = false; menuBtn.setAttribute('aria-expanded', 'false'); document.documentElement.classList.remove('menu-open'); $('span', menuBtn).textContent = T.menu; lenis.start();
    gsap.to(menu, { clipPath: 'circle(0% at 100% 0%)', duration: 0.5, ease: 'power3.inOut', onComplete: () => gsap.set(menu, { visibility: 'hidden' }) });
  }
  menuBtn.addEventListener('click', () => menuOpen ? closeMenu() : openMenu());

  /* ---------- cursor ---------- */
  const cur = $('.cursor');
  if (fine) {
    const cx = gsap.quickTo(cur, 'x', { duration: 0.18, ease: 'power3' }), cy = gsap.quickTo(cur, 'y', { duration: 0.18, ease: 'power3' });
    const root = document.documentElement;
    document.addEventListener('mouseleave', () => cur.classList.add('off'));
    addEventListener('pointermove', e => {
      if (e.pointerType !== 'mouse') return;
      root.classList.add('has-cur');                       // from here on the circle is the pointer
      cx(e.clientX); cy(e.clientY);
      const t = e.target, view = !!t.closest('.tile,.cat-card');
      cur.classList.toggle('off', !!t.closest('input,textarea,select'));
      cur.classList.toggle('big', view);
      cur.classList.toggle('link', !view && !!t.closest('a,button,.pola'));
    });
  }

  /* ---------- lightbox ---------- */
  const lb = $('#lb'), lbImg = $('.lb-stage img', lb), lbTtl = $('.ttl', lb), lbNum = $('.num', lb);
  let lbList = [], lbI = 0;
  function lbShow(i, dir) {
    lbI = (i + lbList.length) % lbList.length; const it = lbList[lbI];
    lbTtl.textContent = it.title || ''; lbNum.textContent = (lbI + 1) + ' / ' + lbList.length;
    gsap.killTweensOf(lbImg);
    gsap.to(lbImg, { opacity: 0, x: -40 * (dir || 0), duration: dir ? 0.16 : 0, onComplete: () => {
      lbImg.onerror = () => { lbImg.onerror = null; if (it.alt2) lbImg.src = it.alt2; };
      lbImg.src = it.full; lbImg.alt = it.title || '';
      const show = () => gsap.fromTo(lbImg, { opacity: 0, x: 40 * (dir || 0), scale: dir ? 1 : 1.04 }, { opacity: 1, x: 0, scale: 1, duration: 0.4, ease: 'power3.out' });
      if (lbImg.complete && lbImg.naturalWidth) show(); else lbImg.onload = show;
    } });
    const nx = lbList[(lbI + 1) % lbList.length]; if (nx) new Image().src = nx.full;
  }
  function lbOpen(list, i) { lbList = list; lb.classList.add('open'); lenis.stop(); gsap.fromTo(lb, { opacity: 0 }, { opacity: 1, duration: 0.3 }); lbShow(i, 0); }
  function lbClose() { gsap.to(lb, { opacity: 0, duration: 0.25, onComplete: () => { lb.classList.remove('open'); lbImg.removeAttribute('src'); } }); lenis.start(); }
  $('.lb-close', lb).addEventListener('click', lbClose);
  $('.lb-prev', lb).addEventListener('click', () => lbShow(lbI - 1, -1));
  $('.lb-next', lb).addEventListener('click', () => lbShow(lbI + 1, 1));
  addEventListener('keydown', e => {
    if (e.key === 'Escape') { if (lb.classList.contains('open')) lbClose(); else closeMenu(); }
    if (!lb.classList.contains('open')) return;
    if (e.key === 'ArrowRight') lbShow(lbI + 1, 1); if (e.key === 'ArrowLeft') lbShow(lbI - 1, -1);
  });
  let sx = null;
  lb.addEventListener('touchstart', e => { sx = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', e => { if (sx === null) return; const dx = e.changedTouches[0].clientX - sx; sx = null; if (Math.abs(dx) > 50) lbShow(lbI + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1); }, { passive: true });

  /* ---------- reveal on scroll: things arrive out of focus and sharpen ---------- */
  function reveals(root) {
    $$('[data-rv]', root || document).forEach(el => {
      gsap.fromTo(el, { opacity: 0, y: 34, filter: 'blur(10px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: 0.9, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 88%', once: true } });
    });
  }

  /* ---------- start ---------- */
  function start(after) {
    const done = () => { lenis.start(); document.body.classList.remove('is-loading'); ScrollTrigger.refresh(); if (location.hash) { const t = document.getElementById(location.hash.slice(1)); if (t) lenis.scrollTo(t, { immediate: true }); } };
    const tl = gsap.timeline({ onComplete: done });
    const loader = $('.loader');
    if (loader && !sessionStorage.getItem('is-seen')) {
      sessionStorage.setItem('is-seen', '1');
      tl.from('.loader img', { scale: 0.7, autoAlpha: 0, duration: 0.7, ease: 'power3.out' })
        .from('.loader p', { autoAlpha: 0, y: 10, duration: 0.5 }, '-=0.3')
        .to(loader, { autoAlpha: 0, scale: 1.25, duration: 0.45, ease: 'power2.in' }, '+=0.45');
    } else if (loader) loader.remove();
    tl.to(shutter, { open: 1, duration: reduced ? 0.01 : 1.1, ease: 'power3.inOut', onUpdate: drawIris }, '-=0.1')
      .to('.hud', { opacity: 1, duration: 0.6 }, '-=0.6');
    if (after) after(tl);
    reveals();
  }

  /* a photo tile that sharpens in when it loads */
  function tile(it, onClick, ratio) {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'tile'; if (ratio) b.style.aspectRatio = String(ratio);
    b.setAttribute('aria-label', T.open + ': ' + (it.alt || it.title || ''));
    b.innerHTML = '<img alt="" loading="lazy">';
    const img = b.firstElementChild; img.alt = it.alt || it.title || '';
    img.onload = () => b.classList.add('in');
    img.onerror = () => { img.onerror = null; img.src = it.full; };
    img.src = it.thumb;
    b.addEventListener('click', onClick);
    return b;
  }

  /* top bar goes dark while a light (paper) section sits under it */
  const papers = $$('.paper');
  if (papers.length) {
    const hudTone = () => document.documentElement.classList.toggle('hud-dark', !menuOpen && papers.some(p => { const r = p.getBoundingClientRect(); return r.top < 56 && r.bottom > 56; }));
    lenis.on('scroll', hudTone); addEventListener('scroll', hudTone, { passive: true }); menuBtn.addEventListener('click', () => setTimeout(hudTone, 0)); hudTone();
  }

  window.IS = { $, $$, lenis, fine, reduced, start, lbOpen, reveals, tile, C, T };
})();

/* services panel in the top bar: the photo and the line under it follow the name you point at */
(function () {
  var dd = document.querySelector('.nav-dd'); if (!dd) return;
  var hud = document.querySelector('.hud'), pics = dd.querySelectorAll('.dd-pic img'), cap = dd.querySelector('.dd-cap'), items = dd.querySelectorAll('.dd-a');
  var subs = ((window.CFG.t.nav.filter(function (l) { return l[3]; })[0] || [])[3]) || [];
  function show(i) { pics.forEach(function (p, j) { p.classList.toggle('on', j === i); }); if (subs[i]) cap.textContent = subs[i][4] || ''; }
  items.forEach(function (a, i) { a.addEventListener('mouseenter', function () { show(i); }); a.addEventListener('focus', function () { show(i); }); });
  var loaded = false;   // the eight photos are fetched the first time the panel opens, not on every page load
  function open(on) { if (on && !loaded) { loaded = true; pics.forEach(function (p) { p.src = p.dataset.src; }); } hud.classList.toggle('dd-open', on); }
  dd.addEventListener('mouseenter', function () { open(true); }); dd.addEventListener('mouseleave', function () { open(false); });
  dd.addEventListener('focusin', function () { open(true); }); dd.addEventListener('focusout', function () { if (!dd.contains(document.activeElement)) open(false); });
})();
