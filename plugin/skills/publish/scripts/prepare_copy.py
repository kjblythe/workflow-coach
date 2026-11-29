#!/usr/bin/env python3
"""Makes the copy of a finished HTML page that gets published as a Claude Artifact, and checks that copy
against the Artifact rules. Standard library only; the user's own files are only ever read.

    python3 -I prepare_copy.py make <page.html> <copy folder> [--also FILE ...] [--paths-read]
        Copies the page and exactly the local files it loads (images, styles, scripts, data, linked pages)
        into the copy folder at the same relative paths, and drops the page's own document skeleton
        (doctype, html, head and body tags), which the Artifact page adds itself. Prints the file list.
        Rebuilt from the originals each time: an earlier copy in that folder is replaced.
        When code builds a file path from pieces, it fails until run again with --also <file> for each file
        that code can load, and --paths-read. Comments are ignored, and dropped from the copy's pages, styles and
        scripts, inline ones too; a script or style whose comments can't be taken out safely fails.
    python3 -I prepare_copy.py check <copy folder> [--term TEXT ...] [--images-seen] [--no-phone]
        Checks the copy. FAIL lines stop the publish; NOTE lines are said to the user. --term names
        something the folder's watch-out list keeps confidential; every text file going out is searched,
        a figure in any written form (4,213 / 4213 / 4 213). Images can't be searched: with a --term, it
        fails until --images-seen says each one was looked at. A data file (or data written into a script) with one
        row per person fails.
        The phone check renders the page 375 pixels wide in headless Chrome, Edge or Chromium (CHROME=/path wins);
        --no-phone for a page made only for paper. Exit 1 on any FAIL.
    python3 -I prepare_copy.py link <copy folder> <artifact link>
        Writes the page's own Artifact link into the copy's main page, as <meta name="artifact-link">, for a
        page that reads it (the interactive deck opens its presenter view from it). Only a claude.ai Artifact
        link is taken, without its ? or # part. Replaces a link written before. Run it after the first
        publish, and before every publish after that (make starts the copy afresh); then publish to that link.
    python3 -I prepare_copy.py prove
        Plants each fault in a scratch page and confirms its check fails (and a clean page passes)."""
import html, io, json, os, re, shutil, subprocess, sys, tempfile

MARK = '.publish-copy'   # written into every copy folder (JSON: the main page, code-built paths, extra files)
SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.publish-copy'}
SKIP_FILES = re.compile(r'^(README.*|CLAUDE\.md|\.DS_Store|.*\.(py|sh|pyc|log))$', re.I)
TEXT_EXT = ('.html', '.htm', '.js', '.mjs', '.css', '.json', '.csv', '.tsv', '.txt', '.svg', '.xml', '.md')
DATA_EXT = ('.json', '.csv', '.tsv', '.txt', '.xml', '.md')
SCRIPT_HOSTS = ('https://cdnjs.cloudflare.com/', 'https://cdn.jsdelivr.net/npm/', 'https://unpkg.com/',
                'https://cdn.tailwindcss.com', 'https://code.jquery.com/')
STYLE_HOSTS = ('https://fonts.googleapis.com/',)
OK_OTHER_HOSTS = ('https://fonts.gstatic.com/',)
MB = 1024 * 1024
# Where the phone check looks for a browser, as the deck's checks/run.py does; CHROME=/path/to/browser wins.
BROWSERS = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
            '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
            '/Applications/Chromium.app/Contents/MacOS/Chromium',
            '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
            r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
# Columns that mean one row per person: a file holding them never goes out with a page.
PERSON_COLUMNS = re.compile(r'^(e-?mail(_address)?|first_?name|last_?name|surname|full_?name|name|phone|mobile|'
                            r'address|postcode|zip|dob|date_of_birth|(member|person|respondent|user|customer|patient|employee)_?id)$', re.I)
# In a script's rows, the fields that say each row is a person; a phone, address or name field alone may be a
# series or a place (a mobile share of visits, a zip code's total).
SCRIPT_PERSON = re.compile(r'^(e-?mail(_address)?|first_?name|last_?name|surname|full_?name|dob|date_of_birth|'
                           r'(member|person|respondent|user|customer|patient|employee)_?id)$', re.I)
# A page's own Artifact link, written by link; a page that reads it says so with this name in its scripts.
OWN_LINK_META = re.compile(r'<meta\b[^>]*\bname\s*=\s*["\']artifact-link["\'][^>]*>\s*', re.I)
# only the form tested as a page's own link (#presenter reaches the frame, a link opens a tab);
# a claude.ai/code/artifact/ link is refused until it has been tested the same way
ARTIFACT_URL = re.compile(r'^https://claude\.ai/artifact/[A-Za-z0-9_-]+')
ASSET = r'(?:json|csv|tsv|txt|md|svg|png|jpe?g|gif|webp|avif|mp4|webm|mp3|wav|woff2?|ttf|otf|js|mjs|css|html?)'


def read(p):
    return open(p, encoding='utf-8', errors='replace').read()


def strip_comments(text, kind):
    """Comments name old files and private notes; neither decides what the page loads."""
    if kind in ('.html', '.htm', '.svg', '.xml'):
        text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    if kind in ('.html', '.htm', '.js', '.mjs', '.css'):
        text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    if kind in ('.html', '.htm', '.js', '.mjs'):
        text = re.sub(r'(?m)(^|[\s;{}>])//[^\n]*', r'\1', text)
    return text


JS_WORD = re.compile(r'[\w$\u0080-￿]+')
REGEX_AFTER_WORDS = {'return', 'typeof', 'instanceof', 'in', 'of', 'new', 'delete', 'void', 'throw', 'case', 'do',
                     'else', 'yield', 'await', 'default'}


