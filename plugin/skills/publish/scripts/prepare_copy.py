#!/usr/bin/env python3
"""Makes the copy of a finished HTML page that gets published as a Claude Artifact, and checks that copy
against the Artifact rules. Standard library only; the user's own files are only ever read.

    python3 -I prepare_copy.py make <page.html> <copy folder> [--also FILE ...] [--paths-read] [--fit-width]
        Copies the page and exactly the local files it loads (images, styles, scripts, data, linked pages)
        into the copy folder at the same relative paths, and drops the page's own document skeleton
        (doctype, html, head and body tags), which the Artifact page adds itself; the html and body tags'
        classes go back on through a first-line script. Prints the file list.
        Rebuilt from the originals each time: an earlier copy in that folder is replaced.
        When code builds a file path from pieces, it fails until run again with --also <file> for each file
        that code can load, and --paths-read. An --also path is looked for beside the page, then from the current
        folder. One from outside the page's folder fails, as any other file from outside it does, and is not
        copied. Comments are ignored, and dropped from the copy's pages, SVG and XML files, styles and scripts, inline ones and style= and on*= values too; a <!-- or /* that is text (in
        a title, a textarea, an attribute's value) stays. What may hold comments that can't be taken out safely
        fails. --fit-width scales a page laid out for paper down to the screen's width on a narrow screen.
    python3 -I prepare_copy.py check <copy folder> [--term TEXT ...] [--images-seen] [--no-phone]
        Checks the copy. FAIL lines stop the publish; NOTE lines are said to the user. --term names
        something the folder's watch-out list keeps confidential; every text file going out is searched,
        a figure in any written form (4,213 / 4213 / 4 213), and base64 text written into a page, decoded. Images
        (files, and base64 images, PDFs and downloads in a page) can't be searched: with a --term, it fails until --images-seen says each
        one was looked at; fonts don't count. A data file (or data written into a script: records, a table of rows
        or CSV text) with one row per person fails.
        The phone check renders the page 375 pixels wide in headless Chrome, Edge or Chromium (CHROME=/path wins, then
        Playwright's headless shell);
        --no-phone for a page made only for paper. Exit 1 on any FAIL.
    python3 -I prepare_copy.py link <copy folder> <artifact link>
        Writes the page's own Artifact link into the copy's main page, as <meta name="artifact-link">, for a
        page that reads it (the interactive deck opens its presenter view from it). Only a claude.ai Artifact
        link is taken, without its ? or # part. Replaces a link written before. Run it after the first
        publish, and before every publish after that (make starts the copy afresh); then publish to that link.
    python3 -I prepare_copy.py prove
        Plants each fault in a scratch page and confirms its check fails (and a clean page passes)."""
import base64, glob, html, io, json, os, re, shutil, subprocess, sys, tempfile, traceback
from pathlib import Path

MARK = '.publish-copy'   # written into every copy folder (JSON: the main page, code-built paths, extra files)
SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.publish-copy'}
SKIP_FILES = re.compile(r'^(README.*|CLAUDE\.md|\.DS_Store|.*\.(py|sh|pyc|log))$', re.I)
TEXT_EXT = ('.html', '.htm', '.js', '.mjs', '.jsx', '.ts', '.tsx', '.css', '.json', '.csv', '.tsv', '.txt', '.svg', '.xml', '.md')
DATA_EXT = ('.json', '.csv', '.tsv', '.txt', '.xml', '.md')
SCRIPT_HOSTS = ('https://cdnjs.cloudflare.com/', 'https://cdn.jsdelivr.net/npm/', 'https://unpkg.com/',
                'https://cdn.tailwindcss.com', 'https://code.jquery.com/')
STYLE_HOSTS = ('https://fonts.googleapis.com/',)
OK_OTHER_HOSTS = ('https://fonts.gstatic.com/',)
MB = 1024 * 1024
FONT_EXT = ('.woff', '.woff2', '.ttf', '.otf', '.eot')   # a font draws the page's own text, which is searched
# A file written into a page as base64: the confidential search reads its text, decoded, when it has any.
TEXT_KIND = re.compile(r'text/|application/(?:json|javascript|ecmascript|xml|xhtml\+xml|ld\+json)$|image/svg', re.I)
FONT_KIND = re.compile(r'font/|application/(?:x-)?font|application/vnd\.ms-fontobject', re.I)
B64_URI = re.compile(r'data:([\w.+-]+/[\w.+-]+)?((?:;[\w.+-]+=[\w.+-]+)*);base64,([A-Za-z0-9+/=\\]*)', re.I)
# A presenter view in a deck's script, as the deck template has had it.
OLD_DECK = re.compile(r'''===?\s*["']presenter["']|[?&#]view=presenter|["']#presenter''')
TEMPLATE_DECK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'guide', 'templates',
                                              'interactive-deck', 'deck.js'))
TEMPLATE_CSS = os.path.join(os.path.dirname(TEMPLATE_DECK), 'deck.css')
# What the template's deck.js shows on a published page (the notice and its buttons, the Presenter view and Full
# screen controls, the "click once" line), each styled only by the template's deck.css. A deck.css from before
# 2.0 lacks some, and they come up as bare browser buttons in the page's corner.
HOSTED_CLASSES = ['toast', 'toast-link', 'toast-copy', 'toast-close', 'controls', 'hint']
# A page laid out for paper: outside its print rules, a width set in paper units (15 cm or more) or at A4 or
# Letter's width in pixels.
PRINT_RULES = re.compile(r'@media[^{]*\bprint\b[^{]*\{(?:[^{}]|\{[^{}]*\})*\}|@page\b[^{]*\{[^}]*\}', re.I)
PAPER = re.compile(r'(?<![\w-])(?:min-|max-)?width\s*:\s*'
                   r'(?:(?:1[5-9]\d|[2-4]\d\d)(?:\.\d+)?mm|(?:1[5-9]|[2-4]\d)(?:\.\d+)?cm|(?:[6-9]|1[0-7])(?:\.\d+)?in|79[345]px|816px)', re.I)
# Where the phone check looks for a browser, as the deck's checks/run.py does: CHROME=/path/to/browser, then
# Playwright's headless shell (headless_shell), then these.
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
SCRIPT_PERSON = re.compile(r'e-?mail(_?addr(ess)?)?$|^(first_?name|last_?name|surname|full_?name|dob|date_?of_?birth|'
                           r'(member|person|respondent|user|customer|patient|employee)_?id)$', re.I)
# A page's own Artifact link, written by link; a page that reads it says so with this name in its scripts.
OWN_LINK_META = re.compile(r'<meta\b[^>]*\bname\s*=\s*["\']artifact-link["\'][^>]*>\s*', re.I)
# only the form tested as a page's own link (#presenter reaches the frame, a link opens a tab);
# a claude.ai/code/artifact/ link is refused until it has been tested the same way
ARTIFACT_URL = re.compile(r'^https://claude\.ai/artifact/[A-Za-z0-9_-]+')
ASSET = r'(?:json|csv|tsv|txt|md|svg|png|jpe?g|gif|webp|avif|mp4|webm|mp3|wav|woff2?|ttf|otf|js|mjs|css|html?)'


def read(p):
    return open(p, encoding='utf-8', errors='replace').read()


def raw_text(p):
    """A file's text, read so that writing it back gives the same bytes, whatever its encoding or line ends."""
    return open(p, encoding='utf-8', errors='surrogateescape', newline='').read()


def write_raw(p, text):
    open(p, 'w', encoding='utf-8', errors='surrogateescape', newline='').write(text)


JS_EXT = ('.js', '.mjs', '.jsx', '.ts', '.tsx')
STRIPPED_EXT = ('.html', '.htm', '.svg', '.xml', '.css', '.js', '.mjs', '.jsx', '.ts', '.tsx', '.md')


def strip_file(text, ext, main=False):
    """One file of the copy without its comments. Returns (text, problems): what may hold comments that
    can't be taken out safely stays as written, and each problem says where."""
    if main or ext in ('.html', '.htm'):
        return strip_page(text)
    if ext in ('.svg', '.xml'):
        return strip_markup(text, xml=True)
    if ext == '.md':   # an HTML comment in Markdown is hidden when it is shown, unless it sits in a code block
        return text, (['a <!-- in it may be a comment, and Markdown can\'t be read for sure'] if '<!--' in text else [])
    try:
        if ext == '.css':
            return strip_css_comments(text), []
        try:
            body = strip_js_comments(text)
        except ValueError as e:   # JSX, TypeScript generics: fine when nothing in it could be a comment
            if unsure_comments(text):
                raise e
            return text, []
        if ext in ('.js', '.mjs') and not still_parses(text, body, ext == '.mjs'):
            raise ValueError('with them out it no longer parses')
        return body, []
    except ValueError as e:
        return text, [str(e)]


def strip_comments(text, kind):
    """Comments name old files and private notes; neither decides what the page loads. A quick version for
    finding a script's or style's files; pages and SVG files are read with strip_markup."""
    if kind in ('.html', '.htm', '.svg', '.xml'):
        text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    if kind in ('.html', '.htm', '.js', '.mjs', '.jsx', '.ts', '.tsx', '.css'):
        text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    if kind in ('.html', '.htm', '.js', '.mjs', '.jsx', '.ts', '.tsx'):
        text = re.sub(r'(?m)(^|[\s;{}>])//[^\n]*', r'\1', text)
    return text


JS_WORD = re.compile(r'[\w$\u0080-￿]+')
REGEX_AFTER_WORDS = {'return', 'typeof', 'instanceof', 'in', 'of', 'new', 'delete', 'void', 'throw', 'case', 'do',
                     'else', 'yield', 'await', 'default'}


def strip_js_comments(src, code_only=False):
    """The script without its // and /* */ comments, reading strings, template literals and regular
    expressions as JavaScript does, so a // inside one stays. Raises ValueError, with the line, wherever it
    can't be sure (an unclosed string, a / that could start a pattern or divide, markup in a script).
    With code_only, what's inside strings, patterns and template text goes too, so every word and brace left
    is code. A string that is just a storage's name stays, since window[…] may be given it, unless it is
    only asked about ("localStorage" in window)."""
    out, i, n = [], 0, len(src)
    last = ''          # the last thing read: '' at the start, a punctuator, 'word' (a keyword before a pattern) or 'value'
    braces = []        # one count per ${ } open inside a template literal
    parens, prev_word = [], ''   # whether each open ( follows if, while, for or with; the last word read
    line = lambda k: src.count('\n', 0, k) + 1
    keep = lambda text, end: (text if not code_only else
                              f' {text[1:-1]} ' if STORAGE.fullmatch(text[1:-1]) and not re.match(r'\s*in\b', src[end:end + 50]) else '""')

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
            if src.startswith('/*!', i) and not code_only:   # a library's licence banner stays: its licence asks for it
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
            out.append(keep(src[i:j + 1], j + 1)); i = j + 1; last = 'value'
        elif c == '`' or (c == '}' and braces and braces[-1] == 0):
            if c == '}':
                braces.pop()
            j, closed = template(i + 1)
            if code_only and not (c == '`' and closed):   # the braces of its ${ } are code, its text isn't
                out.append(('}' if c == '}' else '') + ('""' if closed else '""{'))
            else:
                out.append(keep(src[i:j], j))
            i = j
            if closed:
                last = 'value'
            else:
                braces.append(0); last = '{'
        elif c == '/':
            end = regex_end(i)
            if last == '}' and end is not None or last not in ('value', ')', ']', '}'):
                if end is None:
                    raise ValueError(f'line {line(i)}: a regular expression is never closed on its line')
                out.append('""' if code_only else src[i:end]); i = end; last = 'value'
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


