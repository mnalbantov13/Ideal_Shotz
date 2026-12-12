/* Ideal Shotz — the contact form, the booking form of each service and the prom registration (sent through EmailJS, same account as the old site) */
(() => {
  const { $, $$, start } = window.IS, F = window.FORM;
  const form = $('#form'), msg = $('#fmsg'), err = $('#ferr'), btn = $('button[type=submit]', form), kind = form.dataset.kind;
  const q = new URLSearchParams(location.search);
  const say = (text, good) => { msg.textContent = text; msg.classList.toggle('bad', !good); msg.hidden = false; msg.scrollIntoView({ block: 'center' }); };
  const put = (id, text) => { const el = document.getElementById(id); if (el) el.textContent = text || '—'; };
  const picked = () => $('input[name=package]:checked', form);

  // no dates in the past
  const today = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  $$('input[type=date]', form).forEach(d => { d.min = today; });

  // Extras: hide what the chosen package already includes. "Custom package" shows everything and asks for a description.
  const xbox = $('#extras', form), cbox = $('#customBox', form);
  const extras = () => {
    if (!xbox) return;
    const r = picked(), i = r ? r.dataset.i : '', custom = i === 'custom';
    $$('.chk', xbox).forEach(c => {
      const inc = !custom && c.dataset.in !== '' && c.dataset.in.split(',').includes(i);
      c.hidden = inc; if (inc) $('input', c).checked = false;
    });
    form.classList.toggle('is-custom', custom);
    cbox.hidden = !custom; $('textarea', cbox).required = custom;
  };
  const want = q.get('package');
  if (want !== null) $$('input[name=package]', form).forEach(r => { if (r.dataset.i === want || r.value === want) r.checked = true; });
  form.addEventListener('change', extras); extras();

  if (kind === 'book') {
    // the button on the service page says which package was chosen
    const date = $('input[name=date]', form);
    const upd = () => {
      const r = picked();
      put('sumPack', r && r.dataset.show); put('sumPrice', r && r.dataset.price);
      const d = date && date.value ? new Date(date.value + 'T12:00') : null;
      put('sumDate', d && d.toLocaleDateString(window.CFG.lang === 'bg' ? 'bg-BG' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' }));
    };
    form.addEventListener('input', upd); form.addEventListener('change', upd); upd();
  } else if (kind === 'prom') {
    const count = $('#count');
    const upd = () => {
      const r = picked(), n = parseInt(count.value, 10) || 0;
      const price = r && F.prices[r.value];
      put('sumPack', r && r.dataset.show + (price ? ' · €' + price : '')); put('sumN', n > 0 && String(n));
      put('sumTotal', r && (price ? n > 0 && '€' + price * n : r.dataset.price));
    };
    form.addEventListener('input', upd); form.addEventListener('change', upd); upd();
  }

  form.addEventListener('submit', e => {
    e.preventDefault();
    if (!form.checkValidity()) { err.hidden = false; const bad = $(':invalid:not(fieldset)', form); if (bad) bad.focus(); return; }
    err.hidden = true;
    if (!window.emailjs) return say(F.fail, false);
    const d = Object.fromEntries(new FormData(form));
    const who = { firstName: d.firstName, lastName: d.lastName, email: d.email, first_name: d.firstName, last_name: d.lastName, user_email: d.email, from_name: d.firstName + ' ' + d.lastName };
    let tpl, params;
    if (kind === 'contact') {
      tpl = 'template_7n7xfvf';
      params = { ...who, subject: 'General enquiry', message: d.message + (d.phone ? '\n\nPhone: ' + d.phone : ''),
        body_html: ISMail.contact({ name: who.from_name, phone: d.phone, email: d.email, note: d.message }) };
    } else if (kind === 'book') {
      tpl = 'template_7n7xfvf';
      // every answer becomes one line of the email, under its English label
      const lines = [], seen = {};
      $$('[data-l]', form).forEach(el => {
        const l = el.dataset.l;
        if (el.type === 'checkbox') { if (!el.checked) return; if (seen[l]) { seen[l].v += ', ' + el.value; return; } seen[l] = { l, v: el.value }; lines.push(seen[l]); }
        else if (el.value) lines.push({ l, v: el.value, n: el.name });
      });
      const service = F.names[form.dataset.service] || form.dataset.service, pack = !picked() ? 'Not chosen' : picked().value === 'custom' ? 'Custom package' : picked().value;
      params = { ...who, subject: 'Booking: ' + service + ' / ' + pack,
        message: ['BOOKING REQUEST', 'Service: ' + service, 'Package: ' + pack, ...lines.map(x => x.l + ': ' + x.v), 'Phone: ' + d.phone, '', d.message || '(no extra message)'].join('\n'),
        body_html: ISMail.booking({ service, pack, custom: pack === 'Custom package', price: picked() ? picked().dataset.priceEn : '', customText: d.custom, date: d.date, place: d.place,
          extras: $$('input[name=extras]:checked', form).map(x => x.value), note: d.message, name: who.from_name, phone: d.phone, email: d.email,
          answers: lines.filter(x => !['Extras', 'Custom package request'].includes(x.l) && !['date', 'place'].includes(x.n)).map(x => [x.l, x.v]) }) };
    } else {
      tpl = 'template_prom_reg';
      const price = F.prices[d.package], n = parseInt(d.studentCount, 10) || 0;
      const ex = $$('input[name=extras]:checked', form).map(x => x.value).join(', ');
      const info = [ex && 'Extras: ' + ex, d.custom && 'Custom package request: ' + d.custom, d.additionalInfo].filter(Boolean).join('\n');
      params = { first_name: d.firstName, last_name: d.lastName, email: d.email, phone: d.phone, school_name: d.schoolName, graduation_year: d.graduationYear,
        student_count: d.studentCount, package_name: d.package[0].toUpperCase() + d.package.slice(1), price_per_person: price ? '€' + price : 'Individual offer',
        total_price: price ? '€' + price * n + ' for ' + n + ' students' : 'Individual offer for ' + n + ' students', additional_info: info || 'No additional information provided',
        body_html: ISMail.prom({ school: d.schoolName, year: d.graduationYear, students: d.studentCount, pack: d.package[0].toUpperCase() + d.package.slice(1), custom: d.package === 'custom',
          perPerson: price ? '€' + price : 'Individual offer', total: price ? '€' + price * n : 'Individual offer', customText: d.custom, extras: ex ? ex.split(', ') : [], note: d.additionalInfo,
          name: d.firstName + ' ' + d.lastName, phone: d.phone, email: d.email }) };
    }
    btn.disabled = true; btn.textContent = F.sending;
    emailjs.send('service_2l2impe', tpl, params, { publicKey: 'ypLtPGxmSdgzAI-mK' })
      .then(() => { form.hidden = true; say(F.ok, true); },
            () => { btn.disabled = false; btn.textContent = F.send; say(F.fail, false); });
  });

  start(tl => tl.from('.page-head > *', { y: 40, opacity: 0, filter: 'blur(10px)', duration: 0.9, stagger: 0.1, ease: 'power3.out' }, '-=0.7'));
})();
