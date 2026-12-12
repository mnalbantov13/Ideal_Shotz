# -*- coding: utf-8 -*-
"""Generates every page of the new Ideal Shotz site in English (next/) and Bulgarian (next/bg/).
Run:  python build.py        Edit the texts below, run again, reload the browser.
Every text is a pair: (English, Bulgarian)."""
import os, json, re

HERE = os.path.dirname(os.path.abspath(__file__))
# make-live.py sets this: the pages are then written to that folder, laid out the way the real domain serves them (pages and photos side by side)
LIVE = os.environ.get('IS_LIVE_DIR')
DEST = LIVE or HERE

# ---------------------------------------------------------------- everything editable lives in content.json
# Prices, packages, texts and which photo sits on top of each page. Edit that file, then run update.bat.
def _load():
    path = os.path.join(HERE, 'content.json')
    try:
        return json.load(open(path, encoding='utf-8'))
    except json.JSONDecodeError as e:
        raise SystemExit(f'\n  content.json has a typo on line {e.lineno} (column {e.colno}): {e.msg}.\n'
                         '  Usually a missing comma or quote. Fix that line and run update.bat again.\n')
C = _load()
_p = lambda d: (d['en'], d['bg'])
PHONE1 = (C['contact']['phone'], C['contact']['phone'].replace(' ', ''))
EMAIL = C['contact']['email']
SITE = C.get('site_url', 'https://idealshotz.com/').rstrip('/') + '/'   # where the site lives once it is published
PAGE_FAQ, SITEMAP = {}, {}
PROM = {k: int(v) for k, v in C['prom']['prices_per_person'].items()}
PROM_PLANS = C['prom']['packages']
SERVICES = []
for _d in C['services']:
    _s = dict(slug=_d['page'], gal=_d['gallery_category'], price=min(PROM.values()) if _d['page'] == 'prom' else _d.get('from_price'), name=_p(_d['name']),
              card=tuple(x.replace('{bronze}', str(PROM['bronze'])) for x in _p(_d['card_text'])), hero=_d['photo'])
    if _d.get('photo_position'): _s['pos'] = _d['photo_position']
    if 'heading' in _d:
        _s.update(h=(tuple(_d['heading']['en']), tuple(_d['heading']['bg'])), lead=_p(_d['intro']),
                  packs=[(_p(k['name']), [_p(x) for x in k['includes']], k.get('price'), bool(k.get('most_booked'))) for k in _d['packages']],
                  steps=[((st['title']['en'], st['text']['en']), (st['title']['bg'], st['text']['bg'])) for st in _d['steps']],
                  shots=_d.get('recent_photos', []))
    SERVICES.append(_s)
VER = str(int(__import__('time').time()))

# Big photos on the pages (headers, cards, backgrounds) get a 1400 px copy: images/M/... and photos/_m/...
# Phones and cards load that one; a wide screen still gets the full photo in the page header.
MED_W = 1400
_med_cache = {}
def medium(p):
    """p is a path from the main folder (images/... or photos/...). Returns (path of the copy, width of the original) or None."""
    if p in _med_cache:
        return _med_cache[p]
    res = None
    src = os.path.join(HERE, '..', p)
    if '/Thumb/' not in p and '/_thumbs/' not in p and '/M/' not in p and '/_m/' not in p and os.path.exists(src):
        try:
            from PIL import Image
            with Image.open(src) as im:
                w = im.width
                if w > MED_W * 1.25:
                    mp = p.replace('images/', 'images/M/', 1) if p.startswith('images/') else p.replace('photos/', 'photos/_m/', 1)
                    dst = os.path.join(HERE, '..', mp)
                    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        c = im.convert('RGB'); c.thumbnail((MED_W, 100000), Image.LANCZOS); c.save(dst, 'WEBP', quality=74, method=6)
                    # a copy that is not clearly lighter than the photo itself is pointless: use the photo
                    if os.path.getsize(dst) < os.path.getsize(src) * 0.75:
                        res = (mp, w)
                    else:
                        os.remove(dst)
        except ImportError:
            pass
    _med_cache[p] = res
    return res

def lighter(html, S):
    """Points every big <img> of a page at its smaller copy. The page header keeps the full photo for wide screens."""
    first = [True]
    def one(mm):
        tag, src = mm.group(0), mm.group(1)
        if not src.startswith(S) or 'srcset' in tag:
            return tag
        got = medium(src[len(S):])
        if not got:
            return tag
        mp, w = got
        u = lambda x: (S + x).replace(' ', '%20')
        if 'loading="lazy"' in tag:
            return tag.replace('src="' + src + '"', 'src="' + S + mp + '" decoding="async"')
        pr = ' fetchpriority="high"' if first[0] else ''
        first[0] = False
        return tag.replace('src="' + src + '"', f'src="{S + mp}" srcset="{u(mp)} {MED_W}w, {u(src[len(S):])} {w}w" sizes="100vw"{pr}')
    return re.sub(r'<img\b[^>]*?\bsrc="([^"]+)"[^>]*>', one, html)

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&family=Manrope:wght@400;500;600;700;800&family=Unbounded:wght@600;800&display=swap" rel="stylesheet">')
EMAILJS = '<script src="https://cdn.jsdelivr.net/npm/@emailjs/browser@4/dist/email.min.js"></script>'


