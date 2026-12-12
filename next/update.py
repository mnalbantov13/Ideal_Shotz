# -*- coding: utf-8 -*-
"""Run by update.bat. Picks up new photos from the photos/ folder, then rebuilds every page.

photos/<category>/<Album name>/   <- drop JPG, PNG or WEBP files here
An album folder can be named in both languages:  "Maria and Ivan = Мария и Иван"
To remove a photo from the site, delete it from its album folder and run update.bat again."""
import os, re, sys, json, shutil, subprocess
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PHOTOS = os.path.join(ROOT, 'photos')
THUMBS = os.path.join(PHOTOS, '_thumbs')
ORIG = os.path.join(PHOTOS, '_originals')
# folder name -> gallery category
CATS = {'proms': 'prom', 'weddings-family': 'family', 'events': 'events', 'car-shows': 'shows',
        'cars': 'cars', 'portraits': 'portraits', 'property': 'property', 'drone': 'drone', 'travel': 'travel'}
FULL_MAX, THUMB_W = 2560, 800
EXT = ('.jpg', '.jpeg', '.png', '.webp')

def natural(s):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)', s)]

def safe(name):
    base = re.sub(r'[^A-Za-z0-9._ ()-]+', '-', os.path.splitext(name)[0]).strip(' -.') or 'photo'
    return base + '.webp'

def url(*parts):
    return '/'.join(quote(p) for p in parts)

def photos():
    try:
        from PIL import Image, ImageOps
    except ImportError:
        raise SystemExit('\n  The photo tool needs Pillow. Run this once, then try again:  python -m pip install pillow\n')
    for folder in CATS:
        os.makedirs(os.path.join(PHOTOS, folder), exist_ok=True)
    out, added, kept_thumbs = {}, 0, set()
    for folder, cat in CATS.items():
        cdir = os.path.join(PHOTOS, folder)
        for album in sorted(os.listdir(cdir), key=natural):
            adir = os.path.join(cdir, album)
            if not os.path.isdir(adir):
                continue
            # 1. turn every new file into a web-sized .webp; the original is kept in photos/_originals
            for name in sorted(os.listdir(adir), key=natural):
                src = os.path.join(adir, name)
                if not os.path.isfile(src) or not name.lower().endswith(EXT):
                    continue
                try:
                    with Image.open(src) as im:
                        big = max(im.size) > FULL_MAX
                        if name.lower().endswith('.webp') and not big and name == safe(name):
                            continue
                        im = ImageOps.exif_transpose(im)
                        if im.mode not in ('RGB', 'RGBA'):
                            im = im.convert('RGB')
                        im.thumbnail((FULL_MAX, FULL_MAX), Image.LANCZOS)
                        dst, n = os.path.join(adir, safe(name)), 2
                        while os.path.exists(dst) and os.path.abspath(dst) != os.path.abspath(src):
                            dst = os.path.join(adir, safe(name)[:-5] + f'-{n}.webp'); n += 1
                        tmp = dst + '.tmp'
                        im.save(tmp, format='WEBP', quality=86, method=5)
                except Exception as e:
                    print(f'  ! skipped {folder}/{album}/{name}: not a readable photo ({e})')
                    continue
                keep = os.path.join(ORIG, folder, album)
                os.makedirs(keep, exist_ok=True)
                shutil.move(src, os.path.join(keep, name))
                os.replace(tmp, dst)
                added += 1
                print(f'  + {folder}/{album}/{os.path.basename(dst)}')
            # 2. small versions for the grid, and the list the gallery reads
            items = []
            for name in sorted(os.listdir(adir), key=natural):
                src = os.path.join(adir, name)
                if not (os.path.isfile(src) and name.lower().endswith('.webp')):
                    continue
                tdir = os.path.join(THUMBS, folder, album)
                tpath = os.path.join(tdir, name)
                kept_thumbs.add(os.path.abspath(tpath))
                with Image.open(src) as im:
                    w, h = im.size
                    if not os.path.exists(tpath) or os.path.getmtime(tpath) < os.path.getmtime(src):
                        os.makedirs(tdir, exist_ok=True)
                        t = im.convert('RGB') if im.mode not in ('RGB', 'RGBA') else im.copy()
                        t.thumbnail((THUMB_W, 100000), Image.LANCZOS)
                        t.save(tpath, format='WEBP', quality=78, method=5)
                items.append(dict(f=url('photos', folder, album, name), t=url('photos', '_thumbs', folder, album, name), r=round(w / h, 4)))
            if items:
                en, _, bg = [x.strip() for x in album.partition('=')]
                out.setdefault(cat, []).append(dict(en=en, bg=bg or en, list=items))
    # 3. small versions of photos that were deleted go too
    # small copies of the header photos in photos/_site (used on cards and in the menu)
    site = os.path.join(PHOTOS, '_site')
    if os.path.isdir(site):
        os.makedirs(os.path.join(THUMBS, '_site'), exist_ok=True)
        for name in os.listdir(site):
            if not name.lower().endswith('.webp'): continue
            tpath = os.path.join(THUMBS, '_site', name)
            kept_thumbs.add(os.path.abspath(tpath))
            if not os.path.exists(tpath) or os.path.getmtime(tpath) < os.path.getmtime(os.path.join(site, name)):
                with Image.open(os.path.join(site, name)) as t:
                    t.thumbnail((THUMB_W, 100000), Image.LANCZOS)
                    t.save(tpath, 'WEBP', quality=80)
    for d, _, files in os.walk(THUMBS):
        for f in files:
            p = os.path.abspath(os.path.join(d, f))
            if p not in kept_thumbs:
                os.remove(p)
    for d, _, _ in sorted(os.walk(THUMBS), reverse=True):      # and the folders left empty
        if d != THUMBS and not os.listdir(d):
            os.rmdir(d)
    with open(os.path.join(HERE, 'gallery-extra.js'), 'w', encoding='utf-8') as fh:
        fh.write('// Written by update.py from the photos/ folder. Do not edit by hand.\nwindow.GALLERY_EXTRA = '
                 + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')
    total = sum(len(a['list']) for c in out.values() for a in c)
    print(f'Photos: {added} new, {total} in {sum(len(c) for c in out.values())} album(s) from the photos folder.')

if __name__ == '__main__':
    for _o in (sys.stdout, sys.stderr):          # the Windows console cannot always print Cyrillic folder names
        try: _o.reconfigure(errors='replace')
        except Exception: pass
    photos()
    sys.stdout.flush()
    sys.exit(subprocess.call([sys.executable, os.path.join(HERE, 'build.py')], cwd=HERE))
