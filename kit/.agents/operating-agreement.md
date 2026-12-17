# Operating agreement

The Owner's standing authority for delivery in this project. Every role reads it before consequential delivery steps. Changes need the Owner's traceable authorization (see governing instructions in `AGENTS.md`). Stricter project rules, branch protection and host permission prompts still apply.

Delivery autonomy: supervised (default; no Owner choice recorded)

## Modes

**Supervised:** agents implement and verify within their assignment. The Owner approves each commit, push, pull request and merge, unless approving a batch or adding a standing rule below.

**Autonomous:** within the scope below, agents may implement, commit, push branches to the project's existing remote, open pull requests and merge into the default branch. Merge only after the project's required checks pass on what will land and a separate reviewer who is not the author has accepted the change. A pure integration of an accepted change keeps its acceptance; any other change needs a recheck (see the delivery skill's review and evidence reference). Never bypass protections or required checks, force-push shared branches or rewrite shared history. Report outcomes; the Owner intervenes for reserved decisions and exceptions.

A mode name grants only what this file states. The Owner's absence or silence grants nothing more.

## Scope

This repository and its existing remote. The Owner may narrow it here, for example to paths, branches or labelled issues.

## Reserved for the Owner in every mode

- Spending, new providers or paid services, contacting people, and publishing outside the existing remote.
- Deploying or releasing to users. If a merge deploys automatically, the merge counts as a deployment unless a standing rule below permits it.
- Granting access; changing secrets, permissions, host configuration or automation; and any change to this file or other governing instructions that expands authority or weakens a restriction.
- Destructive or irreversible actions, such as deleting data or others' work, or rewriting shared history.
- Changing the business objective, customer commitments, pricing or legal obligations.

## Standing rules

None yet. Examples the Owner might add:

- Unattended runs allowed overnight within N agent sessions, including Director wake-ups of its own session; morning report in the tracking issue.
- Merges that deploy to staging are allowed; production stays reserved.