def strip_js_comments(src):
    """The script without its // and /* */ comments, reading strings, template literals and regular
    expressions as JavaScript does, so a // inside one stays. Raises ValueError, with the line, wherever it
    can't be sure (an unclosed string, a / that could start a pattern or divide, markup in a script)."""
    out, i, n = [], 0, len(src)
    last = ''          # the last thing read: '' at the start, a punctuator, 'word' (a keyword before a pattern) or 'value'
    braces = []        # one count per ${ } open inside a template literal
    parens, prev_word = [], ''   # whether each open ( follows if, while, for or with; the last word read
    line = lambda k: src.count('\n', 0, k) + 1

    def regex_end(k):  # where a pattern starting at k ends (after its flags), or None if it can't be one
        j, cls = k + 1, False
        while j < n and src[j] != '\n':
            if src[j] == '\\':
                j += 1
            elif src[j] == '[':
                cls = True
            elif src[j] == ']':
                cls = False
            elif src[j] == '/' and not cls:
                j += 1
                while j < n and (src[j].isalnum() or src[j] in '_$'):
                    j += 1
                return j
            j += 1
        return None

    def template(k):   # read template text from k; returns (end, True) at the closing `, or (end, False) at ${
        while k < n:
            if src[k] == '\\':
                k += 2; continue
            if src[k] == '`':
                return k + 1, True
            if src.startswith('${', k):
                return k + 2, False
            k += 1
        raise ValueError(f'line {line(n)}: a template literal is never closed')

    while i < n:
        c, nxt = src[i], src[i + 1:i + 2]
        if c == '/' and nxt == '/':
            j = src.find('\n', i)
            i = n if j < 0 else j
            continue
        elif c == '/' and nxt == '*':
            j = src.find('*/', i + 2)
            if j < 0:
                raise ValueError(f'line {line(i)}: a /* comment is never closed')
            if src.startswith('/*!', i):   # a library's licence banner stays: its licence asks for it
                out.append(src[i:j + 2])
            else:
                out.append('\n' if '\n' in src[i:j] else ' ')
            i = j + 2
            continue
        elif c in '"\'':
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == '\n':
                    raise ValueError(f'line {line(i)}: a string is never closed on its line')
                j += 2 if src[j] == '\\' else 1
            if j >= n:
                raise ValueError(f'line {line(i)}: a string is never closed')
            out.append(src[i:j + 1]); i = j + 1; last = 'value'
        elif c == '`' or (c == '}' and braces and braces[-1] == 0):
            if c == '}':
                braces.pop()
            j, closed = template(i + 1)
            out.append(src[i:j]); i = j
            if closed:
                last = 'value'
            else:
                braces.append(0); last = '{'
        elif c == '/':
            end = regex_end(i)
            if last == '}' and end is not None or last not in ('value', ')', ']', '}'):
                if end is None:
                    raise ValueError(f'line {line(i)}: a regular expression is never closed on its line')
                out.append(src[i:end]); i = end; last = 'value'
            else:
                out.append(c); i += 1; last = '/'
        elif c.isspace():
            out.append(c); i += 1
        elif JS_WORD.match(c):
            word = JS_WORD.match(src, i).group(0)
            out.append(word); i += len(word)
            last = 'word' if word in REGEX_AFTER_WORDS and last != '.' else 'value'
            prev_word = word
            continue
        elif c == '.' and nxt.isdigit():
            m = re.compile(r'\.[\w.]*').match(src, i)
            out.append(m.group(0)); i = m.end(); last = 'value'
        else:
            if c == '<' and last != 'value' and last not in (')', ']', '}') and re.match(r'<[A-Za-z!/>]', src[i:i + 2]):
                raise ValueError(f'line {line(i)}: markup inside the script (JSX or an HTML comment)')
            if c == '(':
                parens.append(prev_word in ('if', 'while', 'for', 'with'))
            elif c == ')' and parens and parens.pop():   # the end of if (...): a pattern may follow
                out.append(c); i += 1; last = 'word'; prev_word = ''; continue
            if c == '{' and braces:
                braces[-1] += 1
            elif c == '}' and braces:
                braces[-1] -= 1
            if c in '+-<' and nxt == c:   # ++ and -- end a value; << shifts
                out.append(c + c); i += 2; last = 'value' if c != '<' else '<'; continue
            out.append(c); i += 1; last = c
        if not c.isspace():
            prev_word = ''
    if braces:
        raise ValueError(f'line {line(n)}: a template literal is never closed')
    return ''.join(out)


JS_TYPES = ('', 'text/javascript', 'application/javascript', 'module', 'text/ecmascript', 'application/ecmascript')
INLINE_SCRIPT = r'(<script\b(?![^>]*(?<![\w-])src\s*=)[^>]*>)(.*?)(</script\s*>)'


def still_parses(before, after, module=False):
    """False only when node is installed, reads the script as written, and can't read it with the comments out."""
    node = shutil.which('node')
    if not node:
        return True
    with tempfile.TemporaryDirectory() as d:
        ok = []
        for name, js in (('before', before), ('after', after)):
            path = os.path.join(d, name + ('.mjs' if module else '.js'))
            open(path, 'w', encoding='utf-8').write(js)
            ok.append(subprocess.run([node, '--check', path], capture_output=True).returncode == 0)
    return ok[1] or not ok[0]


JS_LITERAL = r'''(?:-?\d[\d_.eE+-]*|"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|`(?:[^`\\$]|\\.|\$(?!\{))*`|true|false|null)'''
JS_PAIR = r'''\s*["']?([A-Za-z_$][\w$]*)["']?\s*:\s*''' + JS_LITERAL + r'\s*'
JS_RECORD = re.compile(r'\{(' + JS_PAIR + r'(?:,' + JS_PAIR + r')+),?\s*\}')


def js_records(text):
    """How often each set of fields appears as an object of plain values ({ email: "a@b.c", visits: 3 }) in a script."""
    counts = {}
    for m in JS_RECORD.finditer(text):
        keys = tuple(sorted(re.findall(JS_PAIR, m.group(1))))
        counts[keys] = counts.get(keys, 0) + 1
    return counts


def strip_css_comments(src):
    """The stylesheet without its /* */ comments, reading strings and url() as CSS does, so a /* or // inside
    one stays. A /*! licence banner stays. Raises ValueError, with the line, wherever it can't be sure (an
    unclosed string, comment or url(), or a comment between two words that taking out would join)."""
    out, i, n = [], 0, len(src)
    line = lambda k: src.count('\n', 0, k) + 1
    while i < n:
        c = src[i]
        if src.startswith('/*', i):
            j = src.find('*/', i + 2)
            if j < 0:
                raise ValueError(f'line {line(i)}: a /* comment is never closed')
            if src.startswith('/*!', i):
                out.append(src[i:j + 2])
            elif out and re.match(r'[\w-]', out[-1][-1:]) and re.match(r'[\w(%-]|\.\d', src[j + 2:j + 4]) or \
                    out and out[-1].endswith('/') and src.startswith('*', j + 2):   # and(, 50%, 1.5: joined, they read otherwise
                raise ValueError(f'line {line(i)}: a comment between two words, which taking out would join')
            i = j + 2
        elif c in '"\'':
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == '\n':
                    raise ValueError(f'line {line(i)}: a string is never closed on its line')
                j += 2 if src[j] == '\\' else 1
            if j >= n:
                raise ValueError(f'line {line(i)}: a string is never closed')
            out.append(src[i:j + 1]); i = j + 1
        elif c == '\\':
            out.append(src[i:i + 2]); i += 2
        elif c in 'uU' and re.compile(r'(?i)url\(\s*[^"\'\s)]').match(src, i) and not re.match(r'[\w-]', src[i - 1:i]):
            m = re.compile(r'(?i)url\(\s*(?:[^"\'()\s\\]|\\.)*\s*\)').match(src, i)
            if not m:   # an unquoted url() keeps a /* in it; one that isn't closed cleanly can't be read
                raise ValueError(f'line {line(i)}: a url( is never closed cleanly')
            out.append(m.group(0)); i = m.end()
        else:
            out.append(c); i += 1
    return ''.join(out)