def build(lang):
    en = lang == 'en'
    t = lambda a, b=None: (a[0] if en else a[1]) if b is None else (a if en else b)
    R = '' if en else '../'                 # to next/
    S = ('' if en else '../') if LIVE else ('../' if en else '../../')   # to the photos
    # a photo is either one of the old ones (images/...) or one you added yourself (photos/...)
    img = lambda p: S + (p if p.startswith('photos/') else 'images/' + p)
    def th(p):   # the small version of a photo; a photo without one (photos/_site) is used as it is
        small = p.replace('photos/', 'photos/_thumbs/', 1) if p.startswith('photos/') else 'images/Thumb/' + p
        return S + (small if os.path.exists(os.path.join(HERE, '..', small)) else (p if p.startswith('photos/') else 'images/' + p))
    out = DEST if en else os.path.join(DEST, 'bg')
    os.makedirs(out, exist_ok=True)
    link = lambda s: s['slug'] + '.html'

    cfg = dict(lang=lang, R=R, S=S, phone1=PHONE1, email=EMAIL, t=dict(
        menu=t('Menu', 'Меню'), close=t('Close', 'Затвори'), book=t('Book a shoot', 'Направи запитване'),
        nav=[['index.html', t('Home', 'Начало'), 'home'],
             ['services.html', t('Services', 'Услуги'), 'services', [[link(s), t(s['name']), th(s['hero']), s['price'], t(s['card']).replace('{bronze}', str(PROM['bronze']))] for s in SERVICES],
              dict(label=t('What we shoot', 'Какво снимаме'), all=t('All services and prices', 'Всички услуги и цени'), frm=t('from', 'от'))],
             ['gallery.html', t('Gallery', 'Галерия'), 'gallery'],
             ['about.html', t('About us', 'За нас'), 'about'],
             ['contact.html', t('Contact', 'Контакти'), 'contact']],
        call=t('Call us', 'Обади се'), write=t('Write to us', 'Пиши ни'), follow=t('Follow', 'Последвай ни'), city=t('Sofia, Bulgaria', 'София, България'),
        rights=t('All rights reserved.', 'Всички права запазени.'), view=t('VIEW', 'ВИЖ'),
        prev=t('Previous photo', 'Предишна снимка'), next=t('Next photo', 'Следваща снимка'), viewer=t('Photo viewer', 'Преглед на снимка'),
        cats=t('All', 'Всички'), photos=t('photos', 'снимки'), open=t('Open photo', 'Отвори снимка')))

    per = t('per person', 'на човек')
    # ------------------------------------------------------------ SEARCH ENGINES AND AI ASSISTANTS
    # What each page is called in Google, the short text under it, and the data Google and AI assistants read.
    from urllib.parse import urljoin
    BASE = SITE + ('' if en else 'bg/')
    absimg = lambda p: urljoin(BASE, img(p)).replace(' ', '%20')
    # how people search for each service: (English, Bulgarian)
    KW = dict(prom=('prom photography', 'фотография за абитуриентски бал'), weddings=('wedding photography', 'сватбена фотография'), baptism=('baptism photography', 'фотография за кръщене'),
              birthdays=('birthday and party photography', 'фотография за рожден ден и парти'), events=('event photography', 'фотография за събития'), cars=('car photography', 'автомобилна фотография'),
              portraits=('a portrait session', 'портретна фотосесия'), drone=('property photography', 'фотография на имоти'))
    HEAD = dict(prom=('Prom photographer Sofia', 'Фотограф за абитуриентски бал София'), weddings=('Wedding photographer Sofia', 'Сватбен фотограф София'), baptism=('Baptism photographer Sofia', 'Фотограф за кръщене София'),
                birthdays=('Birthday and party photographer Sofia', 'Фотограф за рожден ден и парти София'), events=('Event and corporate photographer Sofia', 'Фотограф за събития София'),
                cars=('Car photographer Sofia', 'Автомобилна фотография София'), portraits=('Portrait photographer Sofia', 'Портретна фотосесия София'), drone=('Real estate photographer Sofia', 'Фотограф за имоти София'))
    BY = {s['slug']: s for s in SERVICES}

    def prices(s):   # [(package name, price)] of the packages that have a price
        if s['slug'] == 'prom':
            return [(k.capitalize(), v) for k, v in PROM.items()]
        return [(t(n), p) for n, _i, p, _m in s['packs'] if p]

    SEO = {
        'index.html': (t('Photographer in Sofia: weddings, proms, events | Ideal Shotz', 'Фотограф София: сватби, балове, събития | Ideal Shotz'),
                       t('Ideal Shotz is a team of four photographers in Sofia. Weddings, proms, baptisms, parties, events, cars, portraits and property, with prices shown for every package.',
                         'Ideal Shotz е екип от четирима фотографи в София. Сватби, балове, кръщенета, партита, събития, автомобили, портрети и имоти, с показани цени за всеки пакет.')),
        'services.html': (t('Photography services and prices in Sofia | Ideal Shotz', 'Фотографски услуги и цени в София | Ideal Shotz'),
                          t('Photography in Sofia, starting prices: ', 'Фотография в София, начални цени: ')
                          + ', '.join(f"{t(s['name']).lower()} €{s['price']}" for s in SERVICES if s['price']) + '.'),
        'gallery.html': (t('Photo gallery: weddings, proms, cars, portraits | Ideal Shotz', 'Галерия: сватби, балове, автомобили, портрети | Ideal Shotz'),
                         t('The full Ideal Shotz gallery: proms, weddings and baptisms, events, car shows, cars, portraits, drone and travel photos from Sofia and beyond.',
                           'Цялата галерия на Ideal Shotz: балове, сватби и кръщенета, събития, автосъбори, автомобили, портрети, дрон и пътувания от София и не само.')),
        'about.html': (t('About Ideal Shotz: four photographers from Sofia', 'За нас: четирима фотографи от София | Ideal Shotz'),
                       t('Ideal Shotz is four friends from Sofia who have photographed proms, weddings, events and cars since 2021, in Bulgaria and abroad.',
                         'Ideal Shotz са четирима приятели от София, които от 2021 г. снимат балове, сватби, събития и автомобили в България и чужбина.')),
        'contact.html': (t('Contact a photographer in Sofia | Ideal Shotz', 'Контакти: фотограф в София | Ideal Shotz'),
                         t(f'Book a photographer in Sofia. Call {PHONE1[0]}, write to {EMAIL} or send a short booking form. We reply within a day.',
                           f'Търсиш фотограф в София? Обади се на {PHONE1[0]}, пиши на {EMAIL} или изпрати запитване. Отговаряме до един ден.')),
    }
    for s in SERVICES:
        pr = prices(s)
        lo = min(p for _n, p in pr) if pr else None
        per_ = (' ' + per) if s['slug'] == 'prom' else ''
        title = t(*HEAD[s['slug']]) + (f" {t('from', 'от')} €{lo}{per_}" if lo else '') + ' | Ideal Shotz'
        desc = (t(f"{KW[s['slug']][0].capitalize()} in Sofia and across Bulgaria by Ideal Shotz.", f"{KW[s['slug']][1].capitalize()} в София и цяла България от Ideal Shotz.")
                + ((' ' + t('Packages:', 'Пакети:') + ' ' + ', '.join(f"{n} {t('from', 'от')} €{p}" for n, p in pr) + per_ + '.') if pr else '')
                + ' ' + t('We reply within a day.', 'Отговаряме до един ден.'))
        SEO[s['slug'] + '.html'] = (title, desc)

    ORG = {'@type': 'LocalBusiness', '@id': SITE + '#business', 'name': 'Ideal Shotz', 'url': SITE, 'image': urljoin(SITE, '../images/Prom_Hero.webp') if False else SITE + 'assets/mark-white.png',
           'logo': SITE + 'assets/mark-white.png', 'telephone': PHONE1[1], 'email': EMAIL, 'priceRange': '€€',
           'description': t('A team of four photographers based in Sofia, Bulgaria: weddings, proms, baptisms, parties, corporate events, cars, portraits and property.',
                            'Екип от четирима фотографи в София: сватби, балове, кръщенета, партита, фирмени събития, автомобили, портрети и имоти.'),
           'address': {'@type': 'PostalAddress', 'addressLocality': 'Sofia', 'addressCountry': 'BG'},
           'areaServed': [{'@type': 'City', 'name': 'Sofia'}, {'@type': 'Country', 'name': 'Bulgaria'}],
           'knowsLanguage': ['bg', 'en'], 'foundingDate': '2021',
           'sameAs': ['https://www.instagram.com/ideal_shotz/', 'https://www.tiktok.com/@ideal_shotz', 'https://www.facebook.com/people/Ideal-Shotz/100094473528096/']}

    ORG['founder'] = [dict({'@type': 'Person', 'name': m['name']['en'], 'jobTitle': 'Photographer'}, **({'sameAs': ['https://www.instagram.com/' + m['instagram'] + '/']} if m.get('instagram') else {})) for m in C.get('team', []) if m.get('name')]

    def faq(s):
        slug = s['slug']
        kw = t(*KW[slug]); pr = prices(s)
        lo = min(p for _n, p in pr)
        per_ = (' ' + per) if slug == 'prom' else ''
        plist = t(', '.join(f"{n} from €{p}" for n, p in pr), ', '.join(f"„{n}“ от €{p}" for n, p in pr))
        if slug == 'prom':
            pop = next((p for p in PROM_PLANS if p.get('most_popular')), PROM_PLANS[0])
            pop_name = pop['name']; pop_items = [x.replace('<b>', '').replace('</b>', '') for x in pop['includes']['en' if en else 'bg']]
            form = 'prom-register.html'
        else:
            pp = next((p for p in s['packs'] if p[3]), s['packs'][0])
            pop_name = t(pp[0]); pop_items = [t(x) for x in pp[1]]
            form = f'book-{slug}.html'
        return [
            (t(f'How much does {kw} cost in Sofia?', f'Колко струва {kw} в София?'),
             t(f'Our packages start from €{lo}{per_}: {plist}{per_}. These are starting prices. Travel outside Sofia, extra hours and extras are added on top, and you always get the final price before you confirm.',
               f'Пакетите ни започват от €{lo}{per_}: {plist}{per_}. Това са начални цени. Транспорт извън София, допълнителни часове и екстри се добавят отделно и винаги получаваш крайната цена, преди да потвърдиш.')),
            (t(f'What is included in the {pop_name} package?', f'Какво включва пакет „{pop_name}“?'),
             t(f'The {pop_name} package is our most booked one. It includes: ', f'Пакет „{pop_name}“ е най-търсеният ни. Включва: ') + '; '.join(x[0].lower() + x[1:] for x in pop_items) + '.'),
            (t('What if none of the packages fits?', 'Ами ако никой пакет не ми пасва?'),
             t('Choose "Custom package" in the booking form, tick everything you want and describe it. We send you an offer made for you.',
               'Избери „Пакет по поръчка“ във формата за запитване, отбележи всичко, което искаш, и го опиши. Изпращаме ти оферта точно за теб.')),
            (t('Do you shoot outside Sofia?', 'Снимате ли извън София?'),
             t('Yes. We are based in Sofia and travel anywhere in Bulgaria and abroad. Travel outside Sofia is added to the price and you see it before you confirm.',
               'Да. Ние сме от София и пътуваме навсякъде в България и в чужбина. Транспортът извън София се добавя към цената и го виждаш, преди да потвърдиш.')),
            (t('How do I book?', 'Как да запазя дата?'),
             t(f'Send the short booking form on this site or call {PHONE1[0]}. Sending the form is free and not binding. Within a day we confirm the date and send you the final price.',
               f'Изпрати запитване през сайта или се обади на {PHONE1[0]}. Изпращането е безплатно и не те обвързва с нищо. До един ден потвърждаваме датата и ти изпращаме крайната цена.')),
            (t('How do we receive the photos?', 'Как получаваме снимките?'),
             t('Every photo is edited by hand and delivered in an online gallery that you can download and share.',
               'Всяка снимка се обработва ръчно и се предава в онлайн галерия, която можеш да свалиш и споделиш.')),
        ], form

    def faq_html(s):
        qa, form = faq(s)
        PAGE_FAQ[(lang, s['slug'] + '.html')] = qa
        return f'''
  <section class="sec" id="faq">
    <header class="sec-head"><p class="label" data-rv>{t('Questions', 'Въпроси')}</p><h2 class="h2 sm" data-rv>{t('Good to', 'Добре е да')} <em>{t('know.', 'знаеш.')}</em></h2></header>
    <div class="faq">{''.join(f'<details data-rv><summary>{q}</summary><p>{a}</p></details>' for q, a in qa)}</div>
    <p class="fine" data-rv><a href="{form}">{t('Ask for an offer', 'Поискай оферта')} →</a></p>
  </section>'''

    def head_seo(fname, title, desc):
        """Everything in <head> that search engines and link previews read."""
        slug = fname[:-5]
        noindex = fname.startswith('book-') or fname == 'prom-register.html'
        url = BASE + ('' if fname == 'index.html' else fname)
        en_url = SITE + ('' if fname == 'index.html' else fname)
        bg_url = SITE + 'bg/' + ('' if fname == 'index.html' else fname)
        pic = absimg(BY[slug]['hero']) if slug in BY else absimg('Prom_Hero.webp')
        ld = [dict(ORG)]
        if fname == 'index.html':
            ld.append({'@type': 'WebSite', '@id': SITE + '#site', 'url': SITE, 'name': 'Ideal Shotz', 'inLanguage': ['en', 'bg'], 'publisher': {'@id': SITE + '#business'}})
        if slug in BY:
            s = BY[slug]; pr = prices(s)
            svc = {'@type': 'Service', 'name': t(*HEAD[slug]), 'serviceType': KW[slug][0], 'description': desc, 'url': url, 'image': pic, 'provider': {'@id': SITE + '#business'},
                   'areaServed': [{'@type': 'City', 'name': 'Sofia'}, {'@type': 'Country', 'name': 'Bulgaria'}]}
            if pr:
                svc['offers'] = {'@type': 'AggregateOffer', 'priceCurrency': 'EUR', 'lowPrice': min(p for _n, p in pr), 'highPrice': max(p for _n, p in pr), 'offerCount': len(pr),
                                 'offers': [{'@type': 'Offer', 'name': n, 'price': p, 'priceCurrency': 'EUR', 'url': url + '#packages'} for n, p in pr]}
            ld.append(svc)
            ld.append({'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': t('Home', 'Начало'), 'item': BASE},
                {'@type': 'ListItem', 'position': 2, 'name': t('Services', 'Услуги'), 'item': BASE + 'services.html'},
                {'@type': 'ListItem', 'position': 3, 'name': t(s['name']), 'item': url}]})
        qa = PAGE_FAQ.get((lang, fname))
        if qa:
            ld.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]})
        if not noindex:
            SITEMAP.setdefault(fname, True)
        e = lambda x: x.replace('&', '&amp;').replace('"', '&quot;')
        return f'''<meta name="robots" content="{'noindex, follow' if noindex else 'index, follow, max-image-preview:large'}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="bg" href="{bg_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="icon" href="{R}assets/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="96x96" href="{R}assets/favicon.png"><link rel="icon" type="image/png" sizes="192x192" href="{R}assets/icon-192.png"><link rel="apple-touch-icon" href="{R}assets/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ideal Shotz">
<meta property="og:locale" content="{'en_US' if en else 'bg_BG'}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{pic}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': ld}, ensure_ascii=False)}</script>'''

    def page(fname, title, desc, body, key, scripts='', loader=False, book='contact.html'):
        if fname in SEO:
            title, desc = SEO[fname]
        desc = desc.replace('"', '&quot;')
        other = ('bg/' + fname) if en else ('../' + fname)
        html = f'''<!DOCTYPE html>
<html lang="{lang}" class="pre">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#070606">
<title>{title}</title>
<meta name="description" content="{desc}">
{head_seo(fname, title, desc)}
{FONTS}
<link rel="stylesheet" href="{R}style.css">
</head>
<body class="is-loading" data-page="{key}">
{'<div class="loader" aria-hidden="true"><img src="' + R + 'assets/mark.png" alt="" width="123" height="160"><p>' + t("Capturing life's beautiful moments", 'Улавяме важното от живота ви') + '</p></div>' if loader else ''}
<main>
{body}
</main>
<footer class="foot" data-foot></footer>
<script>window.CFG = {json.dumps(dict(cfg, other=other, book=book), ensure_ascii=False)};</script>
<script src="{R}vendor/gsap.min.js"></script>
<script src="{R}vendor/ScrollTrigger.min.js"></script>
<script src="{R}vendor/lenis.min.js"></script>
{scripts}
</body>
</html>
'''
        html = lighter(html, S)
        for name in ('style.css', 'core.js', 'home.js', 'service.js', 'forms.js', 'mail.js', 'gallery.js'):   # so browsers never show a stale copy
            html = html.replace(name + '"', name + '?v=' + VER + '"')
        with open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n') as f:
            f.write(html)

    BR = '<i class="br a"></i><i class="br b"></i><i class="br c"></i><i class="br d"></i>'
    CORE = f'<script src="{R}core.js"></script>'
    INTRO = CORE + '<script>IS.start(tl => tl.from(".page-head > *", {y: 40, opacity: 0, filter: "blur(10px)", duration: .9, stagger: .1, ease: "power3.out"}, "-=0.7"));</script>'
    more = t('More →', 'Виж повече →')
    FROM = t('Starting from', 'Начална цена от')
    OFFER = t('Get an offer', 'Получи оферта')

    # photo behind the closing section of each page: (file, position of the subject)
    OUT = dict(home=('Prom_Hero.webp', '50% 40%'), services=('Events/StartS (3).webp', '50% 50%'), prom=('Prom/Prom (13).webp', '50% 20%'),
               weddings=('Events/Baptism (1).webp', '15% 30%'), baptism=('Events/Baptism (4).webp', '50% 30%'), birthdays=('photos/_site/parties-bottom.webp', '50% 50%'),
               events=('Events/StartH (2).webp', '50% 50%'), cars=('Cars/Mercedes C63S (4).webp', '50% 60%'), portraits=('People/Iva (5).webp', '78% 25%'),
               drone=('Aerial/Aerial (2).webp', '50% 50%'), about=('DJI_0349.webp', '50% 50%'))

    def outro(key, label, h, em, lead, primary=None):
        bg, bpos = OUT[key]
        p = primary or ('contact.html', t('Book a shoot', 'Направи запитване'))
        return f'''  <section class="s-outro" id="book">
    <div class="outro-bg" aria-hidden="true"><img src="{img(bg)}" alt="" loading="lazy" style="object-position:{bpos}"></div>
    <div class="empty">{BR}
      <p class="label">{label}</p>
      <h2>{h} <em>{em}</em></h2>
      <p class="lead">{lead}</p>
      <div class="cta">
        <a class="btn solid" href="{p[0]}">{p[1]}</a>
        <a class="btn" href="tel:{PHONE1[1]}">{PHONE1[0]}</a>
        <a class="btn" href="https://www.instagram.com/ideal_shotz/" target="_blank" rel="noopener noreferrer">Instagram</a>
      </div>
    </div>
  </section>'''

    about = t(["Ideal Shotz began in January 2021 with four friends from Sofia. We were already out shooting every weekend and posting the photos online. People started asking, and the hobby turned into work.",
               "We never split into roles. There is no wedding guy and no car guy here: each of us shoots everything, from a baptism on Sunday morning to a car meet the same night. And when you book us, one of the four of us comes. We never send an outside photographer.",
               "The name is the promise: the ideal shot, every time, from the ideal people for the job. The Z is there so you don't mix us up with anyone else.",
               "The work has taken us from school yards in Sofia to Gumball 3000, Webit and START Summit, and to cities like Rome, Vienna and Kyoto. Wherever it is, we work the same way: we stay out of the way, edit every photo by hand and tell you the price before you say yes."],
              ["Ideal Shotz започна през януари 2021 г. с четирима приятели от София. Вече снимахме всеки уикенд и качвахме снимките в интернет. Хората започнаха да питат и хобито се превърна в работа.",
               "Никога не се разделихме на роли. При нас няма „човекът за сватби“ и „човекът за коли“: всеки от нас снима всичко, от кръщене в неделя сутрин до автосреща същата вечер. И когато ни наемеш, идва един от нас четиримата. Никога не изпращаме външен фотограф.",
               "Името казва всичко: идеалният кадър всеки път, от точните хора за него. А Z-то е там, за да не ни объркаш с никой друг.",
               "Работата ни е водила от училищни дворове в София до Gumball 3000, Webit и START Summit и до градове като Рим, Виена и Киото. Където и да е, работим по един и същ начин: не пречим, обработваме всяка снимка ръчно и ти казваме цената, преди да кажеш „да“."])
    def member(i, m, full=False):
        if not m.get('name') and not m.get('photo'):
            return f'<div class="member" data-rv><b>{t("Photographer", "Фотограф")} {i}</b><span>{t("Photo, name and speciality go here", "Тук идват снимка, име и специалност")}</span></div>'
        L = 'en' if en else 'bg'
        nm = m['name'][L] if m.get('name') else f'{t("Photographer", "Фотограф")} {i}'
        role = m['role'][L] if m.get('role') else ''
        if not m.get('photo'):   # a name but no photo yet
            box = f'<div class="member"{"" if full else " data-rv"}><b>{nm}</b><span>{role or t("Photo coming soon", "Снимката идва скоро")}</span></div>'
            return f'<div class="mcard" data-rv>{box}<p class="bio">{m["bio"][L]}</p></div>' if full and m.get('bio') else box.replace('class="member"', 'class="member" data-rv') if full else box
        fig = (f'<figure class="member has"{"" if full else " data-rv"}><img src="{R}assets/team/{m["photo"]}?v=2" alt="{nm}, {t("photographer", "фотограф")}, Ideal Shotz" loading="lazy" style="object-position:{m.get("photo_position", "50% 30%")}">'
               f'<figcaption><b>{nm}</b>{f'<span>{role}</span>' if role else ''}</figcaption></figure>')
        if not full:
            return fig
        ig = m.get('instagram')
        return (f'<div class="mcard" data-rv>{fig}' + (f'<p class="bio">{m["bio"][L]}</p>' if m.get('bio') else '')
                + (f'<a class="ig" href="https://www.instagram.com/{ig}/" target="_blank" rel="noopener">@{ig}</a>' if ig else '') + '</div>')
    TEAM = C.get('team') or [{}] * 4
    team = ''.join(member(i, m) for i, m in enumerate(TEAM, 1))
    def crew():
        """The team on the About page: one big photo, four names, and only the open one shows its text."""
        L = 'en' if en else 'bg'
        stage, rows, thumbs = '', '', ''
        for i, m in enumerate(TEAM, 1):
            nm = m['name'][L] if m.get('name') else f'{t("Photographer", "Фотограф")} {i}'
            role = m['role'][L] if m.get('role') else ''
            on = ' on' if i == 1 else ''
            alt = f'{nm}, {t("photographer", "фотограф")}, Ideal Shotz'
            if m.get('photo'):
                src = f'{R}assets/team/{m["photo"]}?v=2'
                pos = m.get('photo_position', '50% 30%')
                stage += f'<img class="{on.strip()}" src="{src}" alt="{alt}" style="object-position:{pos}">'
                small = f'<img src="{src}" alt="" loading="lazy" style="object-position:{pos}">'
            else:
                stage += f'<div class="crew-ph{on}"><img src="{R}assets/mark-white.png" alt=""><span>{t("Photo coming soon", "Снимката идва скоро")}</span></div>'
                small = ''
            thumbs += (f'<button type="button" class="{on.strip()}" aria-label="{nm}">' + (f'<img src="{R}assets/team/{m["photo"]}?v=2" alt="" loading="lazy" style="object-position:{m.get("photo_position", "50% 30%")}">' if m.get('photo') else f'<img class="ph" src="{R}assets/mark-white.png" alt="">') + '</button>')
            ig = m.get('instagram')
            more = (small + (f'<p>{m["bio"][L]}</p>' if m.get('bio') else '')
                    + (f'<a class="ig" href="https://www.instagram.com/{ig}/" target="_blank" rel="noopener">@{ig}</a>' if ig else ''))
            rows += (f'<article class="crew-row{on}"><button type="button" aria-expanded="{"true" if on else "false"}"><i>0{i}</i><b>{nm}</b>'
                     + (f'<span>{role}</span>' if role else '') + f'<u aria-hidden="true">+</u></button><div class="crew-more"><div>{more}</div></div></article>')
        return (f'<div class="crew"><div class="crew-stage" data-rv>{stage}</div><div class="crew-list" data-rv><div class="crew-thumbs">{thumbs}</div>{rows}</div></div>'
                """<script>(function(){var c=document.querySelector('.crew');if(!c)return;
var rows=[].slice.call(c.querySelectorAll('.crew-row')),pics=c.querySelector('.crew-stage').children,th=[].slice.call(c.querySelectorAll('.crew-thumbs button')),cur=0,st=null;
function show(i){if(i===cur)return;cur=i;rows.forEach(function(x,j){var on=j===i;x.classList.toggle('on',on);x.querySelector('button').setAttribute('aria-expanded',on);pics[j].classList.toggle('on',on);if(th[j])th[j].classList.toggle('on',on)})}
function pick(i){if(st){var y=st.start+(i+.5)/rows.length*(st.end-st.start);if(window.IS&&IS.lenis)IS.lenis.scrollTo(y);else window.scrollTo(0,y)}else{show(i);setTimeout(function(){if(window.ScrollTrigger)ScrollTrigger.refresh()},600)}}
rows.forEach(function(r,i){r.querySelector('button').addEventListener('click',function(){pick(i)})});
th.forEach(function(b,i){b.addEventListener('click',function(){pick(i)})});
window.addEventListener('load',function(){if(!window.gsap||!window.ScrollTrigger||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
gsap.matchMedia().add('(min-width:821px) and (min-height:540px)',function(){
c.classList.add('pinned');st=ScrollTrigger.create({trigger:c,start:function(){var h=document.querySelector('.hud-bar');return 'top '+((h?h.offsetHeight:90)+(innerHeight<760?12:28))+'px'},end:function(){return '+='+Math.round(innerHeight*1.5)},pin:true,anticipatePin:1,
onUpdate:function(s){show(Math.min(rows.length-1,Math.floor(s.progress*rows.length)));c.style.setProperty('--p',s.progress)}});
return function(){st=null;c.classList.remove('pinned');c.style.removeProperty('--p')}})})})();</script>""")
    team_full = crew()

    # ------------------------------------------------------------ HOME
    def from_price(s):
        return (t('From', 'От') + f" €{s['price']} · ") if s['price'] else ''
    rows = ''.join(f'''
        <a class="panel{' on' if i == 0 else ''}" href="{link(s)}"><img src="{img(s['hero'])}" alt="" loading="lazy" style="object-position:{s.get('pos', '50% 50%')}">
          <span class="p-name">{t(s['name'])}</span>
          <div class="p-body"><b>{t(s['name'])}</b><p>{t(s['card'])}</p><i>{from_price(s)}{more}</i></div></a>''' for i, s in enumerate(SERVICES))
    show = [('events', 'Events/StartS (1).webp', t('Events.', 'Събития.'), t('START Summit. The second the speaker owns the room.', 'START Summit. Мигът, в който лекторът държи залата.')),
            ('prom', 'Prom/Prom (12).webp', t('Proms.', 'Балове.'), t('The dress, the garden, the night you waited twelve years for.', 'Роклята, градината и вечерта, която чакаш дванайсет години.')),
            ('baptism', 'Events/Baptism (1).webp', t('Baptisms.', 'Кръщенета.'), t('The photo they will show her when she is twenty.', 'Снимката, която ще ѝ покажат, когато стане на двайсет.')),
            ('cars', 'Cars/Audi RS6 (1).webp', t('Cars.', 'Автомобили.'), t('Low, dead centre, headlights on. The frame every owner asks for first.', 'Ниско, точно в центъра, със запалени фарове. Кадърът, който всеки собственик иска пръв.')),
            ('portraits', 'People/Iva (1).webp', t('Portraits.', 'Портрети.'), t('One person, good light and no rush.', 'Един човек, хубава светлина и никакво бързане.')),
            ('drone', 'Aerial/Aerial (14).webp', t('From above.', 'Отгоре.'), t('The angle you only get with a drone.', 'Ъгълът, който получаваш само с дрон.'))]
    caps = ''.join(f'<div class="cap-x"><h3>{h}</h3><p>{p}</p><a class="btn" href="{k}.html">{more}</a></div>' for k, _, h, p in show)
    frames = ''.join(f'<img class="car" src="{img(p)}" alt="{h}">' for _, p, h, _ in show)
    # the film strip tells a client what happens after they write to us (not a photo showcase)
    art = dict(
        chat=f'<div class="art a-chat"><p class="bub me">{t("Hi! Are you free on 24 May?", "Здравейте! Свободни ли сте на 24 май?")}</p><p class="bub you dots"><i></i><i></i><i></i></p><p class="bub you txt">{t("We are! Tell us more.", "Свободни сме! Разкажи ни повече.")}</p></div>',
        plan=f'<div class="art a-plan"><div class="cal-h"><span>{t("May", "Май")}</span><span>2027</span></div><div class="cal">{"".join("<i class=pick></i>" if n == 16 else "<i></i>" for n in range(28))}</div><div class="oks"><span>{t("Place", "Място")} ✓</span><span>{t("Hour", "Час")} ✓</span><span>{t("Price", "Цена")} ✓</span></div></div>',
        shoot='<div class="art a-shoot"><div class="vf"><b class="rec"></b><i class="subj"></i><i class="af"></i><i class="flash"></i></div><div class="read"><span>1/250</span><span>F 2.8</span><span>ISO 200</span></div></div>',
        edit=f'<div class="art a-edit"><div class="sw"></div><div class="sl s1"><span>{t("Light", "Светлина")}</span><b></b></div><div class="sl s2"><span>{t("Colour", "Цвят")}</span><b></b></div><div class="sl s3"><span>{t("Detail", "Детайл")}</span><b></b></div></div>',
        gal=f'<div class="art a-gal"><div class="gg">{"".join(f"<i style=--i:{n}></i>" for n in range(9))}</div><div class="dl"></div><p>{t("Download all", "Свали всички")} ↓</p></div>')
    # the film strip tells a client what happens after they write to us; each frame is a small animation of that step
    reel = [('chat', t('You write to us', 'Пишеш ни'), t('Tell us the date and the idea. A message or a call is enough, and we reply within a day.', 'Казваш ни дата и идея. Едно съобщение или обаждане стига, а ние отговаряме до един ден.'), 'P'),
            ('plan', t('We plan it together', 'Планираме заедно'), t('Place, hour, light and outfits. You know the price before anything is booked.', 'Място, час, светлина и тоалети. Знаеш цената, преди да сме запазили каквото и да е.'), 'P'),
            ('shoot', t('We shoot', 'Снимаме'), t('We come to you, in Sofia or anywhere else. You enjoy the day, we take care of the photos.', 'Идваме при теб, в София или където и да е. Ти се радваш на деня, ние мислим за снимките.'), 'L'),
            ('edit', t('We edit by hand', 'Обработваме на ръка'), t('Every photo is edited one by one. No filters thrown over the whole set.', 'Всяка снимка се обработва поотделно. Без един филтър за всички.'), 'P'),
            ('gal', t('You get your gallery', 'Получаваш галерията'), t('An online gallery to download and share with everyone, and a printed album if you want one.', 'Онлайн галерия за сваляне и споделяне с всички, а ако искаш, и печатен албум.'), 'P')]
    strip = ''.join(f'<a class="fr {o}" href="contact.html"><div class="fr-art" aria-hidden="true">{art[a]}</div><div class="fr-cap"><span>{i + 1:02d}</span><b>{h}</b><i>{c}</i></div></a>' for i, (a, h, c, o) in enumerate(reel))
    packs = [('Bronze', t('3 photoshoots, edited photos of your choice, all shots digital.', '3 фотосесии, обработени снимки по избор, всички кадри в дигитален формат.')),
             ('Silver', t('Everything in Bronze + a class album with 2 pages per person.', 'Всичко от Bronze + албум за класа с по 2 страници на човек.')),
             ('Gold', t('Everything in Silver + video messages and QR codes in the album.', 'Всичко от Silver + видео послания и QR кодове в албума.'))]
    off = [('travel', 'Urban/Kyoto (2).webp', t('Cities', 'Градове')), ('travel', 'Nature/BG (4).webp', t('Mountains', 'Планини')),
           ('travel', 'Night/Night (1).webp', t('After dark', 'По тъмно')), ('shows', 'Events/Gumball (3).webp', t('Car shows', 'Автосъбори'))]
    h1 = t(['Capturing', "life's", '<em>beautiful</em>', 'moments.'], ['Улавяме', '<em>важното</em>', 'от живота', 'ви.'])
    home = f'''
  <section class="s-shadow" id="top">
    <div class="stage">
      <div class="ph dim"><img src="{img('DJI_0349.webp')}" alt=""></div>
      <div class="ph lit"><img src="{img('DJI_0349.webp')}" alt="{t('Aerial view of the National Theatre in Sofia', 'Народният театър в София от въздуха')}"></div>
      <div class="vignette"></div>
      <div class="copy copy-a"><h1>{''.join(f'<span class="ln"><span>{x}</span></span>' for x in h1)}</h1></div>
      <div class="copy copy-b"><h2><span>Ideal</span><span>Shotz</span></h2><p>{t('Photography · Sofia, Bulgaria · Since 2021', 'Фотография · София, България · От 2021')}</p></div>
      <p class="hint"><span class="hint-in"><span class="h-mouse">{t('Move the light', 'Движи светлината')}</span><span class="h-touch">{t('Drag the light', 'Плъзни светлината')}</span> · {t('Scroll', 'Скролни')} ↓</span></p>
    </div>
  </section>

  <section class="sec s-intro" id="intro">
    <p class="manifesto" id="manifesto">{t('Four friends from Sofia, shooting since 2021. Proms. Weddings. Baptisms. Events. Cars. Portraits. Homes. No roles and no templates. Each of us shoots all of it.', 'Четирима приятели от София, които снимат от 2021 г. Балове. Сватби. Кръщенета. Събития. Автомобили. Портрети. Имоти. Без роли и без шаблони. Всеки от нас снима всичко.')}</p>
  </section>

  <section class="sec s-services" id="services">
    <header class="sec-head head-row">
      <div><p class="label" data-rv>{t('Our services', 'Нашите услуги')}</p><h2 class="h2" data-rv style="margin-top:18px">{t('What you can', 'Какво можеш да')} <em>{t('book.', 'запазиш.')}</em></h2></div>
      <a class="btn" href="services.html" data-rv>{t('All services →', 'Всички услуги →')}</a>
    </header>
    <div class="panels" id="panels" data-rv>{rows}
    </div>
  </section>

  <section class="s-strip" id="showcase">
    <div class="strip-stage">
      <header class="strip-head">
        <div><p class="label">{t('How it works', 'Как работим')}</p>
          <h2 class="h2 sm" style="margin-top:16px">{t('From your message', 'От съобщението')} <em>{t('to your photos.', 'до снимките.')}</em></h2></div>
        <a class="btn solid" href="contact.html">{t('Book a shoot →', 'Направи запитване →')}</a>
      </header>
      <div class="strip" id="strip"><div class="strip-track">{strip}
        <a class="fr fr-end" href="contact.html"><span>{t('Is your date still free?', 'Свободна ли е твоята дата?')}</span><b>{t('Ask us →', 'Попитай ни →')}</b></a>
      </div></div>
    </div>
  </section>

  <section class="sec s-prom" id="prom">
    <div class="prom-grid">
      <div class="pola-wrap" aria-label="{t('Prom photos. Drag them around.', 'Снимки от балове. Размести ги.')}">
        <figure class="pola p1"><img src="{th('Prom/Prom (1).webp')}" alt="" loading="lazy"><span>{t('best friends', 'най-добри приятели')}</span></figure>
        <figure class="pola p2"><img src="{th('Prom/Prom (12).webp')}" alt="" loading="lazy"><span>{t('the dress', 'роклята')}</span></figure>
        <figure class="pola p3"><img src="{th('Prom/Prom (13).webp')}" alt="" loading="lazy"><span>{t('the whole class', 'целият клас')}</span></figure>
      </div>
      <div>
        <p class="label" data-rv>{t('Prom season', 'Сезон на баловете')}</p>
        <h2 class="h2" data-rv style="margin-top:18px">{t('Your prom,', 'Твоят бал,')} <em>{t('kept.', 'уловен.')}</em></h2>
        <p class="lead" data-rv style="margin-top:20px">{t('Three photoshoots (day, night and the prom itself) at an outdoor location you choose, with every shot delivered digitally.', 'Три фотосесии (дневна, нощна и от самия бал) на избрано от вас място на открито, с всички кадри в дигитален формат.')}</p>
        <div class="packs">{''.join(f'<div class="pack" data-rv><h3>{n}</h3><p>{d}</p><div class="price"><span class="pre">{FROM}</span>€{PROM[n.lower()]}<small>{per}</small></div></div>' for n, d in packs)}</div>
        <a class="btn solid" href="prom.html" data-rv>{t('See full packages →', 'Виж пакетите →')}</a>
      </div>
    </div>
  </section>

  <section class="sec s-about" id="about">
    <div class="about-grid">
      <div>
        <p class="label" data-rv>{t('About us', 'За нас')}</p>
        <h2 class="h2" data-rv style="margin:18px 0 26px">{t('Four friends,', 'Четирима приятели,')} <em>{t('one eye.', 'един поглед.')}</em></h2>
        <p class="lead" data-rv>{about[0]}</p>
        <p class="lead" data-rv>{about[1]}</p>
        <a class="btn" href="about.html" data-rv style="margin-top:28px">{t('More about us →', 'Повече за нас →')}</a>
      </div>
      <div class="team">{team}</div>
    </div>
  </section>

  <section class="sec s-off" id="off">
    <header class="sec-head head-row">
      <div><p class="label" data-rv>{t('Off the clock', 'Извън работно време')}</p><h2 class="h2 sm" data-rv style="margin-top:18px">{t('The camera stays', 'Апаратът остава')} <em>{t('on.', 'включен.')}</em></h2>
        <p class="lead" data-rv style="margin-top:18px">{t('Nobody books these. We shoot them because we cannot help it, and it is how we stay sharp for your day.', 'Тези никой не ги поръчва. Снимаме ги, защото не можем иначе, и така оставаме във форма за твоя ден.')}</p></div>
      <a class="btn" href="gallery.html#travel" data-rv>{t('Travel gallery →', 'Към пътешествията →')}</a>
    </header>
    <div class="off-row">{''.join(f'<a class="also-t" href="gallery.html#{c}" data-rv><img src="{th(p)}" alt="" loading="lazy"><span>{n}</span></a>' for c, p, n in off)}</div>
  </section>
{outro('home', t('Next frame', 'Следващ кадър'), t('Your', 'Твоят'), t('shot.', 'кадър.'), t('Your prom, your wedding, your event, your car. Tell us what you want in the frame.', 'Балът ти, сватбата ти, събитието ти, колата ти. Кажи ни какво искаш в кадъра.'))}'''
    page('index.html', t("Ideal Shotz — Capturing life's beautiful moments", 'Ideal Shotz — Улавяме важното от живота ви'),
         t('Ideal Shotz, photographers from Sofia, Bulgaria. Proms, weddings, baptisms, birthdays, events, cars and portraits.', 'Ideal Shotz, фотографи от София. Балове, сватби, кръщенета, рождени дни, събития, автомобили и портрети.'),
         home, 'home', CORE + f'<script src="{R}home.js"></script>', loader=True)

    # ------------------------------------------------------------ SERVICES (overview)
    cards = ''.join(f'''
      <a class="scard" href="{link(s)}" data-rv>
        <div class="scard-img"><img src="{th(s['hero'])}" alt="{t(s['name'])}" loading="lazy"></div>
        <div class="scard-txt"><span class="n">{i + 1:02d}</span><h2>{t(s['name'])}</h2><p>{t(s['card'])}</p><span class="go">{more}</span></div>
      </a>''' for i, s in enumerate(SERVICES))
    page('services.html', t('Services — Ideal Shotz', 'Услуги — Ideal Shotz'),
         t('What you can book with Ideal Shotz: proms, weddings, baptisms, birthdays, events, cars, portraits and drone photography.', 'Какво можеш да запазиш при Ideal Shotz: балове, сватби, кръщенета, рождени дни, събития, автомобили, портрети и снимки с дрон.'),
         f'''  <header class="page-head">
    <p class="label">{t('Services', 'Услуги')}</p>
    <h1 class="h-svc" style="margin-top:18px">{t('What you can', 'Какво можеш да')} <em>{t('book.', 'запазиш.')}</em></h1>
    <p class="lead">{t('Eight kinds of shoots, each with its own page: what you get, how it works and what it costs. Pick the one that sounds like your day.', 'Осем вида снимки, всеки със своя страница: какво получаваш, как работим и колко струва. Избери това, което ти трябва.')}</p>
  </header>
  <section class="scards">{cards}
  </section>
{outro('services', t('Not on the list?', 'Няма го в списъка?'), t('Just', 'Просто'), t('ask.', 'питай.'), t('If it can be photographed, we have probably tried it. Tell us what you need.', 'Ако може да се снима, вероятно сме го пробвали. Кажи ни от какво имаш нужда.'))}''',
         'services', INTRO)

    # ------------------------------------------------------------ EXTRAS, CUSTOM PACKAGES, PRICE NOTE
    # Shown wherever prices are shown.
    PRICE_NOTE = t('The prices shown are starting prices. Travel outside Sofia, extra hours and extras are added on top. You always get the final price before you confirm anything.',
                   'Показаните цени са начални. Транспорт извън София, допълнителни часове и екстри се добавят отделно. Винаги получаваш крайната цена, преди да потвърдиш каквото и да е.')
    # Everything a client can add, per service: (English, Bulgarian, [packages that already include it]).
    # Packages are counted from 0: 0 = the first package, 1 = the second, 2 = the third.
    # An extra is hidden in the booking form when the chosen package already includes it. "Custom package" shows all of them.
    EXTRAS = dict(
        prom=[('Class album', 'Албум на класа', [1, 2]), ('Album copies for the class teacher and principal', 'Копия на албума за класния и директора', [1, 2]),
              ('Personal quote and contacts in the album', 'Лично послание и контакти в албума', [1, 2]), ('Video with messages for the class', 'Видео с послания за класа', [2]),
              ('Video from the prom night', 'Видео от самия бал', [2]), ('QR codes to the videos in the album', 'QR кодове към видеата в албума', [2]),
              ('Drone footage', 'Кадри с дрон', []), ('An extra photoshoot', 'Допълнителна фотосесия', []), ('Individual portraits of every graduate', 'Индивидуални портрети на всеки абитуриент', []),
              ('Printed photos', 'Разпечатани снимки', []), ('Short clips for Instagram and TikTok', 'Кратки клипове за Instagram и TikTok', [])],
        weddings=[('Second photographer', 'Втори фотограф', [2]), ('Getting-ready photos', 'Снимки от подготовката', [1, 2]), ('A couple session on location', 'Сесия на двойката на избрано място', [1, 2]),
                  ('A first selection within a week', 'Първа селекция до една седмица', [1, 2]), ('Pre-wedding session', 'Предсватбена сесия', [2]), ('A printed wedding album', 'Печатен сватбен албум', [2]),
                  ('Coverage until the end of the night', 'Снимане до края на вечерта', [2]), ('Video', 'Видео', []), ('Drone footage', 'Кадри с дрон', []),
                  ('A short film of the day', 'Кратък филм от деня', []), ('Small albums for the parents', 'Малки албуми за родителите', []), ('Printed photos', 'Разпечатани снимки', []),
                  ('Short clips for Instagram and TikTok', 'Кратки клипове за Instagram и TikTok', [])],
        baptism=[('The lunch or dinner after the church', 'Обядът или вечерята след църквата', [1, 2]), ('Portraits of the child before the ritual', 'Портрети на детето преди ритуала', [1, 2]),
                 ('A first selection within days', 'Първа селекция до няколко дни', [1, 2]), ('A printed album for the family', 'Печатен албум за семейството', [2]),
                 ('A small album for the godparents', 'Малък албум за кръстниците', [2]), ('Video', 'Видео', []), ('Second photographer', 'Втори фотограф', []),
                 ('A family session on another day', 'Семейна сесия в друг ден', []), ('Drone footage', 'Кадри с дрон', []), ('Printed photos', 'Разпечатани снимки', [])],
        birthdays=[('A portrait session of the birthday person', 'Портретна сесия на рожденика', [2]), ('A first selection the next day', 'Първа селекция на другия ден', [1, 2]),
                   ('Second photographer', 'Втори фотограф', []), ('A printed album', 'Печатен албум', []), ('Extra hours', 'Допълнителни часове', []),
                   ('Video', 'Видео', []), ('A short film of the party', 'Кратък филм от празника', []), ('Drone footage', 'Кадри с дрон', []),
                   ('Printed photos', 'Разпечатани снимки', []), ('Short clips for Instagram and TikTok', 'Кратки клипове за Instagram и TikTok', [])],
        events=[('Second photographer', 'Втори фотограф', []), ('Photos sent during the event', 'Снимки още по време на събитието', []), ('Photos of sponsors and stands', 'Снимки на спонсори и щандове', [2]),
                ('Drone footage', 'Кадри с дрон', []), ('Video', 'Видео', []), ('A short highlight film', 'Кратък филм с акцентите', []), ('Portraits of the team or speakers', 'Портрети на екипа или лекторите', []),
                ('Video interviews', 'Видео интервюта', []), ('Extra hours', 'Допълнителни часове', []), ('All photos within 24 hours', 'Всички снимки до 24 часа', []),
                ('Short clips for Instagram and LinkedIn', 'Кратки клипове за Instagram и LinkedIn', [])],
        cars=[('A second location', 'Втора локация', [2]), ('Sunset and night shots', 'Кадри по залез и през нощта', [1, 2]), ('Interior photos', 'Снимки на интериора', [1, 2]),
              ('Photos sized for listings and print', 'Снимки за обяви и печат', [1, 2]), ('Rolling shots on the road', 'Кадри в движение', [2]), ('Short video', 'Кратко видео', [2]),
              ('Drone footage', 'Кадри с дрон', []), ('Vertical clips for Reels and TikTok', 'Вертикални клипове за Reels и TikTok', []), ('Photos with the owner', 'Снимки със собственика', []),
              ('Engine bay and wheel details', 'Детайли на двигателя и джантите', []), ('More edited photos', 'Още обработени снимки', [])],
        portraits=[('A second look or location', 'Втора визия или локация', [1, 2]), ('Help with posing and outfits', 'Помощ с позите и тоалетите', [1, 2]), ('A session at your office', 'Сесия във вашия офис', []),
                   ('More edited photos', 'Още обработени снимки', []), ('Short video', 'Кратко видео', []), ('Vertical clips for Reels and TikTok', 'Вертикални клипове за Reels и TikTok', []),
                   ('Printed photos', 'Разпечатани снимки', [2]), ('Drone shots', 'Кадри с дрон', []), ('Photos with your pet', 'Снимки с домашния любимец', []), ('Photos with your car', 'Снимки с твоята кола', [])],
        drone=[('Photos of the outside and the yard', 'Снимки отвън и на двора', [1, 2]), ('Drone photos', 'Снимки с дрон', [2]), ('Drone video', 'Видео с дрон', [2]),
               ('An edited video of the property', 'Монтирано видео на имота', [2]), ('More edited photos', 'Още обработени снимки', []), ('Photos at dusk with the lights on', 'Снимки по здрач със светнати лампи', []),
               ('Photos of the building and the area', 'Снимки на сградата и района', []), ('Vertical clips for social media', 'Вертикални клипове за социалните мрежи', []),
               ('Photos within 24 hours', 'Снимки до 24 часа', []), ('A repeat drone flight every month (building sites)', 'Повторен полет с дрон всеки месец (строежи)', [])])
    CUSTOM = t('Custom package', 'Пакет по поръчка')
    CUSTOM_HINT = t('Tick everything you want, describe it, and we send you an offer made for you.', 'Отбележи всичко, което искаш, опиши го и ти изпращаме оферта точно за теб.')

    def custom_card(extra=''):
        return (f'<label class="pk any"><input type="radio" name="package" value="custom" data-i="custom" data-price="{t("Individual offer", "Индивидуална оферта")}" data-price-en="Individual offer" data-show="{CUSTOM}"{extra}><span><b>{CUSTOM}</b>'
                f'<small>{CUSTOM_HINT}</small></span></label>')

    def extras_html(slug):
        chips = ''.join(f'<label class="chk" data-in="{",".join(map(str, inc))}"><input type="checkbox" name="extras" value="{e}" data-l="Extras"><span>{t(e, b_)}</span></label>' for e, b_, inc in EXTRAS[slug])
        return f"""<div class="f-checks" id="extras"><p><span class="x-add">{t('Add to it', 'Добави към това')}</span><span class="x-all">{t('What should it include', 'Какво да включва')}</span></p><div>{chips}</div></div>
          <label id="customBox" hidden>{t('Describe what you want', 'Опиши какво искаш')}<textarea name="custom" data-l="Custom package request" rows="4" placeholder="{t('What you need, for how long, where, anything that matters to you…', 'Какво ти трябва, за колко време, къде, всичко важно за теб…')}"></textarea></label>"""

    def custom_cta(href):
        return f"""
    <div class="custom-cta" data-rv><div><h3>{t('None of these fits?', 'Нито един не ти пасва?')}</h3><p>{t('Put together a custom package: tick what you want, describe it, and we send you an offer.', 'Направи си пакет по поръчка: отбележи какво искаш, опиши го и ти изпращаме оферта.')}</p></div>
      <a class="btn" href="{href}">{CUSTOM} →</a></div>
    <p class="fine" data-rv>{PRICE_NOTE}</p>"""

    # ------------------------------------------------------------ one page per service
    step3 = t(('Editing and delivery', 'Every photo is edited by hand and delivered in an online gallery you can download and share.'),
              ('Обработка и предаване', 'Всяка снимка се обработва ръчно и се предава в онлайн галерия, която можеш да свалиш и споделиш.'))
    from urllib.parse import quote

    def packs_html(s):
        cards = ''
        for i, (name, items, price, pop) in enumerate(s['packs']):
            ptxt = f'€{price}' if price else t('On request', 'По запитване')
            cards += f'''
      <article class="plan{' pop' if pop else ''}" data-rv>{'<span class="tag">' + t('Most booked', 'Най-търсен') + '</span>' if pop else ''}
        <h3>{t(name)}</h3><div class="price{'' if price else ' ask'}">{'<span class="pre">' + FROM + '</span>' if price else ''}{ptxt}</div>
        <ul>{''.join(f'<li>{t(x)}</li>' for x in items)}</ul>
        <a class="btn{' solid' if pop else ''}" href="book-{s['slug']}.html?package={i}">{OFFER}</a>
      </article>'''
        return f'''
  <section class="sec" id="packages">
    <header class="sec-head"><p class="label" data-rv>{t('Packages', 'Пакети')}</p><h2 class="h2" data-rv>{t('Pick your', 'Избери своя')} <em>{t('package.', 'пакет.')}</em></h2>
      <p class="lead" data-rv>{t('Every package can be adjusted. Tell us what you need and we will price exactly that.', 'Всеки пакет може да се промени. Кажи ни какво ти трябва и ще дадем цена точно за това.')}</p></header>
    <div class="plans">{cards}
    </div>{custom_cta(f"book-{s['slug']}.html?package=custom")}
  </section>'''

    for s in SERVICES:
        if s['slug'] == 'prom':
            continue
        ask = f"book-{s['slug']}.html"
        steps = [t(x) for x in s['steps']] + [step3]
        shots = [dict(title=t(s['name']), thumb=th(p), full=img(p)) for p in s['shots']]
        others = ''.join(f'<a class="btn" href="{link(o)}">{t(o["name"])}</a>' for o in SERVICES if o is not s)
        sec = dict(
            packs=packs_html(s),
            steps=f'''
  <section class="sec">
    <header class="sec-head"><p class="label" data-rv>{t('How it works', 'Как работим')}</p><h2 class="h2" data-rv>{t('Three', 'Три')} <em>{t('steps.', 'стъпки.')}</em></h2></header>
    <ol class="steps">{''.join(f'<li data-rv><h4>{a}</h4><p>{b}</p></li>' for a, b in steps)}</ol>
  </section>''',
            work='' if not shots else f'''
  <section class="sec">
    <header class="sec-head head-row"><div><p class="label" data-rv>{t('Recent work', 'Скорошни кадри')}</p><h2 class="h2" data-rv style="margin-top:18px">{t('See for', 'Виж с')} <em>{t('yourself.', 'очите си.')}</em></h2></div>
      <a class="btn" href="gallery.html#{s['gal']}" data-rv>{t('Full gallery →', 'Цялата галерия →')}</a></header>
    <div class="mini" id="mini"></div>
  </section>''')
        page(s['slug'] + '.html', f"{t(s['name'])} — Ideal Shotz", t(s['card']),
             f'''  <section class="page-hero">
    <img src="{img(s['hero'])}" alt="{t(s['name'])}" style="object-position:{s['pos']}">
    <header class="page-head">
      <p class="label"><a href="services.html">{t('Services', 'Услуги')}</a> / {t(s['name'])}</p>
      <h1 class="h-svc" style="margin-top:18px">{t(s['h'])[0]} <em>{t(s['h'])[1]}</em></h1>
      <p class="lead">{t(s['lead'])}</p>
    </header>
  </section>
{''.join(sec[k] for k in ('packs', 'steps', 'work'))}{faq_html(s)}
{outro(s['slug'], t(s['name']), t("Let's", 'Да'), t('shoot.', 'снимаме.'), t('Tell us the date and what you have in mind. We reply within a day.', 'Кажи ни дата и какво си намислил. Отговаряме до един ден.'), (ask, t('Book a shoot', 'Направи запитване')))}''',
             'services', CORE + f'<script>window.SHOTS = {json.dumps(shots, ensure_ascii=False)};</script><script src="{R}service.js"></script>', book=ask)

    # ------------------------------------------------------------ PROM
    plans = [(k['name'], bool(k.get('most_popular')), k['includes']['en' if en else 'bg']) for k in PROM_PLANS]
    psteps = t([('The day shoot', 'An outdoor location you choose, in daylight. Portraits, friends, the whole class.'), ('The night shoot', 'The same faces after dark, with city lights and a completely different mood.'), ('The prom', 'The arrival, the outfits, the countdown. We are there for the evening itself.')],
               [('Дневната сесия', 'Избрано от вас място на открито, на дневна светлина. Портрети, приятели, целият клас.'), ('Нощната сесия', 'Същите лица по тъмно, с градски светлини и съвсем различно настроение.'), ('Балът', 'Пристигането, тоалетите, броенето. С вас сме през самата вечер.')])
    pl = t('Prom', 'Балове')
    prom_sets = dict(prom=[dict(title=pl, thumb=th(f'Prom/Prom ({n}).webp'), full=img(f'Prom/Prom ({n}).webp')) for n in (1, 2, 3, 4, 5, 6, 7, 8, 14, 10, 11, 12)],
                     albums=[dict(title=t('Prom album', 'Албум'), thumb=th(f'Prom/Albums ({n}).webp'), full=img(f'Prom/Albums ({n}).webp')) for n in range(1, 7)])
    page('prom.html', t('Prom packages — Ideal Shotz', 'Пакети за балове — Ideal Shotz'),
         t('Prom photography packages from Ideal Shotz: three photoshoots, a class album and video. From €' + str(PROM['bronze']) + ' per person.', 'Пакети за бал от Ideal Shotz: три фотосесии, албум за класа и видео. От €' + str(PROM['bronze']) + ' на човек.'),
         f'''  <section class="page-hero">
    <img src="{img('Prom_Hero.webp')}" alt="{t('A graduating class celebrating', 'Абитуриентски клас празнува')}">
    <header class="page-head">
      <p class="label"><a href="services.html">{t('Services', 'Услуги')}</a> / {t('Proms', 'Балове')}</p>
      <h1 class="h-svc" style="margin-top:18px">{t('Your prom,', 'Твоят бал,')} <em>{t('kept.', 'уловен.')}</em></h1>
      <p class="lead">{t('Capture your most special day with professional photos and videos. Three photoshoots, one album, and a class that will look at it for decades.', 'Балът е една вечер, а снимките остават. Три фотосесии, един албум и клас, който ще го разглежда десетилетия.')}</p>
    </header>
  </section>
  <section class="sec" id="packages">
    <header class="sec-head"><p class="label" data-rv>{t('Choose a package', 'Избери пакет')}</p><h2 class="h2" data-rv>{t('Three ways to', 'Три начина да')} <em>{t('remember.', 'запомниш.')}</em></h2></header>
    <div class="plans">{''.join(f"""
      <article class="plan{' pop' if pop else ''}" data-rv>{'<span class="tag">' + t('Most popular', 'Най-популярен') + '</span>' if pop else ''}
        <h3>{n}</h3><div class="price"><span class="pre">{FROM}</span>€{PROM[n.lower()]}<small>{per}</small></div>
        <ul>{''.join(f'<li>{x}</li>' for x in li)}</ul>
        <a class="btn{' solid' if pop else ''}" href="prom-register.html?package={n.lower()}">{OFFER}</a>
      </article>""" for n, pop, li in plans)}
    </div>{custom_cta('prom-register.html?package=custom')}
  </section>
  <section class="sec">
    <header class="sec-head"><p class="label" data-rv>{t('How it works', 'Как работим')}</p><h2 class="h2" data-rv>{t('Three shoots,', 'Три сесии,')} <em>{t('one story.', 'една история.')}</em></h2></header>
    <ol class="steps">{''.join(f'<li data-rv><h4>{a}</h4><p>{b}</p></li>' for a, b in psteps)}</ol>
  </section>
  <section class="sec" id="prom-work">
    <header class="sec-head head-row"><div><p class="label" data-rv>{t('Our work from proms', 'Нашата работа от балове')}</p><h2 class="h2" data-rv style="margin-top:18px">{t('Get', 'Виж как')} <em>{t('inspired.', 'изглежда.')}</em></h2></div>
      <a class="btn" href="gallery.html#prom" data-rv>{t('Full gallery →', 'Цялата галерия →')}</a></header>
    <div class="tabs"><button type="button" class="on" data-set="prom">{t('Prom', 'Балове')}</button><button type="button" data-set="albums">{t('Albums', 'Албуми')}</button></div>
    <div class="mini" id="mini"></div>
  </section>{faq_html(BY['prom'])}
{outro('prom', t('Class of the year', 'Випуск на годината'), t('Book your', 'Запази за'), t('class.', 'класа.'), t("Pick a package and register, or call us and we'll walk you through it.", 'Избери пакет и се запиши или ни се обади и ще ти обясним всичко.'), ('prom-register.html', t('Register for prom', 'Запиши се за бал')))}''',
         'services', CORE + f'<script>window.SETS = {json.dumps(prom_sets, ensure_ascii=False)};</script><script src="{R}service.js"></script>', book='prom-register.html')

    # ------------------------------------------------------------ ABOUT
    values = t([('We show up early', 'We walk the place before anyone arrives, so when it starts we already know where the light is.'),
                ('We stay out of the way', 'The best photos happen when people forget there is a camera. We are close, but never in the middle.'),
                ('We edit by hand', 'No batch filters. Every photo you receive was opened, looked at and finished by one of us.'),
                ('We answer the phone', 'Before, during and after the shoot you talk to a photographer, not to a form.')],
               [('Идваме рано', 'Обикаляме мястото, преди да е дошъл някой, и когато започне, вече знаем къде е светлината.'),
                ('Не се пречкаме', 'Най-хубавите снимки стават, когато хората забравят за апарата. Близо сме, но никога по средата.'),
                ('Обработваме на ръка', 'Без масови филтри. Всяка снимка, която получаваш, е отворена, огледана и довършена от някого от нас.'),
                ('Вдигаме телефона', 'Преди, по време на и след снимките говориш с фотограф, а не с формуляр.')])
    # events we shot: (name, photo or None, gallery category it opens)
    been = [('AI+X Festival Zurich', 'photos/events/AI+X Festival Zurich = AI+X Festival Цюрих/1.webp', 'events'), ('START Summit', 'Events/StartS (2).webp', 'events'), ('START Hack', 'Events/StartH (2).webp', 'events'),
            ('Webit', 'Events/Webit (2).webp', 'events'), ('Gumball 3000', 'Events/Gumball (3).webp', 'shows'), ('Anantara Concorso Roma', 'Events/ACR (1).webp', 'shows'),
            ('BMW Fest', 'Events/BMW (1).webp', 'shows'), ('Born2Ride Fest', 'Events/B2R (1).webp', 'shows'), ('Gonco Fest', 'Events/gonco (1).webp', 'shows'),
            ('Sejong Culture Academy', 'Events/Korea (2).webp', 'events')]
    # places: (English, Bulgarian, country, where it is on the map)
    places = [('Sofia', 'София', 'BG', '42.70°N 23.32°E'), ('Rome', 'Рим', 'IT', '41.90°N 12.50°E'), ('Vienna', 'Виена', 'AT', '48.21°N 16.37°E'),
              ('Budapest', 'Будапеща', 'HU', '47.50°N 19.04°E'), ('Berlin', 'Берлин', 'DE', '52.52°N 13.40°E'), ('Bucharest', 'Букурещ', 'RO', '44.43°N 26.10°E'),
              ('Kyoto', 'Киото', 'JP', '35.01°N 135.77°E'), ('Osaka', 'Осака', 'JP', '34.69°N 135.50°E'), ('Rio de Janeiro', 'Рио де Жанейро', 'BR', '22.91°S 43.17°W'),
              ('Zurich', 'Цюрих', 'CH', '47.37°N 8.54°E'), ('Transfagarasan', 'Трансфагарашан', 'RO', '45.60°N 24.62°E')]
    tilt = [-2.5, 1.5, -1, 2.5, -1.8, 1, -2.2, 2, -0.8, 1.8, -1.5]
    def pass_html(i, x):
        name, photo, cat = x
        pic = f'<img src="{th(photo)}" alt="" loading="lazy">' if photo else f'<em>{t("photos coming soon", "снимките идват скоро")}</em>'
        inner = f'<i class="hole"></i><span class="p-top">{t("Photo", "Фото")}<b>№ {i + 1:02d}</b></span><span class="p-img">{pic}</span><strong>{name}</strong><small>Ideal Shotz</small>'
        return (f'<a class="pass" href="gallery.html#{cat}" style="--r:{tilt[i % len(tilt)]}deg">{inner}</a>' if cat
                else f'<div class="pass" style="--r:{tilt[i % len(tilt)]}deg">{inner}</div>')
    passes = ''.join(pass_html(i, x) for i, x in enumerate(been))
    stamps = ''.join(f'<span class="stamp s{i % 3}" style="--r:{tilt[(i * 3 + 4) % len(tilt)] * 2.2:.1f}deg"><small>{c} · {geo}</small><b>{t(en_, bg_)}</b><small>{t("shot here", "снимано тук")}</small></span>'
                     for i, (en_, bg_, c, geo) in enumerate(places))
    page('about.html', t('About us — Ideal Shotz', 'За нас — Ideal Shotz'),
         t('Ideal Shotz is four photographers from Sofia, shooting together since January 2021.', 'Ideal Shotz сме четирима фотографи от София, които снимат заедно от януари 2021 г.'),
         f'''  <section class="page-hero">
    <img src="{img('Night/Night (7).webp')}" alt="{t('Sofia at night from above', 'София през нощта отгоре')}" style="object-position:50% 50%">
    <header class="page-head">
      <p class="label">{t('About us', 'За нас')}</p>
      <h1 class="h-svc" style="margin-top:18px">{t('Four friends,', 'Четирима приятели,')} <em>{t('one eye.', 'един поглед.')}</em></h1>
      <p class="lead">{t('Four friends from Sofia who never stopped shooting. Proms, weddings, events, cars, portraits and homes, across Bulgaria and wherever the work takes us.', 'Четирима приятели от София, които така и не спряха да снимат. Балове, сватби, събития, автомобили, портрети и имоти, из цяла България и навсякъде, където ни отведе работата.')}</p>
    </header>
  </section>

  <section class="sec split">
    <div><p class="label" data-rv>{t('Our story', 'Нашата история')}</p><h2 class="h2 sm" data-rv style="margin-top:18px">{t('Since', 'От')} <em>2021.</em></h2></div>
    <div class="story">{''.join(f'<p class="lead" data-rv>{p}</p>' for p in about)}</div>
  </section>

  <section class="sec">
    <ul class="facts" style="margin-top:0">
      <li data-rv><b>2021</b><span>{t('Shooting together since January', 'Снимаме заедно от януари')}</span></li>
      <li data-rv><b>4</b><span>{t('Photographers on the team', 'Фотографи в екипа')}</span></li>
      <li data-rv><b>{len(SERVICES)}</b><span>{t('Kinds of shoots you can book', 'Вида снимки, които правим')}</span></li>
      <li data-rv><b>{len(places)}+</b><span>{t('Cities and places we have shot in', 'Града и места, където сме снимали')}</span></li>
    </ul>
  </section>

  <section class="sec">
    <header class="sec-head"><p class="label" data-rv>{t('The team', 'Екипът')}</p><h2 class="h2 sm" data-rv>{t('Behind the', 'Зад')} <em>{t('camera.', 'апарата.')}</em></h2></header>
    {team_full}
  </section>

  <section class="sec">
    <header class="sec-head"><p class="label" data-rv>{t('How we work', 'Как работим')}</p><h2 class="h2 sm" data-rv>{t('Four', 'Четири')} <em>{t('habits.', 'навика.')}</em></h2></header>
    <ul class="types two">{''.join(f'<li data-rv><h4>{a}</h4><p>{b}</p></li>' for a, b in values)}</ul>
  </section>

  <section class="sec">
    <header class="sec-head"><p class="label" data-rv>{t('Where we have been', 'Къде сме били')}</p><h2 class="h2 sm" data-rv>{t('Events and', 'Събития и')} <em>{t('places.', 'места.')}</em></h2>
      <p class="lead" data-rv>{t('Some of the events we have photographed and the places our cameras have travelled to.', 'Част от събитията, които сме снимали, и местата, до които са стигнали апаратите ни.')}</p></header>
    <p class="label been-l" data-rv>{t('Events we were let into', 'Събития, на които ни пуснаха')}</p>
    <div class="passes" data-rv>{passes}</div>
    <p class="label been-l" data-rv>{t('Stamps in the passport', 'Печати в паспорта')}</p>
    <div class="stamps" data-rv>{stamps}</div>
  </section>
{outro('about', t('Work with us', 'Работи с нас'), t('Say', 'Да се'), t('hello.', 'запознаем.'), t('Tell us about your day and we will tell you how we would shoot it.', 'Разкажи ни за своя ден и ще ти кажем как бихме го заснели.'))}''',
         'about', INTRO)

    # ------------------------------------------------------------ FORMS
    form_cfg = dict(send=t('Send message', 'Изпрати съобщение'), sending=t('Sending…', 'Изпращане…'),
                    ok=t('Message sent. We will get back to you within a day.', 'Съобщението е изпратено. Ще ти отговорим до един ден.'),
                    fail=t('The message could not be sent. Please call us or write to ' + EMAIL + '.', 'Съобщението не можа да се изпрати. Моля, обади ни се или пиши на ' + EMAIL + '.'),
                    names={s['slug']: s['name'][0] for s in SERVICES}, prices=PROM,
                    total=t('Total for {n} students', 'Общо за {n} ученици'))
    opt = f' <span class="opt">{t("optional", "по желание")}</span>'
    about_you = f"""<div class="f-row"><label>{t('First name', 'Име')}<input name="firstName" autocomplete="given-name" placeholder="{t('E.g. Maria', 'Напр. Мария')}" required></label>
          <label>{t('Last name', 'Фамилия')}<input name="lastName" autocomplete="family-name" placeholder="{t('E.g. Ivanova', 'Напр. Иванова')}" required></label></div>
        <div class="f-row"><label>{t('Email', 'Имейл')}<input type="email" name="email" autocomplete="email" placeholder="name@example.com" required></label>
          <label>{t('Phone number', 'Телефон')}<input type="tel" name="phone" autocomplete="tel" placeholder="+359 88 123 4567" required></label></div>"""
    reach_sm = f"""<div class="reach sm"><div><h4>{t('Rather talk?', 'Предпочиташ да се чуем?')}</h4><a href="tel:{PHONE1[1]}">{PHONE1[0]}</a><a href="mailto:{EMAIL}">{EMAIL}</a></div></div>"""

    def ticket(title, rows, note):
        return f"""<aside class="bk-side"><div class="tk" data-rv>
        <p class="tk-top"><span>Ideal Shotz</span><span>{t('Your booking', 'Твоето запитване')}</span></p>
        <h3>{title}</h3>
        <dl>{''.join(f'<div><dt>{a}</dt><dd id="{i}">—</dd></div>' for a, i in rows)}</dl>
        <p class="tk-note">{note}</p>
      </div>{reach_sm}</aside>"""

    # ------------------------------------------------------------ BOOKING: one form per service
    # The questions each service asks. One inner list = one row of the form.
    # A field is (kind, name, (English, Bulgarian), extra). kind: date / text / number / select / checks.
    # "!" after the name makes it required. extra = the example text for text fields, the list of choices for select / checks.
    D = ('date', 'date', ('Preferred date', 'Предпочитана дата'))
    GUESTS = ('number', 'guests', ('Guests', 'Гости'), ('About how many', 'Приблизително колко'))
    UNSURE = ('Not sure yet', 'Още не знам')   # a choice inside some questions
    BOOK = dict(
        weddings=dict(h=(('Book your', 'wedding.'), ('Запази', 'сватбата.')), step=('The day', 'Денят'), rows=[
            [('date', 'date!', ('Wedding date', 'Дата на сватбата')), ('text', 'place', ('City or venue', 'Град или място'), ('E.g. Sofia, the restaurant name', 'Напр. София, името на ресторанта'))],
            [('select', 'coverage', ('How much of the day', 'Каква част от деня'), [('Ceremony only', 'Само церемонията'), ('Half day', 'Половин ден'), ('Full day', 'Целият ден'), UNSURE]), GUESTS]]),
        baptism=dict(h=(('Book the', 'baptism.'), ('Запази', 'кръщенето.')), step=('The day', 'Денят'), rows=[
            [('date', 'date!', ('Date of the baptism', 'Дата на кръщенето')), ('text', 'place', ('Church or city', 'Църква или град'), ('E.g. St. Sedmochislenitsi, Sofia', 'Напр. „Св. Седмочисленици“, София'))],
            [('select', 'coverage', ('What should we cover', 'Какво да заснемем'), [('Only the ritual', 'Само ритуала'), ('The ritual and the restaurant', 'Ритуала и ресторанта'), UNSURE]), GUESTS]]),
        birthdays=dict(h=(('Book your', 'party.'), ('Запази', 'празника.')), step=('The party', 'Празникът'), rows=[
            [('date', 'date!', ('Date of the party', 'Дата на празника')), ('select', 'occasion', ('Occasion', 'Повод'), [('Birthday', 'Рожден ден'), ("Children's party", 'Детски рожден ден'), ('Anniversary', 'Годишнина'), ('Private party', 'Частно парти'), ('Something else', 'Нещо друго')])],
            [('text', 'place', ('Place', 'Място'), ('E.g. a restaurant in Sofia, at home', 'Напр. ресторант в София, у дома')), ('select', 'hours', ('For how long', 'За колко време'), [('1 hour', '1 час'), ('2 hours', '2 часа'), ('3–4 hours', '3–4 часа'), ('The whole evening', 'Цялата вечер'), UNSURE])],
            [GUESTS]]),
        events=dict(h=(('Book your', 'event.'), ('Запази', 'събитието.')), step=('The event', 'Събитието'), rows=[
            [('date', 'date!', ('Event date', 'Дата на събитието')), ('text', 'company!', ('Company or organiser', 'Фирма или организатор'), ('E.g. the company name', 'Напр. името на фирмата'))],
            [('select', 'type', ('Type of event', 'Вид събитие'), [('Conference', 'Конференция'), ('Company party', 'Фирмено парти'), ('Product launch', 'Представяне на продукт'), ('Concert or festival', 'Концерт или фестивал'), ('Team portraits', 'Портрети на екипа'), ('Something else', 'Нещо друго')]),
             ('select', 'hours', ('For how long', 'За колко време'), [('Up to 2 hours', 'До 2 часа'), ('Half a day', 'Половин ден'), ('A full day', 'Цял ден'), ('Several days', 'Няколко дни')])],
            [('text', 'place', ('Place', 'Място'), ('E.g. Sofia Tech Park', 'Напр. София Тех Парк'))]]),
        cars=dict(h=(('Book a', 'car shoot.'), ('Запази', 'автосесия.')), step=('The car', 'Колата'), rows=[
            [('text', 'car!', ('Car (make and model)', 'Кола (марка и модел)'), ('E.g. BMW M4 Competition', 'Напр. BMW M4 Competition')), ('select', 'purpose', ('What is it for', 'За какво е'), [('My own car', 'Моята кола'), ('A car for sale', 'Кола за продажба'), ('A dealership or business', 'Автокъща или бизнес'), ('A car show or meet', 'Събор или среща')])],
            [D, ('text', 'place', ('Place', 'Място'), ('E.g. Sofia, or you suggest', 'Напр. София, или предложете вие'))]]),
        portraits=dict(h=(('Book a', 'session.'), ('Запази', 'сесия.')), step=('The session', 'Сесията'), rows=[
            [('select', 'type!', ('Type of session', 'Вид сесия'), [('Personal', 'Лична'), ('Couple', 'За двойка'), ('Family', 'Семейна'), ('Business or LinkedIn', 'Бизнес или LinkedIn'), ('Something else', 'Нещо друго')]), ('number', 'people', ('How many people', 'Колко души'), ('E.g. 2', 'Напр. 2'))],
            [D, ('select', 'where', ('Where', 'Къде'), [('Outdoors', 'На открито'), ('At home or at the office', 'У дома или в офиса'), ('You suggest a place', 'Предложете вие място')])]]),
        drone=dict(h=(('Book a', 'shoot.'), ('Запази', 'заснемане.')), step=('The property', 'Имотът'), rows=[
            [('select', 'subject!', ('What should we shoot', 'Какво да заснемем'), [('An apartment for sale', 'Апартамент за продажба'), ('A house for sale', 'Къща за продажба'), ('A property for rent or Airbnb', 'Имот за наем или Airbnb'), ('A hotel or venue', 'Хотел или заведение'), ('An office or shop', 'Офис или магазин'), ('Land or construction', 'Терен или строеж'), ('Something else', 'Нещо друго')]),
             ('select', 'size', ('How big is it', 'Колко е голям'), [('Up to 60 m²', 'До 60 м²'), ('60–120 m²', '60–120 м²'), ('120–250 m²', '120–250 м²'), ('Over 250 m²', 'Над 250 м²')])],
            [('text', 'place!', ('Address or area', 'Адрес или район'), ('E.g. Boyana, Sofia', 'Напр. Бояна, София')), D]]))

    def field(f):
        kind, name, lab = f[0], f[1], f[2]
        extra = f[3] if len(f) > 3 else None
        req = True; name = name.rstrip('!')   # every question is required
        cap = t(*lab) + ('' if req or kind == 'checks' else opt)
        a = f'name="{name}" data-l="{lab[0]}"' + (' required' if req else '')
        if kind == 'select':
            return f'<label>{cap}<select {a}><option value="">{t("Choose", "Избери")}</option>' + ''.join(f'<option value="{o[0]}">{t(*o)}</option>' for o in extra) + '</select></label>'
        if kind == 'checks':
            return f'<div class="f-checks"><p>{cap}</p><div>' + ''.join(f'<label class="chk"><input type="checkbox" name="{name}" value="{o[0]}" data-l="{lab[0]}"><span>{t(*o)}</span></label>' for o in extra) + '</div></div>'
        ph = f' placeholder="{t(*extra)}"' if extra else ''
        typ = dict(date='type="date" ', number='type="number" inputmode="numeric" min="1" ', text='')[kind]
        return f'<label>{cap}<input {typ}{a}{ph}></label>'

    for s in SERVICES:
        if s['slug'] not in BOOK:
            continue
        B = BOOK[s['slug']]
        hh = t(*B['h'])
        pk = ''
        for i, (name, items, price, pop) in enumerate(s['packs']):
            ptxt = f'€{price}' if price else t('On request', 'По запитване')
            pk += (f'<label class="pk"><input type="radio" name="package" value="{name[0]}" data-i="{i}" data-price="{(t('from', 'от') + ' ' + ptxt) if price else ptxt}" data-price-en="{('from €' + str(price)) if price else 'On request'}" data-show="{t(name)}"{" checked" if pop else ""}><span>'
                   + (f'<small class="pk-tag">{t("Most booked", "Най-търсен")}</small>' if pop else '')
                   + f'<b>{t(name)}</b><i>{"<small>" + t("from", "от") + "</small> " if price else ""}{ptxt}</i><ul>{"".join(f"<li>{t(x)}</li>" for x in items)}</ul></span></label>')
        pk += custom_card()
        rows = ''.join(('<div class="f-row">' + ''.join(field(f) for f in r) + '</div>') if len(r) > 1 else field(r[0]) for r in B['rows'])
        has_date = any(f[1].rstrip('!') == 'date' for r in B['rows'] for f in r)
        book_cfg = dict(form_cfg, send=t('Get an offer', 'Изпрати запитването'), ok=t('Request sent. We will get back to you within a day to confirm.', 'Запитването е изпратено. До един ден ще се свържем с теб.'))
        page(f"book-{s['slug']}.html", f"{t('Book', 'Запитване')}: {t(s['name'])} | Ideal Shotz",
             t(f"Book {s['name'][0].lower()} photography with Ideal Shotz. Pick a package, tell us the details and we reply within a day.", f"Запитване за фотография с Ideal Shotz: {s['name'][1].lower()}. Избери пакет, кажи ни подробностите и отговаряме до един ден."),
             f"""  <section class="page-hero bk-hero">
    <img src="{img(s['hero'])}" alt="{t(s['name'])}" style="object-position:{s['pos']}">
    <header class="page-head">
      <p class="label"><a href="{link(s)}">{t(s['name'])}</a> / {t('Booking', 'Запитване')}</p>
      <h1 class="h-svc" style="margin-top:18px">{hh[0]} <em>{hh[1]}</em></h1>
      <p class="lead">{t('Three short steps. Nothing is paid now: we check the date and come back to you within a day with a confirmation and a final price.', 'Три кратки стъпки. Сега не се плаща нищо: проверяваме датата и до един ден ти връщаме потвърждение и крайна цена.')}</p>
    </header>
  </section>
  <section class="sec bk">
    <div>
      <form class="form" id="form" data-kind="book" data-service="{s['slug']}" novalidate>
        <div class="bk-step" role="group"><h3 class="bk-h"><span>01</span>{t('Pick a package', 'Избери пакет')}</h3>
          <div class="pks">{pk}</div>
          {extras_html(s['slug'])}
          <p class="f-hint">{PRICE_NOTE} <a href="{link(s)}#packages">{t('Compare the packages', 'Сравни пакетите')}</a></p>
        </div>
        <div class="bk-step" role="group"><h3 class="bk-h"><span>02</span>{t(*B['step'])}</h3>
          {rows}
        </div>
        <div class="bk-step" role="group"><h3 class="bk-h"><span>03</span>{t('About you', 'За теб')}</h3>
          {about_you}
          <label>{t('Anything else we should know', 'Нещо друго, което трябва да знаем')}{opt}<textarea name="message" rows="4" placeholder="{t('Ideas, timing, questions…', 'Идеи, часове, въпроси…')}"></textarea></label>
        </div>
        <p class="f-err" id="ferr" hidden>{t('Please fill in every field. Only the last box is optional.', 'Моля, попълни всички полета. Само последното е по желание.')}</p>
        <button class="btn solid" type="submit">{book_cfg['send']}</button>
      </form>
      <p class="f-msg" id="fmsg" hidden></p>
    </div>
    {ticket(t(s['name']), [(t('Package', 'Пакет'), 'sumPack'), (t('Price', 'Цена'), 'sumPrice')] + ([(t('Date', 'Дата'), 'sumDate')] if has_date else []), t('Starting price. Sending this is free and not binding: within a day we confirm the date and send the final price, with travel and extras included.', 'Начална цена. Изпращането е безплатно и не те обвързва с нищо: до един ден потвърждаваме датата и изпращаме крайната цена с включени транспорт и екстри.'))}
  </section>""",
             'services', EMAILJS + CORE + f'<script>window.FORM = {json.dumps(book_cfg, ensure_ascii=False)};</script><script src="{R}mail.js"></script><script src="{R}forms.js"></script>',
             book='#form')

    # ------------------------------------------------------------ CONTACT
    def pick_card(s):
        href = 'prom-register.html' if s['slug'] == 'prom' else f"book-{s['slug']}.html"
        return f'<a href="{href}" data-rv><img src="{th(s["hero"])}" alt="" loading="lazy"><b>{t(s["name"])}</b><i aria-hidden="true">→</i></a>'
    page('contact.html', t('Contact — Ideal Shotz', 'Контакти — Ideal Shotz'),
         t('Book a shoot with Ideal Shotz. Call, write or send the form and we reply within a day.', 'Направи запитване към Ideal Shotz. Обади се, пиши или изпрати формата и ще отговорим до един ден.'),
         f"""  <section class="page-hero bk-hero">
    <img src="{img('DJI_0349.webp')}" alt="" style="object-position:50% 50%">
    <header class="page-head">
      <p class="label">{t('Contact', 'Контакти')}</p>
      <h1 class="h-svc" style="margin-top:18px">{t("Let's", 'Да')} <em>{t('talk.', 'поговорим.')}</em></h1>
      <p class="lead">{t('Booking a shoot? Pick the service and you get a short form made for it. For anything else, write to us below.', 'Искаш да запазиш дата? Избери услугата и попълни кратката форма за нея. За всичко друго ни пиши по-долу.')}</p>
    </header>
  </section>
  <section class="sec">
    <header class="sec-head"><p class="label" data-rv>{t('Book a shoot', 'Направи запитване')}</p><h2 class="h2 sm" data-rv>{t('What are we', 'Какво ще')} <em>{t('shooting?', 'снимаме?')}</em></h2></header>
    <div class="bk-pick">{''.join(pick_card(s) for s in SERVICES)}</div>
  </section>
  <section class="sec split form-sec" id="write">
    <div>
      <header class="sec-head"><p class="label" data-rv>{t('Something else', 'Нещо друго')}</p><h2 class="h2 sm" data-rv>{t('Write to', 'Пиши')} <em>{t('us.', 'ни.')}</em></h2></header>
      <div class="reach">
        <div data-rv><h4>{t('Call us', 'Обади се')}</h4><a href="tel:{PHONE1[1]}">{PHONE1[0]}</a></div>
        <div data-rv><h4>{t('Write to us', 'Пиши ни')}</h4><a href="mailto:{EMAIL}">{EMAIL}</a></div>
        <div data-rv><h4>{t('Follow', 'Последвай ни')}</h4><a href="https://www.instagram.com/ideal_shotz/" target="_blank" rel="noopener noreferrer">Instagram</a><a href="https://www.tiktok.com/@ideal_shotz" target="_blank" rel="noopener noreferrer">TikTok</a><a href="https://www.facebook.com/people/Ideal-Shotz/100067024976977/" target="_blank" rel="noopener noreferrer">Facebook</a></div>
        <div data-rv><h4>{t('Where', 'Къде')}</h4><span>{t('Sofia, Bulgaria. We travel anywhere.', 'София, България. Пътуваме навсякъде.')}</span></div>
      </div>
    </div>
    <div>
      <form class="form" id="form" data-kind="contact" novalidate>
        <div class="f-row"><label>{t('First name', 'Име')}<input name="firstName" autocomplete="given-name" placeholder="{t('E.g. Maria', 'Напр. Мария')}" required></label>
          <label>{t('Last name', 'Фамилия')}<input name="lastName" autocomplete="family-name" placeholder="{t('E.g. Ivanova', 'Напр. Иванова')}" required></label></div>
        <div class="f-row"><label>{t('Email', 'Имейл')}<input type="email" name="email" autocomplete="email" placeholder="name@example.com" required></label>
          <label>{t('Phone number', 'Телефон')}<input type="tel" name="phone" autocomplete="tel" placeholder="+359 88 123 4567" required></label></div>
        <label>{t('Message', 'Съобщение')}<textarea name="message" rows="6" placeholder="{t('A question, an idea, a collaboration…', 'Въпрос, идея, съвместна работа…')}" required></textarea></label>
        <p class="f-err" id="ferr" hidden>{t('Please fill in your name, a valid email, a phone number and a message.', 'Моля, попълни име, валиден имейл, телефон и съобщение.')}</p>
        <button class="btn solid" type="submit">{form_cfg['send']}</button>
      </form>
      <p class="f-msg" id="fmsg" hidden></p>
    </div>
  </section>""",
         'contact', EMAILJS + CORE + f'<script>window.FORM = {json.dumps(form_cfg, ensure_ascii=False)};</script><script src="{R}mail.js"></script><script src="{R}forms.js"></script>')

    # ------------------------------------------------------------ PROM REGISTRATION
    reg_cfg = dict(form_cfg, send=t('Send registration', 'Изпрати записването'),
                   ok=t('Thank you for registering! We will call you within a day to plan your shoots.', 'Благодарим за записването! Ще ти се обадим до един ден, за да планираме сесиите.'),
                   fail=t('The registration could not be sent. Please call us or write to ' + EMAIL + '.', 'Записването не можа да се изпрати. Моля, обади ни се или пиши на ' + EMAIL + '.'))
    pk = ''
    for k, v in PROM.items():
        plan = next((p for p in PROM_PLANS if p['name'].lower() == k), None)
        pop = bool(plan and plan.get('most_popular'))
        items = plan['includes']['en' if en else 'bg'] if plan else []
        pk += (f'<label class="pk"><input type="radio" name="package" value="{k}" data-i="{list(PROM).index(k)}" data-show="{k.capitalize()}" required{" checked" if pop else ""}><span>'
               + (f'<small class="pk-tag">{t("Most popular", "Най-избиран")}</small>' if pop else '')
               + f'<b>{k.capitalize()}</b><i><small>{t("from", "от")}</small> €{v} <small>{per}</small></i><ul>{"".join(f"<li>{x}</li>" for x in items)}</ul></span></label>')
    pk += custom_card(' required')
    page('prom-register.html', t('Prom registration | Ideal Shotz', 'Записване за бал | Ideal Shotz'),
         t('Register your class for prom photography with Ideal Shotz: pick a package, enter the number of students and see the total before you send.', 'Запиши класа си за фотография за бал с Ideal Shotz: избери пакет, въведи броя ученици и виж общата сума, преди да изпратиш.'),
         f"""  <section class="page-hero bk-hero">
    <img src="{img('Prom_Hero.webp')}" alt="{t('A graduating class celebrating', 'Абитуриентски клас празнува')}">
    <header class="page-head">
      <p class="label"><a href="prom.html">{t('Proms', 'Балове')}</a> / {t('Registration', 'Записване')}</p>
      <h1 class="h-svc" style="margin-top:18px">{t('Register your', 'Запиши своя')} <em>{t('class.', 'клас.')}</em></h1>
      <p class="lead">{t('Two minutes now, and your class has a place in our calendar. We call you back to plan the three shoots.', 'Две минути сега и класът ти има място в календара ни. Обаждаме се, за да планираме трите сесии.')}</p>
    </header>
  </section>
  <section class="sec bk">
    <div>
      <form class="form" id="form" data-kind="prom" novalidate>
        <div class="bk-step" role="group"><h3 class="bk-h"><span>01</span>{t('Pick a package', 'Избери пакет')}</h3>
          <div class="pks">{pk}</div>
          {extras_html('prom')}
          <p class="f-hint">{t('Prices are per person.', 'Цените са на човек.')} {PRICE_NOTE} <a href="prom.html#packages">{t('Compare the packages', 'Сравни пакетите')}</a></p>
        </div>
        <div class="bk-step" role="group"><h3 class="bk-h"><span>02</span>{t('The class', 'Класът')}</h3>
          <label>{t('School name', 'Училище')}<input name="schoolName" placeholder="{t("E.g. High School 'Hristo Botev'", 'Напр. СУ „Христо Ботев“')}" required></label>
          <div class="f-row"><label>{t('Graduation year', 'Година на завършване')}<select name="graduationYear" required><option value="">{t('Select year', 'Избери година')}</option>{''.join(f'<option>{y}</option>' for y in range(2027, 2032))}</select></label>
            <label>{t('Graduating students', 'Брой абитуриенти')}<input type="number" name="studentCount" id="count" inputmode="numeric" min="1" placeholder="{t('E.g. 25', 'Напр. 25')}" required></label></div>
        </div>
        <div class="bk-step" role="group"><h3 class="bk-h"><span>03</span>{t('About you', 'За теб')}</h3>
          {about_you}
          <label>{t('Notes or special requests', 'Бележки или специални желания')}{opt}<textarea name="additionalInfo" rows="4" placeholder="{t('Anything we should know about your class or the day', 'Всичко, което трябва да знаем за класа или деня')}"></textarea></label>
        </div>
        <p class="f-err" id="ferr" hidden>{t('Please fill in every field and choose a package.', 'Моля, попълни всички полета и избери пакет.')}</p>
        <button class="btn solid" type="submit">{reg_cfg['send']}</button>
      </form>
      <p class="f-msg" id="fmsg" hidden></p>
    </div>
    {ticket(t('Proms', 'Балове'), [(t('Package', 'Пакет'), 'sumPack'), (t('Students', 'Абитуриенти'), 'sumN'), (t('Total', 'Общо'), 'sumTotal')], t('Starting prices. Sending this is free and not binding: we call you within a day to plan the shoots and confirm the final price.', 'Начални цени. Изпращането е безплатно и не те обвързва с нищо: до един ден ти се обаждаме, за да планираме сесиите и да потвърдим крайната цена.'))}
  </section>""",
         'services', EMAILJS + CORE + f'<script>window.FORM = {json.dumps(reg_cfg, ensure_ascii=False)};</script><script src="{R}mail.js"></script><script src="{R}forms.js"></script>', book='#form')

    # ------------------------------------------------------------ GALLERY
    page('gallery.html', t('Gallery — Ideal Shotz', 'Галерия — Ideal Shotz'),
         t('The full Ideal Shotz gallery, sorted by category and album.', 'Цялата галерия на Ideal Shotz, подредена по категории и албуми.'),
         f'''  <header class="page-head">
    <p class="label">{t('Gallery', 'Галерия')}</p>
    <h1 style="margin-top:18px">{t('The', 'Нашата')} <em>{t('work.', 'работа.')}</em></h1>
    <p class="lead">{t('Pick a category, then an album. Tap any photo to see it full screen.', 'Избери категория, после албум. Натисни снимка, за да я видиш на цял екран.')}</p>
  </header>
  <div class="filters" id="filters" role="tablist"></div>
  <div class="cats" id="cats"></div>
  <div class="albums" id="albums"></div>''',
         'gallery', f'<script src="{S}gallery-data.js"></script><script src="{S}image-sizes.js"></script><script src="{R}gallery-extra.js?v={VER}"></script>' + CORE + f'<script src="{R}gallery.js?v={VER}"></script>')


