#!/usr/bin/env python3
"""Wrap index.html into a hosting-ready page and copy assets into site/.

index.html is kept in the artifact format (no doctype/head, the Claude viewer adds one).
A normal static host needs the doctype, charset, viewport and the same base reset, so this adds them.
Usage: python3 scripts/build-site.py [outdir]
"""
import shutil, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'site'
src = (root / 'index.html').read_text(encoding='utf-8')
if src.lstrip().lower().startswith('<!doctype'):
    sys.exit('index.html already has a doctype; build step not needed')

head = ('<!doctype html>\n<html lang="th">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
        'body{margin:0}[hidden]{display:none!important}img{max-width:100%}</style>\n')
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)
(out / 'index.html').write_text(head + src + '\n</html>\n', encoding='utf-8')
shutil.copytree(root / 'assets' / 'audio', out / 'assets' / 'audio', ignore=shutil.ignore_patterns('source'))
(out / '.nojekyll').write_text('')
print('built', out)
