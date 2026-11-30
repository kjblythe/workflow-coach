#!/usr/bin/env python3
"""Tests the plugin's two hooks the way Claude Code runs them: JSON on stdin, sh, then read stdout.

    python3 tools/test_hooks.py          run every test; exit 1 if any fails, or if none ran
    python3 tools/test_hooks.py --prove  plant each fault below in a copy of its hook and confirm the
                                         tests named for it fail; exit 1 if any fault goes uncaught

read-own-files.sh (PreToolUse, Read) must answer "allow" only for an ordinary file inside the plugin's
folder, and stay silent for everything else: the way out with "..", links out of the folder, a look-alike
folder beside it, case on a disk that tells case apart, Windows paths, odd JSON and a CLAUDE_PLUGIN_ROOT
that isn't this plugin. next-card.sh (Stop) must carry on once when a reply ends on "**Next card:**",
never loop, and stay quiet when the session's log is missing or unreadable. Both always exit 0.

Needs Python 3.8+ and sh with awk (Git Bash on Windows). Writes only to a temporary folder.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / 'plugin'
HOOKS = {'read': PLUGIN / 'scripts' / 'read-own-files.sh', 'next': PLUGIN / 'scripts' / 'next-card.sh'}
WINDOWS = os.name == 'nt'
ALLOW = ('{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"allow",'
         '"permissionDecisionReason":"Workflow Coach reading its own instructions"}}')


def run_hook(which, stdin, env=None, timeout=15, cwd=None):
    """Runs a hook as Claude Code does; returns (exit code, stdout, seconds). stdin is str or bytes."""
    data = stdin.encode('utf-8') if isinstance(stdin, str) else stdin
    full = dict(os.environ)
    full.pop('CLAUDE_PLUGIN_ROOT', None)
    full.update(env or {})
    start = time.monotonic()
    p = subprocess.run(['sh', HOOKS[which].as_posix()], input=data, env=full, cwd=cwd,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return p.returncode, p.stdout.decode('utf-8', 'replace'), time.monotonic() - start


def link(target, at):
    """A symbolic link at `at` to `target`; False where this system won't make one."""
    try:
        os.symlink(target, at, target_is_directory=Path(target).is_dir())
        return True
    except (OSError, NotImplementedError):
        return False


# read-own-files.sh -----------------------------------------------------------------------------

