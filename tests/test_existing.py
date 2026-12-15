import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'kit'
SKILL = Path('.agents/skills/engineering-health')


class ExistingProjectTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.project = self.base / 'existing project'
        self.add('src/main.py', b'local work\n')
        self.add('.git', b'gitdir: ../worktree\n')
        self.add('.claude/hooks/local', b'keep this hook\n')

    def add(self, name, data=b'local\r\n'):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def snapshot(self):
        return {p.relative_to(self.project): p.read_bytes() if p.is_file() else None
                for p in self.project.rglob('*')}

    def command(self, *args):
        return [sys.executable, '-IBS', str(ROOT / 'partner.py'), str(self.project), *args]

    def run_setup(self, *args, answers='', success=True, home=None):
        env = dict(os.environ, PATH='', HOME=str(home or self.base))
        result = subprocess.run(self.command(*args), input=answers, capture_output=True,
                                text=True, timeout=10, cwd=self.base, env=env)
        text = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, success, text)
        return text

    def test_reject_home_ancestors_and_config_roots(self):
        home = self.project / 'home'
        home.mkdir()
        before = self.snapshot()
        for action in ('--integrate', '--skill-only'):
            for fake_home in (self.project, home):
                text = self.run_setup('--agents', 'all', action, '--yes', home=fake_home, success=False)
                self.assertIn('home directory', text)
        self.assertEqual(self.snapshot(), before)
        self.project = self.project / '.claude'
        text = self.run_setup('--agents', 'all', '--skill-only', '--yes', success=False)
        self.assertIn('configuration directory', text)

    def test_requires_explicit_consent(self):
        before = self.snapshot()
        self.assertIn('Cancelled', self.run_setup(answers='\n'))
        self.assertIn('Cancelled', self.run_setup(answers='2\nall\n\n'))
        self.run_setup('--agents', 'all', '--yes', success=False)
        self.run_setup('--agents', 'all', '--yes', '--int', success=False)
        self.run_setup('--agents', 'all', '--yes', '--integrate', '--skill-only', success=False)
        self.run_setup('--agents', 'all', '--yes', '--skill-only', '--no-engineering-health', success=False)
        self.assertEqual(self.snapshot(), before)

    def test_agent_handoff_not_role_install(self):
        self.add('CLAUDE.md', b'Desk Lead is the sole primary.\n')
        self.add('packages/desk/AGENTS.override.md')
        before = self.snapshot()
        for text in (self.run_setup(answers='1\nall\n\ny\n'),
                     self.run_setup('--agents', 'all', '--engineering-health', '--dry-run')):
            self.assertIn('INTEGRATE.md', text)
            self.assertIn('https://github.com/plaincodelab/business-partner', text)
            self.assertIn('wait for approval', text)
            self.assertIn('No files written', text)
        self.assertEqual(self.snapshot(), before)

    def test_legacy_role_flag_does_not_silently_succeed(self):
        before = self.snapshot()
        for action in ('--dry-run', '--yes'):
            text = self.run_setup('--agents', 'all', '--integrate', action, success=False)
            self.assertIn('--integrate is retired', text)
            self.assertIn('INTEGRATE.md', text)
            self.assertEqual(self.snapshot(), before)

    def test_host_addition_after_bootstrap_needs_agent(self):
        self.project = self.base / 'new'
        text = self.run_setup('--agents', 'pi', '--yes')
        self.assertIn('INTEGRATE.md', text)
        for variant in ('installed', 'adapted'):
            if variant == 'adapted':
                self.add('.agents/agents/director.md', b'Desk Lead owns renewals.\n')
            before = self.snapshot()
            for extra in ([], ['--integrate']):
                report = self.run_setup('--agents', 'codex', '--yes', *extra, success=False)
                self.assertIn('INTEGRATE.md', report)
                self.assertEqual(self.snapshot(), before)

    def test_skill_only_preserves_roles_and_repeats_cleanly(self):
        self.add('AGENTS.md')
        self.add('.agents/agents/director.md')
        self.add('.agents/skills/other/SKILL.md')
        before = self.snapshot()
        preview = self.run_setup('--agents', 'all', '--skill-only', '--dry-run')
        self.assertIn('command aliases', preview)
        self.assertEqual(self.snapshot(), before)
        self.run_setup(answers='2\nall\ny\n')
        after = self.snapshot()
        expected = {p.relative_to(KIT) for p in (KIT / SKILL).rglob('*') if p.is_file()}
        expected.update(Path(f'.{host}/commands/engineering-health.md') for host in ('claude', 'opencode'))
        self.assertEqual({p for p, data in after.items() if data is not None and p not in before}, expected)
        self.assertEqual({p: after[p] for p in before}, before)
        for path in expected:
            self.assertEqual(after[path], (KIT / path).read_bytes())
        text = self.run_setup('--agents', 'all', '--skill-only', '--yes')
        self.assertIn('Already installed', text)
        self.assertEqual(self.snapshot(), after)

    def test_skill_only_is_not_a_host_updater(self):
        self.run_setup('--skill-only', '--agents', 'core', '--yes')
        before = self.snapshot()
        report = self.run_setup('--skill-only', '--agents', 'claude', '--yes', success=False)
        self.assertIn('INTEGRATE.md', report)
        self.assertEqual(self.snapshot(), before)

    def test_partial_or_renamed_skill_not_completed(self):
        self.add(SKILL / 'notes.md')
        before = self.snapshot()
        text = self.run_setup('--agents', 'all', '--skill-only', '--yes', success=False)
        self.assertIn('existing skill or command', text)
        self.assertEqual(self.snapshot(), before)

    def test_all_skill_collisions_reported_before_any_write(self):
        paths = ['.claude/commands/engineering-health.md', '.opencode/commands/engineering-health.md',
                 str(SKILL / 'SKILL.md')]
        for name in paths:
            self.add(name)
        before = self.snapshot()
        for action in ('--dry-run', '--yes'):
            text = self.run_setup('--agents', 'all', '--skill-only', action, success=False)
            for name in paths:
                self.assertIn('Conflict: ' + name, text)
            self.assertEqual(self.snapshot(), before)

    def test_unsafe_types_and_links(self):
        outside = self.base / 'outside'
        outside.mkdir()
        (self.project / '.agents').symlink_to(outside, target_is_directory=True)
        self.add('.claude/commands')
        (self.project / '.opencode/commands').mkdir(parents=True)
        os.mkfifo(self.project / '.opencode/commands/engineering-health.md')
        text = self.run_setup('--agents', 'all', '--skill-only', '--yes', success=False)
        for path in [SKILL / 'SKILL.md', '.claude/commands/engineering-health.md',
                     '.opencode/commands/engineering-health.md']:
            self.assertIn('Conflict: ' + str(path), text)
        self.assertEqual(list(outside.iterdir()), [])

    def test_destination_rechecked_after_confirmation(self):
        # Insert a link after the preview, before responding to the final prompt.
        outside = self.base / 'outside'
        outside.mkdir()
        with subprocess.Popen(self.command('--agents', 'core', '--skill-only'), stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as proc:
            for line in proc.stdout:
                if 'SKILL.md' in line:
                    break
            else:
                self.fail('missing skill preview')
            (self.project / '.agents').symlink_to(outside, target_is_directory=True)
            _, err = proc.communicate('y\n', timeout=10)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn('Target changed', err)
        self.assertEqual(list(outside.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
