/* Ideal Shotz — service pages and the prom page: photo grid + page intro */
(() => {
  const { $, $$, start, lbOpen, tile } = window.IS;
  const mini = $('#mini');
  function show(list) {
    mini.innerHTML = '';
    list.forEach((it, i) => mini.appendChild(tile(it, () => lbOpen(list, i))));
    ScrollTrigger.refresh();
  }
  if (window.SETS) {
    $$('.tabs button').forEach(b => b.addEventListener('click', () => { $$('.tabs button').forEach(x => x.classList.toggle('on', x === b)); show(window.SETS[b.dataset.set]); }));
    show(window.SETS.prom);
  } else if (mini) show(window.SHOTS);
  gsap.to('.page-hero>img', { yPercent: 12, scale: 1.08, ease: 'none', scrollTrigger: { trigger: '.page-hero', start: 'top top', end: 'bottom top', scrub: true } });
  start(tl => tl.from('.page-head > *', { y: 40, opacity: 0, filter: 'blur(10px)', duration: 0.9, stagger: 0.1, ease: 'power3.out' }, '-=0.7'));
})();