def strip_script(attrs, body):
    """An inline script's text without its comments (scripts typed as data or templates stay as written)."""
    if re.search(r'(?<![\w-])src\s*=', attrs, re.I):
        return body
    t = re.search(r'''(?<![\w-])type\s*=\s*["']?\s*([^"'\s>]*)''', attrs, re.I)
    t = t.group(1).lower() if t else ''
    if t not in JS_TYPES:
        if re.search(r'template|html', t):   # markup kept for later: its HTML comments go as the page's do
            body, problems = strip_page(body)
            if problems:
                raise ValueError(problems[0])
            return body
        if re.search(r'json|importmap|speculationrules', t) or not re.search(r'//|/\*', body):
            return body   # data or markup, which holds no script comments, or nothing that could be one
        raise ValueError(f'a script of type {t}, which can\'t be read as plain JavaScript')
    stripped = strip_js_comments(body)
    if not still_parses(body, stripped, t == 'module'):
        raise ValueError('with its comments out it no longer parses')
    return stripped


def strip_style(attrs, body):
    """An inline style's text without its comments."""
    t = re.search(r'''(?<![\w-])type\s*=\s*["']?\s*([^"'\s>]*)''', attrs, re.I)
    t = t.group(1).lower() if t else ''
    if t not in ('', 'text/css'):
        if '/*' not in body:
            return body
        raise ValueError(f'a style of type {t}, which can\'t be read as plain CSS')
    return strip_css_comments(body)


def strip_page(text):
    """The page without its HTML comments, and with comments taken out of each inline script and style.
    Returns (page, problems): a script or style whose comments can't be taken out safely stays as written,
    and each problem says where."""
    out, problems, i = [], [], 0
    at = lambda k: text.count('\n', 0, k) + 1
    opener = re.compile(r'<!--|<(script|style)(?=[\s/>])([^>]*)>', re.I)
    while True:
        m = opener.search(text, i)
        if not m:
            out.append(text[i:]); break
        out.append(text[i:m.start()])
        if not m.group(1):   # ends as a browser ends it: <!--> and <!---> at once, else at --> or --!>
            j = re.compile(r'->|>|.*?--!?>', re.S).match(text, m.end())
            if not j:
                problems.append(f'line {at(m.start())}: an HTML comment is never closed')
                out.append(text[m.start():]); break
            i = j.end(); continue
        tag = m.group(1).lower()
        close = re.compile(r'</' + tag + r'\b[^>]*>', re.I).search(text, m.end())
        if not close:
            problems.append(f'line {at(m.start())}: a <{tag}> is never closed')
            out.append(text[m.start():]); break
        body = text[m.end():close.start()]
        try:
            body = (strip_script if tag == 'script' else strip_style)(m.group(2), body)
        except ValueError as e:   # its line counted in the page, not the script
            w = re.match(r'line (\d+): (.*)', str(e), re.S)
            where, why = (int(w.group(1)) + at(m.end()) - 1, w.group(2)) if w else (at(m.start()), str(e))
            problems.append(f'an inline {tag}, line {where}: {why}')
        out.append(m.group(0) + body + close.group(0))
        i = close.end()
    return ''.join(out), problems


def quoted_refs(text):
    """Every quoted, url()'d or srcset string in a file, each a candidate reference to a local file."""
    for m in re.finditer(r'''(?:\\?["'`])([^"'`\s<>{}\\]{1,300})(?:\\?["'`])|url\(\s*\\?["']?([^)"'\s\\]+)''', text):
        yield (m.group(1) or m.group(2)).strip()
    for m in re.finditer(r'''srcset\s*=\s*\\?["']([^"'\\]+)''', text, re.I):
        for part in m.group(1).split(','):
            if part.strip():
                yield part.strip().split()[0]


def built_paths(text):
    """Places where code builds a file path from pieces (fetch(DIR + 'a.json'), `data/${b}.json`): the files
    it can load can't be found by reading, so Claude must read that code and add them."""
    pats = [r'''["'][\w./-]*/["']\s*\+''', r'''\+\s*["'][\w./-]*\.''' + ASSET + r'''["']''',
            r'`[^`\n]*\$\{[^`\n]*\.''' + ASSET + r'`', r'`[\w./-]+/\$\{[^`\n]*`']
    found = {}
    for p in pats:
        for m in re.finditer(p, text):
            line = text.count('\n', 0, m.start()) + 1
            snippet = text[max(0, m.start() - 30):m.end() + 10].replace('\n', ' ').strip()
            if not re.search(r'https?:', snippet) and line not in found:
                found[line] = snippet
    return sorted(found.items())


def needed_files(page, also=()):
    """The page plus every local file it (or a file it loads) points at, relative to the page's folder.
    Returns (files, outside, missing, built): outside are references that leave the page's folder; built are
    the places code builds a path."""
    base = os.path.dirname(os.path.abspath(page))
    todo = [os.path.abspath(page)] + [os.path.abspath(a) for a in also]
    seen, outside, missing, built = [], set(), set(), []
    while todo:
        f = todo.pop(0)
        if f in seen:
            continue
        if not os.path.isfile(f):
            missing.add(os.path.relpath(f, base)); continue
        seen.append(f)
        ext = os.path.splitext(f)[1].lower()
        if not f.endswith(TEXT_EXT) or f.endswith(DATA_EXT):
            continue
        text = strip_comments(read(f), ext)
        built += [(os.path.relpath(f, base), l, s) for l, s in built_paths(text)]
        attr_refs = set(re.findall(r'''\b(?:src|href|poster|data)\s*=\s*\\?["']([^"'#?\\]+)''', text, re.I))
        for ref in set(quoted_refs(text)) | attr_refs:
            if re.match(r'^(https?:|data:|mailto:|tel:|javascript:|#|//|about:|blob:)', ref, re.I):
                continue
            path = ref.split('#')[0].split('?')[0]
            if not path or '/' == path[-1] or '.' not in os.path.basename(path):
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(f), path))
            if os.path.isfile(target):
                rel = os.path.relpath(target, base)
                parts = rel.split(os.sep)
                if rel.startswith('..'):
                    outside.add(ref)
                elif not (set(parts[:-1]) & SKIP_DIRS or SKIP_FILES.match(parts[-1])):
                    todo.append(target)
            elif ref in attr_refs and not re.search(r'\$\{|\+', ref):
                missing.add(ref)
    return [os.path.relpath(f, base) for f in seen], sorted(outside), sorted(missing), built