STORAGE = re.compile(r'(?<![\w$])(?:localStorage|sessionStorage)(?![\w$])')
TRY_OR_BRACE = re.compile(r'(?<![\w$.])(try)\s*\{|[{}]|' + STORAGE.pattern)


def storage_unguarded(src):
    """Whether a script reads or writes browser storage anywhere but inside the braces of a try that has a
    catch. It goes by where the code is written: a callback that a try sets up for later counts as inside it."""
    try:
        code = strip_js_comments(src, code_only=True)
    except ValueError:   # JSX, TypeScript: its braces as written; ones that don't pair up leave storage unguarded
        code = src
    blocks = [[False, False]]   # the script itself, then each open { : whether a try opened it, storage seen in it
    for m in TRY_OR_BRACE.finditer(code):
        if m.group(0) == '}':
            if len(blocks) > 1:
                is_try, used = blocks.pop()
                if used and not (is_try and re.match(r'\s*catch\b', code[m.end():m.end() + 200])):
                    blocks[-1][1] = True
        elif m.group(0).endswith('{'):
            blocks.append([bool(m.group(1)), False])
        else:
            blocks[-1][1] = True
    return any(used for _, used in blocks)


JS_TYPES = ('', 'text/javascript', 'application/javascript', 'module', 'text/ecmascript', 'application/ecmascript')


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


def data_shapes(text):
    """Data written as plain values in a script or a JSON file. Returns (records, tables, csvs): records counts
    each set of fields seen on an object whose values are all plain ({ email: "a@b.c", tags: ["x"] }, nested
    values too); tables and csvs are (column names, row count) for an array of rows whose first row names the
    columns ([["email", "visits"], ["a@b.c", 3]]) and for CSV text in a string ("email,visits\\na@b.c,3"); emails
    are the email addresses written as values inside an array (a row of a list). JSON text in a string is read too."""
    records, tables, csvs, emails = {}, [], [], set()
    stack = []   # one frame per open { [ (: [kind, keys, plain so far, items, a key comes next]
    n, i = len(text), 0
    escapes = {'n': '\n', 't': '\t', 'r': '\r'}

    def code():   # something other than a plain value: the open object or array isn't data
        if stack:
            stack[-1][2] = False

    def value(v):
        if stack:
            stack[-1][3].append(v)

    def a_string(s):
        if '\n' in s.strip('\n'):
            lines = [l for l in s.strip('\n').split('\n') if l.strip()]
            head = [c.strip().strip('"') for c in re.split(r'[,\t]', lines[0])]
            if len(lines) >= 2 and len(head) >= 1 and all(re.fullmatch(r'[\w .-]+', c) for c in head):
                csvs.append((tuple(head), len(lines) - 1))
        if EMAIL.fullmatch(s.strip()) and any(f[0] == '[' for f in stack):
            emails.add(s.strip().lower())
        if s.strip()[:1] in ('[', '{') and len(s) < 20 * MB:   # JSON.parse(`[...]`)
            r, t, c, e = data_shapes(s)
            for k, v in r.items():
                records[k] = records.get(k, 0) + v
            tables.extend(t); csvs.extend(c); emails.update(e)
        value(('str', s))

    key_colon, double_colon = re.compile(r'\s*:'), re.compile(r'\s*::')
    while i < n:
        c = text[i]
        if c.isspace() or c == ',' and not stack:
            i += 1; continue
        if text.startswith('//', i):
            j = text.find('\n', i); i = n if j < 0 else j; continue
        if text.startswith('/*', i):
            j = text.find('*/', i + 2); i = n if j < 0 else j + 2; continue
        if c in '"\'`':
            j, buf = i + 1, []
            while j < n and text[j] != c and (c == '`' or text[j] != '\n'):
                if text[j] == '\\' and j + 1 < n:
                    buf.append(escapes.get(text[j + 1], text[j + 1])); j += 2; continue
                if c == '`' and text.startswith('${', j):
                    break
                buf.append(text[j]); j += 1
            if j >= n or text[j] != c:   # not a string after all (a pattern, a template with ${}): code
                code(); i += 1; continue
            s, i = ''.join(buf), j + 1
            m = key_colon.match(text, i)
            if m and stack and stack[-1][0] == '{' and stack[-1][4]:
                stack[-1][1].append(s); stack[-1][4] = False; i = m.end()
            else:
                a_string(s)
            continue
        w = JS_WORD.match(text, i)
        if w or re.match(r'-\.?\d|\.\d', text[i:i + 3]):
            if not w or c == '-':
                w = re.compile(r'-?[\w.]+').match(text, i)
            word, i = w.group(0), w.end()
            m = key_colon.match(text, i)
            if m and stack and stack[-1][0] == '{' and stack[-1][4] and not double_colon.match(text, i):
                stack[-1][1].append(word); stack[-1][4] = False; i = m.end()
            elif re.fullmatch(r'-?\.?\d[\w.]*|true|false|null|undefined|NaN|Infinity', word):
                value(('lit', word))
            else:
                code()
            continue
        if c in '{[(':
            stack.append([c, [], c != '(', [], True]); i += 1; continue
        if c in '}])':
            if not stack:
                i += 1; continue
            kind, keys, plain, items, _ = stack.pop()
            i += 1
            if kind == '{' and plain and keys:
                fields = tuple(sorted(keys))
                records[fields] = records.get(fields, 0) + 1
                value(('obj', fields))
            elif kind == '[' and plain:
                rows = [v for v in items if v[0] == 'arr']
                if len(items) >= 2 and items[0][0] == 'arr' and items[0][1] and len(rows) == len(items):
                    tables.append((items[0][1], len(items) - 1))
                value(('arr', tuple(v[1] for v in items) if items and all(v[0] == 'str' for v in items) else ()))
            else:
                code()
            continue
        if c == ',' and stack[-1][0] == '{':
            stack[-1][4] = True
        elif c != ',':
            code()
        i += 1
    return records, tables, csvs, emails


EMAIL = re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+')
CONTACT = re.compile(r'^(name|full_?name|phone|mobile|tel|address|street|postcode|zip(_?code)?)$', re.I)


def person_column(c):
    """Whether a field or column name says the rows are people."""
    c = c.strip().strip('"').replace(' ', '_')
    return bool(PERSON_COLUMNS.match(c) or SCRIPT_PERSON.search(c))


def person_fields(text, least=2):
    """The fields that make data written in a script or JSON file one row per person: two (least) or more records
    with a field that names a person, or two contact fields (a name and a phone); a table or CSV text whose
    columns name a person; or two or more email addresses in a list."""
    records, tables, csvs, emails = data_shapes(text)
    norm = lambda c: c.strip().strip('"').replace(' ', '_')
    found = set()
    for fields, count in records.items():
        if count >= least and (any(SCRIPT_PERSON.search(norm(f)) for f in fields) or sum(bool(CONTACT.match(norm(f))) for f in fields) >= 2):
            found |= {f for f in fields if person_column(f)}
    for head, rows in tables + csvs:
        if rows >= 1 and any(SCRIPT_PERSON.search(norm(c)) for c in head):
            found |= {c for c in head if person_column(c)}
    if len(emails) >= 2:
        found.add('email addresses')
    return found, records, tables, csvs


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


TAG_NAME = re.compile(r'<(/?)([A-Za-z][^\s/>]*)')
TAG_ATTR = re.compile(r'''([^\s"'<>/=][^\s"'<>/=]*)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?''')
# Handlers a browser runs as JavaScript; another attribute that starts with "on" (one=, only=) is text.
HANDLER = re.compile(r'^on(?:click|dblclick|auxclick|contextmenu|mouse\w*|pointer\w*|touch\w*|key\w*|drag\w*|drop|wheel|'
                     r'scroll\w*|focus\w*|blur|input|beforeinput|change|submit|reset|invalid|select\w*|load\w*|unload|'
                     r'beforeunload|error|abort|resize|hashchange|popstate|message\w*|storage|toggle|beforetoggle|'
                     r'animation\w*|transition\w*|play\w*|pause|ended|timeupdate|volumechange|seek\w*|canplay\w*|'
                     r'durationchange|ratechange|copy|cut|paste|begin(?:event)?|end(?:event)?|repeat(?:event)?|activate|'
                     r'show|close|cancel|fullscreen\w*|visibilitychange|pageshow|pagehide|online|offline|print|'
                     r'beforeprint|afterprint)$', re.I)
SHOWN_AS_WRITTEN = ('title', 'textarea', 'xmp', 'plaintext')   # what's inside is text: a <!-- or /* there is shown


def parse_tag(text, k):
    """The tag starting at k: (closing, name, [(name, value, value start, value end, quote)], end), or None when
    there's no tag there. A > inside a quoted value doesn't end the tag."""
    m = TAG_NAME.match(text, k)
    if not m:
        return None
    i, attrs, n = m.end(), [], len(text)
    while i < n:
        while i < n and (text[i].isspace() or text[i] == '/'):
            i += 1
        if i >= n:
            return None
        if text[i] == '>':
            return m.group(1) == '/', m.group(2).lower(), attrs, i + 1
        a = TAG_ATTR.match(text, i)
        if not a:
            i += 1; continue
        g = 2 if a.group(2) is not None else 3 if a.group(3) is not None else 4 if a.group(4) is not None else 0
        attrs.append((a.group(1).lower(), a.group(g) if g else None, a.start(g) if g else a.end(),
                      a.end(g) if g else a.end(), '"' if g == 2 else "'" if g == 3 else ''))
        i = a.end()
    return None


def attr(attrs, name):
    """An attribute's value as written ('' when it has none), or None when the tag hasn't got it."""
    for a in attrs:
        if a[0] == name:
            return a[1] or ''
    return None


def script_type(attrs):
    return (attr(attrs, 'type') or '').strip().lower()


def strip_handler_or_style(name, raw):
    """A style= or on*= value without its comments, written back as the page wrote values. Raises ValueError
    wherever it can't be sure."""
    if not (re.search(r'/\*', raw) if name == 'style' else re.search(r'/[/*]', raw)):
        return raw
    if re.search(r'&[A-Za-z][A-Za-z0-9]*(?![A-Za-z0-9;])', raw):   # browsers and Python read this & differently
        raise ValueError('an & in it that may or may not be read as a character')
    val = html.unescape(raw)
    if name == 'style':
        new = strip_css_comments(val)
    else:
        new = strip_js_comments(val)
        if not still_parses('(function (event) {\n' + val + '\n})', '(function (event) {\n' + new + '\n})'):
            raise ValueError('with its comments out it no longer parses')
    return raw if new == val else new


def write_value(new, quote):
    if quote:
        return new.replace('&', '&amp;').replace(quote, '&quot;' if quote == '"' else '&#39;')
    return '"' + new.replace('&', '&amp;').replace('"', '&quot;') + '"'


def unsure_comments(body):
    """Whether text in a language this script can't read holds something that may be a comment: a //, /* or
    <!-- outside a double-quoted string and a web address. A ' may be an apostrophe, so it pairs nothing."""
    body = re.sub(r'''"(?:[^"\\\n]|\\.)*"''', '', body)
    body = re.sub(r'''\b[A-Za-z][\w+.-]*://[^\s"'<>]*''', '', body)
    return bool(re.search(r'//|/\*|<!--', body))


JS_LIKE = re.compile(r'^(?:text/(?:babel|jsx|typescript|tsx)|x-shader/[\w-]+|text/x-(?:vertex|fragment)-shader)$')


