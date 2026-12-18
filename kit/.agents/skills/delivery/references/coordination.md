# Coordination and recovery

Instructions can detect conflicts; they can't prevent them. Use an atomic mechanism where exclusive ownership matters, or serialize.

## Ownership

- **Discover before dispatching or writing:** the assignment record, local and remote branches, `git worktree list`, open pull requests, recent commits, and sessions, jobs or terminals you can see. A read-only Director discovers through the record or an Engineer. Other Directors are often invisible, and a writer may be active even if idle or unreachable: discovery reduces conflicts, the claim below prevents them.
- **Competing Directors:** if another Director may own the same objective or area, don't dispatch into it. Coordinate through the record or the owner, or take unrelated work.
- **Claim the area before the first write,** with a dedicated claim ref such as `claim/<area>`, not the work branch: resumed work reuses an existing branch, so creating it proves nothing. A claim must fail when someone else already holds it:
  - One repository on one machine: `git branch claim/<area>` fails if it exists.
  - Shared remote: `git push --force-with-lease=refs/heads/claim/<area>: origin <commit>:refs/heads/claim/<area>` creates the ref only if absent. Push a commit unique to the claimant (for example an empty commit naming owner and assignment); pushing an identical commit reports success. Under supervised delivery this push needs owner approval; use a local claim when all writers share one repository.
  - Platform features that reject a second holder, such as a merge queue or an enforced lock.
  - Assigning an issue, adding a label or writing a note is visible but not exclusive: it is a check followed by a write.
  - Without an atomic option, serialize: one Director dispatches into an area at a time. A repository with no commits can't hold a claim ref yet; serialize until the first commit.
  - Your own assignment already holding the claim (resumed or corrected work) is not a conflict.
- A read-only Director claims through its Engineer: make the claim the assignment's first write. If it fails, the Engineer stops and reports.
- **Transfer explicitly.** At handoff, record the new owner; the previous owner stops dispatching. Remove a claim only after its work is merged or its owner abandons it.

## Unexpected writes

If files, branches or refs change without your involvement:

1. Stop writing to the affected area. Don't reset, check out, clean, stash, drop, overwrite or work around the changes.
2. Preserve evidence: `git status`, the diff, and what you were doing.
3. Identify the writer: `git worktree list`, the reflog, running processes, visible sessions or terminals, file times.
4. Report to the assigning agent: what changed, when, the suspected writer and what you paused.
5. Resume only after ownership is reconciled.

## Assignment record

Keep one short record where the project already tracks work (issues, a pull request description or an existing handoff note), readable by the Director. A read-only Director without tracker access needs a project file or an Engineer to read it for them. An Engineer updates it at dispatch, block, hand-off and completion. It is not a backlog: list only active, blocked or unreported work.