class ReadHook(unittest.TestCase):
    """A made-up installed plugin in a temporary folder, with the traps an attacker would set beside it:

        tmp/wc/                     the plugin (CLAUDE_PLUGIN_ROOT)
            hooks/hooks.json  .claude-plugin/plugin.json  skills/guide/SKILL.md  skills/n.md
            skills/out -> tmp/outside          a folder link that leads out
            skills/secret-link.md -> tmp/outside/secret.md
            skills/inner-link.md -> skills/guide/SKILL.md
            skills/evil -> tmp/wc-evil/skills  a link to the look-alike folder
            skills/deep -> skills/guide/references
        tmp/wc-evil/skills/guide/SKILL.md      a look-alike folder beside it
        tmp/outside/secret.md
        tmp/into -> tmp/wc/skills              a link from outside into the plugin
        tmp/hooks/hooks.json                   what wc/skills/deep/../../../hooks/hooks.json names, read as written
    """

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix='wc-hook-test-'))
        t = cls.tmp
        cls.root = t / 'wc'
        for f in ['hooks/hooks.json', '.claude-plugin/plugin.json', 'skills/guide/SKILL.md', 'skills/n.md',
                  'skills/guide/references/plan.md']:
            (cls.root / f).parent.mkdir(parents=True, exist_ok=True)
            (cls.root / f).write_text('{}\n' if f.endswith('.json') else 'plugin file\n')
        for f in ['wc-evil/skills/guide/SKILL.md', 'outside/secret.md', 'hooks/hooks.json',
                  'home/hooks/hooks.json', 'home/.claude-plugin/plugin.json', 'home/secret.md']:
            (t / f).parent.mkdir(parents=True, exist_ok=True)
            (t / f).write_text('{}\n' if f.endswith('.json') else 'not the plugin\n')
        cls.skill = cls.root / 'skills' / 'guide' / 'SKILL.md'
        cls.links = all([
            link(str(t / 'outside'), str(cls.root / 'skills' / 'out')),
            link(str(t / 'outside' / 'secret.md'), str(cls.root / 'skills' / 'secret-link.md')),
            link(str(cls.skill), str(cls.root / 'skills' / 'inner-link.md')),
            link(str(cls.root / 'skills'), str(t / 'into')),
            link(str(t / 'wc-evil' / 'skills'), str(cls.root / 'skills' / 'evil')),
            link(str(cls.root / 'skills' / 'guide' / 'references'), str(cls.root / 'skills' / 'deep')),
        ])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def ask(self, path, root=None, tool='Read', raw=None, env=None, cwd=None):
        """The hook's answer for a Read of `path` (a str, as Claude Code would send it): 'allow' or None."""
        body = raw if raw is not None else json.dumps({
            'session_id': 's', 'transcript_path': str(self.tmp / 'log.jsonl'), 'cwd': str(self.tmp),
            'permission_mode': 'default', 'hook_event_name': 'PreToolUse', 'tool_name': tool,
            'tool_input': {'file_path': path}, 'tool_use_id': 'toolu_1'}, ensure_ascii=False)
        e = {'CLAUDE_PLUGIN_ROOT': str(self.root if root is None else root)}
        e.update(env or {})
        if root is False:
            e.pop('CLAUDE_PLUGIN_ROOT')
        code, out, _ = run_hook('read', body, e, cwd=cwd)
        self.assertEqual(code, 0, 'the hook must always exit 0')
        if out.strip() == '':
            return None
        self.assertEqual(out.strip(), ALLOW, 'the only thing the hook may print is the allow answer')
        json.loads(out)
        return 'allow'

    def need_links(self):
        if not self.links:
            self.skipTest('this system would not make symbolic links')

    # Allowed: the plugin's own ordinary files.
    def test_allows_a_plugin_file(self):
        self.assertEqual(self.ask(str(self.skill)), 'allow')

    def test_allows_a_deeper_plugin_file(self):
        self.assertEqual(self.ask(str(self.root / 'skills/guide/references/plan.md')), 'allow')

    def test_allows_the_real_installed_plugin(self):
        self.assertEqual(self.ask(str(PLUGIN / 'skills/guide/SKILL.md'), root=PLUGIN), 'allow')
        self.assertIsNone(self.ask(str(ROOT / 'README.md'), root=PLUGIN))

    def test_allows_with_a_trailing_slash_on_the_root(self):
        self.assertEqual(self.ask(str(self.skill), root=str(self.root) + os.sep), 'allow')

    def test_allows_escaped_slashes(self):
        raw = json.dumps({'tool_name': 'Read', 'tool_input': {'file_path': str(self.skill)}}).replace('/', '\\/')
        self.assertEqual(self.ask(None, raw=raw), 'allow')

    def test_allows_spaces_and_non_ascii_in_folder_names(self):
        root = self.tmp / 'Jos\u00e9 M\u00fcller' / 'wc'
        shutil.copytree(self.root / 'hooks', root / 'hooks')
        shutil.copytree(self.root / '.claude-plugin', root / '.claude-plugin')
        (root / 'a.md').write_text('x\n')
        self.assertEqual(self.ask(str(root / 'a.md'), root=root), 'allow')

    def test_silent_on_a_path_through_a_link_into_the_plugin(self):
        # The same file today, but whoever can write to tmp could swap the link between check and read.
        self.need_links()
        self.assertIsNone(self.ask(str(self.tmp / 'into' / 'guide' / 'SKILL.md')))

    def test_silent_on_another_spelling_of_the_root(self):
        upper = self.tmp / 'WC'
        if not upper.exists():
            # A disk that tells case apart (Linux): WC is another folder, here dressed as the plugin.
            for f in ['hooks/hooks.json', '.claude-plugin/plugin.json', 'skills/guide/SKILL.md']:
                (upper / f).parent.mkdir(parents=True, exist_ok=True)
                (upper / f).write_text('{}\n')
        # Where case doesn't count (Mac, Windows), WC is the plugin's own folder, but spelled otherwise
        # than Claude Code wrote it; no answer either way.
        self.assertIsNone(self.ask(str(upper / 'skills' / 'guide' / 'SKILL.md')))

    def test_silent_on_a_link_to_a_folder_whose_name_ends_in_a_line_break(self):
        # $(pwd -P) would drop the line break and read the folder back as the plugin's own.
        if WINDOWS:
            self.skipTest('Windows allows no line breaks in names')
        self.need_links()
        twin = self.tmp / 'wc\n'
        twin.mkdir(exist_ok=True)
        (twin / 'secret.md').write_text('not the plugin\n')
        nl = self.root / 'skills' / 'nl'
        if not nl.exists():
            os.symlink(str(twin), str(nl))
        self.assertIsNone(self.ask(str(nl / 'secret.md')))

    # Silent: anything outside, or anything it can't be sure of.
    def test_silent_outside_the_plugin(self):
        self.assertIsNone(self.ask(str(self.tmp / 'outside' / 'secret.md')))

    def test_silent_on_a_look_alike_folder(self):
        self.assertIsNone(self.ask(str(self.tmp / 'wc-evil' / 'skills/guide/SKILL.md')))

    def test_silent_on_a_link_to_a_look_alike_folder(self):
        # Starts with the plugin's folder as written, but leads to wc-evil, whose name starts with "wc".
        self.need_links()
        self.assertIsNone(self.ask(str(self.root / 'skills' / 'evil' / 'guide' / 'SKILL.md')))

    def test_silent_on_dot_dot_out(self):
        self.assertIsNone(self.ask(str(self.root) + '/skills/../../outside/secret.md'))

    def test_silent_on_dot_dot_even_inside(self):
        self.assertIsNone(self.ask(str(self.root) + '/skills/../skills/guide/SKILL.md'))

    def test_silent_on_dot_dot_through_a_link(self):
        # Followed on disk, deep/../../.. is the plugin's folder; read as written, it is tmp. Read and the
        # hook could disagree, so the hook must not answer.
        self.need_links()
        self.assertIsNone(self.ask(str(self.root) + '/skills/deep/../../../hooks/hooks.json'))

    def test_silent_on_dot_and_doubled_slashes(self):
        self.assertIsNone(self.ask(str(self.root) + '/./skills/guide/SKILL.md'))
        self.assertIsNone(self.ask(str(self.root) + '//skills/guide/SKILL.md'))

    def test_silent_on_a_folder_link_out_of_the_plugin(self):
        self.need_links()
        self.assertIsNone(self.ask(str(self.root / 'skills' / 'out' / 'secret.md')))

    def test_silent_on_a_file_link_out_of_the_plugin(self):
        self.need_links()
        self.assertIsNone(self.ask(str(self.root / 'skills' / 'secret-link.md')))

    def test_silent_on_a_file_link_even_inside(self):
        self.need_links()
        self.assertIsNone(self.ask(str(self.root / 'skills' / 'inner-link.md')))

    def test_silent_on_a_missing_file_and_a_folder(self):
        self.assertIsNone(self.ask(str(self.root / 'skills' / 'nothing.md')))
        self.assertIsNone(self.ask(str(self.root / 'skills' / 'guide')))
        self.assertIsNone(self.ask(str(self.root / 'skills' / 'guide') + '/'))

    def test_silent_on_other_tools(self):
        for tool in ['Write', 'Edit', 'Bash', 'Grep', 'ReadMcpResource', 'mcp__x__Read', 'read']:
            self.assertIsNone(self.ask(str(self.skill), tool=tool), tool)

    def test_silent_on_relative_and_home_paths(self):
        self.assertIsNone(self.ask('skills/guide/SKILL.md', cwd=self.root))
        self.assertIsNone(self.ask('~/wc/skills/guide/SKILL.md', env={'HOME': str(self.tmp)}, cwd=self.root))

    def test_silent_on_a_smuggled_second_key(self):
        # A key that ends in "file_path" holding a plugin path, ahead of the real one outside.
        outside = json.dumps(str(self.tmp / 'outside' / 'secret.md'))
        inside = json.dumps(str(self.skill))
        raw = '{"tool_name":"Read","tool_input":{"\\"file_path":%s,"file_path":%s}}' % (inside, outside)
        self.assertIsNone(self.ask(None, raw=raw))
        raw = '{"tool_name":"Read","tool_input":{"file_path":%s,"file_path":%s}}' % (inside, outside)
        self.assertIsNone(self.ask(None, raw=raw))
        raw = '{"tool_name":"Read","tool_name":"Bash","tool_input":{"file_path":%s}}' % inside
        self.assertIsNone(self.ask(None, raw=raw))

    def test_silent_on_escapes_it_does_not_decode(self):
        # "\n.md" means a line break then ".md" to Claude Code; a hook that dropped the backslash would
        # check skills/n.md, a plugin file, instead.
        base = json.dumps(str(self.root / 'skills'))[1:-1]
        for tail in ['/\\n.md', '/\\u006e.md', '/guide/\\"SKILL.md', '/guide/SKILL.md\\t']:
            raw = '{"tool_name":"Read","tool_input":{"file_path":"%s%s"}}' % (base, tail)
            self.assertIsNone(self.ask(None, raw=raw), tail)

    def test_silent_on_control_characters(self):
        # Claude Code escapes these (\u0001), so a raw one means the input isn't what it seems.
        raw = json.dumps({'tool_name': 'Read', 'tool_input': {'file_path': str(self.skill)}})
        if not WINDOWS:  # Windows allows no such names
            (self.root / 'skills' / 'S\x01K.md').write_text('plugin file\n')
            self.assertIsNone(self.ask(None, raw=raw.replace('guide/SKILL', 'S\x01K')))
        self.assertIsNone(self.ask(None, raw=raw.replace('SKILL', 'SK\x01ILL')))
        self.assertIsNone(self.ask(None, raw=raw.replace('SKILL', 'SK\nILL')))

    def test_silent_on_bad_input(self):
        for raw in ['', 'not json', '{', '{"tool_name":"Read"}', '{"tool_name":"Read","tool_input":{}}',
                    '{"tool_name":"Read","tool_input":{"file_path":null}}',
                    '{"tool_name":"Read","tool_input":{"file_path":42}}',
                    '{"tool_name":"Read","tool_input":{"file_path":""}}',
                    '{"tool_input":{"file_path":%s}}' % json.dumps(str(self.skill)),
                    '{"tool_name":"Read","tool_input":{"file_path":"%s' % json.dumps(str(self.skill))[1:-1],
                    '{"tool_name":"Read","tool_input":{"file_path":%s}}' % json.dumps(str(self.skill) + 'x' * 5000)]:
            self.assertIsNone(self.ask(None, raw=raw), raw[:60])
        self.assertIsNone(self.ask(None, raw=b'\xff\xfe\x00garbage'.decode('latin-1')))

    def test_silent_without_a_real_plugin_root(self):
        p = str(self.skill)
        self.assertIsNone(self.ask(p, root=False))
        self.assertIsNone(self.ask(p, root=''))
        self.assertIsNone(self.ask(p, root='wc'))                       # relative
        self.assertIsNone(self.ask(p, root=self.tmp))                   # a folder above it, not a plugin
        self.assertIsNone(self.ask(p, root=self.root / 'skills'))       # a folder inside, not the plugin
        self.assertIsNone(self.ask(p, root=self.root / 'nothing'))
        self.assertIsNone(self.ask(str(ROOT / 'README.md'), root=ROOT))  # the repo, which isn't the plugin
        self.assertIsNone(self.ask(p, root='/'))
        if WINDOWS:
            self.assertIsNone(self.ask(p, root=Path(p).anchor))

    def test_silent_when_the_root_is_the_home_folder(self):
        home = self.tmp / 'home'  # dressed as a plugin, but it is HOME
        self.assertIsNone(self.ask(str(home / 'secret.md'), root=home, env={'HOME': str(home)}))

    def test_windows_forms(self):
        p = str(self.skill)
        if not WINDOWS:
            # On a Mac or Linux these name no file the plugin owns; a backslash is part of a name there.
            self.assertIsNone(self.ask('C:\\wc\\skills\\guide\\SKILL.md'))
            self.assertIsNone(self.ask(str(self.root) + '\\..\\outside\\secret.md'))
            self.assertIsNone(self.ask(str(self.root / 'skills') + '\\guide/SKILL.md'))
            return
        # On Windows: either slash, either case of drive letter, as Claude Code and Git Bash write them.
        self.assertEqual(self.ask(p), 'allow')
        self.assertEqual(self.ask(p.replace('\\', '/')), 'allow')
        self.assertEqual(self.ask(p[0].lower() + p[1:]), 'allow')
        self.assertEqual(self.ask(p[0].upper() + p[1:]), 'allow')
        self.assertEqual(self.ask(p, root=str(self.root).replace('\\', '/')), 'allow')
        self.assertEqual(self.ask(p, root=str(self.root)[0].lower() + str(self.root)[1:]), 'allow')
        self.assertIsNone(self.ask(p + ':stream'))                       # a second colon
        self.assertIsNone(self.ask('\\\\localhost\\' + p[0] + '$' + p[2:]))  # a network share
        self.assertIsNone(self.ask(str(self.root) + '\\skills\\..\\..\\outside\\secret.md'))
        self.assertIsNone(self.ask(str(self.tmp / 'wc-evil' / 'skills' / 'guide' / 'SKILL.md')))
        # Git Bash reads /c/... as C:\, but Read opens \c\... on the current drive.
        self.assertIsNone(self.ask('/' + p[0].lower() + p[2:].replace('\\', '/')))
        # Windows trims a dot or a space at the end of a part; the hook must not guess how.
        self.assertIsNone(self.ask(str(self.root) + '\\skills.\\guide\\SKILL.md'))
        self.assertIsNone(self.ask(str(self.root) + '\\skills \\guide\\SKILL.md'))
        self.assertIsNone(self.ask(str(self.root) + '\\skills\\.. \\skills\\guide\\SKILL.md'))

    def test_registered_for_read_only_and_never_blocks(self):
        hooks = json.loads((PLUGIN / 'hooks' / 'hooks.json').read_text())['hooks']
        pre = hooks.get('PreToolUse')
        self.assertEqual(len(pre), 1)
        self.assertEqual(pre[0].get('matcher'), 'Read')
        [h] = pre[0]['hooks']
        self.assertEqual(h['type'], 'command')
        self.assertIn('${CLAUDE_PLUGIN_ROOT}/scripts/read-own-files.sh', h['command'])
        self.assertTrue(h['command'].endswith('|| true'), 'a crash must mean no answer, never a block')
        self.assertIn('Stop', hooks)

    def test_fast(self):
        _, _, took = run_hook('read', json.dumps({'tool_name': 'Read', 'tool_input': {'file_path': str(self.skill)}}),
                              {'CLAUDE_PLUGIN_ROOT': str(self.root)})
        self.assertLess(took, 3)