def strip_script(attrs, body):
    """A script element's text without its comments (scripts typed as data or templates stay as written).
    Takes the tag's parsed attributes."""
    if attr(attrs, 'src') is not None:   # a script with a src never runs its own text, which still ships
        return body if not re.search(r'//|/\*|<!--', body) else ''
    t = script_type(attrs)
    if t not in JS_TYPES:
        if re.search(r'template|html', t):   # markup kept for later: its HTML comments go as the page's do
            body, problems = strip_page(body)
            if problems:
                raise ValueError(problems[0])
            return body
        if re.search(r'json|importmap|speculationrules', t):
            return body   # data, which holds no comments
        if JS_LIKE.match(t):   # JSX, TypeScript and shaders comment as JavaScript does
            try:
                return strip_js_comments(body)
            except ValueError:
                pass
        if unsure_comments(body):
            raise ValueError(f'its type, {t}, isn\'t plain JavaScript, so a // or /* in it can\'t be read for sure')
        return body
    stripped = strip_js_comments(body)
    if not still_parses(body, stripped, t == 'module'):
        raise ValueError('with its comments out it no longer parses')
    return stripped


def strip_style(attrs, body):
    """A style element's text without its comments. Takes the tag's parsed attributes."""
    t = script_type(attrs)
    if t not in ('', 'text/css'):
        if '/*' not in body:
            return body
        raise ValueError(f'a style of type {t}, which can\'t be read as plain CSS')
    return strip_css_comments(body)


def strip_xml_text(tag, body):
    """An SVG style's or script's text, read as XML: its <!-- --> comments go, and the CSS or JavaScript
    comments in its text and CDATA sections."""
    parts = re.split(r'(<!\[CDATA\[.*?\]\]>|<!--.*?-->)', body, flags=re.S)
    strip = strip_css_comments if tag == 'style' else strip_js_comments
    out = []
    for p in parts:
        if p.startswith('<!--'):
            continue
        cdata = p.startswith('<![CDATA[')
        inner = p[9:-3] if cdata else p
        if not cdata and '&' in inner and re.search(r'/[/*]', inner):
            raise ValueError(f'an SVG {tag} whose text has an & beside what may be a comment')
        if '<' in inner and not cdata:
            raise ValueError(f'an SVG {tag} with markup in it')
        inner = strip(inner)
        out.append('<![CDATA[' + inner + ']]>' if cdata else inner)
    return ''.join(out)


def strip_markup(text, xml=False):
    """The page (or, with xml, an SVG or XML file) without its comments: HTML comments, comments in each
    script and style, and in style= and on*= values. A <!-- or /* that is text stays: in a title or
    textarea, in an attribute's value, or in a CDATA section. Returns (text, problems): what can't be taken
    out safely stays as written, and each problem says where."""
    out, problems, i, n = [], [], 0, len(text)
    foreign = 0   # inside an inline <svg> or <math>, which a page reads as XML: a title there is markup
    at = lambda k: text.count('\n', 0, k) + 1
    while True:
        k = text.find('<', i)
        if k < 0:
            out.append(text[i:]); break
        out.append(text[i:k])
        if text.startswith('<!--', k):
            # HTML ends a comment as a browser does: <!--> and <!---> at once, else at --> or --!>
            j = re.compile(r'.*?-->', re.S).match(text, k + 4) if xml else re.compile(r'->|>|.*?--!?>', re.S).match(text, k + 4)
            if not j:
                problems.append(f'line {at(k)}: a comment is never closed')
                out.append(text[k:]); break
            i = j.end(); continue
        if xml and (text.startswith('<![CDATA[', k) or text.startswith('<?', k) or text.startswith('<!', k)):
            end = {'<![CDATA[': ']]>', '<?': '?>'}
            close = next((e for s, e in end.items() if text.startswith(s, k)), '>')
            if text.startswith('<!DOCTYPE', k) and '[' in text[k:text.find('>', k)]:
                close = ']>'
            j = text.find(close, k)
            if j < 0:
                out.append(text[k:]); break
            out.append(text[k:j + len(close)]); i = j + len(close); continue
        tag = parse_tag(text, k)
        if not tag:
            out.append('<'); i = k + 1; continue
        closing, name, attrs, end = tag
        rebuilt, pos = [], k
        for aname, val, vs, ve, quote in attrs:
            if val is None or not (aname == 'style' or HANDLER.match(aname)):
                continue
            try:
                new = strip_handler_or_style(aname, val)
            except ValueError as e:
                problems.append(f'the {aname}= of a <{name}>, line {at(k)}: {e}'); continue
            if new != val:
                rebuilt += [text[pos:vs], write_value(new, quote)]; pos = ve
        out.append(''.join(rebuilt) + text[pos:end])
        i = end
        if not xml and name in ('svg', 'math'):
            foreign = max(0, foreign - 1) if closing else foreign + (text[end - 2:end] != '/>')
        if closing or text[end - 2:end] == '/>' and (xml or foreign):
            continue
        raw = name in ('script', 'style') or (not xml and not foreign and name in SHOWN_AS_WRITTEN)
        if not raw:
            continue
        close = re.compile(r'</' + re.escape(name) + r'\b[^>]*>', re.I).search(text, end)
        if not close:
            problems.append(f'line {at(k)}: a <{name}> is never closed')
            out.append(text[end:]); break
        body = text[end:close.start()]
        if name in ('script', 'style'):
            try:
                body = strip_xml_text(name, body) if xml or foreign else (strip_script if name == 'script' else strip_style)(attrs, body)
            except ValueError as e:   # its line counted in the page, not the script
                w = re.match(r'line (\d+): (.*)', str(e), re.S)
                where, why = (int(w.group(1)) + at(end) - 1, w.group(2)) if w else (at(k), str(e))
                problems.append(f'an inline {name}, line {where}: {why}')
        out.append(body + close.group(0))
        i = close.end()
    return ''.join(out), problems


def strip_page(text):
    """The page without its comments (see strip_markup). Returns (page, problems)."""
    return strip_markup(text)


def scripts_in(text):
    """Each script element in a page: (its parsed attributes, its text)."""
    done = 0
    for m in re.finditer(r'<script\b', text, re.I):
        tag = parse_tag(text, m.start()) if m.start() >= done else None   # not text inside a script
        if not tag:
            continue
        close = re.compile(r'</script\b[^>]*>', re.I).search(text, tag[3])
        if close:
            done = close.end()
            yield tag[2], text[tag[3]:close.start()]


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


def inside(path, base):
    """Where an existing file sits in the folder base, or None when it isn't in it. Compares folders, not
    their names, so a path through a link (a Mac's /tmp) or in other capitals still counts."""
    parts, folder = [os.path.basename(path)], os.path.dirname(path)
    while not os.path.samefile(folder, base):
        if folder == os.path.dirname(folder):
            return None
        parts.insert(0, os.path.basename(folder)); folder = os.path.dirname(folder)
    return os.path.join(*parts)


def needed_files(page, also=()):
    """The page plus every local file it (or a file it loads) points at, relative to the page's folder.
    Returns (files, outside, missing, built): outside are references, and also files, that leave the page's
    folder; built are the places code builds a path."""
    base = os.path.dirname(os.path.abspath(page))
    todo, seen, outside, missing, built = [os.path.abspath(page)], [], set(), set(), []
    for a in also:   # beside the page first, then from the folder the command runs in
        tried = list(dict.fromkeys(os.path.normpath(os.path.join(d, a)) for d in (base, os.getcwd())))
        f = next((t for t in tried if os.path.isfile(t)), None)
        rel = inside(f, base) if f else None
        if rel:
            todo.append(os.path.join(base, rel))
        elif f:
            outside.add(f)
        else:
            missing.add(f'{a} (tried {" and ".join(tried)})')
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
        text = strip_markup(read(f), ext in ('.svg', '.xml'))[0] if ext in ('.html', '.htm', '.svg') else strip_comments(read(f), ext)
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


SKELETON = [r'<!doctype[^>]*>', r'</?html(?![\w-])[^>]*>', r'</?head(?![\w-])[^>]*>', r'</?body(?![\w-])[^>]*>',   # not <body-text>
            r'<meta\s+charset[^>]*>', r'<meta\s+name=["\']viewport["\'][^>]*>']


RAW_SPANS = re.compile(r'<(script|style|textarea|title|template)\b.*?</\1\s*>', re.I | re.S)


def drop_skeleton(text):
    """The page without its skeleton. Returns (page, the html and body tags' attributes that are lost with it,
    those that have to come back by a script as (what it was, the script), the html tag's classes and the body
    tag's classes, which a first-line script adds back)."""
    lost, scripts, classes, body_classes = [], [], [], []
    raw = [m.span() for m in RAW_SPANS.finditer(text)]   # a <html> in a script's string is text
    for m in re.finditer(r'<(?:html|body)(?![\w-])', text, re.I):   # a custom element such as <body-text> stays
        if any(a <= m.start() < b for a, b in raw):
            continue
        tag = parse_tag(text, m.start())
        for name, val, *_ in (tag[2] if tag else []):
            if tag[1] == 'html' and name == 'lang':   # the Artifact page sets its own
                continue
            if name == 'class':
                (classes if tag[1] == 'html' else body_classes).extend((val or '').split())
            elif re.fullmatch(r'on[a-z]+', name):
                if (val or '').strip():   # an empty one does nothing
                    scripts.append((f'code ({name}) that on a wrapper may never run', as_script(tag[1], name, html.unescape(val))))
            elif tag[1] == 'html' and name == 'data-theme' and val:
                scripts.append((f'a theme (data-theme="{val}"), which is also how a viewer\'s own choice inside Claude arrives, so it is only '
                                f'ever set where there is none', THEME_DEFAULT % json.dumps(html.unescape(val)).replace('<', '\\u003c')))
            else:
                lost.append(name if val is None else f'{name}="{val}"')
    parts, i = [], 0
    for a, b in raw + [(len(text), len(text))]:
        outside = text[i:a]
        for pat in SKELETON:
            outside = re.sub(pat, '', outside, flags=re.I)
        parts += [outside, text[a:b]]; i = b
    return ''.join(parts).strip() + '\n', ' '.join(lost), scripts, classes, body_classes


THEME_DEFAULT = ('<script>if (!document.documentElement.hasAttribute("data-theme")) '
                 'document.documentElement.setAttribute("data-theme", %s);</script>')
# The events a body tag's on* attributes hand to the window; every other one belongs to the tag itself.
WINDOW_EVENTS = {'on' + e for e in ('blur error focus load resize scroll afterprint beforeprint beforeunload hashchange languagechange '
                                    'message messageerror offline online pagehide pagereveal pageshow pageswap popstate '
                                    'rejectionhandled storage unhandledrejection unload').split()}
RETURN_COUNTS = {'onbeforeunload', 'onerror', 'onunhandledrejection'}   # of those, where what the code returns does something


def as_script(tag, name, code):
    """An on* attribute's code as a script that runs it as the attribute did: on the window for the events a
    body tag hands to it, and otherwise on the tag itself, where this and return false mean what they did."""
    takes = 'event, source, lineno, colno, error' if name == 'onerror' else 'event'
    run = f'function ({takes}) {{ ' + code.strip().replace('</', '<\\/') + ('\n' if '//' in code else ' ') + '}'   # a last // ends at its line
    if tag == 'html':
        run = f'document.documentElement.{name} = {run};'
    elif name not in WINDOW_EVENTS:   # once the body is there, wherever in the copy the script is put
        run = f'addEventListener("DOMContentLoaded", function () {{ document.body.{name} = {run}; }});'
    elif name in RETURN_COUNTS:
        run = f'window.{name} = {run};'
    else:   # a listener, beside any window.onload the page sets
        run = f'addEventListener("{name[2:]}", {run});'
    return f'<script>{run}</script>'


