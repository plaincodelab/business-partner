"""Refresh partner.py's embedded text from the exact list of public kit files."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DELEGATES = ('investigator', 'engineer', 'reviewer')
ROLES = ('director', *DELEGATES)


def bundle():
    paths = {
        'core': ['AGENTS.md'] + [f'.agents/agents/{role}.md' for role in ROLES],
        'pi': [],
        'health': [
            f'.agents/skills/engineering-health/{name}'
            for name in ('SKILL.md', 'references/system.md', 'references/ui-ux.md', 'agents/openai.yaml')
        ],
        'health-claude': ['.claude/commands/engineering-health.md'],
        'health-opencode': ['.opencode/commands/engineering-health.md'],
    }
    for host in ('claude', 'opencode', 'codex'):
        ext = 'toml' if host == 'codex' else 'md'
        paths[host] = ['CLAUDE.md'] if host == 'claude' else []
        roles = DELEGATES if host == 'codex' else ROLES
        paths[host] += [f'.{host}/agents/kit-{role}.{ext}' for role in roles]
    result = {}
    for host, names in paths.items():
        result[host] = {}
        for name in names:
            path = ROOT / 'kit' / name
            if path.resolve(strict=True) != path:
                raise ValueError(f'Linked template: {name}')
            result[host][name] = path.read_text(encoding='utf-8')
    return result


if __name__ == '__main__':
    script = ROOT / 'partner.py'
    text = script.read_text(encoding='utf-8')
    start, body = text.split('# BEGIN KIT\n')
    _, end = body.split('\n# END KIT')
    payload = json.dumps(bundle(), ensure_ascii=False, indent=4)
    script.write_text(start + '# BEGIN KIT\nFILES = ' + payload + '\n# END KIT' + end, encoding='utf-8')
