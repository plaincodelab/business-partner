import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
DELEGATES = ('investigator', 'engineer', 'reviewer')
ROLES = ('director', *DELEGATES)
SOURCES = {
    'INTEGRATE.md', 'kit/AGENTS.md', 'kit/CLAUDE.md', 'kit/opencode.jsonc',
    *(f'kit/.agents/agents/{role}.md' for role in ROLES),
    *(f'kit/.claude/agents/kit-{role}.md' for role in ROLES),
    *(f'kit/.codex/agents/kit-{role}.toml' for role in DELEGATES),
    *(f'kit/.{host}/commands/engineering-health.md' for host in ('claude', 'opencode')),
    *(f'kit/.agents/skills/engineering-health/{name}' for name in (
        'SKILL.md', 'agents/openai.yaml', 'references/system.md', 'references/ui-ux.md')),
}


class OfflineTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.script = self.base / 'partner.py'
        self.script.write_bytes((ROOT / 'partner.py').read_bytes())
        (self.base / 'INTEGRATE.md').write_bytes(b'Not the embedded guide')
        (self.base / 'kit').mkdir()
        (self.base / 'kit/AGENTS.md').write_bytes(b'Not the embedded kit')

    def snapshot(self):
        return {p.relative_to(self.base): p.read_bytes() if p.is_file() else None
                for p in self.base.rglob('*')}

    def cli(self, *args, answers=b'', prefix=()):
        before = self.snapshot()
        result = subprocess.run(
            [sys.executable, '-IBS', *prefix, self.script, *args], cwd=self.base,
            env=dict(os.environ, HOME=str(self.base), PATH='', LC_ALL='C'),
            capture_output=True, input=answers, timeout=10,
        )
        self.assertEqual(self.snapshot(), before)
        return result

    def test_self_contained_exact_utf8_reference(self):
        result = self.cli('--offline-upgrade')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b'')
        header, records = result.stdout.split(b'\n\n', 1)
        text = header.decode('utf-8')
        self.assertTrue(text.startswith('Business Partner | Offline upgrade reference'))
        for phrase in ('.txt', 'monorepo', 'host discovery', 'reference only', 'No new permissions',
                       'Do not run the installer', 'wait for approval', 'authenticity'):
            self.assertIn(phrase, text)
        self.assertNotIn('Found on PATH', text)
        self.assertEqual(text.splitlines()[-1], 'Snapshot SHA-256: ' + hashlib.sha256(records).hexdigest())
        for name in sorted(SOURCES):
            expected = (ROOT / name).read_bytes()
            heading, records = records.split(b'\n', 1)
            self.assertEqual(heading.decode('utf-8'), f'=== FILE: {name} ({len(expected)} UTF-8 bytes) ===')
            self.assertEqual(records[:len(expected)], expected, name)
            self.assertEqual(records[len(expected):len(expected) + 2], b'\n\n')
            records = records[len(expected) + 2:]
        self.assertEqual(records, b'')

        # A second run must not even probe PATH, resolve a project or prompt.
        guard = '''
import builtins, pathlib, runpy, shutil, sys
def unexpected(*args):
    raise AssertionError(args)
shutil.which = pathlib.Path.home = builtins.input = unexpected
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name='__main__')
'''
        guarded = self.cli('--offline-upgrade', prefix=('-c', guard))
        self.assertEqual(guarded.returncode, 0, guarded.stderr)
        self.assertEqual(guarded.stdout, result.stdout)

    def test_offline_must_be_used_alone(self):
        for extra in [('new',), ('--agents', 'all'), ('--engineering-health',),
                      ('--no-engineering-health',), ('--skill-only',), ('--integrate',),
                      ('--dry-run',), ('--yes',), ('--offline-upgrade',), ('--help',),
                      ('--',), ('--agents', 'all', '--yes', '--')]:
            for args in [('--offline-upgrade', *extra), (*extra, '--offline-upgrade')]:
                with self.subTest(args=args):
                    result = self.cli(*args)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, b'')
                    self.assertIn(b'--offline-upgrade', result.stderr)

    def test_flag_is_not_an_interactive_destination(self):
        result = self.cli('--agents', 'core', answers=b'--offline-upgrade\nn\ny\n')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'command line', result.stderr)

    def test_existing_handoff_offers_offline_reference(self):
        result = self.cli('kit', '--dry-run')
        self.assertEqual(result.returncode, 0, result.stderr)
        for phrase in (b'python3 -I partner.py --offline-upgrade', b'.txt', b'monorepo',
                       b'host discovery', b'No files written'):
            self.assertIn(phrase, result.stdout)


if __name__ == '__main__':
    unittest.main()