# Scales the whole page down to the screen's width where the screen is narrower than the page (a page laid out
# for paper), as a first-line script; the page lays itself out as before, then shrinks to fit.
FIT_WIDTH = ("(function () { var r = document.documentElement; function fit() { r.style.zoom = ''; "
             "var w = Math.max(r.scrollWidth, document.body ? document.body.scrollWidth : 0); "
             "r.style.zoom = w > innerWidth + 1 ? String(innerWidth / w) : ''; } "
             "addEventListener('DOMContentLoaded', fit); addEventListener('load', fit); addEventListener('resize', fit); })();")


# Puts the body tag's classes back on the Artifact page's own body, at once when the body is already there
# (the script runs inside it), or as soon as the body is made.
BODY_CLASSES = ("(function () { var c = %s; function add() { if (!document.body) return false; "
                "document.body.classList.add.apply(document.body.classList, c); return true; } "
                "if (!add()) { var o = new MutationObserver(function () { if (add()) o.disconnect(); }); "
                "o.observe(document.documentElement, { childList: true }); } })();")


def first_line_script(classes, fit, body_classes=()):
    """The script make puts first in the copy: the html and body tags' classes back on the page, and the fit
    to width."""
    parts = (['document.documentElement.classList.add(' + ', '.join(json.dumps(c) for c in classes) + ');'] if classes else []) + \
            ([BODY_CLASSES % json.dumps(list(body_classes))] if body_classes else []) + \
            ([FIT_WIDTH] if fit else [])
    return ('<script>' + ' '.join(parts).replace('<', '\\u003c') + '</script>\n') if parts else ''


def make(page, out, also=(), paths_read=False, fit_width=False):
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
        if ext in STRIPPED_EXT or rel == files[0]:   # comments can carry private notes
            before = raw_text(dst)
            body, problems = strip_file(before, ext, rel == files[0])
            kept += [(rel, p) for p in problems]
            if body != before:   # a file with nothing to take out stays byte for byte as it was
                write_raw(dst, body)
    main = os.path.join(out, files[0])
    text, attrs, scripts, classes, body_classes = drop_skeleton(raw_text(main))
    write_raw(main, first_line_script(classes, fit_width, body_classes) + text)
    json.dump({'main': files[0], 'built_paths': [f'{f} line {l}: {s}' for f, l, s in built],
               'paths_read': paths_read, 'fit_width': fit_width}, open(os.path.join(out, MARK), 'w'), indent=1)
    print(f'Copy made in {out}')
    print(f'Page: {files[0]}')
    for rel in files[1:]:
        print(f'With it: {rel}')
    for ref in outside:
        print(f'FAIL loads a file from outside its folder, which can\'t be published with it: {ref}')
    for ref in missing:
        print(f'FAIL points at a file that isn\'t there: {ref}')
    if classes:
        print(f'Its html tag\'s classes ({" ".join(classes)}) are added back by a first-line script, since the html tag goes with the skeleton')
    if body_classes:
        print(f'Its body tag\'s classes ({" ".join(body_classes)}) are added back by a first-line script, since the body tag goes with the skeleton')
    if fit_width:
        print('A first-line script scales the page down to the screen\'s width where the screen is narrower than the page')
    if attrs:
        print(f'FAIL its html or body tag had attributes ({attrs}), now gone with the skeleton: move them onto a wrapper in the copy, '
              f'or set them back on that tag in a script where a style or script looks for them there')
    for was, script in scripts:
        print(f'FAIL its html or body tag, now gone with the skeleton, had {was}: put this script in the copy instead: {script}')
    if built and not paths_read:
        for f, l, s in built:
            print(f'FAIL code builds a file path, so the files it loads can\'t be found by reading: {f} line {l}: {s}')
        print('      Read that code, then run make again with --also <file> for each file it can load, and --paths-read.')
    for where, why in kept:
        print(f'FAIL {where} may hold comments that couldn\'t be taken out safely ({why}), so the copy keeps that part as '
              f'written: take any comments out of the copy by hand before publishing')
    return 1 if (outside or missing or attrs or scripts or (built and not paths_read) or kept) else 0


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
    text = OWN_LINK_META.sub('', raw_text(main))
    write_raw(main, f'<meta name="artifact-link" content="{clean}">\n' + text)
    mark['link'] = clean
    json.dump(mark, open(os.path.join(folder, MARK), 'w'), indent=1)
    print(f'Link written into {mark["main"]}: {clean}')
    print('Now publish the copy again to that same link.')
    return 0


def headless_shell():
    """Playwright's headless shell, when it's installed: unlike the installed Chrome, it never shows in the Dock.
    The newest whole build by its number (chromium_headless_shell-1000 before -999; Playwright writes
    INSTALLATION_COMPLETE into a build's folder once its download finishes, so a cut-short one is skipped),
    from PLAYWRIGHT_BROWSERS_PATH when that is set and holds one, otherwise from all of Playwright's usual folders."""
    def newest(roots):
        builds = [(int(m.group(1)), b) for root in roots for b in glob.glob(os.path.join(root, 'chromium_headless_shell-*'))
                  for m in [re.fullmatch(r'chromium_headless_shell-(\d+)', os.path.basename(b))]
                  if m and os.path.isfile(os.path.join(b, 'INSTALLATION_COMPLETE'))]
        for _, build in sorted(builds, reverse=True):
            found = sorted(p for p in glob.glob(os.path.join(build, '*', 'chrome-headless-shell*'))
                           if os.path.basename(p) in ('chrome-headless-shell', 'chrome-headless-shell.exe') and os.path.isfile(p))
            if found:
                return found[0]
        return None
    usual = [os.path.expanduser('~/Library/Caches/ms-playwright'), os.path.expanduser('~/.cache/ms-playwright')]
    if os.environ.get('LOCALAPPDATA'):
        usual.append(os.path.join(os.environ['LOCALAPPDATA'], 'ms-playwright'))
    chosen = os.environ.get('PLAYWRIGHT_BROWSERS_PATH')
    return (newest([chosen]) if chosen else None) or newest(usual)


def browser():
    """The browser the phone check runs, or None when none is found."""
    env = os.environ.get('CHROME')
    if env and os.path.exists(env):
        return env
    shell = headless_shell()
    if shell:
        return shell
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
                              '--virtual-time-budget=6000', '--dump-dom', Path(wrapper).as_uri()],   # a # or ? in a folder's name, escaped
                             capture_output=True, encoding='utf-8', errors='replace', timeout=60).stdout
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


def decoded(m):
    """A base64 data: address as the text it holds: decoded when its type is text, else nothing (an image is
    looked at instead)."""
    if not TEXT_KIND.match(m.group(1) or 'text/plain'):
        return 'data:,'
    try:
        return base64.b64decode(re.sub(r'[\s\\]', '', m.group(3)) + '==', validate=False).decode('utf-8', 'replace')
    except ValueError:
        return 'data:,'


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


# The page's own background: a rule whose selector styles html, :root or body itself, with a background
# declaration. Not a custom element such as <body-text>, not something inside body, not body::before, not
# a value that only names one (var(--background)). A rule inside @media or @layer counts, and so does a
# selector that names the page inside :is() or :where() (:where(body), :is(html, .x)); what sits inside
# :has(), :not(), [attribute values] and quotes never counts, and never splits the selector.
INNER_RULE = re.compile(r'(?:^|(?<=[{};]))([^{};]*)\{([^{}]*)\}')   # starts only after a { } or ;, so a long run stays linear
PAGE_TYPE = re.compile(r'(?:html|body)(?![\w-])', re.I)
ROOT = re.compile(r':root(?![\w-])', re.I)
PSEUDO_ELEMENT = re.compile(r'::|:(?:before|after|first-line|first-letter)(?![\w-])', re.I)
WRAPPER = re.compile(r':(?:is|where|matches|-webkit-any)\($', re.I)
BACKGROUND = re.compile(r'(?:^|[;\s])background(?:-color|-image)?\s*:', re.I)


def top_level(sel):
    """Each character of a selector with whether it sits at the top: outside (), [] and quotes."""
    depth, quote, k = 0, None, 0
    while k < len(sel):
        c = sel[k]
        if quote:
            if c == '\\':
                yield k, c, False
                k += 1
                if k < len(sel):
                    yield k, sel[k], False
            elif c == quote:
                quote = None
                yield k, c, False
            else:
                yield k, c, False
        elif c in '"\'':
            quote = c
            yield k, c, False
        elif c in '([':
            yield k, c, depth == 0
            depth += 1
        elif c in ')]':
            depth = max(0, depth - 1)
            yield k, c, depth == 0
        else:
            yield k, c, depth == 0
        k += 1


def split_top(sel, seps):
    """The selector cut at each top-level character in seps."""
    parts, start = [], 0
    for k, c, top in top_level(sel):
        if top and c in seps:
            parts.append(sel[start:k])
            start = k + 1
    return parts + [sel[start:]]


def styles_page(sel, depth=0):
    """Whether this one selector (no top-level commas) styles html, :root or body itself."""
    if depth > 8:          # :is() inside :is() eight deep: no page writes that
        return False
    subject = [x for x in split_top(sel.strip(), ' \t\n\r\f>+~') if x.strip()]
    if not subject:
        return False
    compound = subject[-1].strip()
    # the compound's own text, with every (...) and [...] left out; the wrappers kept to look inside
    flat, wrappers, opened = [], [], None
    for k, c, top in top_level(compound):
        if top and c == '(' and opened is None:
            opened = k
            if WRAPPER.search(compound[max(0, k - 12):k + 1]):
                wrappers.append(k)
        elif top and c == ')' and opened is not None:
            if opened in wrappers:
                wrappers[wrappers.index(opened)] = (opened + 1, k)
            opened = None
        elif top and opened is None and c not in '[]':
            flat.append(c)
        elif not top and opened is None:
            flat.append(' ')   # inside [...]: a gap, never a name
    flat = ''.join(flat)
    if PSEUDO_ELEMENT.search(flat):
        return False
    if PAGE_TYPE.match(flat) or ROOT.search(flat):
        return True
    return any(isinstance(w, tuple) and any(styles_page(x, depth + 1) for x in split_top(compound[w[0]:w[1]], ','))
               for w in wrappers)


