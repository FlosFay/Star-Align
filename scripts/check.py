#!/usr/bin/env python3
"""Pre-deploy checks. Exit code 1 on any failure."""
import re, subprocess, sys, pathlib, tempfile

root = pathlib.Path(__file__).resolve().parent.parent
html = (root / 'index.html').read_text(encoding='utf-8')
fails = []
ok = lambda m: print('ok  ', m)
bad = lambda m: (print('FAIL', m), fails.append(m))

# 1. inline script parses
scripts = re.findall(r'<script>(.*?)</script>', html, re.S)
if scripts:
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(scripts[-1])
    r = subprocess.run(['node', '--check', f.name], capture_output=True, text=True)
    (ok if r.returncode == 0 else bad)('inline JS syntax' + ('' if r.returncode == 0 else ': ' + r.stderr[:200]))
else:
    bad('no inline script found')

# 2. every audio file referenced exists, and sizes are sane
urls = re.findall(r"url:'(assets/[^']+)'", html)
total = 0
for u in urls:
    p = root / u
    if p.is_file():
        total += p.stat().st_size
    else:
        bad('missing ' + u)
(ok if urls and total < 6_000_000 else bad)(f'{len(urls)} audio files, {total/1e6:.1f} MB (limit 6 MB)')

# 3. originals are not shipped by the page
(bad if 'assets/audio/source' in html else ok)('page does not reference source/ originals')

# 4. only the allowed external host (Google Fonts), no tracking or other CDNs
hosts = set(re.findall(r'https?://([^/"\')\s]+)', html))
extra = {h for h in hosts if not h.endswith(('googleapis.com', 'gstatic.com', 'www.w3.org'))}
(bad if extra else ok)('external hosts: ' + (', '.join(sorted(extra)) or 'fonts only'))

# 5. spec basics
for needle, label in [('prefers-reduced-motion', 'reduced-motion support'), ('visibilitychange', 'visibility handling'), ('pagehide', 'pagehide handling')]:
    (ok if needle in html else bad)(label)

sys.exit(1 if fails else 0)
