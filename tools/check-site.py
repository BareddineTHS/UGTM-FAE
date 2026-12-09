#!/usr/bin/env python3
"""Checks that every local file the site points to exists (documents, page images,
photos, icons). Runs on GitHub after each push; run it yourself with:
    python3 tools/check-site.py"""
import os, re, sys, json, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
src = re.sub(r'/\*[\s\S]*?\*/|<!--[\s\S]*?-->', '', src)  # ignore examples in comments
refs = set()
for m in re.finditer(r'''(?:src|href|file|img|poster|data-preview|data-arcfile)\s*[=:]\s*["']((?:docs|assets|s)/[^"'#?]+)["']''', src):
    refs.add(m.group(1))
for m in re.finditer(r'''["']((?:docs|assets)/[^"'#?<>]+\.(?:pdf|jpe?g|png|webp|mp4|docx?))["']''', src):
    refs.add(m.group(1))
for m in re.finditer(r'''(?:src|href)="([a-zA-Z0-9_\-]+\.(?:png|ico|webmanifest|js|json|html))"''', src):
    refs.add(m.group(1))
# PDFs that have page images: docs/pages/<name> - صفحة N.jpg
pp = re.search(r'var PDF_PAGES=(\{[\s\S]*?\});', src)
if pp:
    try:
        pages = json.loads(re.sub(r"'", '"', pp.group(1)))
        for pdf, n in pages.items():
            base = 'docs/pages/' + re.sub(r'^docs/', '', pdf)[:-4]
            for i in range(1, int(n) + 1): refs.add(f'{base} - صفحة {i}.jpg')
    except Exception as e:
        print('note: could not read PDF_PAGES:', e)
missing = sorted(r for r in refs if not os.path.exists(os.path.join(ROOT, urllib.parse.unquote(r))))
print(f'{len(refs)} linked files checked, {len(missing)} missing')
for r in missing: print('  MISSING:', r)
sys.exit(1 if missing else 0)