def paints_page(css):
    for selectors, declarations in INNER_RULE.findall(css):
        if BACKGROUND.search(declarations) and any(styles_page(s) for s in split_top(selectors, ',')):
            return True
    return False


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
    # 0. No comments left: what make couldn't take out, or anything put into the copy since.
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        if ext in STRIPPED_EXT or f == main:
            text = raw_text(os.path.join(folder, f))
            body, problems = strip_file(text, ext, f == main)
            fails += [f'{f} may hold comments that couldn\'t be taken out safely ({p}): take any out of the copy by hand, '
                      f'after the last make (make starts the copy afresh)' for p in problems]
            if not problems and body != text:
                fails.append(f'{f} still holds comments: make the copy again, or take them out by hand')
    texts = {f: read(os.path.join(folder, f)) for f in files if f.endswith(TEXT_EXT)}
    page = texts[main]
    css = ''.join(texts[f] for f in texts if f.endswith('.css')) + ''.join(
        re.findall(r'<style[^>]*>(.*?)</style>', ''.join(texts[p] for p in pages), re.S | re.I))
    js = ''.join(texts[f] for f in texts if f.endswith(JS_EXT)) + ''.join(
        re.findall(r'<script[^>]*>(.*?)</script>', ''.join(texts[p] for p in pages), re.S | re.I))

    # 1. The main page carries no skeleton; any other linked page keeps its own (it is served without one).
    if re.search(r'<!doctype|<(?:html|head|body)(?![\w-])', RAW_SPANS.sub('', page), re.I):   # not text in a script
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
    if not paints_page(css):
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
    searched = {f: B64_URI.sub(decoded, s) for f, s in texts.items()}   # a base64 file inside a page: its text, if it has any
    for t in terms:
        pat = term_pattern(t)
        for f, s in searched.items():
            n = len(pat.findall(s))
            if n:
                fails.append(f'"{t}", which the watch-out list keeps confidential, appears {n} time(s) in {f}')
    unread = [f for f in files if not f.endswith(TEXT_EXT + FONT_EXT)]
    unread += [f'the files written into {f} as base64 (images, PDFs, downloads)' for f, s in texts.items()
               if any(not TEXT_KIND.match(k) and not FONT_KIND.match(k) for k in (m.group(1) or 'text/plain' for m in B64_URI.finditer(s)))]
    if terms and unread and not images_seen:
        fails.append(f'images and other non-text files can\'t be searched; open each one and look, then pass '
                     f'--images-seen: {", ".join(unread[:12])}{" and more" if len(unread) > 12 else ""}')
    data = [f for f in files if f.endswith(DATA_EXT)]
    for f in data:
        if f.endswith(('.csv', '.tsv')):   # the first line names the columns
            person = [c.strip().strip('"') for c in re.split(r'[,\t]', texts[f].split('\n', 1)[0]) if person_column(c)]
        elif f.endswith('.json'):   # records, a table of rows, CSV text in a string, email addresses in a list
            person = sorted(person_fields(texts[f], least=1)[0])   # a data file: even one record about a person
        else:
            person = []
        if person:
            fails.append(f'{f} looks like one row per person (columns: {", ".join(sorted(set(person)))}); it never goes out')
    scripts = {f: texts[f] for f in texts if f.endswith(JS_EXT)}
    scripts.update({f'{p} (its inline scripts)': '\n'.join(   # a script of CSV is read as CSV text
        json.dumps(body) if re.search(r'csv|tab-separated', script_type(attrs)) else body
        for attrs, body in scripts_in(texts[p]) if attr(attrs, 'src') is None) for p in pages})
    for f, s in scripts.items():   # data written into a script: records, a table of rows or CSV text, in plain values
        person, records, tables, csvs = person_fields(s)
        if person:
            fails.append(f'{f} holds data that looks like one row per person (fields: {", ".join(sorted(person))}); it never goes out')
        if person or any(rows >= 2 and len(head) >= 2 for head, rows in tables + csvs) or any(   # a deck's notes have a NOTE of their own
                k >= 3 and not set(keys) <= {'note', 'notes'} for keys, k in records.items()):
            data.append(f)
    if data:
        notes.append(f'these data files go with the page and anyone who opens it can read them: {", ".join(data)}')
    noted = [f for f in texts if f.endswith(JS_EXT) and re.search(r'''\bnotes?\s*["']?\s*:''', texts[f])]
    if noted:
        notes.append(f'speaker notes in {", ".join(noted)} go with the link; anyone who opens it can read them in the page source')
    # 6. A page that reads its own Artifact link has it, and only the one link wrote.
    written = [re.search(r'content\s*=\s*["\']([^"\']*)', t) for t in OWN_LINK_META.findall(page)]
    written = [w.group(1) if w else '' for w in written]
    if any(w != mark.get('link') for w in written) or len(written) > 1:
        fails.append(f'{main} names an Artifact link that link did not write for this copy ({", ".join(written)}); '
                     f'run link with this page\'s own link, which replaces it (and take it out of the original page if it is there)')
    elif 'artifact-link' not in js and OLD_DECK.search(js) and any(os.path.basename(f) == 'deck.js' for f in files):
        notes.append('this deck has a presenter view, but its deck.js is from an older deck template that can\'t open that view from an '
                     f'Artifact link, so on the published page the presenter view won\'t open: with the user\'s yes, copy deck.js from the '
                     f'plugin\'s template ({TEMPLATE_DECK}) over the deck\'s own in the original, then make the copy again')
    elif 'artifact-link' in js and not written:
        notes.append('the page reads its own Artifact link (a deck opens its presenter view from it), and none is written yet: '
                     'after the first publish, run link with the link it gets, then publish again to that same link')
    if OLD_DECK.search(js) and any(os.path.basename(f) == 'deck.js' for f in files) \
            and any(os.path.basename(f) == 'deck.css' for f in files):
        unstyled = [c for c in HOSTED_CLASSES if not re.search(r'\.' + c + r'(?![\w-])', css)]   # any of its styles
        if unstyled:
            notes.append(f'this deck\'s styles have no rules for {", ".join("." + c for c in unstyled)}, which the template\'s '
                         f'deck.js shows on a published page (the notice, the Presenter view and Full screen controls, the "click '
                         f'once" line), so they would come up as bare buttons in the corner: with the user\'s yes, copy those rules '
                         f'from the plugin\'s template ({TEMPLATE_CSS}: the notice and "hosted only" blocks, and the print rule '
                         f'that hides them) into the deck\'s own deck.css in the original, keeping its tokens and layouts, then '
                         f'make the copy again')
    # 7. Things that work locally but not on an Artifact page.
    if re.search(r'location\.search|URLSearchParams\s*\(\s*(?:window\.)?location', js) and 'location.hash' not in js:
        notes.append('it reads the part of the address after "?", which never reaches an Artifact page; only the # part does')
    if re.search(r'\bprint\s*\(\s*\)', js):
        notes.append('it has a print step, and printing is blocked on an Artifact page; PDF stays a local export')
    unguarded = [f for f, t in texts.items()   # each script on its own, so one's braces never cover the next
                 if any(map(storage_unguarded, [t] if f.endswith(JS_EXT) else [b for _, b in scripts_in(t)] if f in pages else []))]
    if unguarded:
        fails.append(f'browser storage is used outside the braces of a try/catch, in {", ".join(unguarded)}: look at each use. Where storage is '
                     f'blocked, one with no guard stops the script it is in. Wrap it in a try with a catch; one guarded another way (a test '
                     f'first, a wrapper function) is safe already, and a try/catch around it as well does no harm')
    # 8. No sideways scroll at phone width.
    if phone:
        r = phone_width(folder, main)
        if r is None:
            notes.append('no Chrome, Edge or Chromium was found (CHROME=/path/to/browser names one), so phone width wasn\'t checked here; check it in the opened page')
        elif r == 'unrendered':
            fails.append('the phone render didn\'t finish, so phone width isn\'t checked; run the check again, '
                         'or for a page made only for paper pass --no-phone')
        elif r[0] > r[1] + 1:
            screen = PRINT_RULES.sub('', css + page)   # a print stylesheet's paper width says nothing of the screen
            paper = PAPER.search(screen)
            fix = (f'it looks laid out for paper, as "{paper.group(0).strip()}" says: make the copy again with --fit-width, which scales the whole page '
                   f'down to the screen\'s width on a narrow screen' if paper and not mark.get('fit_width') else
                   'box wide tables and charts in their own scrolling box; let a grid item shrink with min-width: 0')
            fails.append(f'at phone width (375 pixels) the page is {r[0]} pixels wide and scrolls sideways; '
                         f'what sticks out: {", ".join(r[2]) or "not found"} ({fix})')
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
              '<script type="text/babel">const v = <p>Hi</p>; // private note\n</script>')
# Comments in a separate SVG and XML file the page loads, beside a // and a <!-- that are text.
DRAWING_SVG = ('<svg xmlns="http://www.w3.org/2000/svg"><!-- private note --><style>/* private note */ .a{fill:red}</style>'
               '<text class="a" style="font-size:9px /* private note */">kept // text</text></svg>')
FEED_XML = '<?xml version="1.0"?>\n<!-- private note -->\n<feed><item><![CDATA[<!-- kept -->]]></item></feed>\n'
# Comments in style= and handler values, beside a // in a handler's string, written as the page writes quotes.
ATTRS_HTML = ('<p style="color:red /* private note */">x</p><button onclick="go() // private note">Go</button>'
              '<button onclick=\'alert(&quot;a//b&quot;) /* private note */\'>Say</button><x-a one="a//b"></x-a>')
# A <!-- and /* that are text: in a title, a textarea and an attribute's value.
SHOWN_HTML = '<textarea><!-- kept --> /* kept */</textarea><p title="<!-- kept too -->">x</p>'
# Scripts in a language other than JavaScript: a shader's comment goes; a web address and a string are not comments.
TYPED_HTML = ('<script type="text/plain">see https://example.org/a</script><script type="text/x-dc">"a // b"</script>'
              '<script type="x-shader/x-fragment">// private note\nvoid main(){ gl_FragColor = vec4(1.0) / 2.0; }</script>'
              '<script type="text/babel">// private note\nconst v = 1;</script>')
# One row per person in each shape data takes in a script, and the same shapes holding no one, which go out as data.
PERSON_SHAPES = [('a table of rows', '[["email", "visits"], ["ann@example.org", 3]]'),
                 ('CSV text in a string', '"Email,visits\\nann@example.org,3\\n"'),
                 ('CSV text in a template literal', '`email,visits\nann@example.org,3`'),
                 ('one-field records', '[{ email: "ann@example.org" }, { email: "bo@example.org" }]'),
                 ('records with a nested value', '[{ email: "ann@example.org", visits: [1, 2] }, { email: "bo@example.org", visits: { w1: 3 } }]'),
                 ('records with a camelCase email field, masked', '[{ emailAddress: "a***@example.org", visits: 3 }, { emailAddress: "b***@example.org", visits: 5 }]'),
                 ('records with a value made by code', '[{ email: "ann@example.org", joined: new Date(2024, 1, 1) }, { email: "bo@example.org", joined: new Date(2024, 2, 1) }]'),
                 ('records with an undefined value', '[{ user_id: "u1", team: undefined }, { user_id: "u2", team: undefined }]'),
                 ('JSON text parsed in a script', 'JSON.parse(`[{"email": "ann@example.org", "visits": 3}, {"email": "bo@example.org", "visits": 5}]`)'),
                 ('rows with no header row', '[["Ann Smith", "ann@example.org", 3], ["Bo Li", "bo@example.org", 5]]'),
                 ('a contact list', '[{ name: "Ann Smith", phone: "0161 555 0101" }, { name: "Bo Li", phone: "0161 555 0102" }]')]
DATA_SHAPES = [('a table of rows', '[["week", "visits"], [1, 3], [2, 5]]'),
               ('CSV text in a string', '"week,visits\\n1,3\\n2,5"'),
               ('one-field records', '[{ v: 1 }, { v: 2 }, { v: 3 }]'),
               ('records with a nested value', '[{ week: 1, split: [40, 60] }, { week: 2, split: [45, 55] }, { week: 3, split: [50, 50] }]')]
LATIN_SVG = '<svg xmlns="http://www.w3.org/2000/svg"><!-- private note --><text y="20">Café £120</text></svg>'.encode('latin-1')
LATIN_XML = '<?xml version="1.0" encoding="ISO-8859-1"?>\r\n<items><item>Café Résumé £120</item></items>\r\n'.encode('latin-1')
OLD_DECK_JS = "const ROLE = params.get('view') === 'presenter' ? 'presenter' : 'audience';"
NEW_DECK_JS = OLD_DECK_JS + " const OWN = document.querySelector('meta[name=\"artifact-link\"]');"
OLD_DECK_CSS = '.stage { position: fixed; inset: 0 } .toast { position: fixed } .toast.open { opacity: 1 }'   # a 1.1.0 deck.css
HOSTED_DECK_CSS = OLD_DECK_CSS + (' .toast-link { display: block } .toast-copy { margin-right: 8px } .toast-close { border: 0 }'
                                  ' .controls { position: fixed } .controls a { color: #fff } .hint { position: fixed }')