| Item | Owner | State | Depends on | Claim | Result |
| --- | --- | --- | --- | --- | --- |
| Fix renewal email (#41) | Engineer, session `w3` | blocked: needs Owner decision on wording | #39 | branch `fix/renewal-email` | — |

States: active, blocked (say on what), needs intervention, done (where the result is). Flag intervention when an item is blocked, stalled past its expected time or its owner is unknown.

## Handoff and recovery

A fresh session cannot assume it receives results addressed to its predecessor. Record a handoff when a session may end, compact or be replaced:

- Active assignments and their actual owners; outstanding results and where they will arrive.
- Running sessions, jobs and terminals, with identifiers and how to reach or read them.
- Branches, worktrees and claims; unmerged or uncommitted work.
- Current authority and limits, citing the operating agreement and any owner messages relied on.
- Decisions made, including defaults the owner may override; evidence and unresolved risks.
- The next safe action.

To recover: read the handoff and the record, then verify against sources (branches, pull requests, sessions, terminals). Collect results from the original launcher where the host only returns them there: reattach or resume that session if supported, read the delegate's terminal or transcript, or check the artifacts it was asked to produce. Never assume a session stopped because it is idle or unreachable.

Before reassigning work whose owner may still be running, establish whether it can still write:

- **Claude Code, OpenCode, Codex:** a launcher's exit doesn't prove its delegate stopped. In single-sample tests, a clean termination (SIGTERM) stopped delegates on all three hosts, but after a crash-style kill (SIGKILL) Codex and Claude Code delegates kept writing, Codex's also survived a hangup (SIGHUP), and background processes a delegate detached outlived their launcher on OpenCode and Claude Code. Check the write target instead: no new writes over a quiet period, and no processes still running in the project directory (for example `lsof +D <dir>`).
- **Pi with Herdr:** `hc ls` shows live terminals; `hc read <id>` shows what each is doing. Children end with their launcher's program unless started with `--outlive-parent` ([Pi with Herdr](#pi-with-herdr)).
- If you can't tell, wait a bounded time for new writes. Then the Director's assignment explicitly transfers the claim, and the new Engineer snapshots the previous owner's uncommitted work without touching its worktree: `git branch rescue/<area> "$(git stash create)"`, plus a copy of any untracked files it needs. New work continues in a separate worktree. Record the takeover.

Never replay an operation whose outcome is uncertain (a push, merge, migration, message or payment): first establish whether it happened.

## Unattended runs

Run unattended only when a standing rule in the operating agreement authorizes it, with scope, time window and budget. The owner's absence is not authorization. Such a rule authorizes the Director to schedule wake-ups of its own session within the window, and no other automation.

**Before the owner leaves,** have an Engineer record in the handoff: the objective and delivery boundaries, the window and budget (sessions, model spend, CI time) and when to stop, how the run wakes and collects results, where the morning report goes, and which decisions are held for the owner.

**During the run:**

- Take reversible defaults within authority and record each where the decision lives: "Default — Owner may override (role, date)". Hold decisions the agreement reserves, irreversible ones and anything changing the objective; continue independent authorized work meanwhile.
- Bound every wait. If a delegate is silent past its expected time, check its session, terminal or artifacts. Mark it stalled in the record; reassign only after ruling out an active writer.
- Keep the handoff current so an interrupted run can recover.
- Stop at the window or budget limit, when a blocker affects all remaining work, or when evidence contradicts the plan.

**Morning report:** outcomes delivered with links, work in progress, held decisions with a recommendation, defaults taken, risks and failed or inconclusive checks, budget used.

**Wake-up and results by host** (verified on the versions named in the README; recheck after upgrades):

| Host | Wake-up | Results |
| --- | --- | --- |
| Claude Code | `kit-director` has the session tools `CronCreate`, `CronList`, `CronDelete` and `ScheduleWakeup`. They fire only while that session stays open and idle, not after exit. Wake-ups also fire in a headless session kept open with `claude -p --input-format stream-json` (observed once). Headless sessions deny anything that would prompt, so a delegate's claim was denied unless the owner pre-allowed those tools (project settings or `--allowedTools`); observed once, failing safely before any write. | Background subagents return only to the launching session. A fresh session can read their transcripts, not receive them. |
| OpenCode | `kit-director` may create prompt automations only; they fire into its own session with its restrictions. Shell automations are refused while shell is denied. Sessions live in OpenCode's background service, so automations fire after the CLI exits while that service runs (observed once). Kit delegates can't create them; deny `automation_create` for the Director too if unwanted. | Subagents return to the parent session; inspect others with `opencode session` commands. |
| Codex | No CLI scheduler. Keep the session working through bounded tasks. | Return to the parent thread; `codex resume` reopens it. |
| Pi with Herdr | No scheduler. One `hc wait --children any --timeout <s>` per call bounds a wait; don't poll with `hc read`. | `hc ls` and `hc read` reach any of the user's terminals, so a fresh session can read delegates' screens; reports sent to an old terminal address don't reach it, and sends to a finished terminal fail. See [Pi with Herdr](#pi-with-herdr). |

Without a host scheduler, the owner may set up an external one (cron, launchd) that starts or resumes a session. That is automation the owner configures, not agents.

## Pi with Herdr

Observed with Pi 1.10.0 and Herdr (`hc`) 0.1.23 unless marked inferred; recheck after upgrades. `hc --skill` documents the commands. Starting delegates this way needs Herdr to be already available and authorized. Run the Director itself inside a Herdr terminal: otherwise `hc wait --children`, parent notes and delegate reports can't reach it (per `hc` help).

**Launch** each delegate in its own terminal, with the assignment as the last argument; a message sent to a booting agent can be dropped (check `first_message.sent` in the result):

```sh
hc run --bg --name <role>-<topic> --cwd <repo> --label bp-role=<role> -- \
  pi --no-approve --no-mcp --session-id <role>-<topic>-<date> --model <provider/id:thinking> \
  --append-system-prompt .agents/agents/<role>.md \
  "<assignment> Report with hc send <director-id> when done or stuck."
```

- `--no-approve` declines project trust for this process. Without it, the project's `.agents/skills` makes Pi ask "Trust this project?", even with `--no-skills`, and a background delegate sits blocked at turn 0. Per Pi's security docs it skips trust-gated project resources: `.pi` settings, MCP configuration, extensions, skills, prompts, themes and system-prompt files, and project `.agents/skills`. `AGENTS.md` and the role file still load; delegates read playbooks by path.
- Use a new session ID per assignment; an existing ID resumes that session (Pi opens the current directory's session with that ID).
- The role file path is relative to `--cwd`. It is already part of the delegate's instructions.
- A delegate sees its own `$HC_TERMINAL_ID`, not the Director's: name the Director's address in the task.
- **Read-only roles** (Investigator, Reviewer) add `--tools read,grep,find,ls --no-skills`. They have no shell, so they can't `hc send` or gather Git evidence: drop the report clause and collect with `hc wait <t>`, then `hc read <t> --lines <n>`.
- Add `--outlive-parent` only when the delegate must survive the Director's terminal (below).

**Wait** with one `hc wait --children any --timeout <s>` (or `hc wait <t>`) per tool call. Don't poll with `hc read`; read a screen after its terminal reports or ends.

**Restart and recovery.** Children end when the launching terminal's program ends unless started with `--outlive-parent`. The parent can't be changed after launch, and a send to a finished terminal fails (exit 11). Before the Director may end, record one handoff row per delegate:

| Terminal (name, address) | Session ID | cwd | Role | Model | Outlives parent | Result path | Claim held |
| --- | --- | --- | --- | --- | --- | --- | --- |

- Inferred, not observed: a Director run in a Herdr shell terminal and restarted there with `pi --continue` keeps its terminal address, so delegates and their reports survive the restart.
- A restarted Director finds delegates with `hc ls --label bp-role=<role>` and the handoff. Resume a session with `pi --session-id <id>` from the same `--cwd` with the same flags; model, thinking and name persist, and the resumed turn reused the cache (observed once). Tell survivors the new address with `hc send`, or, after ruling out an active writer, relaunch them under the new Director.
- `--append-system-prompt` on resume appends the file's current content as another system entry. If the role file changed, start fresh.
- `hc run --keep` showed no resume command for Pi, and a clean exit (even after SIGTERM) is final. Don't rely on it to recover a delegate.

**Compaction.** Pi compacts automatically near the context limit; `/compact` is manual. Sent with `hc send`, `/compact` arrives as an ordinary message and doesn't compact. Under `--no-approve`, project `.pi/settings.json` (including `compaction.reserveTokens`) is ignored; the user-level setting applies. For a new assignment, prefer a fresh session with a short handoff.

**Cleanup.** Once a result is collected and recorded, `hc kill <t>` and `hc rm <t>`, for terminals you launched only.

**Retention.** Pi session files (`~/.pi/agent/sessions/`) store the full system prompt, including `AGENTS.md` and the role file, and the conversation. Apply the project's retention limits.