SKELETON = [r'<!doctype[^>]*>', r'</?html\b[^>]*>', r'</?head\b[^>]*>', r'</?body\b[^>]*>',
            r'<meta\s+charset[^>]*>', r'<meta\s+name=["\']viewport["\'][^>]*>']


def drop_skeleton(text):
    kept = [m.group(1).strip() for m in re.finditer(r'<(?:html|body)\b([^>]*)>', text, re.I)]
    for pat in SKELETON:
        text = re.sub(pat, '', text, flags=re.I)
    return text.strip() + '\n', ' '.join(a for a in kept if a and not re.fullmatch(r'lang=["\'][\w-]+["\']', a))


def make(page, out, also=(), paths_read=False):
    if not os.path.isfile(page):
        sys.exit(f'No page at {page}')
    if os.path.isdir(out) and os.listdir(out):
        if not os.path.isfile(os.path.join(out, MARK)):
            sys.exit(f'{out} has files this script did not make; pick an empty folder')
        shutil.rmtree(out)
    os.makedirs(out, exist_ok=True)
    files, outside, missing, built = needed_files(page, also)
    base = os.path.dirname(os.path.abspath(page))
    kept = []   # files whose comments couldn't all be taken out safely, with why
    for rel in files:
        dst = os.path.join(out, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(base, rel), dst)
        ext = os.path.splitext(rel)[1].lower()
        if rel == files[0] or ext in ('.html', '.htm'):   # comments can carry private notes
            body, problems = strip_page(read(dst))
            kept += [(rel, p) for p in problems]
            open(dst, 'w', encoding='utf-8').write(body)
        elif ext == '.css':
            try:
                body = strip_css_comments(read(dst))
                open(dst, 'w', encoding='utf-8').write(body)
            except ValueError as e:
                kept.append((rel, e))
        elif ext in ('.js', '.mjs'):
            try:
                before = read(dst)
                body = strip_js_comments(before)
                if not still_parses(before, body, ext == '.mjs'):
                    raise ValueError('with them out it no longer parses')
                open(dst, 'w', encoding='utf-8').write(body)
            except ValueError as e:
                kept.append((rel, e))
    main = os.path.join(out, files[0])
    text, attrs = drop_skeleton(read(main))
    open(main, 'w', encoding='utf-8').write(text)
    json.dump({'main': files[0], 'built_paths': [f'{f} line {l}: {s}' for f, l, s in built],
               'paths_read': paths_read}, open(os.path.join(out, MARK), 'w'), indent=1)
    print(f'Copy made in {out}')
    print(f'Page: {files[0]}')
    for rel in files[1:]:
        print(f'With it: {rel}')
    for ref in outside:
        print(f'FAIL loads a file from outside its folder, which can\'t be published with it: {ref}')
    for ref in missing:
        print(f'FAIL points at a file that isn\'t there: {ref}')
    if attrs:
        print(f'FAIL its html or body tag had attributes ({attrs}), now gone with the skeleton: move them onto a wrapper in the copy')
    if built and not paths_read:
        for f, l, s in built:
            print(f'FAIL code builds a file path, so the files it loads can\'t be found by reading: {f} line {l}: {s}')
        print('      Read that code, then run make again with --also <file> for each file it can load, and --paths-read.')
    for where, why in kept:
        print(f'FAIL the comments in {where} couldn\'t be taken out safely ({why}), so the copy keeps them: '
              f'take them out of the copy by hand before publishing')
    return 1 if (outside or missing or attrs or (built and not paths_read) or kept) else 0


def link(folder, url):
    """Write the page's own Artifact link into the copy's main page (replacing one written before)."""
    folder = os.path.abspath(folder)
    if not os.path.isfile(os.path.join(folder, MARK)):
        sys.exit(f'{folder} is not a copy made by "make"; make one first')
    mark = json.load(open(os.path.join(folder, MARK)))
    m = ARTIFACT_URL.match(url.strip())
    if not m:
        print(f'FAIL not a claude.ai Artifact link: {url} (it looks like https://claude.ai/artifact/<id>)')
        return 1
    clean = m.group(0)               # never the ? part: a browser's address there can carry a private key
    main = os.path.join(folder, mark['main'])
    text = OWN_LINK_META.sub('', read(main))
    open(main, 'w', encoding='utf-8').write(f'<meta name="artifact-link" content="{clean}">\n' + text)
    mark['link'] = clean
    json.dump(mark, open(os.path.join(folder, MARK), 'w'), indent=1)
    print(f'Link written into {mark["main"]}: {clean}')
    print('Now publish the copy again to that same link.')
    return 0


def browser():
    """The browser the phone check runs, or None when none is found."""
    env = os.environ.get('CHROME')
    if env and os.path.exists(env):
        return env
    for p in BROWSERS:
        if os.path.exists(p):
            return p
    for name in ('google-chrome', 'chromium', 'chrome', 'msedge'):
        found = shutil.which(name)
        if found:
            return found
    return None


