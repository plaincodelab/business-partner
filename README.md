# Business Partner

Bring a business objective to a new or existing project. No prepared backlog required. Your primary agent acts as the Director: it investigates the problem, recommends where to invest, and can do the work itself. A process change, buying an existing solution, or stopping can be better than writing software.

## Quick start

On macOS or Linux with **Bash or Zsh**, `curl` and Python 3.9+, run:

```bash
python3 -I <(curl -fsSL https://raw.githubusercontent.com/plaincodelab/business-partner/main/partner.py)
```

This runs the [installer](partner.py) directly from `main` while keeping the terminal available for prompts. Use it only if you trust the source. A failed download may not make Python exit with an error. For a reproducible install, download `partner.py` from a specific commit, inspect it and run `python3 -I partner.py`.

Choose a project folder. For an [existing project](#existing-projects), choose how to integrate first. Select the hosts, choose whether to include the [engineering health skill](#optional-engineering-health-review), then confirm the preview with `y`. Press Enter at the skill prompt to include it or `n` to skip. Installing it does not run a review. The installer **detects executable names on PATH**, not login status, feature support, shell aliases or IDE integrations. Press Enter to select the detected hosts. You can instead enter `pi,claude`, `all`, or `core` for shared roles only. No detected CLI? You can still prepare a workspace.

The installer works offline once downloaded. It doesn't install or run agents, change global settings, create a Git repository, fetch templates or require administrator access. It creates files only, never overwriting or merging existing ones. Use a trusted, private destination without concurrent writers. Writes are not transactional; inspect partial files if interrupted.

For explicit selections, append flags to the quick-start command or use a local copy of `partner.py`:

```sh
python3 -I partner.py ./my-business --agents detected --engineering-health --dry-run
python3 -I partner.py ./my-business --agents detected --engineering-health --yes
```

`--yes` requires both a folder and `--agents`. `--dry-run` never writes the workspace. If running from a checkout of this kit, choose the actual project as the target, not the kit itself.

## Existing projects

Select the actual project root, not a parent shared by multiple projects or a user configuration folder. Setup refuses your home directory and its ancestors, as well as paths inside `.git`, `.config`, `.agents`, `.claude`, `.codex`, `.opencode` or `.pi`. If the folder contains more than an optional `.git` directory, setup offers **Integrate Business Partner**, **Install engineering health only**, **Preview integration**, or **Cancel** (default). The installer inspects relevant paths, not your business data or Git history. It doesn't run project code.

Preview either option with a local copy of the installer:

```sh
python3 -I partner.py ./existing-project --integrate --agents all --engineering-health --dry-run
python3 -I partner.py ./existing-project --skill-only --agents all --dry-run
```

Remove `--dry-run` to review and confirm the file list. For unattended writes to a nonempty project, `--yes` also requires `--integrate` or `--skill-only`. Choose only the hosts you want. Skill-only adds the shared skill and selected command files, **no roles or root instructions**.

- **Existing instructions stay in place.** If `AGENTS.md` differs, or is absent but `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.override.md` or `.claude/CLAUDE.md` exists, setup puts shared routing in `.agents/business-partner.md`. It doesn't create competing root instructions that might hide the originals. New native delegates are directed to read both the project instructions and the separate routing file.
- **Check activation.** Don't assume the Director is active. Other instructions, including host-specific overrides, may change what gets loaded. Review the instructions for compatibility, then start a fresh primary session with the prompt printed by setup if needed. For example, with a custom `AGENTS.md`: “Read the existing project instructions and `.agents/business-partner.md`. Follow the Director role. Flag conflicts before acting.” For persistent routing, reconcile the instructions yourself in the entry point your host reads.
- **No automatic upgrades.** `+` means new and `=` means byte-identical. Other differing files at selected paths (including older kit versions), links or incompatible file types block the whole plan before writing. Review conflicts manually or use `--skill-only` to leave roles alone. Repeating an unchanged install is safe. Check for host-specific naming or policy conflicts too; the installer can't infer how existing instructions, agents or hooks interact.

Start with a real decision: “Customers are abandoning renewals. Find out what changed and what commitments we must preserve before recommending a fix.” The Director learns the current workflow and constraints as needed, without requiring a full audit or migration.

## Start with the ambition

After installing the roles, open the workspace and launch **one** of `pi`, `claude`, `opencode` or `codex`. With the kit's default entry points, the primary session takes the Director role. For example:

> I want to find out if independent workshops would pay for help reducing repeat visits. I have six weeks to decide whether to invest. Start with my notes. Don't contact anyone or spend money.

The Director should investigate what it can, surface uncertainties that affect the decision, and recommend a useful next step. A working implementation is not evidence that the business outcome improved. Future sessions can use saved evidence and decisions, not necessarily previous conversations. Nothing monitors your business in the background.

## Four roles, used as needed

| Role | Responsibility |
| --- | --- |
| [Director](kit/.agents/agents/director.md) | Understand the business, prioritize, execute, verify, learn and adapt. |
| [Investigator](kit/.agents/agents/investigator.md) | Gather evidence, test competing explanations, identify what remains unknown. |
| [Engineer](kit/.agents/agents/engineer.md) | Deliver technical outcomes including architecture, infrastructure, tests and recovery. |
| [Reviewer](kit/.agents/agents/reviewer.md) | Independently challenge a decision, experiment or implementation. |

[AGENTS.md](kit/AGENTS.md) routes each session to its role. All role installations include the four Markdown roles. The Director works directly unless handing off adds value. Separate delegates are optional, not mandatory stages.

| Selection | Additional project files | Notes |
| --- | --- | --- |
| `pi` | None | Stock Pi reads AGENTS.md. Role files alone do not spawn agents. |
| `claude` | `CLAUDE.md` and `.claude/agents/` | The default CLAUDE.md imports AGENTS.md. Check `/agents`. |
| `opencode` | `.opencode/agents/` | Look for the named agents in the `@` menu. |
| `codex` | `.codex/agents/` | Requires a version with project custom agents enabled. |

Native definitions use `kit-investigator`, `kit-engineer` and `kit-reviewer`. Host support, trust settings and effective permissions vary. Routing is by instruction, not enforcement. Check actual file reads and available tools before relying on delegation. If your primary session skips the instructions, ask it to read `AGENTS.md`, `.agents/business-partner.md` if installed, and `.agents/agents/director.md`.

**Review the files before trusting a project.** Prompts cannot enforce permissions. The Engineer may have a shell. The Investigator may have web tools; authorize research boundaries explicitly. A read-only filesystem is not a network sandbox. Keep private customer information and credentials out of external queries and source control.

## Optional engineering health review

Interactive setup offers this skill by default. To skip the question, use `--engineering-health` to include it or `--no-engineering-health` to omit it. For compatibility, `--yes` and `--dry-run` skip the skill question and omit the skill unless you specify `--engineering-health` or `--skill-only`. Use the same selection flags for preview and installation.

[Engineering health](kit/.agents/skills/engineering-health/SKILL.md) is a manual, read-only assessment of accumulated risk, not a feature review, scheduler or automatic repair. Use normal tests and change review for routine edits. Choose a focused review before a hard-to-reverse decision or when incidents, rework or user friction recur. Use adaptive after a stretch of development, and comprehensive at major milestones such as the first production launch. Skip a repeat review if little has changed.

| Mode | What to expect | Example (Pi) |
| --- | --- | --- |
| **Adaptive** (default) | Select concerns by risk and explain the scope. | `/skill:engineering-health` |
| **Comprehensive** | Account for all 16 dimensions, with evidence, gaps and reasons for exclusions. | `/skill:engineering-health comprehensive` |
| **Focused** | Investigate a named concern, subsystem or user journey in depth. | `/skill:engineering-health focused UI/UX of mobile checkout` |

Use `/engineering-health` in Claude Code or OpenCode, or `$engineering-health` in Codex, with the same arguments. A named focus without a mode still works. Scope and baseline are independent of mode: `comprehensive billing since the last release` covers all dimensions **within billing**. A missing baseline cannot establish a trend.

The [16 dimensions](kit/.agents/skills/engineering-health/SKILL.md#assessment-dimensions) are architecture, design, evolvability, domain modeling, data modeling, security, reliability, performance, testability, operability, infrastructure, engineering environment, knowledge, business alignment, UI and UX. Comprehensive reviews distinguish a finding (including accepted risk), no issue in the sample, insufficient evidence, skipped work and inapplicability. They do not award a score.

Use a fresh session with project skills or commands enabled. Host versions and permissions vary. If native invocation is unavailable, ask **“Use `.agents/skills/engineering-health/SKILL.md` to review this project. Report findings only.”** The skill requests explicit invocation; metadata enforcement depends on the host. A Director may ask a separate Reviewer to perform the assessment. A solo review is not independent.

The [system guide](kit/.agents/skills/engineering-health/references/system.md) covers architecture, design, data, security, operations, testability and more. The [UI/UX guide](kit/.agents/skills/engineering-health/references/ui-ux.md) follows real tasks, visual hierarchy, accessibility, responsive layouts, feedback and recovery. Both use the same findings format. Provide authorized screenshots, recordings or test results if available; source inspection alone cannot establish the rendered experience or customer impact.

Expect prioritized findings with evidence, business impact, proportional corrections, prevention, detection and a way to verify improvement. A recommendation to leave things alone is valid. For a later comparison, retain the report and revision yourself or explicitly request that the Director save them separately.

**Existing workspace:** use [skill-only installation](#existing-projects) to add the review without changing the project's roles or routing.

## Maintenance

Edit the role texts and adapters under [kit](kit/), then run `python3 tools/sync.py` to refresh the embedded copy. Only allowlisted text files are included. Run `python3 -B -m unittest discover -s tests -v` to check CLI behavior, template consistency and installation safety. These tests do not establish host compatibility, business outcomes or model reliability.