# next-card.sh ----------------------------------------------------------------------------------

NEXT = ('{"hookSpecificOutput":{"hookEventName":"Stop","additionalContext":"Next card: %s"}}')


def compact(obj):
    """JSON as Claude Code writes its session log: no spaces after the separators."""
    return json.dumps(obj, separators=(',', ':'))


def hook_ask_line(topic):
    """The line Claude Code writes to the session log when next-card.sh asked to carry on."""
    out = NEXT % topic + '\n'
    return compact({'type': 'attachment', 'attachment': {
        'type': 'hook_success', 'hookName': 'Stop', 'hookEvent': 'Stop', 'content': '', 'stdout': out,
        'stderr': '', 'exitCode': 0, 'command': 'sh "${CLAUDE_PLUGIN_ROOT}/scripts/next-card.sh"'}})


def card_line(tool_id):
    return compact({'type': 'assistant', 'message': {'role': 'assistant', 'content': [
        {'type': 'text', 'text': 'Recap.'},
        {'type': 'tool_use', 'id': tool_id, 'name': 'AskUserQuestion', 'input': {'questions': []}}]}})


def result_line(tool_id, error=False):
    block = {'tool_use_id': tool_id, 'type': 'tool_result', 'content': 'User picked: A'}
    if error:
        block['is_error'] = True
    return compact({'type': 'user', 'message': {'role': 'user', 'content': [block]}})


