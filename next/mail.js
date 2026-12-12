/* Ideal Shotz: builds the emails the studio receives from the forms.
   The EmailJS template is only an empty frame (email-templates/frame.html); everything you see in the email
   is made here, so its look can be changed in this file without touching EmailJS again.
   Emails are read in Gmail on a phone, so: tables, inline styles, no pictures, no web fonts. */
(() => {
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const F = 'Arial,Helvetica,sans-serif', INK = '#f3efe8', SOFT = '#cfc9be', MUTE = '#9a948a', ACC = '#ffb81c', LINE = '#2b2723', BOX = '#1c1916', CARD = '#131110', DARK = '#0a0908';
  const PAD = 'padding-left:28px;padding-right:28px';
  const cap = (t, c) => `<div style="font:700 10.5px ${F};letter-spacing:1.5px;text-transform:uppercase;color:${c || MUTE}">${esc(t)}</div>`;
  const b = s => `<b style="color:#ffffff">${esc(s)}</b>`;
  const row = (inner, style) => `<tr><td style="${PAD};${style || ''}">${inner}</td></tr>`;

  // the date as people say it: Saturday, 12 June 2027
  const asDate = v => { const d = new Date(v + 'T12:00'); return isNaN(d) ? null : d; };
  const niceDate = v => { const d = asDate(v); return d ? d.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }) : v; };
  // how far away the shoot is, in the words you would use
  const away = d => {
    const n = Math.round((d - new Date().setHours(12, 0, 0, 0)) / 864e5);
    if (n < 0) return ['This date has already passed', true];
    if (n === 0) return ['Today', true];
    if (n === 1) return ['Tomorrow', true];
    if (n < 14) return ['In ' + n + ' days · short notice', true];
    if (n < 70) return ['In ' + Math.round(n / 7) + ' weeks', false];
    return ['In ' + Math.round(n / 30.44) + ' months', false];
  };

  /* ---------- the pieces ---------- */
  // the line Gmail shows next to the subject in the inbox
  const peek = t => `<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:${CARD};font-size:1px;line-height:1px">${esc(t)}</div>`;

  const head = kind => `<tr><td style="padding:16px 28px;background:${DARK};border-bottom:3px solid ${ACC}">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
      <td style="font:800 15px ${F};letter-spacing:2.6px;text-transform:uppercase;color:#ffffff">Ideal Shotz</td>
      <td align="right"><span style="display:inline-block;padding:6px 10px;background:${ACC};font:800 10.5px ${F};letter-spacing:1.5px;text-transform:uppercase;color:#141000">${esc(kind)}</span></td>
    </tr></table></td></tr>`;

  const hero = (tag, name, line) => row(`
    <div style="font:800 11px ${F};letter-spacing:1.8px;text-transform:uppercase;color:${ACC}">${esc(tag)}</div>
    <div style="margin-top:10px;font:800 30px/1.12 ${F};letter-spacing:-.4px;color:#ffffff">${esc(name)}</div>
    <div style="margin-top:12px;font:400 17px/1.55 ${F};color:${SOFT}">${line}</div>`, 'padding-top:30px');

  // the day of the shoot as a calendar leaf, with the place and how far away it is
  const when = (date, place, title) => {
    const d = date && asDate(date);
    if (!d && !place) return '';
    const links = [];
    if (d) {
      const p = n => String(n).padStart(2, '0'), ymd = x => x.getFullYear() + p(x.getMonth() + 1) + p(x.getDate()), next = new Date(d.getTime() + 864e5);
      links.push(['Add to Google Calendar', 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent(title) + '&dates=' + ymd(d) + '/' + ymd(next) + (place ? '&location=' + encodeURIComponent(place) : '')]);
    }
    if (place) links.push(['Open in Maps', 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(place)]);
    const a = d && away(d);
    const leaf = d ? `<td width="86" style="width:86px;vertical-align:top">
        <table role="presentation" width="86" cellpadding="0" cellspacing="0" style="border:1px solid ${ACC}">
          <tr><td align="center" style="padding:5px 0;background:${ACC};font:800 11px ${F};letter-spacing:1.6px;text-transform:uppercase;color:#141000">${d.toLocaleDateString('en-GB', { month: 'short' })} ${d.getFullYear()}</td></tr>
          <tr><td align="center" style="padding:8px 0 2px;background:${DARK};font:800 34px/1 ${F};color:#ffffff">${d.getDate()}</td></tr>
          <tr><td align="center" style="padding:0 0 9px;background:${DARK};font:700 10.5px ${F};letter-spacing:1.4px;text-transform:uppercase;color:${MUTE}">${d.toLocaleDateString('en-GB', { weekday: 'long' })}</td></tr>
        </table></td><td width="18" style="width:18px"></td>` : '';
    return row(`<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:${BOX};border:1px solid ${LINE}"><tr><td style="padding:16px">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>${leaf}
        <td style="vertical-align:middle">
          ${a ? `<div style="font:800 11px ${F};letter-spacing:1.5px;text-transform:uppercase;color:${a[1] ? ACC : MUTE}">${esc(a[0])}</div>` : ''}
          ${d ? `<div style="margin-top:6px;font:800 19px/1.25 ${F};color:#ffffff">${esc(d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }))}</div>` : ''}
          ${place ? `<div style="margin-top:${d ? 4 : 0}px;font:${d ? 400 : 800} ${d ? 15 : 19}px/1.4 ${F};color:${d ? SOFT : '#ffffff'}">${esc(place)}</div>` : ''}
          <div style="margin-top:10px;font:700 12.5px ${F}">${links.map(l => `<a href="${esc(l[1])}" style="color:${ACC};text-decoration:underline">${l[0]}</a>`).join(`<span style="color:${LINE}"> &nbsp;|&nbsp; </span>`)}</div>
        </td></tr></table></td></tr></table>`, 'padding-top:22px');
  };

  // call and reply: the next thing to do
  const actions = (phone, email, subject) => row(`
    <table role="presentation" cellpadding="0" cellspacing="0"><tr>
      ${phone ? `<td style="background:${ACC}"><a href="tel:${esc(phone.replace(/\s+/g, ''))}" style="display:inline-block;padding:14px 20px;font:800 13px ${F};letter-spacing:1px;color:#141000;text-decoration:none">CALL ${esc(phone)}</a></td><td style="width:10px"></td>` : ''}
      <td style="border:1.5px solid ${INK}"><a href="mailto:${esc(email)}?subject=${encodeURIComponent(subject)}" style="display:inline-block;padding:12.5px 20px;font:800 13px ${F};letter-spacing:1px;color:${INK};text-decoration:none">REPLY BY EMAIL</a></td>
    </tr></table>
    <div style="margin-top:10px;font:400 13px ${F};color:${MUTE}">${esc(email)}</div>`, 'padding-top:20px');

  // the facts that decide everything, as tiles
  const tiles = list => {
    list = list.filter(x => x[1]);
    if (!list.length) return '';
    let out = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0">';
    for (let i = 0; i < list.length; i += 2) {
      const cell = x => x ? `<td width="50%" style="padding:13px 16px 14px;border:1px solid ${LINE};background:${BOX};vertical-align:top">${cap(x[0])}<div style="margin-top:7px;font:800 18px/1.25 ${F};color:${x[2] ? ACC : '#ffffff'}">${esc(x[1])}</div></td>` : `<td width="50%"></td>`;
      out += `<tr>${cell(list[i])}${cell(list[i + 1])}</tr>`;
    }
    return row(out + '</table>', 'padding-top:22px');
  };

  // the money line of a prom registration
  const total = (sum, how) => sum ? row(`<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:${ACC}"><tr>
      <td style="padding:15px 18px;vertical-align:middle">${cap('Total for the class', '#5b4200')}<div style="margin-top:4px;font:700 13.5px ${F};color:#3a2a00">${esc(how)}</div></td>
      <td align="right" style="padding:15px 18px;vertical-align:middle;font:800 30px/1 ${F};letter-spacing:-.5px;color:#141000;white-space:nowrap">${esc(sum)}</td>
    </tr></table>`, 'padding-top:10px') : '';

  const section = (title, inner) => inner ? row(`<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
      <td style="vertical-align:middle;padding-right:9px"><div style="width:8px;height:8px;background:${ACC};font-size:0;line-height:0">&nbsp;</div></td>
      <td style="font:800 12px ${F};letter-spacing:1.6px;text-transform:uppercase;color:#ffffff;white-space:nowrap;padding-right:12px">${esc(title)}</td>
      <td width="100%" style="vertical-align:middle"><div style="height:1px;background:${LINE};font-size:0;line-height:0">&nbsp;</div></td>
    </tr></table>${inner}`, 'padding-top:28px') : '';
  const none = t => `<div style="margin-top:12px;font:400 15px ${F};color:${MUTE}">${t}</div>`;
  const checks = list => list && list.length ? '<table role="presentation" cellpadding="0" cellspacing="0" style="margin-top:8px">' + list.map(x => `<tr><td style="padding:6px 10px 6px 0;font:800 15px ${F};color:${ACC};vertical-align:top">&#10003;</td><td style="padding:6px 0;font:600 16px/1.4 ${F};color:${INK}">${esc(x)}</td></tr>`).join('') + '</table>' : '';
  const rows = list => { list = list.filter(x => x[1]); return list.length ? '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:4px">' + list.map(([l, v], i) => `<tr><td style="padding:11px 12px 11px 0;${i < list.length - 1 ? `border-bottom:1px solid ${LINE};` : ''}width:42%;vertical-align:top">${cap(l)}</td><td style="padding:11px 0;${i < list.length - 1 ? `border-bottom:1px solid ${LINE};` : ''}vertical-align:top;font:600 16px/1.4 ${F};color:${INK}">${esc(v)}</td></tr>`).join('') + '</table>' : ''; };
  const quote = text => text ? `<div style="margin-top:12px;padding:16px 18px;background:${BOX};border-left:3px solid ${ACC};font:400 16px/1.6 ${F};color:${INK};white-space:pre-line">${esc(text)}</div>` : '';

  const foot = from => `<tr><td style="padding:30px 0 0"></td></tr><tr><td style="padding:15px 28px 16px;background:${DARK};border-top:1px solid ${LINE};font:400 12px/1.6 ${F};color:${MUTE}">
    Sent from ${esc(from)} on idealshotz.com · ${esc(new Date().toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }))}<br>
    <span style="color:${SOFT}">The site promises an answer within a day.</span></td></tr>`;

  const wrap = (preview, inner) => peek(preview) + `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:${CARD};border:1px solid ${LINE}">${inner}</table>`;
  const first = n => String(n || '').trim().split(/\s+/)[0];

  window.ISMail = {
    niceDate,
    /* o: service, pack, price, custom (bool), customText, date, place, extras [], answers [[label, value]], note, name, phone, email */
    booking(o) {
      const pack = o.custom ? 'Custom package' : o.pack;
      const line = (o.custom ? 'Wants a ' + b('custom package') : 'Wants ' + b(o.pack)) + ' for ' + b(o.service) + (o.date ? ' on ' + b(niceDate(o.date)) : '') + (o.place ? ' in ' + b(o.place) : '') + '.';
      return wrap([o.service, pack, o.date && niceDate(o.date), o.place].filter(Boolean).join(' · '),
        head('Booking') + hero('New booking request · ' + o.service, o.name, line)
        + actions(o.phone, o.email, 'Your ' + o.service.toLowerCase() + ' booking with Ideal Shotz')
        + when(o.date, o.place, o.service + ': ' + o.name)
        + tiles([['Package', pack, true], ['Price shown on the site', o.price]])
        + section(o.custom ? 'What the package should include' : 'Extras they want added', checks(o.extras) || (o.custom ? '' : none('No extras chosen.')))
        + section('Their own description', quote(o.customText))
        + section('The other answers', rows(o.answers || []))
        + section('Message', quote(o.note) || none('No message.'))
        + foot('the ' + o.service.toLowerCase() + ' booking form'));
    },
    /* o: school, year, students, pack, perPerson, total, custom, customText, extras [], note, name, phone, email */
    prom(o) {
      const pack = o.custom ? 'Custom package' : o.pack;
      const line = b(o.school) + ', class of ' + b(o.year) + ': ' + b(o.students + ' students') + ', ' + (o.custom ? 'a ' + b('custom package') : 'package ' + b(o.pack)) + '.';
      const priced = o.total && !o.custom;
      return wrap([o.school, o.students + ' students', pack, priced && o.total].filter(Boolean).join(' · '),
        head('Prom') + hero('New prom registration', o.name, line)
        + actions(o.phone, o.email, 'Your prom registration with Ideal Shotz')
        + tiles([['Package', pack, true], ['Students', o.students], ['School', o.school], ['Class of', o.year]])
        + (priced ? total(o.total, o.students + ' students × ' + o.perPerson) : '')
        + section(o.custom ? 'What the package should include' : 'Extras they want added', checks(o.extras) || (o.custom ? '' : none('No extras chosen.')))
        + section('Their own description', quote(o.customText))
        + section('Notes', quote(o.note) || none('No notes.'))
        + foot('the prom registration form'));
    },
    /* o: name, phone, email, note */
    contact(o) {
      return wrap(String(o.note || '').slice(0, 110),
        head('Message') + hero('New message from the website', o.name, 'A general question, not a booking.')
        + actions(o.phone, o.email, 'Your message to Ideal Shotz')
        + section(first(o.name) + ' wrote', quote(o.note))
        + foot('the contact form'));
    }
  };
})();