DECK_PAGE = '<link rel="stylesheet" href="deck.css"><script src="deck.js"></script>'
PAPER_PAGE = '<style>@page { size: A4 } .sheet{width:210mm;min-height:297mm}</style><div class="sheet">A report</div>'
BUILT = '<script>fetch(DIR + \'summary.json\')</script>'
THEMED = '<style>:root[data-theme="light"] .wide{width:900px}</style><p class="wide">x</p>'
WIDENS = '<script>function widen() { document.body.insertAdjacentHTML("beforeend", "<table style=\'width:900px\'><tr><td>x</td></tr></table>"); }</script>'
STORAGE_OPEN = [('after the word country', "const country = 'NZ'; localStorage.setItem('c', country)"),
                ('after a try that has closed', 'try { go() } catch (e) {} localStorage.setItem("c", 1)'),
                ('in the catch itself', 'try { go() } catch (e) { sessionStorage.clear() }'),
                ('in a try with no catch', 'try { localStorage.setItem("c", 1) } finally { go() }'),
                ('after a try { in a string, a pattern and a template', 'const a = "try {", b = /try {/, c = `try { ${a} try {`; localStorage.setItem("c", 1)'),
                ('named in brackets', 'window["localStorage"].setItem("c", 1)'),
                ('named by a choice inside the brackets', 'window[keep ? "localStorage" : "sessionStorage"].setItem("c", 1)'),
                ('named in a variable first', 'const kind = "localStorage"; window[kind].setItem("c", 1)'),
                ('inside a template literal', 'const t = `a ${localStorage.getItem("c")} b`')]