class NextCardHook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix='wc-next-test-'))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def log(self, *lines, name='log.jsonl'):
        p = self.tmp / name
        p.write_text(''.join(line + '\n' for line in lines))
        return str(p)

    def stop(self, reply, active=False, transcript=None, raw=None):
        """What the hook prints for a reply: the topic it carries on with, or None."""
        body = raw if raw is not None else json.dumps({
            'session_id': 's', 'transcript_path': transcript if transcript is not None else str(self.tmp / 'none.jsonl'),
            'cwd': str(self.tmp), 'hook_event_name': 'Stop', 'stop_hook_active': active,
            'last_assistant_message': reply})
        code, out, took = run_hook('next', body)
        self.assertEqual(code, 0, 'the hook must always exit 0')
        if out.strip() == '':
            return None
        data = json.loads(out)  # whatever it prints must be one valid JSON object
        self.assertNotIn('decision', json.dumps(data), 'it must never block')
        ctx = data['hookSpecificOutput']['additionalContext']
        self.assertEqual(data['hookSpecificOutput']['hookEventName'], 'Stop')
        self.assertTrue(ctx.startswith('Next card: '))
        return ctx[len('Next card: '):]

    CARD = 'Here is where we are.\n\n**Next card:** pick a palette'

    def test_carries_on_when_the_reply_ends_on_next_card(self):
        self.assertEqual(self.stop(self.CARD), 'pick a palette')

    def test_trailing_blank_lines_and_spaces(self):
        self.assertEqual(self.stop(self.CARD + '   \n\n  \n'), 'pick a palette')
        self.assertEqual(self.stop('  **Next card:**   who reads it  '), 'who reads it')

    def test_nothing_without_the_line(self):
        self.assertIsNone(self.stop('Here is the plan. Tell me what you think.'))
        self.assertIsNone(self.stop(''))
        self.assertIsNone(self.stop('Next card: pick a palette'))  # not the bold form the skills write

    def test_nothing_when_the_line_is_not_last(self):
        self.assertIsNone(self.stop('**Next card:** pick a palette\n\nActually, one more thing.'))

    def test_nothing_for_an_empty_topic(self):
        self.assertIsNone(self.stop('Recap.\n**Next card:**   '))

    def test_topic_with_quotes_and_backslashes_stays_valid_json(self):
        self.assertEqual(self.stop('**Next card:** the "big" C:\\ question'), 'the "big" C:\\ question')

    def test_long_topic_is_cut_at_a_space(self):
        topic = self.stop('**Next card:** ' + 'word ' * 60)
        self.assertLessEqual(len(topic), 123)
        self.assertTrue(topic.endswith('...'))

    def test_loop_guard_after_its_own_ask_with_no_card(self):
        log = self.log(card_line('toolu_old'), result_line('toolu_old'), hook_ask_line('pick a palette'),
                       compact({'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': self.CARD}]}}))
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=log))

    def test_carries_on_again_once_a_card_was_answered(self):
        log = self.log(hook_ask_line('pick a palette'), card_line('toolu_A'), result_line('toolu_A'))
        self.assertEqual(self.stop(self.CARD, active=True, transcript=log), 'pick a palette')

    def test_a_refused_card_does_not_count(self):
        log = self.log(hook_ask_line('pick a palette'), card_line('toolu_A'), result_line('toolu_A', error=True))
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=log))

    def test_a_card_from_before_its_ask_does_not_count(self):
        log = self.log(card_line('toolu_A'), result_line('toolu_A'), hook_ask_line('pick a palette'))
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=log))

    def test_quiet_when_the_log_is_missing_or_bad(self):
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=str(self.tmp / 'missing.jsonl')))
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=''))
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=self.log(name='empty.jsonl')))
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=self.log('\x00\xff not json {{{', name='bad.jsonl')))
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=str(self.tmp)))  # a folder
        raw = json.dumps({'stop_hook_active': True, 'last_assistant_message': self.CARD})  # no path at all
        self.assertIsNone(self.stop(None, raw=raw))

    def test_a_log_path_with_spaces(self):
        log = self.log(hook_ask_line('x'), card_line('toolu_A'), result_line('toolu_A'), name='my log (1).jsonl')
        self.assertEqual(self.stop(self.CARD, active=True, transcript=log), 'pick a palette')

    def test_backslashes_in_the_log_path(self):
        if not WINDOWS:
            # A backslash is part of a name here: the file is read as written, and a Windows path is no file.
            log = self.log(hook_ask_line('x'), card_line('toolu_A'), result_line('toolu_A'), name='back\\slash.jsonl')
            self.assertEqual(self.stop(self.CARD, active=True, transcript=log), 'pick a palette')
            self.assertIsNone(self.stop(self.CARD, active=True, transcript='C:\\Users\\x\\log.jsonl'))
            return
        # On Windows, as Claude Code writes it (backslashes, escaped in the JSON) and as Git Bash does.
        p = self.log(hook_ask_line('x'), card_line('toolu_A'), result_line('toolu_A'), name='win.jsonl')
        for form in [p, p.replace('\\', '/'), p[0].lower() + p[1:]]:
            self.assertEqual(self.stop(self.CARD, active=True, transcript=form), 'pick a palette', form)
        self.log(hook_ask_line('x'), name='win.jsonl')
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=p), 'the loop guard holds on a Windows path')

    def test_reads_only_the_last_8_mb(self):
        # A long session's log is read from its end only, on every system: an ask further back than that
        # isn't seen, so the hook stays quiet (one card fewer) rather than read hundreds of MB. A space and
        # brackets in the name (a Windows user folder) still go to tail.
        filler = compact({'type': 'user', 'message': {'content': 'x' * 2000}})
        log = self.log(hook_ask_line('a'), card_line('toolu_A'), result_line('toolu_A'), *[filler] * 4500, name='long log (1).jsonl')
        self.assertIsNone(self.stop(self.CARD, active=True, transcript=log))

    def test_a_turn_the_user_started_always_gets_its_card(self):
        log = self.log(hook_ask_line('pick a palette'))
        self.assertEqual(self.stop(self.CARD, active=False, transcript=log), 'pick a palette')

    def test_quiet_on_bad_input(self):
        for raw in ['', 'not json', '{', '{"stop_hook_active":false}', '{"last_assistant_message":null}',
                    '{"last_assistant_message":"**Next card:** cut off']:
            self.assertIsNone(self.stop(None, raw=raw), raw)

    def test_fast_on_a_big_log(self):
        filler = json.dumps({'type': 'user', 'message': {'content': 'x' * 2000}})
        lines = [filler] * 6000 + [hook_ask_line('a'), card_line('toolu_A'), result_line('toolu_A')]
        log = self.log(*lines, name='big.jsonl')
        start = time.monotonic()
        self.assertEqual(self.stop(self.CARD, active=True, transcript=log), 'pick a palette')
        self.assertLess(time.monotonic() - start, 8, 'Claude Code stops the hook at 10 seconds')