def phone_width(folder, page):
    """Renders the page 375 pixels wide (inside a same-origin frame, so Chrome's 500-pixel window floor
    doesn't apply) and returns (page width, the outermost elements that stick out), or None without Chrome."""
    exe = browser()
    if not exe:
        return None
    inner = ('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" '
             'content="width=device-width, initial-scale=1"></head><body>' + read(os.path.join(folder, page)) + '</body></html>')
    probe = ('f.onload=()=>setTimeout(()=>{const w=f.contentWindow,d=f.contentDocument,W=w.innerWidth,out=[];'
             'for(const e of d.body.querySelectorAll("*")){const r=e.getBoundingClientRect(),p=e.parentElement.getBoundingClientRect();'
             'let a=e.parentElement,boxed=false;while(a&&a!==d.body){if(/auto|scroll|hidden|clip/.test(getComputedStyle(a).overflowX)){boxed=true;break}a=a.parentElement}'
             'if(!boxed&&r.right>W+1&&p.right<=W+1&&r.width>0&&getComputedStyle(e).position!=="fixed")out.push(e.tagName.toLowerCase()+(e.id?"#"+e.id:"")+(e.className&&typeof e.className==="string"?"."+e.className.trim().split(/\\s+/).join("."):""))}'
             'document.body.setAttribute("data-result",JSON.stringify([d.documentElement.scrollWidth,W,out.slice(0,5)]))},1500)')
    wrapper = os.path.join(folder, '.phone-check.html')
    open(wrapper, 'w', encoding='utf-8').write(
        '<!doctype html><html><body style="margin:0"><iframe id="f" width="375" height="812" style="border:0" srcdoc="'
        + html.escape(inner) + '"></iframe><script>' + probe + '</script></body></html>')
    prof = tempfile.mkdtemp(prefix='publish-check-')
    try:
        # Foreground with a time limit: on timeout Python stops only the Chrome it started (browser-safety.md).
        dom = subprocess.run([exe, '--headless=new', f'--user-data-dir={prof}', '--window-size=800,900',
                              '--virtual-time-budget=6000', '--dump-dom', 'file://' + wrapper],
                             capture_output=True, text=True, timeout=60).stdout
    except subprocess.TimeoutExpired:
        dom = ''
    finally:
        shutil.rmtree(prof, ignore_errors=True)
        os.remove(wrapper)
    m = re.search(r'data-result="([^"]*)"', dom)
    if not m:
        return 'unrendered'
    width, view, out = json.loads(html.unescape(m.group(1)))
    return width, view, out


def term_pattern(t):
    """The term as written, plus each figure in it (three digits or more) in any written form:
    4,213 / 4213 / 4 213 / 4.213 / 4&nbsp;213."""
    sep = r"(?:[,.\s\u00a0\u202f'\u2019]|&nbsp;|&#8239;|&#x202f;|&thinsp;)?"
    pats = [re.escape(t)]
    for num in re.findall(r'\d[\d,.\s\u00a0\u202f\']*\d|\d', t):
        digits = re.sub(r'\D', '', num)
        if len(digits) >= 3:
            pats.append(r'(?<!\d)' + sep.join(digits) + r'(?!\d)')
    return re.compile('|'.join(pats), re.I)


