#!/usr/bin/env python3
"""Tests two of the setup skill's templates the way a project would use them.

    python3 tools/test_templates.py          run every test; exit 1 if any fails, or if none ran
    python3 tools/test_templates.py --prove  plant each fault below in a copy of its template and confirm
                                             the tests named for it fail; exit 1 if any fault goes uncaught

hooks/quiet-check.sh: the settings entry its header gives, copied as written into a project whose folder
name has a space, must run the hook, which reports a failing fast check in one line of context.
checks/check_citations.py: its own self-test must pass, including an .html draft whose page machinery
(an SVG's xmlns, a font link, scripts) is not read as citations.

Needs Python 3.8+ and sh. The quiet hook reads JSON with jq, plutil or python3, and is not run on
Windows (its bash and perl run there only under Git Bash). Writes only to a temporary folder.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / 'plugin' / 'skills' / 'setup' / 'templates'
FILES = {'hook': TEMPLATES / 'hooks' / 'quiet-check.sh',
         'citations': TEMPLATES / 'checks' / 'check_citations.py'}
WINDOWS = os.name == 'nt'
JSON_READER = any(shutil.which(t) for t in ('jq', 'plutil', 'python3'))


def settings_entry(hook_text):
    """The settings.json entry written in the hook's header comment, parsed."""
    m = re.search(r'merge this into\n# \.claude/settings\.json[^\n]*\n((?:#   .*\n)+)', hook_text)
    if not m:
        raise AssertionError("the hook's header has no settings entry after 'merge this into'")
    return json.loads(''.join(line[1:].strip() for line in m.group(1).splitlines()))


class QuietHook(unittest.TestCase):
    @unittest.skipIf(WINDOWS, 'the quiet hook is a bash and perl script; not run on Windows')
    @unittest.skipUnless(JSON_READER, 'no jq, plutil or python3 here for the hook to read JSON with')
    def test_settings_entry_runs_in_a_folder_with_a_space(self):
        text = FILES['hook'].read_text()
        entry = settings_entry(text)['hooks']['PostToolUse'][0]
        command = entry['hooks'][0]['command']
        self.assertTrue(re.fullmatch(entry['matcher'], 'Write'), 'the entry no longer matches a Write')
        work = Path(tempfile.mkdtemp(prefix='wc-templates-'))
        try:
            project = work / 'My Project'
            (project / '.claude' / 'hooks').mkdir(parents=True)
            (project / 'src').mkdir()
            watch = re.compile(r'^WATCH=.*$', re.M)
            fast = re.compile(r'^FAST=.*$', re.M)
            self.assertEqual((len(watch.findall(text)), len(fast.findall(text))), (1, 1))
            text = watch.sub(lambda _: 'WATCH=("src/")', text)
            text = fast.sub(lambda _: """FAST='printf "  - planted fault in the totals\\n"; exit 1'""", text)
            hook = project / '.claude' / 'hooks' / 'quiet-check.sh'
            hook.write_text(text)
            hook.chmod(0o755)
            env = dict(os.environ, CLAUDE_PROJECT_DIR=str(project))
            stdin = json.dumps({'hook_event_name': 'PostToolUse', 'tool_name': 'Write', 'cwd': str(project),
                                'tool_input': {'file_path': str(project / 'src' / 'totals.md')}})
            p = subprocess.run(['sh', '-c', command], input=stdin, env=env, cwd=str(project),
                               capture_output=True, text=True, timeout=60)
            self.assertIn('planted fault in the totals', p.stdout,
                          f'the entry did not run the hook (exit {p.returncode}): {p.stderr.strip()[:300]}')
            self.assertEqual(json.loads(p.stdout)['hookSpecificOutput']['hookEventName'], 'PostToolUse')
        finally:
            shutil.rmtree(work, ignore_errors=True)


class CitationCheck(unittest.TestCase):
    def test_citation_self_test_passes(self):
        p = subprocess.run([sys.executable, '-I', str(FILES['citations']), '--self-test'],
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(p.returncode, 0, p.stdout[-2000:] + p.stderr[-1000:])
        self.assertRegex(p.stdout, r'self-test passed: (\d+) of \1')
        self.assertIn("an .html draft passes with an SVG's xmlns", p.stdout)


# Each fault: (template, what it breaks, the text, what it becomes, the tests that must then fail).
FAULTS = [
    ('hook', "the settings entry leaves the project folder's path unquoted",
     '"command": "\\"$CLAUDE_PROJECT_DIR\\"/.claude/hooks/quiet-check.sh"',
     '"command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/quiet-check.sh"',
     [] if WINDOWS or not JSON_READER else ['test_settings_entry_runs_in_a_folder_with_a_space']),
    ('citations', 'an .html draft is searched for addresses everywhere, tags and scripts included',
     '    if f.suffix.lower() not in (".html", ".htm"):\n        return LINK.findall(text)\n',
     '    return LINK.findall(text)\n',
     ['test_citation_self_test_passes']),
]


def run_tests(names=None):
    """Runs the tests (all, or the named ones); returns the unittest result."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for case in (QuietHook, CitationCheck):
        for name in loader.getTestCaseNames(case):
            if names is None or name in names:
                suite.addTest(case(name))
    stream = sys.stderr if names is None else io.StringIO()  # a fault's expected failures stay quiet
    return unittest.TextTestRunner(verbosity=0 if names else 1, stream=stream).run(suite)


def prove():
    missed = 0
    work = Path(tempfile.mkdtemp(prefix='wc-templates-prove-'))
    real = dict(FILES)
    try:
        for n, (which, what, old, new, expect) in enumerate(FAULTS, 1):
            if not expect:
                print(f'  skip  {which}: {what} (no test can fail for it on this system)')
                continue
            text = real[which].read_text()
            if text.count(old) != 1:
                print(f'  STALE {which}: {what}: the text to break is not in the template exactly once')
                missed += 1
                continue
            copy = work / f'{n}-{real[which].name}'
            copy.write_text(text.replace(old, new))
            FILES[which] = copy
            result = run_tests(set(expect))
            FILES[which] = real[which]
            failed = {t.id().rsplit('.', 1)[1] for t, _ in result.failures + result.errors}
            if result.testsRun != len(expect) or result.skipped:
                print(f'  ERROR {which}: {what}: ran {result.testsRun - len(result.skipped)} of {len(expect)} named tests')
                missed += 1
            elif failed != set(expect):
                print(f'  MISS  {which}: {what}: not caught by {sorted(set(expect) - failed)}')
                missed += 1
            else:
                print(f'  ok    {which}: {what}: caught by {", ".join(sorted(failed))}')
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print('Every fault caught.' if not missed else f'{missed} fault(s) not caught.')
    return 1 if missed else 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--prove']:
        sys.exit(prove())
    if sys.argv[1:]:
        sys.exit(__doc__)
    if shutil.which('sh') is None:
        sys.exit('No sh on PATH; on Windows, run this from Git Bash.')
    result = run_tests()
    if result.testsRun - len(result.skipped) == 0:
        print('No tests ran, so nothing passed.')
        sys.exit(1)
    sys.exit(0 if result.wasSuccessful() else 1)
