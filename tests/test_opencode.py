import json
from pathlib import Path
import unittest


KIT = Path(__file__).resolve().parents[1] / 'kit'
DELEGATES = ('kit-investigator', 'kit-engineer', 'kit-reviewer', 'kit-verifier')


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError(f'Duplicate OpenCode configuration key in {list(obj)}')
    return obj


class OpenCodeTests(unittest.TestCase):
    def setUp(self):
        # Ship the JSON subset of JSONC so policy checks need no host or parser dependency.
        text = (KIT / 'opencode.jsonc').read_text(encoding='utf-8')
        config = json.loads(text, object_pairs_hook=unique_keys)
        self.assertEqual(set(config), {'agents'})  # No global permissions or default override.
        self.agents = config['agents']
        self.assertEqual(set(self.agents), {'kit-director', *DELEGATES})

    def test_native_routing(self):
        self.assertFalse(any((KIT / '.opencode/agents').glob('kit-*.md')))
        for name, agent in self.agents.items():
            with self.subTest(name=name):
                self.assertEqual(set(agent), {'description', 'mode', 'system', 'permissions'})
                self.assertTrue(agent['description'].strip())
                role = name.split('-')[1]
                system = agent['system']
                self.assertIn('AGENTS.md', system)
                self.assertIn(f'.agents/agents/{role}.md', system)
                if name not in ('kit-engineer', 'kit-verifier'):
                    self.assertIn('read-only', system)
                if name == 'kit-director':
                    self.assertEqual(agent['mode'], 'primary')
                    guard, primary = system.split('.agents/agents/director.md')
                    self.assertIn('subagent', guard)
                    self.assertIn('delegated assignment', guard)
                    self.assertIn('do not act as Director or delegate further', guard)
                    self.assertIn("Only as the owner's primary", guard)
                    for delegate in DELEGATES:
                        self.assertIn(delegate, primary)
                else:
                    self.assertEqual(agent['mode'], 'subagent')
                    self.assertIn(f'delegated {role.title()}, not the Director', system)
                    self.assertNotIn('.agents/agents/director.md', system)
                    self.assertIn('Do not delegate further or contact the owner', system)
                    self.assertIn('to the assigning agent', system)

    def test_only_narrows_inherited_permissions(self):
        # Denials only, except Git inspection inside a closed shell list and the Verifier's evidence folder.
        # Rules are last-match-wins, so each allow must follow its blanket deny and precede the guards.
        inspect = ['status', 'log', 'show', 'diff', 'rev-parse', 'rev-list', 'merge-base', 'merge-tree',
                   'ls-files', 'ls-tree', 'cat-file', 'blame', 'describe', 'branch --list', 'worktree list']
        guards = ['*>*', '*<*', '* --output*', '*--ext-diff*', '*--no-index*', '*--contents*']
        for name, agent in self.agents.items():
            with self.subTest(name=name):
                actions = ['webfetch', 'websearch']
                if name != 'kit-verifier':
                    actions.append('browser')
                if name not in ('kit-engineer', 'kit-verifier'):
                    actions.extend(['external_directory', 'skill'])
                if name in DELEGATES:
                    actions.extend(['subagent', 'question', 'automation_create'])
                limits = [(action, '*', 'deny') for action in actions]
                if name != 'kit-engineer':
                    limits.append(('edit', '*', 'deny'))
                if name == 'kit-director':
                    limits.extend([('read', '*.env', 'deny'), ('read', '*.env.*', 'deny'), ('shell', '*', 'deny'),
                                   ('subagent', 'explore', 'deny'), ('subagent', 'general', 'deny'),
                                   ('subagent', 'kit-director', 'deny')])
                shell = []
                if name in ('kit-investigator', 'kit-reviewer'):
                    shell = ([('shell', '*', 'deny')] + [('shell', f'git {c} *', 'allow') for c in inspect]
                             + [('shell', g, 'deny') for g in guards])
                    limits.extend(shell)
                if name == 'kit-verifier':
                    limits.append(('edit', '.verify/*', 'allow'))
                rules = [(r['action'], r['resource'], r['effect']) for r in agent['permissions']]
                self.assertCountEqual(rules, limits)
                self.assertEqual([r for r in rules if r[0] == 'shell'], shell or [r for r in rules if r[0] == 'shell'])
                edits = [r for r in rules if r[0] == 'edit']
                if name == 'kit-verifier':
                    self.assertEqual(edits, [('edit', '*', 'deny'), ('edit', '.verify/*', 'allow')])


if __name__ == '__main__':
    unittest.main()