def check(folder, terms, phone=True, images_seen=False):
    folder = os.path.abspath(folder)
    if not os.path.isfile(os.path.join(folder, MARK)):
        sys.exit(f'{folder} is not a copy made by "make"; make one first')
    try:
        mark = json.load(open(os.path.join(folder, MARK)))
    except ValueError:
        sys.exit(f'{folder} was made by an older version of this script; make it again')
    files = []
    for d, dirs, fs in os.walk(folder):
        files += [os.path.relpath(os.path.join(d, f), folder) for f in fs if not f.startswith('.')]
    pages = [f for f in files if f.endswith(('.html', '.htm'))]
    fails, notes = [], []
    main = mark['main']
    if main not in files:
        print('FAIL no HTML page in the copy'); return 1
    if mark['built_paths'] and not mark['paths_read']:
        fails += ['code builds a file path, and make was not told the files it loads: ' + b for b in mark['built_paths']]
    texts = {f: read(os.path.join(folder, f)) for f in files if f.endswith(TEXT_EXT)}
    page = texts[main]
    css = ''.join(texts[f] for f in texts if f.endswith('.css')) + ''.join(
        re.findall(r'<style[^>]*>(.*?)</style>', ''.join(texts[p] for p in pages), re.S | re.I))
    js = ''.join(texts[f] for f in texts if f.endswith(('.js', '.mjs'))) + ''.join(
        re.findall(r'<script[^>]*>(.*?)</script>', ''.join(texts[p] for p in pages), re.S | re.I))

    # 1. The main page carries no skeleton; any other linked page keeps its own (it is served without one).
    if re.search(r'<!doctype|<html\b|<head\b|<body\b', page, re.I):
        fails.append(f'{main} still has its own document skeleton (doctype, html, head or body tags)')
    for p in pages:
        if p != main and not re.match(r'\s*<!doctype', texts[p], re.I):
            fails.append(f'{p} is a second page and needs its own <!doctype html>, charset and viewport lines')
    # 2. Outside scripts and stylesheets only from the allowed places, scripts at an exact version.
    for p in pages:
        for src in re.findall(r'<script\b[^>]*\bsrc\s*=\s*["\'](https?:[^"\']+)', texts[p], re.I):
            if not src.startswith(SCRIPT_HOSTS):
                fails.append(f'{p} loads a script from a place Artifact pages block: {src}')
            elif not re.search(r'\d+\.\d+\.\d+', src):
                fails.append(f'{p} loads a script with no exact version number: {src}')
        for tag in re.findall(r'<link\b[^>]*>', texts[p], re.I):
            href = re.search(r'href\s*=\s*["\'](https?:[^"\']+)', tag)
            if href and re.search(r'stylesheet', tag, re.I) and not href.group(1).startswith(STYLE_HOSTS):
                fails.append(f'{p} loads a stylesheet from outside Google Fonts: {href.group(1)}')
        for src in re.findall(r'\b(?:src|poster)\s*=\s*["\'](https?:[^"\']+)', texts[p], re.I):
            if not src.startswith(SCRIPT_HOSTS + OK_OTHER_HOSTS) and 'script' not in src:
                notes.append(f'{p} loads a file from another site, which may not show: {src}')
    for imp in re.findall(r'@import\s+(?:url\()?["\']?(https?:[^"\')\s]+)', css):
        if not imp.startswith(STYLE_HOSTS):
            fails.append(f'a stylesheet imports one from outside Google Fonts: {imp}')
    # 3. Dark colors follow the viewer's in-app choice too, and an in-app light choice wins over the system.
    if re.search(r'prefers-color-scheme\s*:\s*dark', css):
        if not re.search(r'\[data-theme\s*=\s*["\']?dark', css):
            fails.append('the dark colors follow only the computer\'s setting, not a dark choice made inside Claude '
                         '(repeat them under :root[data-theme="dark"])')
        if not re.search(r':not\(\s*\[data-theme\s*=\s*["\']?light', css):
            fails.append('the dark colors ignore a light choice made inside Claude '
                         '(guard the system rule with :root:not([data-theme="light"]))')
    if not re.search(r'(?:^|[}\s,])(?:html|body)\b[^{]*\{[^}]*background', css):
        fails.append('the page sets no background of its own on html or body')
    # 4. Sizes and counts.
    size = os.path.getsize(os.path.join(folder, main))
    if size > 16 * MB:
        fails.append(f'{main} is {size / MB:.1f} MB; a page may be 16 MB at most')
    for f in files:
        s, limit = os.path.getsize(os.path.join(folder, f)), (16 if f.endswith(TEXT_EXT) else 15)
        if f != main and s > limit * MB:
            fails.append(f'{f} is {s / MB:.1f} MB; each file may be {limit} MB at most')
    if len(files) > 255:
        fails.append(f'{len(files)} files; one publish takes 255 at most')
    if sum(os.path.getsize(os.path.join(folder, f)) for f in files) > 64 * MB:
        fails.append('the files come to more than 64 MB, the most one publish takes')
    # 5. Confidential material named by the watch-out list, in every text file going out.
    for t in terms:
        pat = term_pattern(t)
        for f, s in texts.items():
            n = len(pat.findall(s))
            if n:
                fails.append(f'"{t}", which the watch-out list keeps confidential, appears {n} time(s) in {f}')
    unread = [f for f in files if not f.endswith(TEXT_EXT)]
    if terms and unread and not images_seen:
        fails.append(f'images and other non-text files can\'t be searched; open each one and look, then pass '
                     f'--images-seen: {", ".join(unread[:12])}{" and more" if len(unread) > 12 else ""}')
    data = [f for f in files if f.endswith(DATA_EXT)]
    for f in data:
        head = texts[f].split('\n', 1)[0] if f.endswith(('.csv', '.tsv')) else ' '.join(re.findall(r'"(\w+)"\s*:', texts[f]))
        cols = [c.strip().strip('"') for c in re.split(r'[,\t ]', head) if c.strip()]
        person = [c for c in cols if PERSON_COLUMNS.match(c)]
        if person:
            fails.append(f'{f} looks like one row per person (columns: {", ".join(sorted(set(person)))}); it never goes out')
    scripts = {f: texts[f] for f in texts if f.endswith(('.js', '.mjs'))}
    scripts.update({f'{p} (its inline scripts)': ''.join(m[1] for m in re.findall(INLINE_SCRIPT, texts[p], re.S | re.I))
                    for p in pages})
    for f, s in scripts.items():   # data written into a script: the same set of fields, with plain values, row after row
        rows = js_records(s)
        person = {c for keys, k in rows.items() if k >= 2 and any(SCRIPT_PERSON.match(x) for x in keys)
                  for c in keys if PERSON_COLUMNS.match(c)}
        if person:
            fails.append(f'{f} holds data that looks like one row per person (fields: {", ".join(sorted(person))}); it never goes out')
        if person or any(k >= 3 for k in rows.values()):
            data.append(f)
    if data:
        notes.append(f'these data files go with the page and anyone who opens it can read them: {", ".join(data)}')
    noted = [f for f in texts if f.endswith(('.js', '.mjs')) and re.search(r'''\bnotes?\s*["']?\s*:''', texts[f])]
    if noted:
        notes.append(f'speaker notes in {", ".join(noted)} go with the link; anyone who opens it can read them in the page source')
    # 6. A page that reads its own Artifact link has it, and only the one link wrote.
    written = [re.search(r'content\s*=\s*["\']([^"\']*)', t) for t in OWN_LINK_META.findall(page)]
    written = [w.group(1) if w else '' for w in written]
    if any(w != mark.get('link') for w in written) or len(written) > 1:
        fails.append(f'{main} names an Artifact link that link did not write for this copy ({", ".join(written)}); '
                     f'run link with this page\'s own link, which replaces it (and take it out of the original page if it is there)')
    elif 'artifact-link' in js and not written:
        notes.append('the page reads its own Artifact link (a deck opens its presenter view from it), and none is written yet: '
                     'after the first publish, run link with the link it gets, then publish again to that same link')
    # 7. Things that work locally but not on an Artifact page.
    if re.search(r'location\.search|URLSearchParams\s*\(\s*(?:window\.)?location', js) and 'location.hash' not in js:
        notes.append('it reads the part of the address after "?", which never reaches an Artifact page; only the # part does')
    if re.search(r'\bprint\s*\(\s*\)', js):
        notes.append('it has a print step, and printing is blocked on an Artifact page; PDF stays a local export')
    for m in re.finditer(r'\b(?:localStorage|sessionStorage)\b', js):
        if 'try' not in js[max(0, m.start() - 400):m.start()]:
            fails.append('it uses browser storage outside a try/catch; the page breaks where storage is blocked')
            break
    # 8. No sideways scroll at phone width.
    if phone:
        r = phone_width(folder, main)
        if r is None:
            notes.append('no Chrome, Edge or Chromium was found (CHROME=/path/to/browser names one), so phone width wasn\'t checked here; check it in the opened page')
        elif r == 'unrendered':
            fails.append('the phone render didn\'t finish, so phone width isn\'t checked; run the check again, '
                         'or for a page made only for paper pass --no-phone')
        elif r[0] > r[1] + 1:
            fails.append(f'at phone width (375 pixels) the page is {r[0]} pixels wide and scrolls sideways; '
                         f'what sticks out: {", ".join(r[2]) or "not found"} (box wide tables and charts in their own scrolling box; let a grid item shrink with min-width: 0)')
    for f in fails:
        print('FAIL', f)
    for n in notes:
        print('NOTE', n)
    print(f'{len(files)} files checked; {len(fails)} to fix, {len(notes)} to mention')
    return 1 if fails else 0


CLEAN = ('<title>Test page</title>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter">\n'
         '<style>:root{--bg:#fff} @media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#111}}\n'
         ':root[data-theme="dark"]{--bg:#111} body{background:var(--bg);margin:0}</style>\n'
         '<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>\n'
         '<img src="logo.svg" alt=""><p>Visits rose to 412.</p>\n'
         '<script>try { localStorage.getItem("x") } catch (e) {}</script>\n')
READS_LINK = '<script>const own = document.querySelector(\'meta[name="artifact-link"]\');</script>'
ABOUT = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><a href="page.html">Back</a>'
# Comments to strip, beside a // and a /* that must stay: in strings, a template literal and patterns.
APP_JS = ('/*! lib 1.0 | MIT licence */\n/* private note: the old figures */\nconst site = "https://example.org//x"; // private note\n'
          "const re = /\\/\\//g, cls = /[/]/; const t = `a // b ${'/*'} c`; const half = 4 / 2; /* private note */\n"
          'if /* private note */ (half) /"/.test(site);\n')
INLINE_JS = ('<script data-type="x">// private note\n</script>'
             '<script>// private note\nconst u = "a//b"; const w = \'/* kept */\'; /* private note */</script>')
