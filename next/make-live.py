"""Makes the folder that goes on the real domain.

    python make-live.py

writes  ../live/  : the new site laid out exactly the way idealshotz.com serves it
(pages at the top, bg/ for Bulgarian, photos beside them). Nothing else is touched:
the old site in the main folder and the test copy in next/ stay as they are.
Upload or publish the CONTENTS of live/ as the root of the site.
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIVE = os.path.join(ROOT, 'live')

if os.path.isdir(LIVE):
    shutil.rmtree(LIVE)
os.makedirs(LIVE)

# the pages, sitemap.xml, robots.txt and llms.txt
subprocess.run([sys.executable, os.path.join(HERE, 'build.py')], check=True, env=dict(os.environ, IS_LIVE_DIR=LIVE))

# scripts, styles and logos
for f in ('core.js', 'home.js', 'service.js', 'forms.js', 'mail.js', 'gallery.js', 'gallery-extra.js', 'style.css'):
    shutil.copy2(os.path.join(HERE, f), LIVE)
for d in ('assets', 'vendor'):
    shutil.copytree(os.path.join(HERE, d), os.path.join(LIVE, d))
for f in ('gallery-data.js', 'image-sizes.js', 'CNAME'):
    if os.path.exists(os.path.join(ROOT, f)):
        shutil.copy2(os.path.join(ROOT, f), LIVE)

# the photos (not the full-size originals kept for safety)
shutil.copytree(os.path.join(ROOT, 'images'), os.path.join(LIVE, 'images'))
shutil.copytree(os.path.join(ROOT, 'photos'), os.path.join(LIVE, 'photos'), ignore=shutil.ignore_patterns('_originals'))

# GitHub Pages skips folders that start with an underscore (photos/_thumbs) unless this file is there
open(os.path.join(LIVE, '.nojekyll'), 'w').close()

size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(LIVE) for f in fs)
print('live/ is ready:', round(size / 1048576), 'MB')
