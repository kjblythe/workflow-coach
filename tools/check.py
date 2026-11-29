#!/usr/bin/env python3
"""Checks the repo's shape before a release. Run from anywhere: python3 tools/check.py

1. Layout: the marketplace installs only plugin/, and nothing for the README or Pages lives there.
2. Links: every link and image in README.md, CONTRIBUTING.md and any docs/*.md resolves, including anchors and
   the GitHub Pages addresses (each must match a file under docs/).
3. Samples: no page under docs/ loads anything from outside its own site, and every file a page
   loads is there.
4. Wording: no claims of better, unique or first on the public pages.
5. Plugin links: no fixed claude.ai Artifact link in plugin/. Artifact types differ by account, so the
   skills find a type at run time (Artifact list, scope types) instead of carrying its link.

Prints one line per problem and exits 1 if there are any; says how much it checked either way.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parent.parent
PAGES = 'https://kjblythe.github.io/workflow-coach/'
problems = []
counts = {'links': 0, 'pages files': 0, 'loads': 0, 'plugin files': 0}


def problem(msg):
    problems.append(msg)


# 1. Layout -------------------------------------------------------------------------------------
market = ROOT / '.claude-plugin' / 'marketplace.json'
plugin_dir = ROOT / 'plugin'
manifest = plugin_dir / '.claude-plugin' / 'plugin.json'
if not market.is_file():
    problem('layout: .claude-plugin/marketplace.json is missing')
else:
    m = json.loads(market.read_text())
    sources = [p.get('source') for p in m.get('plugins', [])]
    if sources != ['./plugin']:
        problem(f'layout: marketplace plugin sources are {sources}, expected ["./plugin"]')
    extra = sorted(p.name for p in market.parent.iterdir() if p.name != 'marketplace.json')
    if extra:
        problem(f'layout: the root .claude-plugin/ holds more than marketplace.json: {extra}')
if not manifest.is_file():
    problem('layout: plugin/.claude-plugin/plugin.json is missing')
else:
    name = json.loads(manifest.read_text()).get('name')
    if market.is_file() and name not in [p.get('name') for p in json.loads(market.read_text()).get('plugins', [])]:
        problem(f'layout: plugin.json name {name!r} is not listed in marketplace.json')
for leaked in ['docs', 'README.md', 'CONTRIBUTING.md', 'tools']:
    if (plugin_dir / leaked).exists():
        problem(f'layout: plugin/{leaked} would be installed with the plugin')
for f in plugin_dir.rglob('*'):
    if f.suffix.lower() in {'.webp', '.gif', '.mp4', '.jpg', '.jpeg'}:
        problem(f'layout: README or sample media inside the plugin: {f.relative_to(ROOT)}')
for f in ['skills', 'hooks', 'scripts', 'shared']:
    if (ROOT / f).exists():
        problem(f'layout: {f}/ sits at the repo root; the plugin lives in plugin/')
licenses = [ROOT / 'LICENSE', plugin_dir / 'LICENSE']
for lic in licenses:
    if not lic.is_file():
        problem(f'layout: {lic.relative_to(ROOT)} is missing')
if all(lic.is_file() for lic in licenses) and licenses[0].read_bytes() != licenses[1].read_bytes():
    problem('layout: LICENSE and plugin/LICENSE differ')


# 2. Links --------------------------------------------------------------------------------------
def slug(heading):
    s = heading.strip().lower()
    s = re.sub(r'[^\w\- ]', '', s)
    return s.replace(' ', '-')


def anchors_of(md_path):
    text = re.sub(r'```.*?```', '', md_path.read_text(), flags=re.S)
    seen, out = {}, set()
    for h in re.findall(r'^#{1,6}\s+(.+?)\s*#*$', text, flags=re.M):
        s = slug(h)
        n = seen.get(s, 0)
        out.add(s if n == 0 else f'{s}-{n}')  # GitHub numbers repeated headings
        seen[s] = n + 1
    return out


def pages_target(url):
    rel = unquote(urlsplit(url).path)[len(urlsplit(PAGES).path):]
    t = ROOT / 'docs' / rel
    return t / 'index.html' if rel == '' or rel.endswith('/') else t


public_md = [ROOT / 'README.md', ROOT / 'CONTRIBUTING.md'] + sorted((ROOT / 'docs').glob('*.md'))
for md in public_md:
    if not md.is_file():
        problem(f'links: {md.relative_to(ROOT)} is missing')
        continue
    text = re.sub(r'```.*?```', '', md.read_text(), flags=re.S)
    text = re.sub(r'`[^`\n]*`', '', text)  # examples in inline code aren't links
    targets = re.findall(r'\]\(([^)\s]+)\)', text)
    targets += re.findall(r'(?:src|srcset|href)="([^"]+)"', text)
    for t in targets:
        counts['links'] += 1
        where = f'{md.relative_to(ROOT)} -> {t}'
        if t.startswith(PAGES):
            if not pages_target(t).is_file():
                problem(f'links: {where}: no matching file under docs/')
            continue
        if re.match(r'^(https?:|mailto:)', t):
            continue
        path, _, frag = t.partition('#')
        target = (md.parent / unquote(path)).resolve() if path else md
        if not target.exists():
            problem(f'links: {where}: file not found')
        elif frag and target.suffix == '.md' and frag not in anchors_of(target):
            problem(f'links: {where}: no heading #{frag}')


# 3. Samples ------------------------------------------------------------------------------------
LOADS = [
    r'<(?:script|img|source|iframe|audio|video|track|embed)\b[^>]*?\ssrc="([^"]+)"',
    r'<(?:img|source)\b[^>]*?\ssrcset="([^"]+)"',
    r'<link\b[^>]*?\shref="([^"]+)"',
    r'url\(\s*["\']?([^"\')]+)["\']?\s*\)',
    r'@import\s+["\']([^"\']+)["\']',
    r'\bfetch\(\s*["\']([^"\']+)["\']',
]
for f in sorted((ROOT / 'docs').rglob('*')):
    if f.suffix.lower() not in {'.html', '.css', '.js'}:
        continue
    counts['pages files'] += 1
    text = f.read_text(errors='replace')
    for pat in LOADS:
        for ref in re.findall(pat, text, flags=re.I):
            ref = ref.strip()
            if ref.startswith(('data:', 'blob:')):
                continue
            for one in [r.strip().split(' ')[0] for r in ref.split(',')] if 'srcset=' in pat else [ref]:
                if not one or one.startswith(('data:', 'blob:', '#', '{', '$', 'about:')) or '${' in one or '+' in one:
                    continue
                counts['loads'] += 1
                where = f'{f.relative_to(ROOT)} -> {one[:90]}'
                if re.match(r'^(https?:)?//', one):
                    problem(f'samples: loads from outside the site: {where}')
                    continue
                path = unquote(one.split('#')[0].split('?')[0])
                if path and not (f.parent / path).resolve().exists():
                    problem(f'samples: file not found: {where}')


# The Pages home links to each sample; those links must land on a page.
home = ROOT / 'docs' / 'index.html'
if home.is_file():
    for ref in re.findall(r'<a\b[^>]*?\shref="([^"]+)"', home.read_text()):
        counts['links'] += 1
        if re.match(r'^(https?:|mailto:|#)', ref):
            continue
        t = home.parent / unquote(ref.split('#')[0])
        if not (t / 'index.html' if ref.endswith('/') else t).is_file():
            problem(f'links: docs/index.html -> {ref}: no page there')


# 4. Wording ------------------------------------------------------------------------------------
BANNED = r'\b(better|unique|uniquely|first[- ]ever|the first (?:plugin|tool|way)|best[- ]in[- ]class|only plugin)\b'
for md in public_md + [ROOT / 'docs' / 'index.html']:
    if md.is_file():
        for n, line in enumerate(md.read_text().splitlines(), 1):
            hit = re.search(BANNED, line, flags=re.I)
            if hit:
                problem(f'wording: {md.relative_to(ROOT)}:{n}: "{hit.group(0)}"')

# 5. Plugin links -------------------------------------------------------------------------------
# A real Artifact id is long; short placeholders in the publish script's self-tests (AbC123) don't match.
FIXED_ARTIFACT = re.compile(r'(?:https?:(?://|\\/\\/))?(?:www\.)?claude\.ai(?:/|\\/)(?:code(?:/|\\/)|public(?:/|\\/))?artifacts?(?:/|\\/)[A-Za-z0-9_-]{16,}', re.I)
for f in sorted(plugin_dir.rglob('*')):
    if not f.is_file() or f.suffix.lower() == '.png':
        continue
    counts['plugin files'] += 1
    for n, line in enumerate(f.read_text(errors='replace').splitlines(), 1):
        for hit in FIXED_ARTIFACT.findall(line):
            problem(f'plugin links: {f.relative_to(ROOT)}:{n}: fixed Artifact link {hit}; '
                    'find the type at run time instead')

print(f"Checked {counts['links']} links in {len(public_md)} pages, "
      f"{counts['loads']} loads in {counts['pages files']} sample files, "
      f"{counts['plugin files']} plugin files for fixed Artifact links.")
if counts['links'] == 0 or counts['loads'] == 0 or counts['plugin files'] == 0:
    problem('check: nothing was checked, so nothing passed')
for p in problems:
    print('  ' + p)
print('OK' if not problems else f'{len(problems)} problem(s)')
sys.exit(1 if problems else 0)
