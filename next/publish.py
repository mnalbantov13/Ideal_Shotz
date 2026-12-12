"""Puts the finished site in the main folder, which is what idealshotz.com shows after a push to GitHub.

    python publish.py

1. builds live/ (see make-live.py)
2. copies its pages, scripts and styles over the ones in the main folder.
The photos are not copied: images/ and photos/ in the main folder are already the ones the site uses.
After this, commit and push the main folder to put the changes on the domain.
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIVE = os.path.join(ROOT, 'live')
SKIP = {'images', 'photos', 'CNAME', 'gallery-data.js', 'image-sizes.js'}

subprocess.run([sys.executable, os.path.join(HERE, 'make-live.py')], check=True)
n = 0
for name in os.listdir(LIVE):
    if name in SKIP:
        continue
    src, dst = os.path.join(LIVE, name), os.path.join(ROOT, name)
    if os.path.isdir(src):
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        shutil.copy2(src, dst)
    n += 1
print('main folder updated:', n, 'items')
