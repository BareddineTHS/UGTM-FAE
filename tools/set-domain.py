#!/usr/bin/env python3
"""Switch the whole site to a new address in one go (run from the repo root):
    python3 tools/set-domain.py fae-taounate.org
It replaces the current site URL everywhere (index.html, share pages, sitemap, robots,
security.txt, share texts, the share-page script), writes the CNAME file for GitHub Pages,
then rebuilds the share pages. Commit and push afterwards."""
import os, re, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) != 2: sys.exit(__doc__)
dom = re.sub(r'^https?://', '', sys.argv[1].strip()).strip('/')
host, _, path = dom.partition('/')
dom = host.lower() + ('/' + path if path else '')   # keep the path's capitals: GitHub Pages paths are case-sensitive
new = 'https://' + dom + '/'
src = open(os.path.join(ROOT, 'tools/make-share-pages.py'), encoding='utf-8').read()
old = re.search(r"SITE = '([^']+)'", src).group(1)
if old == new: sys.exit('Already on ' + new)
FILES = ['index.html', 'share-texts.html', 'share-texts.md', 'sitemap.xml', 'robots.txt', '404.html',
         '.well-known/security.txt', 'manifest.webmanifest', 'tools/make-share-pages.py', 'README.md']
FILES += ['s/' + f for f in os.listdir(os.path.join(ROOT, 's')) if f.endswith(('.html', '.json'))]
n = 0
for f in FILES:
    p = os.path.join(ROOT, f)
    if not os.path.exists(p): continue
    t = open(p, encoding='utf-8').read()
    if old in t:
        open(p, 'w', encoding='utf-8').write(t.replace(old, new)); n += 1
if dom.endswith('.github.io') or '.github.io/' in dom:   # plain GitHub Pages address: no CNAME
    if os.path.exists(os.path.join(ROOT, 'CNAME')): os.remove(os.path.join(ROOT, 'CNAME'))
    print(f'{old} -> {new} in {n} files; no CNAME (GitHub Pages address)')
else:
    open(os.path.join(ROOT, 'CNAME'), 'w').write(dom + '\n')
    print(f'{old} -> {new} in {n} files; CNAME = {dom}')
subprocess.run([sys.executable, os.path.join(ROOT, 'tools/make-share-pages.py')], check=False)
print('REMINDER: links must never break. Also update NEW in 404.html/index.html of the public repo '
      'BareddineTHS.github.io (redirect for the old address), and keep the previous address redirecting.')
