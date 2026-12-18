# Review and evidence

## What a verdict covers

- A verdict covers one exact candidate: a commit ID or diff, plus the evidence it names. Record it, for example "Accepted at `a1b2c3d`".
- Later changes are not covered. After prescribed corrections, recheck the delta before acceptance. The same Reviewer may confirm its findings are fixed; that is a recheck, not a fresh opinion.
- Get a fresh independent review when the delta is substantial, changes approach or adds new risk, when the reviewer's context is compromised, or when stakes warrant a second opinion.
- **Pure integration** keeps an acceptance: the patch is unchanged (same `git patch-id`, or an empty `git range-diff`) and main's movement doesn't touch the reviewed files or what they depend on. Rerun the checks the integration could affect on the integrated candidate and say so. Resolving a conflict in reviewed code, or main changing a dependency, is a change; recheck it.
- When main moves, review findings still hold if the reviewed files and their dependencies are unchanged. Check results hold only for the candidate they ran on; rerun those the movement could invalidate.
- The author never approves their own work. A self-check is evidence, not review.

## Disposition of findings

- **Blocking:** harms users, data, security, commitments or the objective. Resolve before acceptance. A plausible risk that would be blocking stays blocking until evidence resolves it.
- **Cheap and relevant:** fix in the current change, then recheck.
- **Preference or speculative:** dismiss briefly, or omit.
- **Consequential but out of scope:** record one follow-up with its evidence in the existing tracker.

Don't create follow-ups for minor observations or list findings for completeness.

## Provenance

Label evidence as independent (gathered by someone other than the author), author-supplied or unverified. Independent of the author doesn't mean independent of a shared environment.

"Read-only" Git can write or run code: `--output` writes files; repository config can run external diff, textconv, fsmonitor, pager, merge-driver and clean-filter programs; `fetch` and `merge-tree --write-tree` write to the repository. Compare commits rather than the working tree, and treat repository config as trusted only if only trusted writers can change it. Run Git from the project root; some hosts don't treat `git -C <path>` as read-only. Where your host permits Git, prefer `git --no-pager -c core.fsmonitor=false diff --no-ext-diff --no-textconv` and `GIT_OPTIONAL_LOCKS=0`. Check mergeability without writing to the repository (merge drivers still run):

```sh
GIT_OPTIONAL_LOCKS=0 GIT_OBJECT_DIRECTORY="$(mktemp -d)" \
GIT_ALTERNATE_OBJECT_DIRECTORIES="$(git rev-parse --path-format=absolute --git-common-dir)/objects" \
git merge-tree --write-tree --name-only <base> <candidate>
```

**Read evidence in parts.** Everything read stays in the session and is reprocessed every turn. Start with the file list and `--stat` (or `gh pr diff --name-only`), then read the hunks you need per file (`git diff <base> <candidate> -- <path>`). Don't load a whole large diff or log; summarize or filter first. For images, capture and read only the views in scope, at the smallest useful size, and cite their paths instead of re-reading them.

If your role can't run what you need, request a fixed evidence job through the assigning agent: exact commands and commit, run by an Engineer who isn't the author, raw output returned unedited.

## Checks that need more evidence

Triggers: timing and deadlines, signals and process lifecycle, concurrency and races, migrations, persistence or schema changes, environment-sensitive behavior and performance.

For these, add proportionate evidence: repeat the targeted test many times, run it under load or constrained resources, run the slow suite that covers it, exercise migrations forward and back on representative data, or compare with the baseline. Ordinary changes don't need this.

A retry that turns a failure green is a finding, not a pass. Report the failure rate and investigate.

## Shared resources

- Parallel agents share CPU, memory, ports, databases, caches and rate limits. Before heavy or timing-sensitive checks, look at load (for example `uptime`) and what else is running; coordinate through the Director or the assignment record.
- Serialize timing-sensitive and performance checks and run them in a quiet or equivalent environment.
- Compare candidate and baseline under the same conditions, ideally interleaved.
- If the environment was overloaded or the baseline fails too, report the result as inconclusive, never as a pass or a failure of the change.