# pages from the earlier structure that no longer exist
for stale in ('aerial.html', 'travel.html', 'nature.html', 'night.html'):
    for d in (DEST, os.path.join(DEST, 'bg')):
        p = os.path.join(d, stale)
        if os.path.exists(p):
            os.remove(p)
for lang in ('en', 'bg'):
    build(lang)

# the "page not found" page. One file for the whole site: the host shows it for any wrong address,
# so on the real domain its links start from the top of the site. It picks the language from the address.
_P, _PH = ('/', '/') if LIVE else ('', '../')
with open(os.path.join(DEST, '404.html'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#070606">
<meta name="robots" content="noindex">
<title>Page not found | Ideal Shotz</title>
<link rel="icon" href="{_P}assets/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="96x96" href="{_P}assets/favicon.png"><link rel="apple-touch-icon" href="{_P}assets/apple-touch-icon.png">
{FONTS}
<style>
*{{box-sizing:border-box;margin:0}}
html,body{{height:100%}}
body{{background:#070606;color:#f4f1ea;font:400 17px/1.6 Manrope,system-ui,sans-serif;display:flex;flex-direction:column;min-height:100svh;overflow-x:hidden}}
.bg{{position:fixed;inset:0;background:url("{_PH}images/Night/Night%20(7).webp") center/cover;filter:blur(14px) brightness(.28) saturate(.8);transform:scale(1.1);z-index:-1}}
a{{color:inherit;text-decoration:none}}
.top{{display:flex;align-items:center;justify-content:space-between;padding:26px clamp(20px,5vw,60px)}}
.logo{{display:flex;align-items:center;gap:12px;font:800 15px/1 Unbounded,sans-serif;text-transform:uppercase;letter-spacing:-.01em}}
.logo img{{height:38px;width:auto;flex:none}}
.lang{{font:700 12px/1 Manrope,sans-serif;letter-spacing:.16em;color:rgba(244,241,234,.55)}}
.lang a.on,.lang a:hover{{color:#f4f1ea}}
main{{flex:1;display:flex;align-items:center;padding:20px clamp(20px,5vw,60px) 60px}}
.frame{{position:relative;width:min(980px,100%);margin:0 auto;padding:clamp(34px,7vw,84px) clamp(22px,6vw,76px)}}
.frame s{{position:absolute;width:26px;height:26px;border:0 solid #ffb81c}}
.frame s:nth-of-type(1){{left:0;top:0;border-left-width:2px;border-top-width:2px}}
.frame s:nth-of-type(2){{right:0;top:0;border-right-width:2px;border-top-width:2px}}
.frame s:nth-of-type(3){{left:0;bottom:0;border-left-width:2px;border-bottom-width:2px}}
.frame s:nth-of-type(4){{right:0;bottom:0;border-right-width:2px;border-bottom-width:2px}}
.label{{font:700 clamp(1.5rem,3vw,2rem)/1 Caveat,cursive;color:#ffb81c}}
h1{{margin:14px 0 20px;font:800 clamp(2.1rem,7.4vw,5.4rem)/.98 Unbounded,sans-serif;text-transform:uppercase;letter-spacing:-.045em}}
h1 em{{font-style:normal;color:#ffb81c}}
p.lead{{max-width:34em;color:rgba(244,241,234,.78)}}
.go{{display:flex;flex-wrap:wrap;gap:12px;margin-top:34px}}
.go a{{padding:16px 24px;border:1px solid rgba(244,241,234,.28);font:700 12px/1 Manrope,sans-serif;letter-spacing:.16em;text-transform:uppercase;transition:background .25s,color .25s,border-color .25s}}
.go a:first-child{{background:#ffb81c;border-color:#ffb81c;color:#070606}}
.go a:hover{{background:#f4f1ea;border-color:#f4f1ea;color:#070606}}
.meta{{margin-top:30px;font:700 11px/1 Manrope,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:rgba(244,241,234,.4)}}
[data-l]{{display:none}} html[lang=en] [data-l=en],html[lang=bg] [data-l=bg]{{display:revert}}
html[lang=en] .go[data-l=en],html[lang=bg] .go[data-l=bg],html[lang=en] .logo[data-l=en],html[lang=bg] .logo[data-l=bg]{{display:flex}}
</style>
<script>if (location.pathname.indexOf('/bg/') > -1) document.documentElement.lang = 'bg';</script>
</head>
<body>
<div class="bg"></div>
<div class="top">
  <a class="logo" href="{_P}index.html" data-l="en"><img src="{_P}assets/mark.png" alt=""><span>Ideal Shotz</span></a>
  <a class="logo" href="{_P}bg/index.html" data-l="bg"><img src="{_P}assets/mark.png" alt=""><span>Ideal Shotz</span></a>
  <p class="lang"><a id="len" href="#">EN</a> / <a id="lbg" href="#">BG</a></p>
</div>
<main>
  <div class="frame"><s></s><s></s><s></s><s></s>
    <div data-l="en">
      <p class="label">Error 404</p>
      <h1>This shot is <em>out of frame.</em></h1>
      <p class="lead">The page you are looking for was moved, renamed or never existed. Everything we shoot is still one click away.</p>
    </div>
    <div class="go" data-l="en"><a href="{_P}index.html">Home</a><a href="{_P}services.html">Services and prices</a><a href="{_P}gallery.html">Gallery</a><a href="{_P}contact.html">Contact</a></div>
    <div data-l="bg">
      <p class="label">Грешка 404</p>
      <h1>Този кадър е <em>извън рамката.</em></h1>
      <p class="lead">Страницата, която търсиш, е преместена, преименувана или никога не е съществувала. Всичко, което снимаме, е на един клик.</p>
    </div>
    <div class="go" data-l="bg"><a href="{_P}bg/index.html">Начало</a><a href="{_P}bg/services.html">Услуги и цени</a><a href="{_P}bg/gallery.html">Галерия</a><a href="{_P}bg/contact.html">Контакти</a></div>
    <p class="meta">ISO 404 &nbsp;·&nbsp; f/0 &nbsp;·&nbsp; 1/∞</p>
  </div>
</main>
<script>
(function () {{
  var h = document.documentElement, en = document.getElementById('len'), bg = document.getElementById('lbg');
  function set(l) {{ h.lang = l; en.className = l === 'en' ? 'on' : ''; bg.className = l === 'bg' ? 'on' : ''; document.title = (l === 'bg' ? 'Страницата не е намерена' : 'Page not found') + ' | Ideal Shotz'; }}
  en.onclick = function (e) {{ e.preventDefault(); set('en'); }}; bg.onclick = function (e) {{ e.preventDefault(); set('bg'); }};
  set(h.lang === 'bg' ? 'bg' : 'en');
}})();
</script>
</body>
</html>
""")

urls = sorted(SITEMAP, key=lambda f: (f != 'index.html', f))
u = lambda pre, f: SITE + pre + ('' if f == 'index.html' else f)
import datetime
today = datetime.date.today().isoformat()
with open(os.path.join(DEST, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')
    for name in urls:
        for pre in ('', 'bg/'):
            f.write(f'  <url><loc>{u(pre, name)}</loc><lastmod>{today}</lastmod>'
                    f'<xhtml:link rel="alternate" hreflang="en" href="{u("", name)}"/><xhtml:link rel="alternate" hreflang="bg" href="{u("bg/", name)}"/></url>\n')
    f.write('</urlset>\n')
with open(os.path.join(DEST, 'robots.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('# Search engines and AI assistants are welcome to read this site.\nUser-agent: *\nAllow: /\n\n'
            + ''.join(f'User-agent: {a}\nAllow: /\n\n' for a in ('GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Google-Extended', 'Bingbot'))
            + f'Sitemap: {SITE}sitemap.xml\n')
# a plain summary of the business for AI assistants
with open(os.path.join(DEST, 'llms.txt'), 'w', encoding='utf-8', newline='\n') as f:
    L = ['# Ideal Shotz', '', '> Ideal Shotz is a team of four photographers based in Sofia, Bulgaria, working since 2021. They photograph proms, weddings, baptisms, birthdays and parties, corporate events, cars, portraits and property, in Sofia, across Bulgaria and abroad. The site is in English, with a Bulgarian version under /bg/.', '',
         f'- Phone: {PHONE1[0]}', f'- Email: {EMAIL}', '- Based in: Sofia, Bulgaria. Travels anywhere; travel outside Sofia is charged on top.', '- Languages: Bulgarian, English',
         '- Prices are starting prices in euro. Travel outside Sofia, extra hours and extras are added on top. The client gets the final price before confirming.',
         '- Every service also offers a custom package: the client describes what they need and receives an individual offer.', '- Every shoot is done by one of the four founders. Ideal Shotz never sends an outside photographer.', '', '## Services and starting prices', '']
    for s in SERVICES:
        if s['slug'] == 'prom':
            pr = ', '.join(f'{k.capitalize()} from €{v} per person' for k, v in PROM.items())
        else:
            pr = ', '.join(f'{n[0]} from €{p}' for n, _i, p, _m in s['packs'] if p)
        L.append(f"- [{s['name'][0]} ({s['name'][1]})]({SITE}{s['slug']}.html): {s['card'][0].replace('{bronze}', str(PROM['bronze']))} Packages: {pr}.")
    L += ['', '## Pages', '', f'- [All services and prices]({SITE}services.html)', f'- [Gallery]({SITE}gallery.html)', f'- [About the team]({SITE}about.html)', f'- [Contact and booking]({SITE}contact.html)', f'- [Bulgarian version]({SITE}bg/)', '']
    f.write('\n'.join(L))
print('built', len([f for f in os.listdir(DEST) if f.endswith('.html') and f != '404.html']), 'pages per language')