STORAGE_SAFE = [('far from where it opens', 'try { ' + 'go("}"); ' * 80 + 'localStorage.setItem("c", 1) } catch (e) {}'),
                ('deeper in its braces', 'function f() { try { if (a) { const t = `}${localStorage.getItem("c")}}`; } } catch { return null } }'),
                ('in a try with no catch inside one that has it', 'try { try { localStorage.clear() } finally { go() } } catch (e) {}'),
                ('after asking whether there is any', 'if ("localStorage" in window) { try { localStorage.clear() } catch (e) {} }'),
                ('and only its name in a string', 'try{sessionStorage.clear()}catch(e){} const t = "Saved in localStorage";')]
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
    ('a background only on a custom element whose name starts with body',
     lambda s: s.replace('body{background:var(--bg);margin:0}', 'body{margin:0} body-text{background:var(--bg)}'), {}, ('fail', 'background')),
    ('a background only on what is inside body, or in a value that names one',
     lambda s: s.replace('body{background:var(--bg);margin:0}', 'body{margin:0;color:var(--background)} body main{background:var(--bg)} '
                         'html > body > div{background:#fff} body::before{background:#fff} body:after{background-color:#fff}'), {}, ('fail', 'background')),
    ('a page background on body picked by attributes that hold ~= and spaces',
     lambda s: s.replace('body{background:var(--bg);margin:0}', 'body[class~="page"][data-x="a b"]:not(.a .b){background:var(--bg)}'), {}, ('pass', None)),
    ('a page background on body named inside :where(), and on html inside :is() beside a class',
     lambda s: s.replace('body{background:var(--bg);margin:0}', ':where(body){background:var(--bg)} :is(html, .x){background-color:#fff} body{margin:0}'), {}, ('pass', None)),
    ('a page background on body picked by :has(> …), with a list inside it',
     lambda s: s.replace('body{background:var(--bg);margin:0}', 'body:has(> :is(main, .app)){background:var(--bg)} body{margin:0}'), {}, ('pass', None)),
    ('a page background on body picked by an attribute value holding spaces, a comma and a ]',
     lambda s: s.replace('body{background:var(--bg);margin:0}', 'body[data-x="a ] b, c"]{background:var(--bg)} body{margin:0}'), {}, ('pass', None)),
    ('a background only on what :is(body) holds, on body::before through :where(), inside :has(), or in an attribute value',
     lambda s: s.replace('body{background:var(--bg);margin:0}', 'body{margin:0} :is(body) main{background:#fff} :where(body)::before{background:#fff} '
                         '.x:has(> body){background:#fff} :is(body > main, .x){background:#fff} [data-x="a, body"]{background:#fff} :not(body){background:#fff}'),
     {}, ('fail', 'background')),
    ('a page background on :root, the html element',
     lambda s: s.replace('body{background:var(--bg);margin:0}', ':root{background:var(--bg)} body{margin:0}'), {}, ('pass', None)),
    ('a page background on body inside @layer, written without spaces',
     lambda s: s.replace('body{background:var(--bg);margin:0}', '@layer base{html.page,body{background:var(--bg)}}'), {}, ('pass', None)),
    ('storage outside try', lambda s: s.replace('try { localStorage.getItem("x") } catch (e) {}', 'localStorage.getItem("x")'), {}, ('fail', 'storage')),
    *[(f'storage outside try, {what}', lambda s, j=j: s + '<script>' + j + '</script>', {}, ('fail', 'storage'))
      for what, j in STORAGE_OPEN],
    *[(f'storage inside try, {what}', lambda s, j=j: s + '<script>' + j + '</script>', {}, ('pass', None)) for what, j in STORAGE_SAFE],
    ('storage outside try, in a script of JSX', lambda s: s + '<script type="text/babel">const country = <p>NZ</p>; localStorage.setItem("c", 1)</script>',
     {}, ('fail', 'storage')),
    ('storage outside try in one script, after another script that opens a try in its text',
     lambda s: s + '<script>const a = "try {";</script><script>localStorage.setItem("c", 1)</script>', {}, ('fail', 'storage')),
    ('an --also file from outside the page\'s folder', lambda s: s + BUILT, {'also': ['outside/x.json'], 'paths_read': True, 'folder': 'made/copy'},
     ('makefail', 'loads a file from outside its folder')),
    ('an --also file that isn\'t there', lambda s: s + BUILT, {'also': ['src/gone.json'], 'paths_read': True},
     ('makefail', 'isn\'t there: src/gone.json (tried ')),
    ('an --also file named from the page\'s folder, beside one of that name where the command runs', lambda s: s + BUILT,
     {'also': ['summary.json'], 'paths_read': True}, ('pass', 'summary.json')),
    ('an --also file in the page\'s folder, by its full path', lambda s: s + BUILT, {'also': ['WORK/src/summary.json'], 'paths_read': True},
     ('pass', 'summary.json')),
    ('an --also file in the page\'s folder', lambda s: s + BUILT, {'also': ['outside/../src/summary.json'], 'paths_read': True}, ('pass', 'summary.json')),
    ('code on the body tag that runs at load', lambda s: s, {'html': '<html><body onload="init(&quot;a&quot;)">'},
     ('makefail', 'put this script in the copy instead: <script>addEventListener("load", function (event) { init("a") });</script>')),
    ('code on the body tag for leaving the page, which returns a value', lambda s: s, {'html': '<html><body onbeforeunload="return 1" onscroll="">'},
     ('makefail', 'copy instead: <script>window.onbeforeunload = function (event) { return 1 };</script>')),
    ('return false in a body tag\'s oncopy, put back as make says: it blocks the copy',
     lambda s: s + WIDENS + '<script>addEventListener("load", () => { if (!document.body.dispatchEvent(new Event("copy", { cancelable: true }))) widen(); });</script>',
     {'html': '<html><body oncopy="return false">', 'as_told': True, 'phone': True}, ('fail', 'scrolls sideways')),
    ('this in a body tag\'s onclick, put back as make says: it is the body',
     lambda s: s + '<style>.open{width:900px}</style><script>addEventListener("load", () => document.body.click());</script>',
     {'html': '<html><body onclick="this.classList.add(\'open\')">', 'as_told': True, 'phone': True}, ('fail', 'scrolls sideways')),
    ('a theme on the html tag, put back as make says, where the viewer chose the other', lambda s: s + THEMED + '<script>document.documentElement.setAttribute("data-theme", "dark")</script>',
     {'html': '<html data-theme="light">', 'as_told': True, 'phone': True}, ('checks', 'only ever set where there is none')),
    ('a theme on the html tag, put back as make says, where the viewer chose none', lambda s: s + THEMED,
     {'html': '<html data-theme="light">', 'as_told': True, 'phone': True}, ('fail', 'scrolls sideways')),
    ('code on the body tag, put back as make says: it runs', lambda s: s + WIDENS, {'html': '<html><body onload="widen()">', 'as_told': True, 'phone': True},
     ('fail', 'scrolls sideways')),
    ('a wide table, the copy in a folder with a # and spaces in its name', lambda s: s + '<table style="width:900px"><tr><td>\u201cx\u201d</td></tr></table>',
     {'phone': True, 'folder': 'Q3 #2 review/copy'}, ('fail', 'scrolls sideways')),
    ('a clean page, the copy in a folder with a # and spaces in its name', lambda s: s, {'phone': True, 'folder': 'Q3 #2 review/copy'}, ('pass', None)),
    *([] if os.name == 'nt' else [   # Windows allows no ? in a name, and asks for rights to make a link
        ('a wide table, the copy in a folder with a ? and a % in its name', lambda s: s + '<table style="width:900px"><tr><td>x</td></tr></table>',
         {'phone': True, 'folder': 'ready? 50%23/copy'}, ('fail', 'scrolls sideways')),
        ('an --also file in the page\'s folder, named through a link to it', lambda s: s + BUILT,
         {'also': ['linked/summary.json'], 'paths_read': True}, ('pass', 'summary.json'))]),
    ('a confidential figure', lambda s: s, {'terms': ['412']}, ('fail', 'confidential')),
    ('a confidential figure written another way', lambda s: s + '<p>Members: 4&nbsp;213</p>', {'terms': ['4,213 members']}, ('fail', 'confidential')),
    ('an image the confidential search can\'t read', lambda s: s + '<img src="chart.png" alt="">', {'terms': ['zzz']}, ('fail', 'can\'t be searched')),
    ('a row-per-person data file', lambda s: s + '<script>fetch("people.csv")</script>', {}, ('fail', 'row per person')),
    ('a path built in code', lambda s: s + '<script>fetch(DIR + \'summary.json\')</script>', {}, ('fail', 'builds a file path')),
    ('a wide table at phone width', lambda s: s + '<table style="width:900px"><tr><td>x</td></tr></table>', {'phone': True}, ('fail', 'scrolls sideways')),
    ('a wide table, the copy named by a relative path', lambda s: s + '<table style="width:900px"><tr><td>x</td></tr></table>',
     {'phone': True, 'relative': True}, ('fail', 'scrolls sideways')),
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
    ('scripts in other languages: comments out, web addresses and strings kept', lambda s: s + TYPED_HTML, {},
     ('tidy', {'page.html': ['https://example.org/a', '"a // b"', 'vec4(1.0) / 2.0', 'const v = 1;']})),
    ('a script in a language it can\'t read, with what may be a comment', lambda s: s + '<script type="text/x-dc">x // private note</script>', {},
     ('makefail', 'page.html may hold comments')),
    ('comments in a second page, its inline script and style, and its stylesheet', lambda s: s + '<a href="notes.html">Notes</a>', {},
     ('tidy', {'notes.html': ['"/* kept */ // kept"', 'url(https://example.org//a/*b.png)', '"<!-- kept -->"', 'body{background:#fff}',
                              '<p>kept text</p>', '<b>kept</b>'],
               'notes.css': ['"/* kept too */"']})),
    ('a comment in the main page\'s inline style', lambda s: s + '<style>/* private note */ .q::before{content:"/* kept */"}</style>', {},
     ('tidy', {'page.html': ['"/* kept */"']})),
    ('a second page whose script comments can\'t be taken out safely', lambda s: s + '<a href="draft.html">Draft</a>', {},
     ('makefail', 'draft.html may hold comments')),
    *[(f'one row per person as {what}, in an inline script', lambda s, d=d: s + f'<script>const D = {d};</script>', {}, ('fail', 'one row per person'))
      for what, d in PERSON_SHAPES],
    *[(f'data as {what}, in a script file', lambda s: s + '<script src="data.js"></script>', {'data_js': f'const D = {d};'}, ('note', 'data.js'))
      for what, d in DATA_SHAPES],
    ('one row per person as a table of rows, in a JSON file', lambda s: s + '<script>fetch("people.json")</script>', {}, ('fail', 'row per person')),
    ('one row per person in a script of CSV', lambda s: s + '<script type="text/csv">email,visits\nann@example.org,3\nbo@example.org,5\n</script>', {},
     ('fail', 'one row per person')),
    ('one person\'s record in a JSON file', lambda s: s + '<script>fetch("profile.json")</script>', {}, ('fail', 'row per person')),
    ('a paragraph of text in a script', lambda s: s + '<script>const intro = `Welcome to the board pack\nThis quarter went well\nRead on below`;</script>', {},
     ('quiet', 'data files')),
    ('a script tag written inside a script', lambda s: s + '<script>const t = \'<script>[{email:"a@x.org"},{email:"b@x.org"}]</scr\' + \'ipt>\';</script>', {},
     ('quiet', 'row per person')),
    ('chart data in a JSON file, with a name per series', lambda s: s + '<script>fetch("chart.json")</script>', {}, ('pass', 'chart.json')),
    ('a count of emails sent, week by week', lambda s: s + '<script>const D = [{ week: 1, email_opens: 300 }, { week: 2, email_opens: 320 }];</script>', {},
     ('pass', None)),
    ('records filled in by code, not written as values', lambda s: s + '<script>const D = [{ email: u.email }, { email: v.email }];</script>', {}, ('pass', None)),
    ('a deck on an older template, with a presenter view and no link reader', lambda s: s + '<script src="deck.js"></script>', {'deck_js': OLD_DECK_JS},
     ('note', 'older deck template')),
    ('a page that isn\'t a deck, with a presenter role', lambda s: s + '<script>' + OLD_DECK_JS + '</script>', {}, ('quiet', 'older deck template')),
    ('a deck with the new deck.js and a deck.css from before the hosted controls', lambda s: s + DECK_PAGE,
     {'deck_js': NEW_DECK_JS, 'deck_css': OLD_DECK_CSS}, ('note', 'no rules for .toast-link, .toast-copy, .toast-close, .controls, .hint')),
    ('a deck on an older template whose deck.css also predates the hosted controls', lambda s: s + DECK_PAGE,
     {'deck_js': OLD_DECK_JS, 'deck_css': OLD_DECK_CSS}, ('note', 'no rules for .toast-link')),
    ('a deck whose deck.css styles the hosted controls', lambda s: s + DECK_PAGE,
     {'deck_js': NEW_DECK_JS, 'deck_css': HOSTED_DECK_CSS}, ('quiet', 'no rules for')),
    ('a wide table on a page with a print stylesheet', lambda s: s + '<style>@media print { .sheet { width: 210mm } } @page { size: A4 }</style>'
     '<table style="width:900px"><tr><td>x</td></tr></table>', {'phone': True}, ('fail', 'scrolling box')),
    ('a page laid out for paper in pixels, at phone width', lambda s: s + '<div style="width:794px">A report</div>', {'phone': True}, ('fail', '--fit-width')),
    ('<html> written in a script\'s string', lambda s: s + '<script>const S = \'<html class="print"><body>\';</script>', {'html': '<html class="no-js">'},
     ('tidy', {'page.html': ['<script>document.documentElement.classList.add("no-js");</script>', "const S = '<html class=\"print\"><body>';"]})),
    ('a figure that appears only inside a base64 font', lambda s: s + '<style>@font-face{font-family:B;src:url(data:font/woff2;base64,AAAA7391BBBB)}</style>',
     {'terms': ['7391']}, ('pass', None)),
    ('a figure in the text after a base64 image', lambda s: s + '<p>logo data:image/png;base64,iVBOR and revenue 7391 here</p>', {'terms': ['7391'], },
     ('fail', 'confidential')),
    ('a figure inside base64 text', lambda s: s + '<a href="data:text/plain;base64,TWVtYmVyczogNzM5MQ==">notes</a>', {'terms': ['7,391']}, ('fail', 'confidential')),
    ('an image written into the page as base64', lambda s: s + '<img src="data:image/png;base64,iVBORw0KGgo=" alt="">', {'terms': ['zzz']},
     ('fail', 'written into page.html as base64')),
    ('a PDF written into the page as base64', lambda s: s + '<embed type="application/pdf" src="data:application/pdf;base64,JVBERi0xLjQ=">', {'terms': ['zzz']},
     ('fail', 'written into page.html as base64')),
    ('a font file beside a confidential search', lambda s: s + '<style>@font-face{font-family:B;src:url(brand.woff2)}</style>', {'terms': ['zzz']},
     ('pass', 'brand.woff2')),
    ('classes on the html tag, which its styles target', lambda s: s + '<style>html.dark p{color:#eee}</style>', {'html': '<html class="dark" lang="en">'},
     ('first', '<script>document.documentElement.classList.add("dark");')),
    ('classes on the body tag, which its styles target', lambda s: s + '<style>body.wide main{max-width:none}</style>',
     {'html': '<html><body class="wide print-ready">'}, ('first', '<script>(function () { var c = ["wide", "print-ready"]; function add()')),
    ('classes on both the html and the body tag', lambda s: s, {'html': '<html class="dark"><body class="wide">'},
     ('first', '<script>document.documentElement.classList.add("dark"); (function () { var c = ["wide"];')),
    ('a custom element whose name starts with body', lambda s: s + '<body-text class="x">kept</body-text>', {},
     ('tidy', {'page.html': ['<body-text class="x">kept</body-text>']})),
    ('a deck whose hosted-control rules sit in another stylesheet', lambda s: s + DECK_PAGE + '<link rel="stylesheet" href="chrome.css">',
     {'deck_js': NEW_DECK_JS, 'deck_css': OLD_DECK_CSS, 'chrome_css': HOSTED_DECK_CSS}, ('quiet', 'no rules for')),
    ('attributes other than classes on the body tag', lambda s: s, {'html': '<html><body class="wide" data-theme="x">'},
     ('makefail', 'had attributes (data-theme="x")')),
    ('a page laid out for paper, at phone width', lambda s: s + PAPER_PAGE, {'phone': True}, ('fail', '--fit-width')),
    ('a page laid out for paper, fitted to the width', lambda s: s + PAPER_PAGE, {'phone': True, 'fit_width': True}, ('pass', None)),
    ('what make couldn\'t take out, still in the copy at check', lambda s: s + '<script type="text/x-dc">x // private note</script>', {},
     ('fail', 'after the last make')),
    ('a comment put into the copy after make', lambda s: s, {'append': '<!-- private note -->'}, ('fail', 'still holds comments')),
    ('a comment in a script of Markdown', lambda s: s + '<script type="text/markdown">\n# Notes\n<!-- private note -->\n</script>', {},
     ('makefail', 'page.html may hold comments')),
    ('a JSX comment after apostrophes', lambda s: s + '<script type="text/babel">const A = () => <h1>Kyle\'s view</h1>; // Q3\'s private note</script>', {},
     ('makefail', 'page.html may hold comments')),
    ('comments in an inline SVG\'s title and style', lambda s: s + '<svg><title>Chart<!-- private note --></title><style><!-- private note -->.a{fill:red}</style></svg>', {},
     ('tidy', {'page.html': ['<svg><title>Chart</title><style>.a{fill:red}</style></svg>']})),
    ('a comment in a Markdown file the page loads', lambda s: s + '<script>fetch("notes.md")</script>', {}, ('makefail', 'notes.md may hold comments')),
    ('a comment in a JSX file the page loads', lambda s: s + '<script type="text/babel" src="app.jsx"></script>', {}, ('tidy', {'app.jsx': ['const A = 1;']})),
    ('SVG and XML files that aren\'t UTF-8', lambda s: s + '<img src="latin.svg" alt=""><script>fetch("latin.xml")</script>', {},
     ('bytes', {'latin.svg': LATIN_SVG.replace(b'<!-- private note -->', b''), 'latin.xml': LATIN_XML})),
    ('a style whose comments can\'t be taken out safely', lambda s: s + '<style>.q{margin:0/* private note */auto}</style>', {},
     ('makefail', 'page.html may hold comments')),
    ('comments in style= and handler values', lambda s: s + ATTRS_HTML, {},
     ('tidy', {'page.html': ['style="color:red "', 'onclick="go() "', 'onclick=\'alert("a//b")  \'', 'one="a//b"']})),
    ('a handler with an & that can be read two ways', lambda s: s + '<p onclick="go(1) /* private note */ &amp x">x</p>', {},
     ('makefail', 'page.html may hold comments')),
    ('comments in an SVG file and an XML file the page loads', lambda s: s + '<img src="drawing.svg" alt=""><script>fetch("feed.xml")</script>', {},
     ('tidy', {'drawing.svg': ['.a{fill:red}', 'kept // text', 'style="font-size:9px "'], 'feed.xml': ['<![CDATA[<!-- kept -->]]>', '<feed>']})),
    ('the text of a script with a src, and src= in another script\'s attribute',
     lambda s: s + '<script src="visits.js">/* private note */</script><script data-note="see src=x">// private note\nconst q = 1;</script>', {},
     ('tidy', {'page.html': ['<script src="visits.js"></script>', 'const q = 1;']})),
    ('a <!-- and /* that are text, in a title, a textarea and an attribute', lambda s: s.replace('<title>Test page', '<title>Test <!-- kept --> page') + SHOWN_HTML, {},
     ('tidy', {'page.html': ['<title>Test <!-- kept --> page</title>', '<textarea><!-- kept --> /* kept */</textarea>', 'title="<!-- kept too -->"']})),
]


def parses(js, work):
    """Whether node reads the script without a syntax error; true when node isn't installed (the strings are checked anyway)."""
    node = shutil.which('node')
    if not node:
        return True
    path = os.path.join(work, 'parse-check.js')
    open(path, 'w').write(js)
    return subprocess.run([node, '--check', path], capture_output=True).returncode == 0


def files_in(folder, leave_out=None):
    return {os.path.join(d, f) for d, _, fs in os.walk(folder) for f in fs
            if not (leave_out and (d + os.sep).startswith(leave_out + os.sep))}


