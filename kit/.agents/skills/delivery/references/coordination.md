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
- **Pi with Herdr:** `hc ls` shows live terminals; `hc read <id>` shows what each is doing.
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
| Claude Code | `kit-director` has the session tools `CronCreate`, `CronList`, `CronDelete` and `ScheduleWakeup`. They fire only while that session stays open and idle, not after exit. Wake-ups also fire in a headless session kept open with `claude -p --input-format stream-json` (observed once). Headless sessions deny anything that would prompt, so a delegate's claim or commit fails unless the owner pre-allows those tools (project settings or `--allowedTools`); observed once, failing safely before any write. | Background subagents return only to the launching session. A fresh session can read their transcripts, not receive them. |
| OpenCode | `kit-director` may create prompt automations only; they fire into its own session with its restrictions. Shell automations are refused while shell is denied. Sessions live in OpenCode's background service, so automations fire after the CLI exits while that service runs (observed once). Kit delegates can't create them; deny `automation_create` for the Director too if unwanted. | Subagents return to the parent session; inspect others with `opencode session` commands. |
| Codex | No CLI scheduler. Keep the session working through bounded tasks. | Return to the parent thread; `codex resume` reopens it. |
| Pi with Herdr | No scheduler. `hc wait --children any --timeout <s>` bounds waits. | `hc ls` and `hc read` reach any of the user's terminals, so a fresh session can read delegates' screens; reports sent to an old session's ID don't reach it. |

Without a host scheduler, the owner may set up an external one (cron, launchd) that starts or resumes a session. That is automation the owner configures, not agents.
