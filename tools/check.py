#!/usr/bin/env python3
"""Checks the repo's shape before a release. Run from anywhere: python3 tools/check.py

1. Layout: the marketplace installs only plugin/, nothing for the README or Pages lives there, and
   every skill's front-matter version matches plugin.json.
2. Links: every link and image in README.md, CONTRIBUTING.md and any docs/*.md resolves, including anchors and
   the GitHub Pages addresses (each must match a file under docs/).
3. Samples: no page under docs/ loads anything from outside its own site, and every file a page
   loads is there.
4. Wording: no claims of better, unique or first on the public pages.
5. Plugin links: no fixed claude.ai Artifact link in plugin/. Artifact types differ by account, so the
   skills find a type at run time (Artifact list, scope types) instead of carrying its link.
6. Sources: each sample keeps the files it started from in docs/samples/<sample>/sources/, with a
   README.md; the README gallery and the Pages home each link to that folder; and nothing in it
   looks like an answer key, a run log, a local path, an email address or a mention of the plugin.
   Those files are published as they were given, so check 3 does not apply to them.
7. Type lookups: every lookup in plugin/ written as the Artifact tool's `list` with scope types pages a
   long listing (`type_query`) and names three outcomes, in its own paragraph, list item or table row:
   listed, not listed, and the listing failed (Claude couldn't check); outcomes set out in the paragraph
   right after the lookup count too. Each type the skills fall back from (Whiteboard, Slides, Docs,
   Motion, Dashboard) has such a lookup. A line elsewhere that turns on one of those types being there
   or not ("Without Docs, ...", "when the Motion type is available") must, within its paragraph, list
   item or table row (or the paragraph after), either name a file that holds that type's lookup or say
   the outcomes itself ("not listed", "the listing failed", "couldn't check"); the files holding a
   type's lookup are exempt for that type. It reads words, not meaning: a lookup with all the words
   that still merges the outcomes would pass.
8. Local files: there is a .gitignore, and git tracks nothing it ignores (Python caches, .DS_Store
   and the like), so none of it is committed or ships inside plugin/. Skipped, with a line saying so,
   when the folder isn't a git checkout.
9. Browser choice: the browser lookup in shared/browser-safety.md, run in bash and zsh, and the deck checks'
   and the publish phone check's own lookups pick the CHROME setting first, then Playwright's headless
   shell (the newest whole build by its number, so -1000 before -999, never one whose download was cut
   short; from PLAYWRIGHT_BROWSERS_PATH when it holds one, otherwise across the Mac's and Linux's usual
   folders), and the installed Chrome (which shows in the Dock on every start) only when neither is there.
   The deck README's PDF export opens with the same lookup, word for word, then starts the browser in a
   scratch profile under a time limit and deletes the profile after.
   The deck's two-window check picks the CHROME setting alone, or Playwright's own Chromium (the
   newest whole build, from PLAYWRIGHT_BROWSERS_PATH when it holds one, otherwise across the usual folders;
   never the headless shell, in which its pop-up and framed-deck parts fail, and on a Mac only Chrome for
   Testing) with one installed browser to fall back on. Run with stand-in home folders holding stand-in browsers, so nothing is started.
10. Present script: the deck's present.sh finds a browser installed in /Applications or in the user's own
   ~/Applications (the first wins when it is in both), opens that very copy, and says so and opens nothing
   when it is in neither. Run in bash with stand-in folders and stand-in Mac commands, so nothing is started.

Prints one line per problem and exits 1 if there are any; says how much it checked either way.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parent.parent
PAGES = 'https://kjblythe.github.io/workflow-coach/'
REPO = 'https://github.com/kjblythe/workflow-coach/'
SAMPLES = ROOT / 'docs' / 'samples'
problems = []
counts = {'links': 0, 'pages files': 0, 'loads': 0, 'plugin files': 0, 'source files': 0, 'type lookups': 0,
          'type mentions': 0, 'browser lookups': 0, 'present cases': 0}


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
    # Every skill states the plugin's version in its front matter; a release bump must reach them all.
    version = json.loads(manifest.read_text()).get('version')
    skills = sorted((plugin_dir / 'skills').glob('*/SKILL.md'))
    if not version:
        problem('layout: plugin.json states no version')
    if not skills:
        problem('layout: no plugin/skills/*/SKILL.md found, so no skill version was checked')
    for s in skills:
        front = s.read_text().split('\n---', 1)[0]
        found = re.findall(r'^[ \t]+version:\s*"?([^"\s]+)"?\s*$', front, re.M)
        if found != [version]:
            problem(f'layout: {s.relative_to(ROOT)} states version {found or "none"}, plugin.json says {version!r}')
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


def repo_target(url):
    """A github.com/.../tree/main/<path> or blob/main/<path> link: the folder or file it shows, or None."""
    m = re.match(r'^(tree|blob)/main/(.+?)/?$', unquote(urlsplit(url).path)[len(urlsplit(REPO).path):])
    if not m:
        return None
    t = ROOT / m.group(2)
    return t if (t.is_dir() if m.group(1) == 'tree' else t.is_file()) else None


def pages_target(url):
    rel = unquote(urlsplit(url).path)[len(urlsplit(PAGES).path):]
    t = ROOT / 'docs' / rel
    return t / 'index.html' if rel == '' or rel.endswith('/') else t


public_md = ([ROOT / 'README.md', ROOT / 'CONTRIBUTING.md'] + sorted((ROOT / 'docs').glob('*.md'))
             + sorted(SAMPLES.glob('*/sources/README.md')))
for md in public_md:
    if not md.is_file():
        problem(f'links: {md.relative_to(ROOT)} is missing')
        continue
    text = re.sub(r'```.*?```', '', md.read_text(), flags=re.S)
    text = re.sub(r'`[^`\n]*`', '', text)  # examples in inline code aren't links
    targets = re.findall(r'\]\(([^)\s<]+)\)', text)
    targets += re.findall(r'\]\(<([^>]+)>\)', text)  # a link whose target has spaces
    targets += re.findall(r'(?:src|srcset|href)="([^"]+)"', text)
    for t in targets:
        counts['links'] += 1
        where = f'{md.relative_to(ROOT)} -> {t}'
        if t.startswith(PAGES):
            if not pages_target(t).is_file():
                problem(f'links: {where}: no matching file under docs/')
            continue
        if re.match(r'^(tree|blob)/', t[len(REPO):]) and t.startswith(REPO) and repo_target(t) is None:
            problem(f'links: {where}: no matching file or folder in the repo')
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
def in_sources(f):
    return f.is_relative_to(SAMPLES) and len(f.relative_to(SAMPLES).parts) > 2 and f.relative_to(SAMPLES).parts[1] == 'sources'


for f in sorted((ROOT / 'docs').rglob('*')):
    if f.suffix.lower() not in {'.html', '.css', '.js'} or in_sources(f):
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
        if ref.startswith(REPO) and re.match(r'^(tree|blob)/', ref[len(REPO):]) and repo_target(ref) is None:
            problem(f'links: docs/index.html -> {ref}: no matching file or folder in the repo')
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

# 6. Sources ------------------------------------------------------------------------------------
LEAK_NAME = re.compile(r'answer[-_ ]?key|^scenario\.md$|rubric|grading|planted|\.(log|err|jsonl?)$', re.I)
TEXT_SUFFIXES = {'.md', '.txt', '.csv', '.svg', '.html', '.css'}  # the scan below can read these
LEAKS = [
    (re.compile(r'answer[ -]key|planted|rubric|grader|grading|seeded (?:error|problem)', re.I), 'scenario design'),
    (re.compile(r'\b(?:claude|anthropic|workflow[ -]coach)\b', re.I), 'the plugin or its maker'),
    (re.compile(r'/Users/|/home/|\b[A-Z]:\\|~/'), 'a local path'),
    (re.compile(r'[\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b'), 'an email address'),
]
home_text = home.read_text() if home.is_file() else ''
readme_text = (ROOT / 'README.md').read_text() if (ROOT / 'README.md').is_file() else ''
if not SAMPLES.is_dir():
    problem('sources: docs/samples/ is missing')
for sample in sorted(p for p in SAMPLES.iterdir() if p.is_dir()) if SAMPLES.is_dir() else []:
    src = sample / 'sources'
    name = sample.name
    if not (src / 'README.md').is_file():
        problem(f'sources: docs/samples/{name}/sources/README.md is missing')
    url = f'{REPO}tree/main/docs/samples/{name}/sources'
    for page, text in [('README.md', readme_text), ('docs/index.html', home_text)]:
        if not re.search(re.escape(url) + r'/?[)"]', text):
            problem(f'sources: {page} has no link to {url}')
    for f in sorted(src.rglob('*')) if src.is_dir() else []:
        rel = f.relative_to(ROOT)
        if f.name.startswith('.'):
            problem(f'sources: hidden file {rel}')
        if not f.is_file():
            continue
        counts['source files'] += 1
        if LEAK_NAME.search(f.name):
            problem(f'sources: {rel}: the name looks like a scenario, answer or log file')
        if f.suffix.lower() not in TEXT_SUFFIXES:
            problem(f'sources: {rel}: not a text file, so it can\'t be scanned; look at it, then add its type')
            continue
        if f == src / 'README.md':
            continue  # written for the reader, so it names the plugin
        for n, line in enumerate(f.read_text(errors='replace').splitlines(), 1):
            for pat, what in LEAKS:
                hit = pat.search(line)
                if hit:
                    problem(f'sources: {rel}:{n}: {what}: "{hit.group(0)}"')

# 7. Type lookups -------------------------------------------------------------------------------
LOOKUP = re.compile(r'scope\W{0,4}types\b')
OUTCOMES = [
    (re.compile(r'type_query'), 'paging a long listing (`type_query`)'),
    (re.compile(r'\bnot listed\b|\bhas no (?:such|\w+) type\b', re.I), '"not listed" (this account lacks the type)'),
    (re.compile(r'\b(?:listing|lookup|call) failed\b', re.I), '"the listing failed"'),
    (re.compile(r"couldn.t check", re.I), '"Claude couldn\'t check" (not the same as lacking it)'),
]
FALLBACK_TYPES = ['Whiteboard', 'Slides', 'Docs', 'Motion', 'Dashboard']
ITEM = re.compile(r'^(\s*)(?:[-*]|\d+\.)\s')


def unit_span(lines, i):
    """The block line i belongs to, as (start, end): its table row; its list item with what is nested
    under it; or, outside a list item, the paragraph (up to a blank line or a heading)."""
    if lines[i].lstrip().startswith('|'):
        return i, i + 1
    start = i
    while start > 0 and lines[start - 1].strip() and not lines[start - 1].lstrip().startswith('#') \
            and not ITEM.match(lines[start]):
        start -= 1
    m = ITEM.match(lines[start])
    end = i + 1
    if m:
        indent = len(m.group(1))
        while end < len(lines) and lines[end].strip() and not lines[end].lstrip().startswith('#'):
            nested = ITEM.match(lines[end])
            if nested and len(nested.group(1)) <= indent:
                break
            if not nested and len(lines[end]) - len(lines[end].lstrip()) <= indent:
                break
            end += 1
    else:
        while end < len(lines) and lines[end].strip() and not lines[end].lstrip().startswith('#'):
            end += 1
    return start, end


def units(lines, i):
    """The text line i must answer within, then that text with the block after it added (a lookup that
    ends "Three outcomes:" and sets them out in a list below a blank line)."""
    start, end = unit_span(lines, i)
    unit = '\n'.join(lines[start:end])
    nxt = end
    while nxt < len(lines) and not lines[nxt].strip():
        nxt += 1
    if nxt < len(lines) and not lines[nxt].lstrip().startswith('#') and not lines[i].lstrip().startswith('|'):
        after = nxt
        while after < len(lines) and lines[after].strip() and not lines[after].lstrip().startswith('#'):
            after += 1
        return [flat(unit), flat(unit + '\n' + '\n'.join(lines[nxt:after]))]
    return [flat(unit)]


def flat(text):
    """Text with its line breaks and indents as single spaces, so a phrase wrapped across lines matches."""
    return ' '.join(text.split())


def lookup_unit(lines, i):
    return units(lines, i)[0]


# A line that turns on a type being there or not. Type names are matched with their capital, so "no
# motion" or "without a dashboard" in ordinary prose isn't one.
def absence(t):
    return re.compile(
        rf"\b(?i:without|no|lacks?|lacking|(?:doesn.t|does not|don.t|do not) have) (?i:the |a |an )?{t}\b"
        rf"|\b{t}(?: type| artifact(?: type)?)? (?:is|isn.t|is not|was|wasn.t|was not|are|aren.t) (?:not )?"
        rf"(?:available|unavailable|listed|there|missing|absent|in this session)\b"
        rf"|\b{t}\b[^.;]*\b(?i:when|if|once|unless|while) (?:that|the|this|its) (?:type|artifact type) "
        rf"(?:is|isn.t|is not)\b")


ABSENCE = {t: absence(t) for t in FALLBACK_TYPES}
SAYS_OUTCOMES = [re.compile(r'\bnot listed\b|\bhas no (?:such|\w+) type\b', re.I), OUTCOMES[2][0], OUTCOMES[3][0]]

looked_up = set()
lookup_files = {t: set() for t in FALLBACK_TYPES}   # the files holding each type's lookup
for f in sorted(plugin_dir.rglob('*.md')):
    lines = f.read_text().splitlines()
    for n, line in enumerate(lines):
        # a lookup wrapped across two lines ("scope:" at the end of one, "types" opening the next) counts once
        wrapped = n + 1 < len(lines) and LOOKUP.search(line.rstrip() + ' ' + lines[n + 1].lstrip()) \
            and not LOOKUP.search(lines[n + 1])
        if not (LOOKUP.search(line) or wrapped):
            continue
        counts['type lookups'] += 1
        candidates = units(lines, n)
        unit = next((u for u in candidates if all(pat.search(u) for pat, _ in OUTCOMES)), candidates[0])
        looked_up.update(t for t in FALLBACK_TYPES if re.search(rf'\b{t}\b(?: type)?', unit) and re.search(rf'\b(?:no|the) {t}\b|\b{t} (?:type|is not listed)\b', unit, flags=re.I))
        for t in FALLBACK_TYPES:
            if re.search(rf'\b{t}\b', unit):
                lookup_files[t].add(f)
        for pat, what in OUTCOMES:
            if not pat.search(unit):
                problem(f'type lookups: {f.relative_to(ROOT)}:{n + 1}: the lookup never says {what}')
for t in FALLBACK_TYPES:
    if t not in looked_up:
        problem(f'type lookups: no lookup in plugin/ names the {t} type, so nothing says how to tell '
                'it missing from the lookup failing')

for f in sorted(p for p in plugin_dir.rglob('*') if p.suffix in ('.md', '.tmpl')):
    lines = f.read_text().splitlines()
    for n, line in enumerate(lines):
        for t in FALLBACK_TYPES:
            if not ABSENCE[t].search(line) or f in lookup_files[t]:
                continue
            counts['type mentions'] += 1
            ok = any(any(h.name in u for h in lookup_files[t]) or all(p.search(u) for p in SAYS_OUTCOMES)
                     for u in units(lines, n))
            if not ok:
                problem(f'type lookups: {f.relative_to(ROOT)}:{n + 1}: falls back when {t} is missing but neither '
                        f'names the file that looks it up ({", ".join(sorted(h.name for h in lookup_files[t])) or "none found"}) '
                        'nor says the outcomes (not listed, the listing failed, couldn\'t check)')

# 8. Local files --------------------------------------------------------------------------------
if not (ROOT / '.gitignore').is_file():
    problem('local files: .gitignore is missing, so caches and .DS_Store can be committed')
try:   # only this repo's .gitignore counts, never a contributor's own global excludes
    tracked = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-ci', '--exclude-from=' + str(ROOT / '.gitignore')],
                             capture_output=True, text=True, check=True).stdout.split('\n') \
        if (ROOT / '.gitignore').is_file() else []
except (OSError, subprocess.CalledProcessError):
    tracked = []
    print('Not a git checkout, so tracked local files were not checked.')
for t in tracked:
    if t:
        problem(f'local files: git tracks {t}, which .gitignore ignores; git rm --cached it')

# 9. Browser choice ------------------------------------------------------------------------------
SAFETY = ROOT / 'plugin' / 'shared' / 'browser-safety.md'
lookup = re.search(r'```bash\n(.*?)```', SAFETY.read_text(), re.S)
if not lookup:
    problem('browser choice: shared/browser-safety.md has no bash block that picks the browser')
# The deck README's PDF export opens with the same lookup, word for word, and the next line starts the browser
# in a scratch profile, under a time limit, and the profile is deleted after
DECK_README = ROOT / 'plugin/skills/guide/templates/interactive-deck/README.md'
export = [b for b in re.findall(r'```bash\n(.*?)```', DECK_README.read_text(), re.S) if '"$C" ' in b]
START = re.compile(r"""P=\$\(mktemp -d\) && perl -e 'alarm \d+; exec @ARGV' "\$C" (.|\n)*--user-data-dir="\$P"(.|\n)*\nrm -rf "\$\{P:\?\}"\n$""")
if lookup and (len(export) != 1 or not export[0].startswith(lookup.group(1))):
    problem('browser choice: the deck README\'s PDF export must open with browser-safety.md\'s lookup, word for word')
elif lookup and not START.match(export[0][len(lookup.group(1)):]):
    problem('browser choice: right after the lookup, the deck README\'s PDF export must start the browser in a '
            'scratch profile (P=$(mktemp -d)) under a perl alarm, and end with rm -rf "${P:?}"')
SCRIPTS = {'checks/run.py': ROOT / 'plugin/skills/guide/templates/interactive-deck/checks/run.py',
           'prepare_copy.py': ROOT / 'plugin/skills/publish/scripts/prepare_copy.py'}
INSTALLED = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
with tempfile.TemporaryDirectory() as home:
    # Every lookup here only names a browser: the stand-ins are empty files, and nothing is started
    def stand_in(*parts, whole=True):
        f = Path(home, *parts)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text('')
        if whole:   # Playwright writes this into a build's folder once its download finishes
            build = next(i for i, p in enumerate(parts) if re.fullmatch(r'chromium(_headless_shell)?-\d+', p))
            Path(home, *parts[:build + 1], 'INSTALLATION_COMPLETE').write_text('')
        return str(f)
    LINUX, MAC = ('.cache', 'ms-playwright'), ('Library', 'Caches', 'ms-playwright')
    def shell_build(n, where, folder=LINUX, whole=True):
        arch = 'mac-arm64' if folder == MAC else 'linux64'
        return stand_in(where, *folder, f'chromium_headless_shell-{n}', f'chrome-headless-shell-{arch}',
                        'chrome-headless-shell', whole=whole)
    # As text, -999 sorts after -1000 and -1255: a text sort picks the oldest build in each of these
    shell_build(999, 'linux')
    linux = shell_build(1000, 'linux')
    shell_build(1001, 'linux', whole=False)   # a download cut short: newest by number, but never picked
    renamed = stand_in('linux', *LINUX, 'chromium_headless_shell-1002.old', 'chrome-headless-shell-linux64',
                       'chrome-headless-shell', whole=False)   # a whole build, renamed by hand: not one to pick
    Path(renamed).parent.parent.joinpath('INSTALLATION_COMPLETE').write_text('')
    shell_build(999, 'mac-shell', MAC)
    mac_shell = shell_build(1255, 'mac-shell', MAC)
    shell_build(1256, 'mac-shell', MAC, whole=False)
    shell_build(999, 'both', MAC)   # the Mac folder comes first: newest across both folders, not the first found
    both = shell_build(1255, 'both')
    chosen = shell_build(1000, 'chosen')   # for PLAYWRIGHT_BROWSERS_PATH: older than both's -1255, and still picked
    shell_build(1255, 'cut-short', MAC, whole=False)
    own = Path(home, 'own-browser')
    own.write_text('')
    base = {k: v for k, v in os.environ.items() if k not in ('CHROME', 'PLAYWRIGHT_BROWSERS_PATH', 'LOCALAPPDATA')}
    empty = Path(home, 'empty')
    empty.mkdir()
    at = lambda *p: str(Path(home, *p))
    cases = [('with headless shells -999, -1000, a cut-short -1001 and a renamed -1002.old', {'HOME': at('linux')}, linux),
             ("with headless shells -999, -1255 and a cut-short -1256 in the Mac's folder", {'HOME': at('mac-shell')}, mac_shell),
             ("with -999 in the Mac's folder and -1255 in .cache", {'HOME': at('both')}, both),
             ('with PLAYWRIGHT_BROWSERS_PATH holding an older build', {'HOME': at('both'),
              'PLAYWRIGHT_BROWSERS_PATH': at('chosen', *LINUX)}, chosen),
             ('with PLAYWRIGHT_BROWSERS_PATH holding none', {'HOME': at('both'), 'PLAYWRIGHT_BROWSERS_PATH': str(empty)}, both),
             ('with CHROME set', {'HOME': at('both'), 'CHROME': str(own),
                                  'PLAYWRIGHT_BROWSERS_PATH': at('chosen', *LINUX)}, str(own))]
    # Nothing usable in the stand-in home: each falls through to an installed browser, or to none
    fall = [('with neither', {'HOME': str(empty)}),
            ('with only a cut-short headless shell', {'HOME': at('cut-short')})]
    # In bash, and in zsh where it's there (the Mac's own shell, where a helper's commands run; zsh stops on a
    # pattern that matches nothing, where bash goes on)
    shells = ['bash'] + (['zsh'] if shutil.which('zsh') else [])
    if 'zsh' not in shells:
        print('Note: zsh not found, so browser-safety.md\'s lookup was run in bash only.')
    for sh, (name, env, want) in [(sh, c) for sh in shells for c in cases + [(n, e, INSTALLED) for n, e in fall]]:
        if not lookup:
            break
        try:
            got = subprocess.run([sh, '-c', lookup.group(1) + 'printf %s "$C"'], capture_output=True, text=True,
                                 env={**base, **env, 'USERPROFILE': env['HOME']}).stdout
        except OSError as e:
            problem(f'browser choice: {sh} could not run browser-safety.md\'s lookup ({e})')
            break
        counts['browser lookups'] += 1
        if got != want:
            problem(f'browser choice: browser-safety.md in {sh}, {name}, picks "{got}", not "{want}"')
    # Windows' %LOCALAPPDATA% folder, which the Python lookups read (the shell command is for a Mac or Linux)
    shell_build(999, 'win-shell')
    win_shell = stand_in('win-shell', 'AppData', 'Local', 'ms-playwright', 'chromium_headless_shell-1255',
                         'chrome-headless-shell-win64', 'chrome-headless-shell.exe')
    py_cases = cases + [("with -999 in .cache and -1255 in %LOCALAPPDATA%", {'HOME': at('win-shell'),
                         'LOCALAPPDATA': at('win-shell', 'AppData', 'Local')}, win_shell)]
    for label, script in SCRIPTS.items():
        for name, env, want in py_cases + [(n, e, None) for n, e in fall]:
            run = subprocess.run([sys.executable, '-c', 'import importlib.util as u, sys; s = u.spec_from_file_location("m", sys.argv[1]); '
                                  'm = u.module_from_spec(s); s.loader.exec_module(m); print("PICKED", m.browser(), end="")', str(script)],
                                 capture_output=True, text=True, env={**base, **env, 'USERPROFILE': env['HOME']})
            got = run.stdout.removeprefix('PICKED ')
            counts['browser lookups'] += 1
            if want is None:   # an installed browser, or none (run.py then stops and says so): nothing from the stand-in home
                if home in run.stdout or (not run.stdout.startswith('PICKED ') and 'No Chrome' not in run.stderr):
                    problem(f'browser choice: {label}, {name}, picks "{got}" ({run.stderr.strip()[-200:]}); '
                            f'it must fall through to an installed browser or none')
            elif got != want:
                problem(f'browser choice: {label}, {name}, picks "{got}", not "{want}" ({run.stderr.strip()[-200:]})')
    # The two-window check, with --which-browser, which prints its choice and starts nothing
    TWO = ROOT / 'plugin/skills/guide/templates/interactive-deck/checks/two-windows.mjs'
    shell_build(1300, '')   # a whole headless shell, newer than any Chromium: never the two-window check's pick
    stand_in('.cache', 'ms-playwright', 'chromium-999', 'chrome-linux64', 'chrome')
    newest = stand_in('.cache', 'ms-playwright', 'chromium-1000', 'chrome-linux64', 'chrome')
    stand_in('.cache', 'ms-playwright', 'chromium-1001', 'chrome-linux64', 'chrome', whole=False)   # a download cut short
    mac = stand_in('mac', 'Library', 'Caches', 'ms-playwright', 'chromium-1', 'chrome-mac-arm64',
                   'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing')
    only_shell = stand_in('shell-only', '.cache', 'ms-playwright', 'chromium_headless_shell-1',
                          'chrome-headless-shell-linux64', 'chrome-headless-shell', whole=False)
    old_mac = stand_in('mac-old', 'Library', 'Caches', 'ms-playwright', 'chromium-1', 'chrome-mac',
                       'Chromium.app', 'Contents', 'MacOS', 'Chromium')
    # The Mac's folder comes first: the newest across both folders, not the first one found
    stand_in('across', 'Library', 'Caches', 'ms-playwright', 'chromium-999', 'chrome-mac-arm64',
             'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing')
    across = stand_in('across', '.cache', 'ms-playwright', 'chromium-1255', 'chrome-linux64', 'chrome')
    chosen_chromium = stand_in('chosen-chromium', 'chromium-1000', 'chrome-linux64', 'chrome')   # older than across's -1255
    stand_in('win', '.cache', 'ms-playwright', 'chromium-999', 'chrome-linux64', 'chrome')
    win = stand_in('win', 'AppData', 'Local', 'ms-playwright', 'chromium-1255', 'chrome-win', 'chrome.exe')
    # The newest whole build holds only the old Chromium.app, never used: the next one down holds Chrome for Testing
    stand_in('skip-newest', 'Library', 'Caches', 'ms-playwright', 'chromium-1300', 'chrome-mac', 'Chromium.app',
             'Contents', 'MacOS', 'Chromium')
    next_down = stand_in('skip-newest', 'Library', 'Caches', 'ms-playwright', 'chromium-1200', 'chrome-mac-arm64',
                         'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing')
    # CHROME first: it alone is tried, so if --which-browser is ever ignored, this case's run fails at once on
    # the stand-in and the loop stops before any case whose fallback is a real installed browser
    two_cases = [('with CHROME set', {'HOME': home, 'CHROME': str(own)}, str(own)),
                 ("with Playwright's Chromium, two whole builds, one cut short, and its headless shell", {'HOME': home}, newest),
                 ('with CHROME set to a missing file', {'HOME': home, 'CHROME': str(Path(home, 'gone'))}, newest),
                 ("with Playwright's Chromium laid out as on a Mac", {'HOME': str(Path(home, 'mac'))}, mac),
                 ('with PLAYWRIGHT_BROWSERS_PATH', {'HOME': str(empty), 'PLAYWRIGHT_BROWSERS_PATH': str(Path(home, '.cache', 'ms-playwright'))}, newest),
                 ("with -999 in the Mac's folder and -1255 in .cache", {'HOME': str(Path(home, 'across'))}, across),
                 ('with PLAYWRIGHT_BROWSERS_PATH holding an older build', {'HOME': str(Path(home, 'across')),
                  'PLAYWRIGHT_BROWSERS_PATH': str(Path(home, 'chosen-chromium'))}, chosen_chromium),
                 ('with PLAYWRIGHT_BROWSERS_PATH holding none', {'HOME': str(Path(home, 'across')),
                  'PLAYWRIGHT_BROWSERS_PATH': str(empty)}, across),
                 ("with -999 in .cache and -1255 in %LOCALAPPDATA%", {'HOME': str(Path(home, 'win')),
                  'LOCALAPPDATA': str(Path(home, 'win', 'AppData', 'Local'))}, win),
                 ('with the newest whole build holding only Chromium.app', {'HOME': str(Path(home, 'skip-newest'))}, next_down)]
    # Last, the one case that can reach a real browser: the cases before it stop the loop if the switch is ignored
    for name, env, want in two_cases + [('with only a headless shell', {'HOME': str(Path(home, 'shell-only'))}, None),
                                        ("with Playwright's old Chromium.app on a Mac, never seen out of the Dock",
                                         {'HOME': str(Path(home, 'mac-old'))}, None)]:
        try:
            got = subprocess.run(['node', str(TWO), '--which-browser'], capture_output=True, text=True, timeout=30,
                                 env={**base, **env, 'USERPROFILE': env['HOME']}).stdout
        except (OSError, subprocess.TimeoutExpired) as e:
            problem(f'browser choice: node (Node 22 or later) could not run two-windows.mjs --which-browser ({e})')
            break
        counts['browser lookups'] += 1
        if 'RESULT:' in got:   # the switch was ignored and the check ran (against a stand-in, which can't start)
            problem(f'browser choice: two-windows.mjs --which-browser ran the check instead of naming the browser ({name})')
            break
        first, *then = got.split('\n')   # the browser it tries first, then its one fallback
        if want is None:   # an installed browser, or none: never the headless shell, nothing from the stand-in home
            if home in got:
                problem(f'browser choice: two-windows.mjs, {name}, picks "{first}", which it must never use')
        elif first != want:
            problem(f'browser choice: two-windows.mjs, {name}, picks "{first}", not "{want}"')
        elif 'CHROME' in env and Path(env['CHROME']).exists() and then:
            problem(f'browser choice: two-windows.mjs, {name}, falls back to "{then[0]}"; CHROME names the only browser to try')
        elif any(home in t for t in then) or len(then) > 1:
            problem(f'browser choice: two-windows.mjs, {name}, falls back to {then}: one installed browser at most')

# 10. Present script -----------------------------------------------------------------------------
PRESENT = ROOT / 'plugin/skills/guide/templates/interactive-deck/present.sh'
with tempfile.TemporaryDirectory() as tmp:
    everyone, stubs = Path(tmp, 'Everyone Applications'), Path(tmp, 'stubs')
    stubs.mkdir()
    # Stand-ins for the Mac commands the script calls: no browser is running, and open only notes what it was given
    for cmd, does in {'uname': 'echo Darwin', 'pgrep': 'exit 1', 'osascript': 'exit 1',
                      'open': 'printf "%s\\n" "$@" > "$OPENED"'}.items():
        Path(stubs, cmd).write_text(f'#!/bin/sh\n{does}\n')
        Path(stubs, cmd).chmod(0o755)
    text = PRESENT.read_text()
    if text.count('in /Applications "$HOME/Applications"; do') != 1:
        problem('present script: present.sh no longer looks in /Applications, then "$HOME/Applications"')
    copy = Path(tmp, 'present.sh')
    copy.write_text(text.replace('in /Applications "$HOME', f'in "{everyone}" "$HOME'))
    for name, there, arg, want in [
            ("in the user's own Applications", ['own/Google Chrome'], 'chrome', 'own/Google Chrome'),
            ("Edge in the user's own Applications, Chrome for everyone", ['own/Microsoft Edge', 'all/Google Chrome'], 'edge', 'own/Microsoft Edge'),
            ('in both', ['own/Google Chrome', 'all/Google Chrome'], 'chrome', 'all/Google Chrome'),
            ('in neither', ['own/Microsoft Edge'], 'chrome', None)]:
        user, opened = Path(tmp, 'a user'), Path(tmp, 'opened.txt')
        where = {'own': user / 'Applications', 'all': everyone}
        for d in (user, everyone):
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir()
        opened.unlink(missing_ok=True)
        app = lambda p: where[p.split('/')[0]] / (p.split('/')[1] + '.app')
        for p in there:
            app(p).mkdir(parents=True)
        run = subprocess.run(['bash', str(copy), arg], capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL,
                             env={**os.environ, 'HOME': str(user), 'OPENED': str(opened), 'PATH': f'{stubs}{os.pathsep}{os.environ["PATH"]}'})
        counts['present cases'] += 1
        got = opened.read_text().splitlines() if opened.exists() else []
        if want and (run.returncode or str(app(want)) not in got or '--disable-backgrounding-occluded-windows' not in got):
            problem(f'present script: with the browser {name}, open was given {got} (exit {run.returncode}: {(run.stdout + run.stderr).strip()[-160:]})')
        elif not want and (not run.returncode or got or 'is not in' not in run.stdout):
            problem(f'present script: with the browser {name}, it exited {run.returncode}, opened {got} and said "{run.stdout.strip()[-160:]}"')

print(f"Checked {counts['links']} links in {len(public_md)} pages, "
      f"{counts['loads']} loads in {counts['pages files']} sample files, "
      f"{counts['plugin files']} plugin files for fixed Artifact links, "
      f"{counts['source files']} source files, {counts['type lookups']} type lookups, "
      f"{counts['type mentions']} lines that fall back from a type, {counts['browser lookups']} browser lookups, "
      f"{counts['present cases']} present.sh cases.")
if counts['links'] == 0 or counts['loads'] == 0 or counts['plugin files'] == 0 or counts['source files'] == 0 \
        or counts['type lookups'] == 0 or counts['browser lookups'] == 0 or counts['present cases'] == 0:
    problem('check: nothing was checked, so nothing passed')
for p in problems:
    print('  ' + p)
print('OK' if not problems else f'{len(problems)} problem(s)')
sys.exit(1 if problems else 0)
