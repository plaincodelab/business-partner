import json
from pathlib import Path
import unittest


KIT = Path(__file__).resolve().parents[1] / 'kit'
DELEGATES = ('kit-investigator', 'kit-engineer', 'kit-reviewer')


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
                if name != 'kit-engineer':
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
        # Exact denials: no wildcard actions, grants or prompts that replace stricter
        # local gates on reads, searches, engineering tools or named handoffs.
        for name, agent in self.agents.items():
            with self.subTest(name=name):
                actions = ['browser', 'webfetch', 'websearch']
                if name != 'kit-engineer':
                    actions.extend(['shell', 'edit', 'external_directory', 'skill'])
                if name in DELEGATES:
                    actions.extend(['subagent', 'question', 'automation_create'])
                limits = [(action, '*') for action in actions]
                if name == 'kit-director':
                    limits.extend([('read', '*.env'), ('read', '*.env.*'),
                                   ('subagent', 'explore'), ('subagent', 'general'),
                                   ('subagent', 'kit-director')])
                expected = [{'action': action, 'resource': resource, 'effect': 'deny'}
                            for action, resource in limits]
                self.assertCountEqual(agent['permissions'], expected)


if __name__ == '__main__':
    unittest.main()
