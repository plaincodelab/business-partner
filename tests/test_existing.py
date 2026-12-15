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
        self.assertIn('Cancelled', self.run_setup(answers='1\nall\n\n\n'))
        preview = self.run_setup(answers='3\nall\n\n')
        self.assertIn('Preview only', preview)
        self.assertIn('Engineering health: included (manual)', preview)
        self.assertIn('Preview only', self.run_setup('--agents', 'core', '--dry-run'))
        self.run_setup('--agents', 'all', '--yes', success=False)
        self.run_setup('--agents', 'all', '--yes', '--int', success=False)
        self.run_setup('--agents', 'all', '--yes', '--integrate', '--skill-only', success=False)
        self.run_setup('--agents', 'all', '--yes', '--skill-only', '--no-engineering-health', success=False)
        self.assertEqual(self.snapshot(), before)

    def test_integrate_and_repeat(self):
        self.add('.agents/skills/other/SKILL.md')
        self.add('.codex/agents/local.toml')
        self.add('.opencode/agents/local.md')
        before = self.snapshot()
        text = self.run_setup(answers='1\nall\n\ny\n')
        self.assertIn('Found: .git', text)
        expected = {p.relative_to(KIT): p.read_bytes() for p in KIT.rglob('*') if p.is_file()}
        after = self.snapshot()
        self.assertEqual({p: after[p] for p in before}, before)
        self.assertEqual({p: data for p, data in after.items() if p not in before and data is not None}, expected)
        repeat = self.run_setup('--integrate', '--agents', 'all', '--engineering-health', '--yes')
        self.assertIn('Already installed', repeat)
        self.assertEqual(self.snapshot(), after)

    def test_custom_entry_points_and_delegate_routing(self):
        self.add('AGENTS.md')
        self.add('CLAUDE.md', b'custom rules\n')
        before = self.snapshot()
        args = ('--agents', 'all', '--integrate', '--yes')
        report = self.run_setup(*args)
        self.assertIn('Automatic Director routing is not guaranteed', report)
        self.assertIn('Keep existing instructions: CLAUDE.md', report)
        self.assertIn('Confirm your host loads .agents/business-partner.md', report.split('Created and verified')[1])
        after = self.snapshot()
        self.assertEqual({p: after[p] for p in before}, before)
        self.assertEqual(after[Path('.agents/business-partner.md')], (KIT / 'AGENTS.md').read_bytes())
        adapters = list(self.project.glob('.*/agents/kit-*'))
        self.assertEqual(len(adapters), 9)
        for path in adapters:
            self.assertIn('AGENTS.md, .agents/business-partner.md and .agents/agents/', path.read_text())
        again = self.run_setup(*args)
        self.assertIn('Already installed', again)
        self.assertIn('Confirm your host loads .agents/business-partner.md', again)
        self.assertEqual(self.snapshot(), after)

    def test_custom_agents_no_competing_claude_import(self):
        self.add('AGENTS.md')
        self.run_setup('--integrate', '--agents', 'claude', '--yes')
        self.assertFalse((self.project / 'CLAUDE.md').exists())
        self.assertTrue((self.project / '.agents/business-partner.md').is_file())

    def test_existing_claude_only(self):
        self.add('CLAUDE.md')
        text = self.run_setup('--integrate', '--agents', 'claude', '--yes')
        self.assertIn('Keep existing instructions: CLAUDE.md', text)
        self.assertEqual((self.project / 'CLAUDE.md').read_bytes(), b'local\r\n')
        self.assertFalse((self.project / 'AGENTS.md').exists())
        self.assertIn('Confirm your host loads .agents/business-partner.md', text)
        self.assertEqual((self.project / '.agents/business-partner.md').read_bytes(), (KIT / 'AGENTS.md').read_bytes())

    def test_other_instruction_files_are_not_shadowed(self):
        root = self.project
        for i, name in enumerate(('CLAUDE.md', 'AGENTS.override.md', 'CLAUDE.local.md', '.claude/CLAUDE.md')):
            with self.subTest(name=name):
                self.project = root / f'case-{i}'
                original = self.add(name)
                hosts = 'opencode' if name == 'CLAUDE.md' else 'all'
                args = ('--integrate', '--agents', hosts, '--yes')
                report = self.run_setup(*args)
                self.assertIn('Confirm your host loads .agents/business-partner.md', report)
                self.assertIn('Keep existing instructions: ' + name, report)
                self.assertEqual(original.read_bytes(), b'local\r\n')
                self.assertFalse((self.project / 'AGENTS.md').exists())
                if name != 'CLAUDE.md':
                    self.assertFalse((self.project / 'CLAUDE.md').exists())
                for path in self.project.glob('.*/agents/kit-*'):
                    self.assertIn('existing project instructions, .agents/business-partner.md', path.read_text())
                self.assertIn('Already installed', self.run_setup(*args))

    def test_skill_only_then_add_roles(self):
        self.add('AGENTS.md')
        before = self.snapshot()
        self.run_setup('--agents', 'all', '--skill-only', '--dry-run')
        self.assertEqual(self.snapshot(), before)
        self.run_setup(answers='2\nall\ny\n')
        after = self.snapshot()
        expected = {p.relative_to(KIT) for p in (KIT / SKILL).rglob('*') if p.is_file()}
        expected.update(Path(f'.{host}/commands/engineering-health.md') for host in ('claude', 'opencode'))
        self.assertEqual({p for p, data in after.items() if data is not None and p not in before}, expected)
        self.assertEqual({p: after[p] for p in before}, before)
        self.run_setup('--agents', 'all', '--integrate', '--engineering-health', '--yes')
        integrated = self.snapshot()
        self.assertEqual({p: integrated[p] for p in expected}, {p: after[p] for p in expected})

    def test_all_collisions_reported_before_any_write(self):
        self.add('AGENTS.md')
        paths = ['.agents/business-partner.md', '.agents/agents/director.md',
                 '.claude/agents/kit-engineer.md', '.opencode/commands/engineering-health.md',
                 '.codex/agents/kit-reviewer.toml', str(SKILL / 'SKILL.md')]
        for name in paths:
            self.add(name)
        before = self.snapshot()
        for action in ('--dry-run', '--yes'):
            text = self.run_setup('--agents', 'all', '--integrate', '--engineering-health', action, success=False)
            for name in paths:
                self.assertIn('Conflict: ' + name, text)
            self.assertEqual(self.snapshot(), before)

    def test_unsafe_types_and_links(self):
        outside = self.base / 'outside'
        outside.mkdir()
        (self.project / '.agents').symlink_to(outside, target_is_directory=True)
        (self.project / 'AGENTS.md').symlink_to(outside / 'missing')
        self.add('.claude/agents')
        os.mkfifo(self.project / 'CLAUDE.md')
        text = self.run_setup('--agents', 'all', '--integrate', '--engineering-health', '--yes', success=False)
        for path in ['AGENTS.md', 'CLAUDE.md', '.claude/agents/kit-engineer.md', '.agents/agents/director.md']:
            self.assertIn('Conflict: ' + path, text)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((self.project / '.codex').exists())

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
