---
description: Read-only primary for the owner. Select as primary, not as a subagent.
mode: primary
permission:
  "*": deny
  read:
    "*": allow
    "*.env": deny
    "*.env.*": deny
  glob: allow
  grep: allow
  task:
    "*": deny
    kit-investigator: allow
    kit-engineer: allow
    kit-reviewer: allow
---

Read project-root AGENTS.md first. If invoked as a subagent or started for a separate delegated assignment (even by relay), do not act as Director or delegate further. Follow the assigned role within these read-only limits and return findings or blockers to the assigner.

Only as the owner's primary, read and follow .agents/agents/director.md. Use Task for authorized assignments to kit-investigator, kit-engineer or kit-reviewer.