PEOPLE_JS = 'const PEOPLE = [\n  { email: "ann@example.org", visits: 3 },\n  { visits: 5, email: `bo@example.org` }\n];\n'
VISITS_JS = 'const WEEKS = [{ week: 1, mobile: 40, desktop: 60 }, { week: 2, mobile: 45, desktop: 55 }, { week: 3, mobile: 50, desktop: 50 }];\n'
# A second page with comments in its markup, an inline script, an inline style and its stylesheet, beside a /*,
# a // and a <!-- that must stay: in CSS strings, an unquoted url() and a script string.
NOTES_HTML = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">\n'
              '<!-- private note --><link rel="stylesheet" href="notes.css">\n'
              '<style>/* private note */ body{background:#fff} .q::before{content:"/* kept */ // kept"}\n'
              '.m{background:url(https://example.org//a/*b.png)}</style>\n'
              '<script>// private note\nconst a = "<!-- kept -->"; /* private note */</script><a href="page.html">Back</a>\n'
              '<!--><p>kept text</p><script type="text/x-template"><!-- private note --><b>kept</b></script>')
NOTES_CSS = '/* private note */\n.q::after{content:"/* kept too */"}\n'
DRAFT_HTML = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">\n'
              '<script type="text/babel">// private note\nconst v = 1;</script>')
# (what is planted, the page change, how the copy is made and checked, what must happen). Most must FAIL with
# the words given; a few are about which files the copy holds.
CASES = [
    ('a clean page', lambda s: s, {'phone': True}, ('pass', None)),
    ('the skeleton kept', lambda s: s, {'replant': True}, ('fail', 'skeleton')),
    ('a blocked script host', lambda s: s.replace('https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0', 'https://example.org/js'), {}, ('fail', 'block')),
    ('a script with no version', lambda s: s.replace('d3/7.9.0/d3.min.js', 'd3/latest/d3.min.js'), {}, ('fail', 'exact version')),
    ('an outside stylesheet', lambda s: s.replace('https://fonts.googleapis.com/css2?family=Inter', 'https://use.typekit.net/abc.css'), {}, ('fail', 'Google Fonts')),
    ('dark colors from the system only', lambda s: s.replace(':root[data-theme="dark"]{--bg:#111}', ''), {}, ('fail', 'dark choice')),
    ('no guard for a light choice', lambda s: s.replace(':root:not([data-theme="light"])', ':root'), {}, ('fail', 'light choice')),
    ('no page background', lambda s: s.replace('body{background:var(--bg);margin:0}', 'body{margin:0}'), {}, ('fail', 'background')),
    ('storage outside try', lambda s: s.replace('try { localStorage.getItem("x") } catch (e) {}', 'localStorage.getItem("x")'), {}, ('fail', 'storage')),
    ('a confidential figure', lambda s: s, {'terms': ['412']}, ('fail', 'confidential')),
    ('a confidential figure written another way', lambda s: s + '<p>Members: 4&nbsp;213</p>', {'terms': ['4,213 members']}, ('fail', 'confidential')),
    ('an image the confidential search can\'t read', lambda s: s + '<img src="chart.png" alt="">', {'terms': ['zzz']}, ('fail', 'can\'t be searched')),
    ('a row-per-person data file', lambda s: s + '<script>fetch("people.csv")</script>', {}, ('fail', 'row per person')),
    ('a path built in code', lambda s: s + '<script>fetch(DIR + \'summary.json\')</script>', {}, ('fail', 'builds a file path')),
    ('a wide table at phone width', lambda s: s + '<table style="width:900px"><tr><td>x</td></tr></table>', {'phone': True}, ('fail', 'phone width')),
    ('a wide table, the copy named by a relative path', lambda s: s + '<table style="width:900px"><tr><td>x</td></tr></table>',
     {'phone': True, 'relative': True}, ('fail', 'phone width')),
    ('a file named only in a comment', lambda s: s + '<!-- old: "people.csv" --><script>// was fetch("people.csv")\n</script>', {}, ('without', 'people.csv')),
    ('a file named inside escaped quotes', lambda s: s + '<script>const S = "<img src=\\"media/a.svg\\">";</script>', {}, ('with', 'media/a.svg')),
    ('a second image in a srcset', lambda s: s.replace('<img src="logo.svg"', '<img src="logo.svg" srcset="logo.svg 1x, logo@2x.png 2x"'), {}, ('with', 'logo@2x.png')),
    ('two pages that link to each other', lambda s: s + '<a href="about.html">About</a>', {}, ('pass', 'about.html')),
    ('a page that reads its own link, none written yet', lambda s: s + READS_LINK, {}, ('note', 'none is written yet')),
    ('its own link written, from an address with a private key', lambda s: s + READS_LINK,
     {'link': 'https://claude.ai/artifact/AbC123?sk=secret#presenter'}, ('linked', 'https://claude.ai/artifact/AbC123')),
    ('its own link written twice', lambda s: s + READS_LINK, {'link': 'https://claude.ai/artifact/Old1', 'relink': 'https://claude.ai/artifact/New2'},
     ('linked', 'https://claude.ai/artifact/New2')),
    ('a link that is not a claude.ai Artifact link', lambda s: s + READS_LINK, {'link': 'https://example.org/artifact/x'}, ('refused', None)),
    ('a claude.ai/code/artifact/ link, a form not tested as a page\'s own', lambda s: s + READS_LINK,
     {'link': 'https://claude.ai/code/artifact/code-test-1'}, ('refused', None)),
    ('an Artifact link in the page that link did not write', lambda s: '<meta name="artifact-link" content="https://claude.ai/artifact/Other9">' + s + READS_LINK,
     {}, ('fail', 'did not write')),
    ('comments in a script file and an inline script', lambda s: s + '<script src="app.js"></script>' + INLINE_JS, {}, ('stripped', None)),
    ('a script holding one row per person', lambda s: s + '<script src="people.js"></script>', {}, ('fail', 'one row per person')),
    ('an inline script holding one row per person', lambda s: s + '<script>' + PEOPLE_JS + '</script>', {}, ('fail', 'one row per person')),
    ('data written into a script', lambda s: s + '<script src="visits.js"></script>', {}, ('note', 'visits.js')),
    ('a script whose comments can\'t be taken out safely', lambda s: s + '<script type="text/babel" src="view.js"></script>', {},
     ('makefail', 'couldn\'t be taken out safely')),
    ('an inline script of a type that isn\'t plain JavaScript, with a comment',
     lambda s: s + '<script type="text/babel">// private note\nconst v = 1;</script>', {}, ('makefail', 'couldn\'t be taken out safely')),
    ('comments in a second page, its inline script and style, and its stylesheet', lambda s: s + '<a href="notes.html">Notes</a>', {},
     ('tidy', {'notes.html': ['"/* kept */ // kept"', 'url(https://example.org//a/*b.png)', '"<!-- kept -->"', 'body{background:#fff}',
                              '<p>kept text</p>', '<b>kept</b>'],
               'notes.css': ['"/* kept too */"']})),
    ('a comment in the main page\'s inline style', lambda s: s + '<style>/* private note */ .q::before{content:"/* kept */"}</style>', {},
     ('tidy', {'page.html': ['"/* kept */"']})),
    ('a second page whose script comments can\'t be taken out safely', lambda s: s + '<a href="draft.html">Draft</a>', {},
     ('makefail', 'comments in draft.html couldn\'t')),
    ('a style whose comments can\'t be taken out safely', lambda s: s + '<style>.q{margin:0/* private note */auto}</style>', {},
     ('makefail', 'comments in page.html couldn\'t')),
]