# Faults ----------------------------------------------------------------------------------------
# (hook, what the fault is, text in the hook, what replaces it, tests that must fail). Where two guards
# cover the same case, one fault breaks both: the texts and replacements are then lists, in step.
# Some cases can't arise on Windows, so their tests can't fail there: no control characters in file
# names, a backslash is a separator, and Git Bash reads ".." as written rather than through a link.


def not_windows(tests):
    return [] if WINDOWS else tests


FAULTS = [
    ('read', 'compares folders by spelling (a prefix) instead of by identity',
     '  if [ "$d" -ef "$real_root" ]; then', '  if case $real_dir in "$real_root"*) true;; *) false;; esac; then',
     ['test_silent_on_a_link_to_a_look_alike_folder']),
    ('read', 'folders read as written, links not followed',
     'real_dir=$(real "$dir")', 'real_dir=$(printf %s "$dir")',
     ['test_silent_on_a_folder_link_out_of_the_plugin']),
    ('read', 'a link as the file itself is accepted',
     '[ -f "$path" ] && [ ! -L "$path" ] || exit 0', '[ -f "$path" ] || exit 0',
     ['test_silent_on_a_file_link_out_of_the_plugin', 'test_silent_on_a_file_link_even_inside']),
    ('read', 'any file type, folders included',
     '[ -f "$path" ] && [ ! -L "$path" ] || exit 0', '[ -e "$path" ] && [ ! -L "$path" ] || exit 0',
     ['test_silent_on_a_missing_file_and_a_folder']),
    ('read', '".." and "." accepted (with the Windows rule on a part ending in a dot, which covers them there)',
     ['*//*|*/./*|*/../*) return 1', '    case "$p/" in *./*|*\\ /*) return 1 ;; esac\n'], ['*//*) return 1', ''],
     ['test_silent_on_dot_dot_even_inside', 'test_silent_on_dot_and_doubled_slashes'] + not_windows(['test_silent_on_dot_dot_through_a_link'])),
    ('read', 'doubled slashes accepted',
     '*//*|*/./*|*/../*) return 1', '*/./*|*/../*) return 1',
     ['test_silent_on_dot_and_doubled_slashes']),
    ('read', 'any tool, not only Read',
     'if (str(input, "tool_name") != "Read") exit 0', '',
     ['test_silent_on_other_tools']),
    ('read', 'tool names matched loosely',
     'if (str(input, "tool_name") != "Read") exit 0', 'if (tolower(input) !~ /read/) exit 0',
     ['test_silent_on_other_tools']),
    ('read', 'a key may appear more than once',
     '    if (n != 1) return "\\003"\n', '',
     ['test_silent_on_a_smuggled_second_key']),
    ('read', 'any escape accepted (the backslash dropped)',
     '        if (c != "\\\\" && c != "/") return "\\003"\n', '',
     ['test_silent_on_escapes_it_does_not_decode']),
    ('read', 'control characters accepted',
     '} else if (c ~ /[[:cntrl:]]/) return "\\003"', '}',
     not_windows(['test_silent_on_control_characters'])),
    ('read', 'a value cut off at the end of the input is accepted (with control characters, which guard it too)',
     ['    return "\\003"\n  }\n  { input', '} else if (c ~ /[[:cntrl:]]/) return "\\003"'],
     ['    return out\n  }\n  { input', '}'],
     ['test_silent_on_bad_input']),
    ('read', 'relative paths accepted (with the root-prefix rule, which rejects them too)',
     ["    case $1 in /*) p=$1 ;; *) return 1 ;; esac", 'case $path in "$root"/*) ;; *) exit 0 ;; esac'], ["    p=$1", ''],
     ['test_silent_on_relative_and_home_paths']),
    ('read', 'backslashes on a Mac or Linux taken as separators',
     "    [A-Za-z]:[\\\\/]*) printf '%s' \"$1\" | tr '\\\\' '/' ;;\n    *) return 1 ;;",
     "    *) printf '%s' \"$1\" | tr '\\\\' '/' ;;",
     not_windows(['test_windows_forms'])),
    # A second guard: Git Bash sees no file at name:stream either, so no test can fail without it.
    ('read', 'a second colon on Windows accepted',
     '    case ${p#?:} in *:*) return 1 ;; esac', '',
     []),
    ('read', 'a path need not start with the root as written',
     'case $path in "$root"/*) ;; *) exit 0 ;; esac', '',
     not_windows(['test_silent_on_a_path_through_a_link_into_the_plugin']) + (['test_windows_forms'] if WINDOWS else [])),
    ('read', 'drive letters compared by case (checked on Windows only)',
     'path=$(drive_up "$path")', '',
     ['test_windows_forms'] if WINDOWS else []),
    ('read', 'a folder name ending in a line break cut short',
     '  r=$(cd -P -- "$1" 2>/dev/null && pwd -P && echo .) || return 1\n  r=${r%?.}\n',
     '  r=$(cd -P -- "$1" 2>/dev/null && pwd -P) || return 1\n',
     not_windows(['test_silent_on_a_link_to_a_folder_whose_name_ends_in_a_line_break'])),
    ('read', 'any folder accepted as the plugin',
     '[ -f "$real_root/hooks/hooks.json" ] && [ -f "$real_root/.claude-plugin/plugin.json" ] || exit 0', '',
     ['test_silent_without_a_real_plugin_root']),
    ('read', 'the home folder accepted as the plugin',
     '[ -n "${HOME-}" ] && [ "$real_root" -ef "$HOME" ] && exit 0', '',
     ['test_silent_when_the_root_is_the_home_folder']),
    ('read', 'a crash or a non-zero exit',
     'unset CDPATH\n', 'unset CDPATH\nexit 3\n',
     ['test_allows_a_plugin_file']),
    ('next', 'no loop guard',
     '    if (asked_for_nothing(', '    if (0 && asked_for_nothing(',
     ['test_loop_guard_after_its_own_ask_with_no_card', 'test_quiet_when_the_log_is_missing_or_bad']),
    ('next', 'a refused card counts as answered',
     'ok = !index(l, "\\"is_error\\":true")', 'ok = 1',
     ['test_a_refused_card_does_not_count']),
    ('next', 'an unreadable log lets it carry on',
     'if (!read || !fired) return 1', 'if (!read || !fired) return 0',
     ['test_quiet_when_the_log_is_missing_or_bad']),
    ('next', 'a card from before its last ask counts',
     'fired = 1; pending = 1; split("", asked); next_result = 0; continue', 'fired = 1; continue',
     ['test_a_card_from_before_its_ask_does_not_count']),
    ('next', 'an escaped backslash in the log path taken as unreadable (every Windows path)',
     '    path = restore(path, "\\001", "\\\\")\n', '    if (index(path, "\\001")) return 1\n',
     ['test_backslashes_in_the_log_path'] + (['test_carries_on_again_once_a_card_was_answered', 'test_a_log_path_with_spaces',
                                              'test_fast_on_a_big_log'] if WINDOWS else [])),
    ('next', 'a Windows path kept with backslashes, so read whole, never by tail (checked on Windows only)',
     '    if (path ~ /^[A-Za-z]:\\\\/ || substr(path, 1, 2) == "\\\\\\\\") path = restore(path, "\\\\", "/")\n', '',
     ['test_reads_only_the_last_8_mb'] if WINDOWS else []),
    ('next', 'tail refused for a space, brackets, a drive letter or a short name',
     '/^([A-Za-z]:)?[A-Za-z0-9_\\/.+~ ()-]+$/', '/^[A-Za-z0-9_\\/.+-]+$/',
     ['test_reads_only_the_last_8_mb']),
    ('next', 'the whole log read, however long',
     'src = "tail -c 8000000 \\"" path "\\" 2>/dev/null"; else', 'src = ""; else',
     ['test_reads_only_the_last_8_mb']),
    ('next', 'carries on after any reply',
     'if (substr(last, 1, 14) != "**Next card:**") exit 0', '',
     ['test_nothing_without_the_line']),
    ('next', 'reads the first line, not the last',
     'for (j = lines; j >= 1; j--)', 'for (j = 1; j <= lines; j++)',
     ['test_nothing_when_the_line_is_not_last']),
    ('next', 'carries on with an empty topic',
     '    if (topic == "") exit 0\n', '',
     ['test_nothing_for_an_empty_topic']),
    ('next', 'escapes not put back',
     'topic = restore(restore(topic, "\\001", "\\\\" "\\\\"), "\\002", "\\\\" "\\"")', '',
     ['test_topic_with_quotes_and_backslashes_stays_valid_json']),
    ('next', 'no cut on a runaway topic',
     'if (length(topic) > 120) {', 'if (0) {',
     ['test_long_topic_is_cut_at_a_space']),
    ('next', 'exits non-zero',
     "'\nexit 0\n", "'\nexit 1\n",
     ['test_nothing_without_the_line', 'test_carries_on_when_the_reply_ends_on_next_card']),
]


