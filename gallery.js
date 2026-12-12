/* Ideal Shotz — gallery: category → albums → photos.
   The categories follow what people book. To move an album, change the lists in CATS below. */
(() => {
  const { $, start, lbOpen, C, T, lenis } = window.IS;
  const SIZES = window.IMAGE_SIZES || {}, bg = C.lang === 'bg', S = C.S;
  const local = s => S + s.replace('images/Blur/', 'images/');
  const thumb = s => S + s.replace('images/Blur/', 'images/Thumb/');
  const L = (en, b) => bg ? b : en;

  /* everything the old site has, by album title */
  const SRC = {}, FLAT = {};
  GALLERY_DATA.forEach(c => { FLAT[c.id] = c.images || []; (c.albums || []).forEach(a => { SRC[a.title.trim()] = a; }); });
  const mk = (im, title) => { const z = SIZES[im.src]; return { title, thumb: thumb(im.src), full: local(im.src), alt2: /^https?:/.test(im.fullSrc) ? im.fullSrc : '', alt: title, r: z ? z[0] / z[1] : 0.8 }; };
  const album = (name, title) => { const a = SRC[name]; if (!a) return null; const tt = title || (bg && a.titleBG) || a.title.trim(); return { title: tt, key: name, list: a.images.map(im => mk(im, tt)) }; };
  const flat = (ids, title) => ({ title, list: ids.flatMap(id => FLAT[id] || []).map(im => mk(im, title)) });
  const tall = [4, 5, 6, 7, 8, 10];
  const prom = (kind, nums, title) => ({ title, list: nums.map(n => ({ title, thumb: `${S}images/Thumb/Prom/${kind} (${n}).webp`, full: `${S}images/Prom/${kind} (${n}).webp`, alt2: '', alt: title, r: kind === 'Prom' && tall.includes(n) ? 0.665 : 0.8 })) });
  const all = id => (GALLERY_DATA.find(c => c.id === id).albums || []).map(a => album(a.title.trim()));

  const CATS = [
    { id: 'prom', label: L('Proms', 'Балове'), cover: 'Prom/Prom (13).webp', albums: [
        prom('Prom', [1, 2, 3, 4, 5, 6, 7, 8, 14, 10, 11, 12, 13], L('Prom sessions', 'Фотосесии за бал')),
        album('Prom 2024', L('Prom night 2024', 'Балове 2024')),
        prom('Albums', [1, 2, 3, 4, 5, 6], L('Printed albums', 'Печатни албуми'))] },
    { id: 'family', label: L('Weddings & family', 'Сватби и семейство'), cover: 'Events/Baptism (1).webp', albums: [album('Baptism', L('Baptism', 'Кръщене'))] },
    { id: 'events', label: L('Events', 'Събития'), cover: 'Events/StartS (2).webp', albums: ['START Summit', 'START Hack', 'Webit', 'Sejong Culture Academy'].map(n => album(n)) },
    { id: 'shows', label: L('Car shows', 'Автосъбори'), cover: 'Events/Gumball (3).webp', albums: ['Gumball 3000', 'Anantara Concorso Roma', 'BMW Fest 2026', 'BMW Fest 2025', 'Born2Ride Fest 2025', 'Gonco Fest', 'Serres'].map(n => album(n)) },
    { id: 'cars', label: L('Cars', 'Автомобили'), cover: 'Cars/Audi RS6 (1).webp', albums: [...all('cars'), flat(['bandw'], L('Black & white', 'Черно-бели'))] },
    { id: 'portraits', label: L('Portraits', 'Портрети'), cover: 'People/Iva (1).webp', albums: all('people') },
    { id: 'property', label: L('Property', 'Имоти'), albums: [] },   /* filled from photos/property */
    { id: 'drone', label: L('Drone', 'Дрон'), cover: 'Aerial/Aerial (14).webp', albums: [flat(['aerial'], '')] },
    { id: 'travel', label: L('Travel', 'Пътешествия'), cover: 'Urban/Kyoto (2).webp', albums: [...all('urban'), ...all('nature'), flat(['night', 'astro'], L('After dark', 'По тъмно'))] }
  ];
  /* albums that come from the photos/ folder (see update.bat): a folder with the name of an existing album adds to it, a new name becomes a new album at the top */
  const EX = window.GALLERY_EXTRA || {};
  CATS.forEach(c => (EX[c.id] || []).slice().reverse().forEach(a => {
    const tt = bg ? a.bg : a.en, list = a.list.map(p => ({ title: tt, thumb: S + p.t, full: S + p.f, alt2: '', alt: tt, r: p.r }));
    const old = c.albums.find(x => x && (x.key === a.en || x.title === tt));
    if (old) { list.forEach(it => { it.title = it.alt = old.title; }); old.list.push(...list); } else c.albums.unshift({ title: tt, list });
  }));
  const cats = {};
  CATS.forEach(c => { c.albums = c.albums.filter(a => a && a.list.length); if (c.albums.length) cats[c.id] = c; });
  const ids = CATS.map(c => c.id).filter(id => cats[id]);
  const count = id => cats[id].albums.reduce((n, a) => n + a.list.length, 0);

  const filters = $('#filters'), catsEl = $('#cats'), albumsEl = $('#albums');
  filters.innerHTML = `<button type="button" data-id="">${T.cats}</button>` + ids.map(id => `<button type="button" data-id="${id}">${cats[id].label}<sup>${count(id)}</sup></button>`).join('');
  catsEl.innerHTML = ids.map(id => `<a class="cat-card" href="#${id}" data-id="${id}"><img src="${cats[id].cover ? S + 'images/Thumb/' + cats[id].cover : cats[id].albums[0].list[0].thumb}" alt="${cats[id].label}" loading="lazy"><span class="cc-t">${cats[id].label}</span><span class="cc-n">${count(id)} ${T.photos}</span></a>`).join('');

  /* layout: rows that always fill the width. In an album that mixes upright and wide photos,
     two wide ones are stacked so they stand as tall as an upright one. */
  function toUnits(list) {
    const mixed = list.some(i => i.r < 1) && list.filter(i => i.r >= 1.15).length >= 2;
    if (!mixed) return list.map(it => ({ r: it.r, items: [it] }));
    const out = []; let hold = null;
    list.forEach(it => {
      if (it.r < 1.15) return out.push({ r: it.r, items: [it] });
      if (hold) { out.push({ r: 1 / (1 / hold.r + 1 / it.r), items: [hold, it] }); hold = null; } else hold = it;
    });
    if (hold) out.push({ r: hold.r, items: [hold] });
    return out;
  }
  function tileEl(it, every, relay) {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'tile';
    b.setAttribute('aria-label', T.open + ': ' + it.alt);
    const img = document.createElement('img'); img.alt = it.alt; img.loading = 'lazy'; img.decoding = 'async';
    const tries = [it.full, it.alt2].filter(Boolean);                       // if the small file is missing, fall back to the big one
    img.onerror = () => { const n = tries.shift(); if (n) img.src = n; else img.onerror = null; };
    // the photo itself has the last word on its proportions: if the stored size was off, lay the album out again
    img.onload = () => { const r = img.naturalWidth / img.naturalHeight; if (r && Math.abs(r - it.r) / it.r > 0.012) { it.r = r; relay(); } };
    img.src = it.thumb; b.appendChild(img);
    b.addEventListener('click', () => lbOpen(every, it.i));
    return b;
  }
  /* every tile gets the exact proportions of its photo, so nothing is ever cropped */
  function fill(box, list, every) {
    box.innerHTML = '';
    const relay = () => { clearTimeout(box._t); box._t = setTimeout(() => fill(box, list, every), 150); };
    const W = box.clientWidth - parseFloat(getComputedStyle(box).paddingLeft) * 2, gap = parseFloat(getComputedStyle(box).rowGap) || 8;
    const target = innerWidth <= 620 ? 230 : innerWidth <= 1100 ? 330 : 430, cap = Math.min(innerHeight * 0.8, 760);
    const units = toUnits(list), total = units.reduce((n, u) => n + u.r, 0), n = Math.max(1, Math.round(total / (W / target)));
    // an album of six upright photos reads best as two rows of three
    const six = innerWidth > 620 && units.length === 6 && units.every(u => u.items.length === 1 && u.r < 1);
    let row = [], sum = 0, cum = 0, k = 1;
    const flush = () => {
      if (!row.length) return;
      const stacked = row.filter(u => u.items.length > 1).reduce((a, u) => a + u.r, 0);
      const h = Math.min(cap, (W - gap * (row.length - 1) + gap * stacked) / sum), el = document.createElement('div');
      el.className = 'row';
      row.forEach(u => {
        const d = document.createElement('div'); d.className = 'unit';
        const w = u.items.length > 1 ? (h - gap) * u.r : h * u.r;
        d.style.width = w.toFixed(2) + 'px';
        u.items.forEach(it => { const b = tileEl(it, every, relay); b.style.height = (w / it.r).toFixed(2) + 'px'; d.appendChild(b); });
        el.appendChild(d);
      });
      box.appendChild(el); row = []; sum = 0;
    };
    units.forEach((u, i) => {
      row.push(u); sum += u.r; cum += u.r;
      const nx = units[i + 1];
      if (six ? (i === 2 || !nx) : (!nx || (k < n && cum + nx.r / 2 > total * k / n))) { flush(); k++; }
    });
  }

  let current = null;
  function build(id) {
    albumsEl.innerHTML = '';
    const c = cats[id], every = c.albums.flatMap(a => a.list);            // the viewer walks the whole category
    every.forEach((it, i) => { it.i = i; });
    c.albums.forEach(al => {
      const sec = document.createElement('section'); sec.className = 'album';
      if (al.title) sec.innerHTML = `<header class="album-head"><h2>${al.title}</h2><span>${al.list.length} ${T.photos}</span></header>`;
      const box = document.createElement('div'); box.className = 'rows';
      sec.appendChild(box); albumsEl.appendChild(sec);
      fill(box, al.list, every);
    });
  }
  function show(id, quick) {
    if (!cats[id]) id = '';
    if (id === current) return; current = id;
    [...filters.children].forEach(b => b.classList.toggle('on', b.dataset.id === id));
    const swap = () => { catsEl.style.display = id ? 'none' : ''; albumsEl.style.display = id ? '' : 'none'; if (id) build(id); ScrollTrigger.refresh(); };
    if (quick) return swap();
    const box = id ? albumsEl : catsEl, old = id ? catsEl : albumsEl;
    gsap.to(old, { opacity: 0, duration: 0.18, onComplete: () => {
      swap(); gsap.set(old, { opacity: 1 });
      gsap.fromTo(box, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4 });
      const top = filters.getBoundingClientRect().top + scrollY; if (scrollY > top) lenis.scrollTo(top, { immediate: true });
    } });
  }
  const go = id => { history.replaceState(null, '', id ? '#' + id : location.pathname); show(id); };
  filters.addEventListener('click', e => { const b = e.target.closest('button'); if (b) go(b.dataset.id); });
  catsEl.addEventListener('click', e => { const a = e.target.closest('.cat-card'); if (a) { e.preventDefault(); e.stopPropagation(); go(a.dataset.id); } }, true);
  let lastW = innerWidth, rz;
  addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (Math.abs(innerWidth - lastW) > 30) { lastW = innerWidth; if (current) build(current); } }, 200); });

  const hash = location.hash.slice(1);
  history.replaceState(null, '', location.pathname + (cats[hash] ? '#' + hash : ''));
  show(hash, true);
  start(tl => tl.from('.page-head > *', { y: 40, opacity: 0, filter: 'blur(10px)', duration: 0.9, stagger: 0.1, ease: 'power3.out' }, '-=0.7'));
})();