def parses(js, work):
    """Whether node reads the script without a syntax error; true when node isn't installed (the strings are checked anyway)."""
    node = shutil.which('node')
    if not node:
        return True
    path = os.path.join(work, 'parse-check.js')
    open(path, 'w').write(js)
    return subprocess.run([node, '--check', path], capture_output=True).returncode == 0


def prove():
    work = tempfile.mkdtemp(prefix='publish-prove-')
    ok, here = True, os.getcwd()
    try:
        src = os.path.join(work, 'src')
        os.makedirs(os.path.join(src, 'media'))
        for name, body in [('logo.svg', '<svg xmlns="http://www.w3.org/2000/svg"/>'), ('media/a.svg', '<svg xmlns="http://www.w3.org/2000/svg"/>'),
                           ('README.md', 'not published'), ('people.csv', 'email,visits\na@b.c,3\n'), ('about.html', ABOUT),
                           ('summary.json', '{"visits": 412}'), ('app.js', APP_JS), ('people.js', PEOPLE_JS),
                           ('visits.js', VISITS_JS), ('view.js', 'const v = <p>Hi</p>; // private note\n'),
                           ('notes.html', NOTES_HTML), ('notes.css', NOTES_CSS), ('draft.html', DRAFT_HTML)]:
            open(os.path.join(src, name), 'w').write(body)
        for name in ('chart.png', 'logo@2x.png'):
            open(os.path.join(src, name), 'wb').write(b'\x89PNG\r\n\x1a\n')
        for name, plant, how, (want, what) in CASES:
            if how.get('phone') and not browser():
                print('SKIP', name, '(no Chrome)'); continue
            open(os.path.join(src, 'page.html'), 'w').write('<!doctype html><html><head></head><body>' + plant(CLEAN) + '</body></html>')
            out = os.path.join(work, 'copy')
            real = sys.stdout
            sys.stdout = io.StringIO()
            try:
                made = make(os.path.join(src, 'page.html'), out)
                if how.get('replant'):   # make drops the skeleton; plant it back in the copy
                    open(os.path.join(out, 'page.html'), 'w').write('<!doctype html><html><head></head><body>' + CLEAN + '</body></html>')
                linked = [link(out, how[k]) for k in ('link', 'relink') if k in how]
                os.chdir(work)
                code = check('copy' if how.get('relative') else out, how.get('terms', []), phone=how.get('phone', False))
                text = sys.stdout.getvalue()
            finally:
                sys.stdout = real
                os.chdir(here)
            copied = {os.path.relpath(os.path.join(d, f), out) for d, _, fs in os.walk(out) for f in fs}
            fails = [l for l in text.splitlines() if l.startswith('FAIL')]
            if want == 'pass':
                good = made == 0 and code == 0 and 'README.md' not in copied and 'logo.svg' in copied and (not what or what in copied)
            elif want == 'fail':
                good = code == 1 and any(what in l for l in fails)
            elif want == 'note':
                good = code == 0 and any(l.startswith('NOTE') and what in l for l in text.splitlines())
            elif want == 'linked':   # one link, the clean one, no private key, and the check passes with no note on it
                page = read(os.path.join(out, 'page.html'))
                good = (linked[-1] == 0 and code == 0 and page.count('<meta name="artifact-link"') == 1
                        and f'content="{what}"' in page and 'sk=' not in page and 'none is written' not in text)
            elif want == 'stripped':   # no comment left, every // and /* that isn't one kept, and both scripts still run
                app, page = read(os.path.join(out, 'app.js')), read(os.path.join(out, 'page.html'))
                inline = re.findall(r'<script>(.*?)</script>', page, re.S)[-1]
                kept = ['/*! lib 1.0 | MIT licence */', '"https://example.org//x"', '/\\/\\//g', '/[/]/', "`a // b ${'/*'} c`", '4 / 2',
                        '/"/.test(site)']
                good = (made == 0 and code == 0 and 'private note' not in app + page and all(k in app for k in kept)
                        and '"a//b"' in inline and "'/* kept */'" in inline and parses(app, work) and parses(inline, work))
            elif want == 'tidy':   # no comment left in these pages and styles, each /*, // and <!-- that isn't one kept, scripts still run
                texts = {f: read(os.path.join(out, f)) for f in what}
                good = (made == 0 and code == 0 and not any('private note' in t for t in texts.values())
                        and all(k in texts[f] for f, ks in what.items() for k in ks)
                        and all(parses(js, work) for t in texts.values() for js in re.findall(r'<script>(.*?)</script>', t, re.S)))
            elif want == 'makefail':
                good = made == 1 and any(what in l for l in fails)
            elif want == 'refused':
                good = linked == [1] and '<meta name="artifact-link"' not in read(os.path.join(out, 'page.html'))
            else:
                good = (what in copied) == (want == 'with')
            ok &= good
            print('PASS' if good else 'BROKEN', name, '' if good else '\n' + text)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print('Every check caught its planted fault.' if ok else 'A check missed its planted fault: fix the check.')
    return 0 if ok else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    vals = lambda flag: [a[i + 1] for i, x in enumerate(a) if x == flag and i + 1 < len(a)]
    if a[:1] == ['make'] and len(a) >= 3:
        sys.exit(make(a[1], a[2], vals('--also'), '--paths-read' in a))
    if a[:1] == ['check'] and len(a) >= 2:
        sys.exit(check(a[1], vals('--term'), phone='--no-phone' not in a, images_seen='--images-seen' in a))
    if a[:1] == ['link'] and len(a) == 3:
        sys.exit(link(a[1], a[2]))
    if a == ['prove']:
        sys.exit(prove())
    sys.exit(__doc__)
