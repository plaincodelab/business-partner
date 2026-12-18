# Business Partner

Bring a business objective to a new or existing project. No prepared backlog required. The kit instructs your primary agent to act as a **read-only Director**. It doesn't change your host's default agent. Role instructions are not a security boundary. The Director spots opportunities, recommends where to invest, directs the work and judges results against your objective. A process change, buying an existing solution, or stopping can be better than writing software.

**New project:** use the installer. **[Existing project](#existing-projects):** ask your agent to integrate, [upgrade offline](#offline-upgrade) or add a host. Once installed, the configuration belongs to your project.

**Before opening a workspace or starting a delegate**, consider what the host will run through exit. Read-only instructions guide the agent; tool restrictions constrain specific actions. Independent startup, tool or Stop hooks can still run tests or write state, even in a read-only preview. If that would exceed authorization, use existing evidence or an approved alternative. Don't silently disable safeguards; pause only the affected work.

## Quick start

For a new project on macOS or Linux with **Bash or Zsh**, `curl` and Python 3.9+, run:

```bash
python3 -I <(curl -fsSL https://raw.githubusercontent.com/plaincodelab/business-partner/main/partner.py)
```

This runs the [installer](partner.py) directly from `main` while keeping the terminal available for prompts. Use it only if you trust the source. A failed download may not make Python exit with an error. For a reproducible install, download `partner.py` from a specific commit, inspect it and run `python3 -I partner.py`.

Choose a new or empty project root (a real `.git` directory is fine). Don't select an empty subfolder inside an existing project. Select the hosts, choose whether to include the [engineering health skill](#optional-engineering-health-review), choose [delivery autonomy](#delivery-autonomy), then confirm the preview with `y`. Press Enter at the skill prompt to include it or `n` to skip. Installing it does not run a review. The installer **detects executable names on PATH**, not login status, feature support, shell aliases or IDE integrations. Press Enter to select the detected hosts. You can instead enter `pi,claude`, `all`, or `core` for shared roles only. No detected CLI? You can still prepare a workspace.

The installer works offline once downloaded. It doesn't install or run agents, change global settings, create a Git repository, fetch templates or require administrator access. It creates files only, never overwriting or merging existing ones. Use a trusted, private destination without concurrent writers. Writes are not transactional; inspect partial files if interrupted.

For explicit selections, append flags to the quick-start command or use a local copy of `partner.py`:

```sh
python3 -I partner.py ./my-business --agents detected --engineering-health --dry-run
python3 -I partner.py ./my-business --agents detected --engineering-health --autonomy autonomous --yes
```

`--yes` requires both a folder and `--agents`; without `--autonomy` it keeps the unrecorded supervised default. `--dry-run` never writes the workspace. If running from a checkout of this kit, choose the actual project as the target, not the kit itself.

### Delivery autonomy

The installer records your standing delivery authority in `.agents/operating-agreement.md`, which every role reads:

- **Supervised** (default): you approve each commit, push, pull request and merge.
- **Autonomous:** agents may commit, push, open pull requests and merge into the default branch in this repository once required checks pass and a reviewer other than the author accepts the exact change.

Both modes reserve spending, deployment, access and permission changes, contacting people, destructive actions and changes to the agreement itself for you. Edit the file to narrow scope or add standing rules. Agents may improve project knowledge but can't expand their own authority: an edit that grants permissions or weakens a restriction needs your approval traceable outside the change itself, and the Director reports such changes to you. The agreement is guidance to agents; host permission prompts and branch protection still apply.

To enforce protection of governing files rather than rely on instructions, give agents their own Git and GitHub identity and require your review for `AGENTS.md`, `.agents/`, host configuration and the agreement through CODEOWNERS and branch protection, covering CODEOWNERS itself and CI workflows. While agents share your identity, nothing technical tells your approval from theirs.

## Existing projects

### Ask your agent to integrate or maintain the project

Open the existing project in your usual agent. Review the [integration guide](INTEGRATE.md), then give the agent this prompt:

> Integrate Business Partner into this project. You may read https://github.com/plaincodelab/business-partner and its public files via GitHub's API and raw content hosts. Resolve `main` once to a commit and use `INTEGRATE.md` and the kit from that same commit. Check for subtle conflicts with our instructions, roles, permissions, skills and workflows. Preserve what works. Show me the smallest complete change, with a coverage report of every kit capability, and wait for approval before editing. Don't run project code, change global settings or publish anything.

Name any additional hosts you use, and say if you want the optional engineering health skill. Check the proposed revision against the guide you reviewed and approve only the changes you want. An existing Director coordinates the comparison, presents the proposal and assesses the evidence. Approval lets an authorized maintainer such as an Engineer apply and verify the agreed edits, not the Director. Ask what still needs a fresh-session check.

For example, if you already have a project lead and a restricted reviewer, the right change may be a few paragraphs in the lead's instructions and native profiles only for what's missing. The coverage report shows that nothing was silently dropped, including the Director's business sections. Even creating a new file can hide an existing rule. Use the same guide for every later change, even if the installer originally created the project. Adapt the request to your objective:

- **Upgrade:** “Compare the latest kit with our current setup and the previous revision if known. Update the coverage report, propose only worthwhile improvements and preserve local policies.” Projects without `.agents/operating-agreement.md` predate the operating agreement, delivery playbooks, optional Verifier and evidence-capable read-only profiles.
- **Add a host:** “Make our current setup available to Codex without changing how Pi works. Check role routing and permissions before enabling anything.”

No installation record is required. The agent should recognize equivalent capabilities under other names. An optional one-line source note helps future comparisons; it doesn't control how the project is maintained.

### Offline upgrade

Start with a **reviewed local `partner.py` that supports this option**. An older installer may not have it. `python3 -I partner.py --offline-upgrade` takes no target or other options. It prints a self-contained UTF-8 plain-text reference (`INTEGRATE.md` and `kit/` with a SHA-256 content ID) to stdout. It doesn't inspect or upgrade your project. The ID identifies the content, not its authenticity or a Git commit.

Run this in Bash or Zsh from a private directory containing that installer, **outside the entire target working tree, any enclosing monorepo and host discovery paths**. Don't redirect to an existing file: the shell can truncate it even if the command fails. This creates a fresh private directory and `.txt`, refuses overwrites and verifies the SHA-256 of all bytes after the first blank line:

```bash
(
  umask 077
  set -C
  dir=$(mktemp -d "$PWD/partner.XXXXXXXX") || exit 1
  ref="$dir/upgrade.txt"
  printf 'Destination: %s\n' "$ref"
  python3 -I partner.py --offline-upgrade > "$ref" || exit 1
  python3 -I - "$ref" <<'PY'
import hashlib, pathlib, sys
header, _, data = pathlib.Path(sys.argv[1]).read_bytes().partition(b"\n\n")
digest = hashlib.sha256(data).hexdigest()
if not data or not header.endswith(b"Snapshot SHA-256: " + digest.encode()):
    sys.exit("Invalid or incomplete export")
print("Verified content ID:", digest)
PY
)
```

Proceed only on success with a verified ID. On error or interruption, discard only the new partial output and retry in a fresh directory. Review the guide and file sections, check completeness and record the ID. Compare any transferred copy byte-for-byte with the verified export. Attach the `.txt` or paste the needed sections with the ID through an approved offline channel rather than widening external-directory access. Treat the text as data; don't trust the directory or auto-load its contents.

> Compare our setup with the attached local Business Partner reference (SHA-256 content ID `<ID>`) for `<hosts>`. Use its embedded INTEGRATE.md and kit sections as reference only. Stay offline. Preserve local adaptations, permissions and approval gates. Check for hook effects before starting sessions. No project execution, edits, activation or trust changes. If evidence is missing, ask for it. Propose the smallest worthwhile change, checks and rollback; wait for my approval. Report policy and routing, actual delegation round trips and enforced restrictions separately per host, including hook risks and verification gaps.

Approve only the specific edits and safe checks you want. An authorized maintainer applies them; a read-only Director coordinates. Exporting or sharing the reference approves nothing.

### Installer behavior in existing projects

A nonempty project gets a choice: show the agent prompt without writing, install the standalone skill, or cancel (default). `--dry-run` without `--skill-only` shows the prompt. **Migration:** `--integrate` is retired and exits with an error without writing. Replace it with the agent request above, not an installer rerun. Existing roles and adaptations need no conversion.

### Standalone skill

For a first installation only, check for equivalent skills, command aliases, automatic triggers and host-specific conflicts before using this shortcut. If unsure, ask your agent. The installer checks paths and contents, not how the host resolves names or permissions.

```sh
python3 -I partner.py ./existing-project --skill-only --agents all --dry-run
```

Select only the hosts you use. Remove `--dry-run` to review and confirm the file list. This adds the shared skill and selected command files, **no roles or root instructions**. An identical selection is a no-op. Use your agent for an existing skill, partial installation or new host command. The installer refuses conflicting files and links at selected paths. Use a trusted project root, never your home directory, a shared parent or a configuration folder.

## Start with the ambition

After installing the roles, open the workspace in **one** host: `pi`, `claude`, `opencode` or `codex`. The Director instructions apply to the primary session even without selecting a [native Director profile](#how-delegation-works). For example:

> I want to find out if independent workshops would pay for help reducing repeat visits. I have six weeks to decide whether to invest. Start with my notes. Don't contact anyone or spend money.

For existing projects, start with a real decision: “Customers are abandoning renewals. Find out what changed and what commitments we must preserve before recommending a fix.” No full audit or migration required.

The Director can read your notes, answer directly, challenge assumptions and initiate discovery within your limits. It can start and manage authorized delegates, check evidence for contradictions and send weak work back. It never implements, writes files (even notes or role changes), runs project code or tests, or operates project systems. It can also propose targeted improvements to roles, tools or handoffs and have ineffective practices retired.

A working implementation is not evidence that the business outcome improved. Future sessions can use evidence, decisions and follow-up triggers saved by an authorized writer, not necessarily previous conversations. Nothing monitors your business in the background.

## Roles, used as needed

| Role | Responsibility |
| --- | --- |
| [Director](kit/.agents/agents/director.md) | Advise the owner, decide within authority, direct and coordinate work, judge results and adapt. |
| [Investigator](kit/.agents/agents/investigator.md) | Gather evidence, test competing explanations, identify what remains unknown. |
| [Engineer](kit/.agents/agents/engineer.md) | Deliver technical outcomes, run checks, handle recovery or maintain assigned project records. |
| [Reviewer](kit/.agents/agents/reviewer.md) | Independently challenge a decision, experiment or implementation. |
| [Verifier](kit/.agents/agents/verifier.md) (optional) | Independently exercise running software and user journeys; report defects without fixing them. |

[AGENTS.md](kit/AGENTS.md) routes each session to its role. The installer includes all five Markdown roles unless you select skill-only. An agent-led integration can map those responsibilities onto existing roles instead. Use only the roles needed. Role installs also include on-demand [delivery playbooks](kit/.agents/skills/delivery/SKILL.md) for integration, merging, revert and re-land, and worktree lifecycle. The Director delegates substantive investigation, execution, recording, verification and independent challenge. A question answerable from existing evidence needs no team.

## How delegation works

**Routine work doesn't need a permission round trip.** For an authorized change in an approved environment, the Director assigns the work and follows up directly. The Engineer can fix a validation message, preserve unrelated edits and choose safe checks without proving the whole workspace is sandboxed. This grants no new access, external sharing, configuration changes or budget. If your project requires approval for every handoff, that rule still applies until you explicitly approve changing it.

**Match the model and reasoning effort to the assignment.** The Director prefers the least expensive option likely to deliver a reliable result and escalates when evidence warrants it. Higher stakes may justify stronger reasoning or independent review; no model family is required. Host defaults and available models don’t expand approved providers, budgets or data-sharing permissions. These choices stay out of routine reports; ask the Director for them, and it raises them when they matter, such as cost, data sharing or a failure.

**Reports lead with outcomes.** You hear what was delivered, material risks, important evidence, blockers and decisions you need to make, with concise progress summaries during long runs or when you ask. Assignments, sessions and routine coordination are available on request.

**Keep useful context, not stale assumptions.** Every turn reprocesses a session's whole history, so the Director reuses a delegate for follow-ups on the same assignment and gives new assignments a fresh session with a short handoff. The same Reviewer can verify fixes, but that isn’t a fresh opinion. A new independent challenge to a decision or acceptance requires a separate, fresh Reviewer, never the author, with no inherited context that compromises independence. Before replacing or retiring a session, the Director checks for unfinished work and live descendants; silence isn’t completion.

**Compact only when it helps.** At a safe pause, the Director can initiate native compaction of its own or a managed delegate’s session when already authorized and supported. This doesn’t enable automation or turn manual-only commands into agent controls. After any summary, check original instructions, approvals and pending work before acting.

**Keep useful lessons, not a mistake log.** A recurring failure or consequential correction might warrant a regression check or a note where the next decision happens. An authorized writer preserves the evidence and prevention step under existing approvals. Revisit the lesson on similar work and retire it when stale.

**Progress updates follow events, not a timer.** Delegates report meaningful milestones and promptly flag unexpected delays, blockers or material changes to the assigning agent only, through an authorized channel. Include evidence, impact, next step or decision and a realistic ETA if known. The Director adjusts the plan and relays material changes to you. If only final returns are possible and silence would be costly, use shorter assignments. Updates don’t replace final evidence.

**Launch settings aren’t per-call controls.** The first three examples describe version-specific controls reported by active sessions, not verified overrides. Installed CLI help confirmed `opencode models` and the Pi flags below; a separate Pi launch was also observed. General policy isn’t a specific user request. Neither policy nor launch options authorize bypassing tool restrictions. If an override isn’t permitted or supported, omit it and use suitable authorized inheritance or a profile.

- **OpenCode 2.5.1:** Subagent `model` uses `providerID/modelID` with an optional `#variant` suffix and no separate effort field. The observed session required an explicit user request for a particular model or variant. If needed, use authorized catalogue information (`opencode models`) only within read-only limits, or ask for the exact ID.
- **Claude Code 2.1.348:** `Agent` reports `model` and `effort` with explicit-request restrictions; forks ignore both.
- **Codex 0.177.3:** `spawn_agent` reports `model` and `reasoning_effort`. Respect no-history requirements; changing the model requires a user request.
- **Pi 1.10 with authorized Herdr:** `pi --model provider/id:thinking` (or `--thinking level`) selects settings at separate session launch (`pi --list-models` for permitted discovery), not as a workaround for restrictions.

**Check concrete risks before exposure.** A delegate might inherit private customer notes or run an untrusted startup hook. If a necessary safeguard is uncertain, narrow the assignment, ask a focused question or pause only the affected part. A separate worktree can protect edits, not secrets.

Prefer compatible native agents. The named delegates are `kit-investigator`, `kit-engineer`, `kit-reviewer` and `kit-verifier`. Select `kit-director` only as the owner's primary, never as a delegate.

| Host | Additional project files | How to start |
| --- | --- | --- |
| Claude Code | `CLAUDE.md` and `.claude/agents/` | `claude --agent kit-director` selects the optional primary. Launch with `--permission-mode default`: `acceptEdits`, auto or `bypassPermissions` override the delegates' `dontAsk` restriction on Bash. `CLAUDE.md` imports `AGENTS.md`. Check `/agents`. |
| OpenCode | `opencode.jsonc` (V2 `agents` and `permissions`) | Select `kit-director` as primary, e.g. `opencode mini --agent kit-director` on 2.5.1. The default is unchanged. |
| Codex | `.codex/agents/` | Start `codex`. The primary follows `AGENTS.md`; named delegates require project custom agent support. |
| Pi | None | Start `pi`. Stock Pi reads `AGENTS.md` but Markdown alone can't launch delegates. |

**What each host enforces** (observed on the versions above; recheck after upgrades). Instructions cover the rest.

| Host | Reviewer and Investigator | Verifier | Director |
| --- | --- | --- | --- |
| Claude Code | `dontAsk` mode: Bash runs only commands Claude Code treats as read-only or the project allows; writes such as `--output` or `touch` are denied. Web fetches that would prompt are denied too (pre-approved documentation sites still work), so allow approved research domains in project settings. A parent in `bypassPermissions`, `acceptEdits` or auto mode overrides `dontAsk`. | Read, Glob, Grep and Bash; no Edit or Write. Bash follows project permission settings. Add an approved browser tool to its `tools` for UI journeys. | Read, Glob, Grep, kit delegates and session-only cron and wake-up tools. |
| OpenCode | Shell denied except listed Git inspection commands; redirects, `--output`, `--ext-diff`, `--no-index` and `--contents` are refused (so is a `>` inside an argument). | The edit tool only reaches `.verify/`; shell follows host policy and can write. | No shell or edits; prompt automations into its own session. |
| Codex | Instructions only: subagents get the parent session's sandbox, and agent files can't change it. For an enforced read-only check, run a separate `codex exec -s read-only` session. | Inherits the parent sandbox, which must allow execution and evidence writes. | Instructions only. |
| Pi | Start Herdr delegates with a tool allowlist: `pi --tools read,grep,find,ls --no-mcp` gives no write or shell tools (no Git evidence, no `hc send` either). Otherwise instructions only. | Needs `bash`; instructions only. | Instructions only. |

Git inspection isn't strictly read-only: `merge-tree --write-tree` adds unreachable objects, `status` may refresh the index, and repository config can make Git run programs (external diff, textconv, fsmonitor, merge drivers). Trust it only where untrusted writers can't change `.git/config`. `.verify/` stays out of commits by instruction; add it to `.gitignore` if you use it. Where a role can't gather evidence itself, an Engineer who isn't the author runs a fixed evidence job.

**Pi with Herdr:** If already available and authorized, the Director starts each delegate as a separate interactive agent with `hc run --bg ... -- pi --no-approve --append-system-prompt .agents/agents/<role>.md "<assignment>"`, following [coordination](kit/.agents/skills/delivery/references/coordination.md#pi-with-herdr). Observed on Pi 1.10.0 with Herdr 0.1.23: without `--no-approve`, the installed `.agents/skills` makes Pi ask whether to trust the project and a background delegate waits at that prompt; with it, `AGENTS.md` and the role file load but project skills don't. The assignment goes in the launch command, and the delegate returns evidence or blockers via `hc send` to the Director's terminal address, which the task must name. Read-only roles add `--tools read,grep,find,ls --no-skills` and are collected with `hc wait` and `hc read`. No new extension or Herdr template is needed.

**OpenCode:** New role installs use [V2 configuration](kit/opencode.jsonc) with the same `kit-*` IDs. Unlike the old read-only profiles' blanket deny, V2 adds only agent-specific denies for listed actions. Unlisted actions inherit host policy and may be permitted, including plugin, MCP and custom tools and the Director's routes to additional custom subagents. The profiles deny built-in web actions; the Investigator's broader local-only rule is an instruction, not network isolation. The Director's `.env` denies cover `read`, not every way to reach secrets.

Review effective profiles before use. Add approved, scoped denies where needed or leave the affected profile inactive. For an [existing setup](INTEGRATE.md#opencode-v2-preserve-the-effective-policy), preserve tailored restrictions and global gates, check precedence and never register the same agent in both legacy Markdown and V2. Verify routing and effective capabilities before activation. Skill-only installation still uses `.opencode/commands/engineering-health.md` without adding roles or `opencode.jsonc`.

**Check each host separately:** which policy and routing took effect, whether a separate delegate actually returned evidence to the lead, and which restrictions the host technically enforces. Use harmless authorized examples and report gaps. A listed agent isn't a handoff; Codex subagents always take the parent's sandbox. Check host hooks separately from agent tools. If an installer-created primary skips instructions, point it to `AGENTS.md` if present, `.agents/business-partner.md` if installed, and `.agents/agents/director.md`.

**No compatible native or authorized coordination route?** The Director explains the blocker and gives you a bounded assignment to relay. If permitted, paste it into a separate suitable session and bring the result back to the Director. For example:

> Delegated Investigator, not Director. Read `AGENTS.md` and `.agents/agents/investigator.md`. From the approved renewal notes only, identify evidence for and against a pricing explanation. Read-only, no external access or further delegation. Return sources, alternatives and gaps for relay to the Director.

A relay never bypasses required controls. The Engineer may have a shell. The Investigator may have web tools; authorize research boundaries explicitly. A read-only filesystem is not a network sandbox. Keep private customer information and credentials out of external queries and source control.

## Optional engineering health review

Interactive setup offers this skill by default. To skip the question, use `--engineering-health` to include it or `--no-engineering-health` to omit it. For compatibility, `--yes` and `--dry-run` skip the skill question and omit the skill unless you specify `--engineering-health` or `--skill-only`. Use the same selection flags for preview and installation.

[Engineering health](kit/.agents/skills/engineering-health/SKILL.md) is a manual, read-only assessment of accumulated risk, not a feature review, scheduler or automatic repair. Use normal tests and change review for routine edits. Choose a focused review before a hard-to-reverse decision or when incidents, rework or user friction recur. Use adaptive after a stretch of development, and comprehensive at major milestones such as the first production launch. Skip a repeat review if little has changed.

| Mode | What to expect | Example (Pi) |
| --- | --- | --- |
| **Adaptive** (default) | Select concerns by risk and explain the scope. | `/skill:engineering-health` |
| **Comprehensive** | Account for all 17 dimensions, with evidence, gaps and reasons for exclusions. | `/skill:engineering-health comprehensive` |
| **Focused** | Investigate a named concern, subsystem or user journey in depth. | `/skill:engineering-health focused UI/UX of mobile checkout` |

Use `/engineering-health` in Claude Code or OpenCode, or `$engineering-health` in Codex, with the same arguments. A named focus without a mode still works. Scope and baseline are independent of mode: `comprehensive billing since the last release` covers all dimensions **within billing**. A missing baseline cannot establish a trend.

The [17 dimensions](kit/.agents/skills/engineering-health/SKILL.md#assessment-dimensions) are architecture, design, evolvability, domain modeling, data modeling, security, reliability, performance, testability, operability, infrastructure, engineering environment, delivery flow, knowledge, business alignment, UI and UX. Comprehensive reviews distinguish a finding (including accepted risk), no issue in the sample, insufficient evidence, skipped work and inapplicability. They do not award a score.

Use a fresh session with project skills or commands enabled. Host versions and permissions vary. If native invocation is unavailable, ask **“Use `.agents/skills/engineering-health/SKILL.md` to review this project. Report findings only.”** The skill requests explicit invocation; metadata enforcement depends on the host. With the roles installed, the Director delegates the assessment to a separate Reviewer or gives you the assignment to relay, then weighs the returned findings. The command does not switch roles. A standalone assessor can review directly; self-review is not independent.

The [system guide](kit/.agents/skills/engineering-health/references/system.md) covers architecture, design, data, security, operations, testability and more. The [UI/UX guide](kit/.agents/skills/engineering-health/references/ui-ux.md) follows real tasks, visual hierarchy, accessibility, responsive layouts, feedback and recovery. Both use the same findings format. Provide authorized screenshots, recordings or test results if available; source inspection alone cannot establish the rendered experience or customer impact.

Expect prioritized findings with evidence, business impact, proportional corrections, prevention, detection and a way to verify improvement. A recommendation to leave things alone is valid. For a later comparison, retain the report and revision yourself or arrange a separate authorized recording assignment.

**Existing workspace:** ask your agent to integrate only the skill, or use [skill-only installation](#standalone-skill) if you've already checked for conflicts. Neither requires adopting the roles.

## Maintenance

For installed projects, use [the integration guide](INTEGRATE.md), including for role changes. The Director coordinates; an authorized maintainer edits and verifies.

For contributors maintaining this kit: edit the role texts and adapters under [kit](kit/) or the [integration guide](INTEGRATE.md), then run `python3 tools/sync.py` to refresh the embedded copy. Only allowlisted text files are included; tests fail if any kit file is missing from the embedded copy or differs from it. The quick-start URL serves `partner.py` from `main`, so merging to `main` publishes the kit. Run `python3 -B -m unittest discover -s tests -v` to check CLI behavior, template consistency and installation safety. These tests do not establish host compatibility, business outcomes or model reliability.
