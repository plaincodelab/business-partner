import importlib.util
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'kit'
SCRIPT = ROOT / 'partner.py'
HOSTS = ('pi', 'claude', 'opencode', 'codex')
AGREEMENT = Path('.agents/operating-agreement.md')


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.bin = self.base / 'bin'
        self.bin.mkdir()
        self.target = self.base / 'new workspace'

    def cli(self, *args, answers='', success=True):
        result = subprocess.run(
            [sys.executable, '-IBS', str(SCRIPT), *map(str, args)],
            env=dict(os.environ, PATH=str(self.bin)), cwd=self.base,
            input=answers, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def fake_cli(self, name):
        file = self.bin / name
        file.write_text('#!/bin/sh\ntouch_me=unexpected; echo "$touch_me" > called\n')
        file.chmod(0o700)

    def verify_install(self, target, hosts, health=False):
        names = {Path('AGENTS.md'), Path('.agents/operating-agreement.md')}
        for role in ('director', 'investigator', 'engineer', 'reviewer', 'verifier'):
            names.add(Path('.agents/agents') / (role + '.md'))
        names.update(p.relative_to(KIT) for p in (KIT / '.agents/skills/delivery').rglob('*.md'))
        if 'claude' in hosts:
            names.add(Path('CLAUDE.md'))
            names.add(Path('.claude/agents/kit-director.md'))
        if 'opencode' in hosts:
            names.add(Path('opencode.jsonc'))
        for host in set(hosts) & {'claude', 'codex'}:
            ext = '.toml' if host == 'codex' else '.md'
            for role in ('investigator', 'engineer', 'reviewer', 'verifier'):
                names.add(Path('.' + host) / 'agents' / ('kit-' + role + ext))
        if health:
            skill = Path('.agents/skills/engineering-health')
            for child in ('SKILL.md', 'references/system.md', 'references/ui-ux.md', 'agents/openai.yaml'):
                names.add(skill / child)
            for host in set(hosts) & {'claude', 'opencode'}:
                names.add(Path('.' + host) / 'commands/engineering-health.md')
        self.assertEqual(names, {p.relative_to(target) for p in target.rglob('*') if p.is_file()})
        for rel in names - {AGREEMENT}:
            self.assertEqual((target / rel).read_bytes(), (KIT / rel).read_bytes(), rel)
        return self.agreement_mode(target)

    def agreement_mode(self, target):
        # Only the mode line may differ from the template.
        installed = (target / AGREEMENT).read_text(encoding='utf-8').splitlines()
        template = (KIT / AGREEMENT).read_text(encoding='utf-8').splitlines()
        self.assertEqual(len(installed), len(template))
        changed = [(a, b) for a, b in zip(installed, template) if a != b]
        self.assertLessEqual(len(changed), 1)
        if not changed:
            return 'default'
        line, original = changed[0]
        self.assertEqual(original, 'Delivery autonomy: supervised (default; no Owner choice recorded)')
        self.assertRegex(line, r'^Delivery autonomy: (supervised|autonomous) '
                               r'\(chosen by the Owner in the installer, \d{4}-\d\d-\d\d\)$')
        return line.split()[2]

    def test_autonomy_choice(self):
        cases = [(('--yes',), '', 'default'), (('--autonomy', 'autonomous', '--yes'), '', 'autonomous'),
                 ((), '\n\ny\n', 'supervised'), ((), '\n2\ny\n', 'autonomous'),
                 ((), '\nmaybe\nautonomous\ny\n', 'autonomous')]
        for number, (flags, answers, mode) in enumerate(cases):
            with self.subTest(flags=flags, answers=answers):
                target = self.base / f'autonomy-{number}'
                text = self.cli(target, '--agents', 'pi', *flags, answers=answers)
                # Interactive runs accept the default skill; --yes omits it.
                self.assertEqual(self.verify_install(target, ('pi',), health=bool(answers)), mode)
                self.assertIn('Delivery autonomy: ' + ('supervised' if mode == 'default' else mode), text)
                self.assertIn(str(AGREEMENT), text)
        preview = self.cli(self.target, '--agents', 'pi', '--autonomy', 'autonomous', '--dry-run')
        self.assertIn('Delivery autonomy: autonomous', preview)
        self.assertFalse(self.target.exists())
        self.cli(self.base / 'skill', '--skill-only', '--agents', 'pi', '--autonomy', 'autonomous',
                 '--yes', success=False)
        self.assertFalse((self.base / 'skill').exists())
        self.cli(self.target, '--agents', 'pi', '--autonomy', 'reckless', '--yes', success=False)

    def test_every_combination(self):
        for n in range(5):
            for hosts in itertools.combinations(HOSTS, n):
                choice = ','.join(hosts) or 'core'
                with self.subTest(choice=choice):
                    target = self.base / choice
                    text = self.cli(target, '--agents', choice, '--yes')
                    self.verify_install(target, hosts)
                    self.assertEqual('claude --agent kit-director' in text, 'claude' in hosts)
                    self.assertEqual('select kit-director as primary' in text, 'opencode' in hosts)
                    before_install = text.split('Created and verified', 1)[0]
                    self.assertEqual('Warning: OpenCode V2' in before_install, 'opencode' in hosts)

    def test_claude_primary_tool_limits_and_role_routing(self):
        self.cli(self.target, '--agents', 'claude', '--yes')
        path = self.target / '.claude/agents/kit-director.md'
        start, header, body = path.read_text(encoding='utf-8').split('---\n', 2)
        self.assertEqual(start, '')
        self.assertIn('description: ', header)
        self.assertEqual([line for line in header.splitlines() if not line.startswith('description: ')], [
            'name: kit-director',
            'tools: Read, Glob, Grep, Agent(kit-investigator, kit-engineer, kit-reviewer, kit-verifier), CronCreate, CronList, CronDelete, ScheduleWakeup',
        ])
        guard, primary = body.split('.agents/agents/director.md')
        self.assertIn('AGENTS.md', guard)
        self.assertIn('subagent', guard)
        self.assertIn('delegated assignment', guard)
        self.assertIn('do not act as Director or delegate further', guard)
        for name in ('kit-investigator', 'kit-engineer', 'kit-reviewer'):
            self.assertIn(name, primary)

    def test_skill_only_in_new_folder_omits_primary_and_launch_advice(self):
        text = self.cli(self.target, '--agents', 'all', '--skill-only', '--yes')
        self.assertNotIn('kit-director', text)
        self.assertNotIn('Warning: OpenCode V2', text)
        self.assertFalse(any(self.target.glob('.*/agents/kit-*')))
        self.assertFalse((self.target / 'opencode.jsonc').exists())
        self.assertTrue((self.target / '.agents/skills/engineering-health/SKILL.md').is_file())

    def test_pi_herdr_route(self):
        text = self.cli(self.target, '--agents', 'pi', '--yes')
        self.verify_install(self.target, ('pi',))
        self.assertIn('pi --no-approve', text)
        self.assertNotIn('--no-approve', self.cli(self.base / 'claude', '--agents', 'claude', '--yes'))
        refs = self.target / '.agents/skills/delivery/references'
        coordination = (refs / 'coordination.md').read_text(encoding='utf-8')
        for phrase in ('## Pi with Herdr', '--no-approve', '--session-id', '--outlive-parent',
                       '--append-system-prompt .agents/agents/<role>.md', 'hc wait --children any',
                       '--session-id <role>-<topic>-<date>', 'Use a new session ID per assignment'):
            self.assertIn(phrase, coordination)
        director = (self.target / '.agents/agents/director.md').read_text(encoding='utf-8')
        self.assertNotIn('fixed age or token cutoffs', director)
        self.assertIn('Give a new assignment a fresh session', director)
        self.assertIn('coordination.md#pi-with-herdr', director)
        # Herdr templates are user-global (~/.config/herdr-core/templates); the installer must not write them.
        script = SCRIPT.read_text(encoding='utf-8')
        for path in ('herdr-core', '.config/herdr', 'templates/'):
            self.assertNotIn(path, script)
        self.assertFalse([p for p in self.target.rglob('*') if 'herdr' in p.name.lower() or p.name == 'templates'])

    def test_bundle_matches_fresh_sync(self):
        spec = importlib.util.spec_from_file_location('sync', ROOT / 'tools/sync.py')
        sync = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sync)
        guide = json.dumps(sync.source('INTEGRATE.md'), ensure_ascii=False)
        payload = json.dumps(sync.bundle(), ensure_ascii=False, indent=4)
        expected = '# BEGIN KIT\nGUIDE = ' + guide + '\nFILES = ' + payload + '\n# END KIT'
        self.assertIn(expected, SCRIPT.read_text(encoding='utf-8'), 'Run python3 tools/sync.py')

    def test_opt_in_health_and_command_routing(self):
        for host in (*HOSTS, 'core', 'all'):
            with self.subTest(host=host):
                target = self.base / host
                self.cli(target, '--agents', host, '--engineering-health', '--yes')
                hosts = HOSTS if host == 'all' else (() if host == 'core' else (host,))
                self.verify_install(target, hosts, health=True)
                skill = Path('.agents/skills/engineering-health/SKILL.md')
                text = (target / skill).read_text(encoding='utf-8')
                self.assertIn('disable-model-invocation: true', text.split('---', 2)[1])
                self.assertIn('allow_implicit_invocation: false',
                              (target / skill.parent / 'agents/openai.yaml').read_text())
                for reference in ('references/system.md', 'references/ui-ux.md'):
                    self.assertIn('(' + reference + ')', text)
                for command in target.glob('.*/commands/engineering-health.md'):
                    body = command.read_text(encoding='utf-8')
                    self.assertIn(str(skill), body)
                    self.assertIn('$ARGUMENTS', body)

    def test_health_preview_and_cancel(self):
        self.fake_cli('opencode')
        options = (self.target, '--agents', 'detected', '--engineering-health')
        preview = self.cli(*options, '--dry-run')
        self.assertIn('  + opencode.jsonc', preview.splitlines())
        for phrase in ('Warning: OpenCode V2', 'denies only', 'not a closed allowlist',
                       'MCP, plugins, custom tools', 'additional custom subagents for the Director',
                       'inherit permissions and may be allowed', 'effective permissions before use',
                       'approved, scoped denies'):
            self.assertIn(phrase, preview)
        self.assertNotIn('.opencode/agents/', preview)
        self.assertIn('.opencode/commands/engineering-health.md', preview)
        self.assertNotIn('.claude/commands/', preview)
        self.assertIn('references/ui-ux.md', preview)
        self.assertFalse(self.target.exists())
        cancelled = self.cli(*options, answers='\nn\n')
        self.assertLess(cancelled.index('Warning: OpenCode V2'), cancelled.index('Create these files?'))
        self.assertFalse(self.target.exists())

    def test_detected_default_does_not_execute_cli(self):
        self.fake_cli('codex')
        self.fake_cli('pi')
        (self.bin / 'claude').touch()  # Not executable.
        text = self.cli(answers='new workspace\n\n\n\ny\n')
        self.assertIn('pi, codex', text)
        self.assertIn('Engineering health: included (manual)', text)
        self.assertFalse((self.base / 'called').exists())
        self.verify_install(self.target, ('pi', 'codex'), health=True)

    def test_override_detected(self):
        self.fake_cli('claude')
        self.cli(self.target, answers='opencode, PI,pi\nn\n\nyes\n')
        self.verify_install(self.target, ('opencode', 'pi'))

    def test_no_cli_default(self):
        self.cli(self.target, answers='\n\n\ny\n')
        self.verify_install(self.target, (), health=True)

    def test_interactive_health_choice(self):
        for choice, include in [('yes', True), ('N', False), ('invalid\nno', False)]:
            with self.subTest(choice=choice):
                target = self.base / choice.splitlines()[0]
                text = self.cli(target, '--agents', 'all', answers=choice + '\n\ny\n')
                self.assertIn('[Y/n]', text)
                self.verify_install(target, HOSTS, health=include)

    def test_explicit_choices_skip_question(self):
        for flag, include in [('--engineering-health', True), ('--no-engineering-health', False)]:
            target = self.base / ('with' if include else 'without')
            text = self.cli(target, '--agents', 'all', flag, answers='\ny\n')
            self.assertNotIn('[Y/n]', text)
            self.verify_install(target, HOSTS, health=include)
        self.cli(self.target, '--agents', 'pi', '--engineering-health',
                 '--no-engineering-health', '--yes', success=False)
        self.assertFalse(self.target.exists())

    def test_empty_directory_and_all(self):
        self.target.mkdir()
        self.cli(self.target, '--agents', 'all', '--yes')
        self.verify_install(self.target, HOSTS)

    def test_dry_run_and_decline_write_nothing(self):
        self.fake_cli('claude')
        text = self.cli(self.target, '--agents', 'detected', '--dry-run')
        self.assertIn('.claude/agents/kit-reviewer.md', text)
        self.assertFalse(self.target.exists())
        self.assertNotIn('skills/engineering-health', text)
        self.cli(self.target, '--agents', 'all', answers='\n\n\n')
        self.assertFalse(self.target.exists())
        self.cli(self.target, '--agents', 'all', answers='y\n\n', success=False)  # EOF at final consent
        self.assertFalse(self.target.exists())
        self.cli(self.target, '--agents', 'pi', success=False)  # EOF
        self.assertFalse(self.target.exists())

    def test_bad_arguments(self):
        for args in [('--yes',), ('--agents', 'detected', '--yes'),
                     ('--agents', 'unknown'), ('--agents', '../x'), ('--agents', '')]:
            self.cli(self.target, *args, success=False)
        self.cli('--agents', 'all', '--yes', success=False)
        self.assertFalse(self.target.exists())

    def test_existing_files_preserved(self):
        self.target.mkdir()
        existing = self.target / 'AGENTS.md'
        existing.write_text('leave me alone')
        self.cli(self.target, '--agents', 'all', '--yes', success=False)
        self.assertEqual(existing.read_text(), 'leave me alone')
        self.assertEqual(list(self.target.iterdir()), [existing])

    def test_git_directory_preserved(self):
        marker = self.target / '.git' / 'HEAD'
        marker.parent.mkdir(parents=True)
        marker.write_text('original')
        self.cli(self.target, '--agents', 'core', '--yes')
        self.assertEqual(marker.read_text(), 'original')
        self.assertTrue((self.target / 'AGENTS.md').is_file())

    def test_reject_links(self):
        elsewhere = self.base / 'elsewhere'
        elsewhere.mkdir()
        self.target.symlink_to(elsewhere, target_is_directory=True)
        self.cli(self.target, '--agents', 'core', '--yes', success=False)
        self.target.unlink()
        self.target.mkdir()
        (self.target / '.git').symlink_to(elsewhere, target_is_directory=True)
        self.cli(self.target, '--agents', 'all', '--yes', success=False)
        self.assertEqual(list(elsewhere.iterdir()), [])
        self.assertFalse((self.target / 'AGENTS.md').exists())


if __name__ == '__main__':
    unittest.main()
