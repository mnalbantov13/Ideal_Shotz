/* Ideal Shotz — home page scenes */
(() => {
  const { $, $$, fine, start } = window.IS;
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const small = () => innerWidth <= 860;

  /* ---------- 1. hero: the light ---------- */
  const stage = $('.s-shadow .stage'), lit = $('.ph.lit');
  const light = { x: 0.5, y: 0.58, tx: 0.5, ty: 0.58, expo: 0, last: -1e4, used: false, on: true };
  const setLight = e => { light.tx = e.clientX / innerWidth; light.ty = e.clientY / innerHeight; light.last = performance.now(); light.used = true; };
  addEventListener('pointermove', setLight, { passive: true });
  addEventListener('touchmove', e => { const t = e.touches[0]; if (t) setLight(t); }, { passive: true });

  gsap.ticker.add(() => {
    if (!light.on) return;
    const now = performance.now();
    if (now - light.last > 2600 && (!fine || !light.used)) {       // nobody steering: the light wanders
      const t = now / 1000; light.tx = 0.5 + Math.sin(t * 0.55) * 0.3; light.ty = 0.56 + Math.sin(t * 0.83 + 1) * 0.2;
    }
    light.x = lerp(light.x, light.tx, 0.12); light.y = lerp(light.y, light.ty, 0.12);
    const e = light.expo;
    stage.style.setProperty('--lx', (light.x * 100).toFixed(2) + '%');
    stage.style.setProperty('--ly', (light.y * 100).toFixed(2) + '%');
    stage.style.setProperty('--lr', lerp(small() ? 30 : 21, 190, e * e).toFixed(2) + 'vmax');
    lit.classList.toggle('full', e >= 0.995);
  });

  gsap.timeline({ scrollTrigger: { trigger: '.s-shadow', start: 'top top', end: '+=220%', pin: true, scrub: 0.5, onToggle: s => { light.on = s.isActive || s.progress === 0; } } })
    .to('.hint-in', { autoAlpha: 0, duration: 0.08 }, 0.04)
    .to(light, { expo: 1, duration: 0.5, ease: 'none' }, 0.08)
    .to('.copy-a', { autoAlpha: 0, yPercent: -62, filter: 'blur(14px)', duration: 0.22 }, 0.24)
    .fromTo('.copy-b', { autoAlpha: 0, scale: 1.25, filter: 'blur(22px)' }, { autoAlpha: 1, scale: 1, filter: 'blur(0px)', duration: 0.26 }, 0.5)
    .to('.ph img', { scale: 1.12, duration: 1, ease: 'none' }, 0);

  /* ---------- 2. text pulls into focus ---------- */
  const man = $('#manifesto');
  man.innerHTML = man.textContent.trim().split(/\s+/).map(w => '<span class="w">' + w + '</span>').join(' ');
  gsap.fromTo('#manifesto .w', { filter: 'blur(11px)', opacity: 0.12 }, {
    filter: 'blur(0px)', opacity: 1, stagger: 0.06, ease: 'none',
    scrollTrigger: { trigger: man, start: 'top 85%', end: 'bottom 55%', scrub: 0.4 }
  });

  /* ---------- 3. services: the panel you point at opens ---------- */
  const panels = $$('.panel');
  const openPanel = p => panels.forEach(x => x.classList.toggle('on', x === p));
  panels.forEach(p => { p.addEventListener('mouseenter', () => openPanel(p)); p.addEventListener('focus', () => openPanel(p)); });

  /* ---------- 4. film strip: scroll down and the roll runs sideways (on phones you swipe it) ---------- */
  const track = $('.strip-track');
  gsap.matchMedia().add('(min-width: 861px)', () => {
    const dist = () => Math.max(0, track.scrollWidth - innerWidth);
    gsap.to(track, { x: () => -dist(), ease: 'none',
      scrollTrigger: { trigger: '.s-strip', start: 'top top', end: () => '+=' + dist(), pin: '.strip-stage', scrub: 0.4, invalidateOnRefresh: true } });
  });

  /* ---------- 5. prom polaroids: drop in, then drag them ---------- */
  const polas = $$('.pola');
  gsap.from(polas, { y: -120, opacity: 0, rotation: i => [-30, 26, 12][i], duration: 0.9, ease: 'back.out(1.4)', stagger: 0.14, scrollTrigger: { trigger: '.pola-wrap', start: 'top 75%', once: true } });
  let z = 5;
  polas.forEach(p => {
    let sx = 0, sy = 0, ox = 0, oy = 0, drag = false;
    p.addEventListener('pointerdown', e => { drag = true; sx = e.clientX; sy = e.clientY; ox = +gsap.getProperty(p, 'x'); oy = +gsap.getProperty(p, 'y'); p.style.zIndex = ++z; p.setPointerCapture(e.pointerId); gsap.to(p, { scale: 1.05, duration: 0.2 }); });
    p.addEventListener('pointermove', e => { if (drag) gsap.set(p, { x: ox + e.clientX - sx, y: oy + e.clientY - sy }); });
    const up = () => { if (!drag) return; drag = false; gsap.to(p, { scale: 1, duration: 0.3 }); };
    p.addEventListener('pointerup', up); p.addEventListener('pointercancel', up);
  });

  /* ---------- go ---------- */
  const hero = $('.ph.lit img');
  hero.decode && hero.decode().catch(() => {});
  let started = false;
  const go = () => {
    if (started) return; started = true;
    start(tl => tl.to('.ln>span', { y: 0, duration: 1, stagger: 0.09, ease: 'power4.out' }, '-=0.75').to('.hint', { opacity: 1, duration: 0.6 }, '-=0.3'));
  };
  if (hero.complete) go(); else { hero.addEventListener('load', go); hero.addEventListener('error', go); setTimeout(go, 3500); }
})();