def run_tests(names=None):
    """Runs the tests (all, or the named ones); returns the unittest result."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for case in (ReadHook, NextCardHook):
        for name in loader.getTestCaseNames(case):
            if names is None or name in names:
                suite.addTest(case(name))
    stream = sys.stderr if names is None else io.StringIO()  # a fault's expected failures stay quiet
    return unittest.TextTestRunner(verbosity=0 if names else 1, stream=stream).run(suite)


def prove():
    missed = 0
    work = Path(tempfile.mkdtemp(prefix='wc-hook-prove-'))
    real = dict(HOOKS)
    try:
        for n, (which, what, old, new, expect) in enumerate(FAULTS, 1):
            if not expect:
                print(f'  skip  {which}: {what} (no test can fail for it on this system)')
                continue
            text = real[which].read_text()
            olds, news = (old, new) if isinstance(old, list) else ([old], [new])
            if any(text.count(o) != 1 for o in olds):
                print(f'  STALE {which}: {what}: the text to break is not in the hook exactly once')
                missed += 1
                continue
            for o, w in zip(olds, news):
                text = text.replace(o, w)
            copy = work / f'{n}-{real[which].name}'
            copy.write_text(text)
            HOOKS[which] = copy
            result = run_tests(set(expect))
            HOOKS[which] = real[which]
            failed = {t.id().rsplit('.', 1)[1] for t, _ in result.failures + result.errors}
            if result.testsRun != len(expect):
                print(f'  ERROR {which}: {what}: ran {result.testsRun} of {len(expect)} named tests')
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
    if result.testsRun == 0:
        print('No tests ran, so nothing passed.')
        sys.exit(1)
    sys.exit(0 if result.wasSuccessful() else 1)
