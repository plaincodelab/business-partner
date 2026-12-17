"""Refresh partner.py from the integration guide and allowlisted public kit files."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DELEGATES = ('investigator', 'engineer', 'reviewer', 'verifier')
ROLES = ('director', *DELEGATES)


def source(name):
    path = ROOT / name
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f'Linked or non-file source: {name}')
    return path.read_bytes().decode('utf-8')


def bundle():
    paths = {
        'core': ['AGENTS.md', '.agents/operating-agreement.md'] + [f'.agents/agents/{role}.md' for role in ROLES] + [
            f'.agents/skills/delivery/{name}' for name in ('SKILL.md', 'references/coordination.md', 'references/evidence.md', 'references/integration.md')
        ],
        'pi': [],
        'health': [
            f'.agents/skills/engineering-health/{name}'
            for name in ('SKILL.md', 'references/system.md', 'references/ui-ux.md', 'agents/openai.yaml')
        ],
        'health-claude': ['.claude/commands/engineering-health.md'],
        'health-opencode': ['.opencode/commands/engineering-health.md'],
        'claude': ['CLAUDE.md'] + [f'.claude/agents/kit-{role}.md' for role in ROLES],
        'opencode': ['opencode.jsonc'],
        'codex': [f'.codex/agents/kit-{role}.toml' for role in DELEGATES],
    }
    return {group: {name: source('kit/' + name) for name in names}
            for group, names in paths.items()}


if __name__ == '__main__':
    script = ROOT / 'partner.py'
    text = script.read_text(encoding='utf-8')
    start, body = text.split('# BEGIN KIT\n')
    _, end = body.split('\n# END KIT')
    guide = json.dumps(source('INTEGRATE.md'), ensure_ascii=False)
    payload = json.dumps(bundle(), ensure_ascii=False, indent=4)
    script.write_text(start + '# BEGIN KIT\nGUIDE = ' + guide + '\nFILES = ' + payload +
                      '\n# END KIT' + end, encoding='utf-8')