def windows_python():
    """What's wrong with SKILL.md's way of finding Python on Windows, where python3 may be missing or a
    stand-in for the Microsoft Store; '' when nothing is. On Windows it also runs the commands SKILL.md names."""
    skill = read(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'SKILL.md'))
    step = re.search(r'^2\. \*\*Make the copy\.\*\*.*?(?=^3\. )', skill, re.S | re.M)
    route = re.search(r'On Windows.*', step.group(0) if step else '', re.S)
    tries = re.findall(r'`([^`]+) --version`', route.group(0)) if route else []
    if tries != ['py -3', 'python']:
        return f'(step 2 should try py -3, then python; it tries {", ".join(tries) or "nothing"})'
    if not re.search(r'by reading the\s+files\s+yourself', route.group(0)):
        return '(step 2 gives no way on when neither works)'
    if os.name == 'nt':
        for t in tries:
            exe = shutil.which(t.split()[0])
            if exe and re.match(r'Python 3\.', subprocess.run([exe, *t.split()[1:], '--version'], capture_output=True, text=True).stdout):
                return ''
        return '(neither command it names runs Python 3 here)'
    return ''


def prints_any_text(work):
    """What goes wrong when make prints an arrow and output is in a Windows code page without one; '' when nothing does."""
    folder = os.path.join(work, 'arrow')
    os.makedirs(folder)
    open(os.path.join(folder, 'page.html'), 'w', encoding='utf-8').write('<body onload="go(\'\u2192\')"><img src="a\u2192b.png">')
    ran = subprocess.run([sys.executable, os.path.abspath(__file__), 'make', 'page.html', 'copy'], cwd=folder, capture_output=True,
                         env={**os.environ, 'PYTHONIOENCODING': 'cp1252', 'PYTHONUTF8': '0'})
    said = ran.stdout.decode('utf-8', 'replace')
    good = ran.returncode == 1 and 'a\u2192b.png' in said and "go('\u2192')" in said and not ran.stderr
    return '' if good else f'(exit {ran.returncode}: {ascii(ran.stderr.decode("utf-8", "replace")[-200:])})'


def reads_every_word(work):
    """What the command line drops or lets past without a word: a second file or term after one flag, a flag
    with nothing after it, a flag misspelled; '' when nothing is."""
    folder = os.path.join(work, 'words')
    os.makedirs(folder)
    for name, body in [('page.html', CLEAN.replace('<img src="logo.svg" alt="">', '')), ('a.json', '{}'), ('b.json', '{}')]:   # which the page doesn't name
        open(os.path.join(folder, name), 'w').write(body)
    def run(*words):
        ran = subprocess.run([sys.executable, '-I', os.path.abspath(__file__), *words], cwd=folder, capture_output=True)
        return ran.returncode, (ran.stdout + ran.stderr).decode('utf-8', 'replace')
    make_it = ('make', 'page.html', 'copy')
    for wrong in (['--also'], ['--also', '--paths-read'], ['--alsoo', 'a.json'], ['--also=a.json'], ['a.json']):
        code, said = run(*make_it, *wrong)
        if code != 1 or 'nothing was done' not in said or os.path.exists(os.path.join(folder, 'copy')):
            return f'(make {" ".join(wrong)} was let past)'
    code, said = run(*make_it, '--also', 'a.json', 'b.json', '--paths-read')
    if code or not {'a.json', 'b.json'} <= set(os.listdir(os.path.join(folder, 'copy'))):
        return f'(the second file after --also was dropped: exit {code}, {said})'
    code, said = run('check', 'copy', '--no-phone', '--term', 'zzz', '412')
    return '' if code == 1 and '"412"' in said else '(the second text after --term was dropped)'


def prove():
    work = tempfile.mkdtemp(prefix='publish-prove-')
    ok, here, skipped = True, os.getcwd(), 0
    try:
        src = os.path.join(work, 'src')
        os.makedirs(os.path.join(src, 'media'))
        os.makedirs(os.path.join(work, 'outside'))
        open(os.path.join(work, 'outside', 'x.json'), 'w').write('{"visits": 412}')
        open(os.path.join(work, 'summary.json'), 'w').write('{"visits": 1}')
        if os.name != 'nt':
            os.symlink(src, os.path.join(work, 'linked'))
        for name, body in [('logo.svg', '<svg xmlns="http://www.w3.org/2000/svg"/>'), ('media/a.svg', '<svg xmlns="http://www.w3.org/2000/svg"/>'),
                           ('README.md', 'not published'), ('people.csv', 'email,visits\na@b.c,3\n'), ('about.html', ABOUT),
                           ('summary.json', '{"visits": 412}'), ('app.js', APP_JS), ('people.js', PEOPLE_JS),
                           ('visits.js', VISITS_JS), ('view.js', 'const v = <p>Hi</p>; // private note\n'),
                           ('notes.html', NOTES_HTML), ('notes.css', NOTES_CSS), ('draft.html', DRAFT_HTML),
                           ('drawing.svg', DRAWING_SVG), ('feed.xml', FEED_XML),
                           ('people.json', '[["email", "visits"], ["ann@example.org", 3]]\n'),
                           ('notes.md', '# Notes\n<!-- private note -->\n'),
                           ('profile.json', '{"email": "ann@example.org", "phone": "0161 555 0101"}\n'),
                           ('chart.json', '{"series": [{"name": "Mobile", "data": [40, 45]}, {"name": "Desktop", "data": [60, 55]}]}\n'), ('app.jsx', '// private note\nconst A = 1;\n')]:
            open(os.path.join(src, name), 'w').write(body)
        for name, body in [('latin.svg', LATIN_SVG), ('latin.xml', LATIN_XML)]:
            open(os.path.join(src, name), 'wb').write(body)
        for name in ('chart.png', 'logo@2x.png', 'brand.woff2'):
            open(os.path.join(src, name), 'wb').write(b'\x89PNG\r\n\x1a\n')
        for name, plant, how, (want, what) in CASES:
            if how.get('phone') and not browser():
                print('SKIP', name, '(no Chrome)'); skipped += 1; continue
            top = how.get('html', '<html>') + ('' if '<body' in how.get('html', '') else '<head></head><body>')
            open(os.path.join(src, 'page.html'), 'w', encoding='utf-8').write('<!doctype html>' + top + plant(CLEAN) + '</body></html>')
            open(os.path.join(src, 'data.js'), 'w').write(how.get('data_js', ''))
            open(os.path.join(src, 'deck.js'), 'w').write(how.get('deck_js', ''))
            open(os.path.join(src, 'deck.css'), 'w').write(how.get('deck_css', ''))
            open(os.path.join(src, 'chrome.css'), 'w').write(how.get('chrome_css', ''))
            out = os.path.join(work, *how.get('folder', 'copy').split('/'))
            shutil.rmtree(out, ignore_errors=True)   # what a case that crashed left half made
            before = files_in(work, out)
            real = sys.stdout
            sys.stdout = io.StringIO()
            made, code, linked, crashed = 1, 1, [], False
            try:
                os.chdir(work)
                made = make(os.path.join(src, 'page.html'), out, [a.replace('WORK', work) for a in how.get('also', [])],
                            how.get('paths_read', False), how.get('fit_width', False))
                if how.get('as_told'):   # paste in the script make's FAIL line gives
                    told = re.findall(r'^FAIL .*?(<script>.*</script>)$', sys.stdout.getvalue(), re.M)
                    open(os.path.join(out, 'page.html'), 'a').write('\n'.join(told))
                if how.get('replant'):   # make drops the skeleton; plant it back in the copy
                    open(os.path.join(out, 'page.html'), 'w').write('<!doctype html><html><head></head><body>' + CLEAN + '</body></html>')
                if how.get('append'):
                    open(os.path.join(out, 'page.html'), 'a').write(how['append'])
                linked = [link(out, how[k]) for k in ('link', 'relink') if k in how]
                code = check('copy' if how.get('relative') else out, how.get('terms', []), phone=how.get('phone', False))
            except (Exception, SystemExit):   # a case that crashes or gives up is broken, and the rest still run
                crashed = True
                print(traceback.format_exc())
            finally:
                text = sys.stdout.getvalue()
                sys.stdout = real
                os.chdir(here)
            copied = {os.path.relpath(f, out).replace(os.sep, '/') for f in files_in(out)}
            stray = files_in(work, out) - before   # make writes nowhere but the copy folder
            if stray:
                text += f'written outside the copy folder: {", ".join(sorted(stray))}\n'
            fails = [l for l in text.splitlines() if l.startswith('FAIL')]
            try:
                good = not crashed and not stray and judge(want, what, made, code, linked, text, fails, copied, out, work)
            except (OSError, IndexError):   # the copy lacks what the case reads
                good = False
            ok &= good
            print('PASS' if good else 'BROKEN', name, '' if good else '\n' + text)
        for name, said in [('SKILL.md finds a working Python on Windows, or goes by hand', windows_python()),
                           ('a page\'s own characters, printed where the code page lacks them', prints_any_text(work)),
                           ('every file after one --also and text after one --term is read, and anything else is refused', reads_every_word(work))]:
            ok &= not said
            print('BROKEN' if said else 'PASS', name, said)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    if skipped:
        print(f'{skipped} phone-width case(s) not run: no Chrome, Edge or Chromium was found.')
    print(('Every check that ran caught its planted fault.' if skipped else 'Every check caught its planted fault.') if ok else 'A check missed its planted fault: fix the check.')
    return 0 if ok else 1


def judge(want, what, made, code, linked, text, fails, copied, out, work):
    """Whether one prove case came out as it must."""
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
    elif want == 'first':   # the copy starts with this script, and makes and checks clean
        good = made == 0 and code == 0 and read(os.path.join(out, 'page.html')).startswith(what)
    elif want == 'quiet':   # makes and checks clean, with no NOTE about this
        good = made == 0 and code == 0 and what not in text
    elif want == 'bytes':   # these files come out exactly so, byte for byte
        good = made == 0 and all(open(os.path.join(out, f), 'rb').read() == b for f, b in what.items())
    elif want == 'makefail':
        good = made == 1 and any(what in l for l in fails)
    elif want == 'checks':   # make says this, and the copy checks clean once that is done
        good = made == 1 and any(what in l for l in fails) and code == 0
    elif want == 'refused':
        good = linked == [1] and '<meta name="artifact-link"' not in read(os.path.join(out, 'page.html'))
    else:
        good = (what in copied) == (want == 'with')
    return good


def options(words, lists, switches):
    """The flags after a command's own words: each flag in lists with every word up to the next flag, and the
    switches given. Stops at anything else, so no file or confidential term is ever dropped without a word."""
    got, flag = {f: [] for f in lists}, None
    for w, after in zip(words, words[1:] + ['--']):
        if w in lists:
            flag = w
            if after.startswith('--'):
                sys.exit(f'{w} needs something after it; nothing was done')
        elif w in switches:
            got[w], flag = True, None
        elif flag and not w.startswith('--'):
            got[flag].append(w)
        else:
            sys.exit(f'{w} is not something this command takes ({", ".join(lists + switches)}); nothing was done')
    return got


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):   # Windows may use a code page that lacks a page's own characters
        stream.reconfigure(encoding='utf-8', errors='replace')
    a = sys.argv[1:]
    if a[:1] == ['make'] and len(a) >= 3:
        o = options(a[3:], ('--also',), ('--paths-read', '--fit-width'))
        sys.exit(make(a[1], a[2], o['--also'], '--paths-read' in o, '--fit-width' in o))
    if a[:1] == ['check'] and len(a) >= 2:
        o = options(a[2:], ('--term',), ('--no-phone', '--images-seen'))
        sys.exit(check(a[1], o['--term'], phone='--no-phone' not in o, images_seen='--images-seen' in o))
    if a[:1] == ['link'] and len(a) == 3:
        sys.exit(link(a[1], a[2]))
    if a == ['prove']:
        sys.exit(prove())
    sys.exit(__doc__)
