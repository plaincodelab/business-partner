# Integration and recovery

Use the project's existing branching model, CI and tooling. Nothing here prescribes a platform, branching strategy or repository layout. Ask before changing shared history, gates or another owner's work.

## Parallel work, controlled integration

- Implement in parallel; integrate through one controlled path. Split work so parallel changes rarely touch the same area.
- Prefer native merge queues, required checks and branch protection where available over custom gates or scripts.
- Serialize conflicting final gates. Competing gates that invalidate each other starve; let one finish, then rebase or requeue the next.
- Hold the integration lock or queue slot through the merge, not only through the check. A check that passes outside the lock proves nothing about what lands.
- Validate the exact candidate that will land: the merge result or queue candidate, not a stale branch head.

## When main moves

- Identify what moved and whether it touches the reviewed area, its dependencies, shared contracts or the checks themselves.
- If it doesn't, reuse applicable review and check evidence. State what you re-verified (for example, a clean rebase and the affected suite) and what you reused.
- Re-run only the checks the movement could invalidate. Request re-review only when the reviewed change or its assumptions changed.

## Stale gates and locks

- Identify the holder and its owner before acting. Preserve its work and state.
- Release only when the holder is verified gone or the owner authorizes it. Report what you released and why.
- A recurring stale gate is a process defect: fix the cause, don't add another gate.

## Avoid pipeline churn

Before building gate tooling, compare delivery-infrastructure changes with product changes, repeated reviews or checks, time blocked and Owner interventions. If coordination overhead is overtaking product delivery, simplify: fewer gates, a native queue, coarser integration or less parallelism. Build tooling only when a simpler remedy won't do, and name when to retire it.

## Revert and re-land

1. **Establish what landed.** Commit IDs, merge vs squash vs rebase, what was deployed and what has since built on it.
2. **Protect subsequent work.** Check whether later changes depend on the bad commit. Coordinate with their owners before reverting under them.
3. **Revert with a new commit;** never rewrite shared history. `git revert <commit>` for a normal or squash-merged commit; `git revert -m 1 <merge>` for a merge commit (keeps the mainline parent). Verify the revert with the same checks that should have caught the defect.
4. **Diagnose** the original defect before re-landing. A flaky check is a defect too: in the test, the code or the environment.
5. **Add regression evidence** that fails on the defect and passes on the fix.
6. **Re-land:**
   - Usually as a fresh change containing the original work plus the fix.
   - Revert the revert only when the original commit was correct and the fix is a separate change on top.
   - After reverting a merge commit, re-merging the same branch brings nothing back: Git considers those commits merged. Revert the revert, cherry-pick the work onto current main, or `git rebase --no-ff <original base>` to create new commits. A plain rebase silently drops the already-merged commits.
7. **Review the re-land as a new candidate.** Earlier approval covered different code.

## Worktree lifecycle

- **Before creating:** check the project's branch and worktree naming conventions and existing scripts or tooling. Use them.
- **Keep create, rename and cleanup compatible.** If tooling keys on names or paths, don't rename behind it: use the tool, or update both together.
- **Verify identity before acting:** path, branch, HEAD and `git worktree list`. Don't trust a name or a remembered path.
- **Preserve work:** check for dirty, untracked, stashed or unmerged changes before removing, resetting or switching. Report anything unexpected; don't discard it.
- **Cleanup is part of done.** Once a topic is merged, or abandoned by its owner, remove its worktree, local branch, remote branch and claim. First confirm that nothing would be lost: preserve work as above (including ignored files and stashes), and check the branch is in the fetched remote default branch's history or, after a squash merge, that both its local and remote heads equal the merged pull request's head. Deleting a remote branch is a push: follow the operating agreement. If the platform already deletes merged head branches, that covers the remote side.
- **Never delete a worktree or branch merely because an assignment appears finished.** Verify as above; if it is dirty, unmerged or owned by someone else, keep it and report it.
- A worktree separates edits, not data, credentials or side effects. It is never a security boundary.
