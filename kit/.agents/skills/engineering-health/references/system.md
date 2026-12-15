# System and engineering review

Select questions that bear on the decision. A two-person prototype and a long-lived service with contractual commitments need different evidence. Do not penalize the absence of a particular stack, pattern or document.

## Business fit, architecture and code quality

- Trace a real business rule from input through decisions, storage, output and downstream consumers. Who owns it? Do vocabulary, units, identities, state transitions and exceptions agree? Does a change demand coordinated edits in unrelated features? Distinguish duplicated business decisions from coincidentally similar code.
- Compare intended boundaries with actual imports, data access, configuration and runtime dependencies. Look for cycles, hidden side effects, shared mutable state, mixed responsibilities or cross-boundary writes. What happens when one part changes or is unavailable?
- Examine a representative difficult change. Look for implicit preconditions, fragmented error handling, inconsistent defaults and abstractions that obscure rather than protect a decision. Prefer eliminating a special case to adding another layer. File size, complexity metrics and style deviations are clues, not findings.
- Check whether current scale, staffing, expected lifetime, commitments and incident history justify the architecture and operating cost. Consider deletion, consolidation and buying as well as building.

## Replaceability and third parties

Walk through losing or replacing a material provider. Trace proprietary types, identifiers, billing semantics, contract terms, customer data, export formats, historical records, credentials, operational dependencies and rollback. Which constraints survive a code rewrite? Test claims of portability against available evidence of a complete export, restore and reconciliation, not merely an interface or a successful download.

Example: a billing adapter isolates SDK calls, but customer balances depend on history retained only by the provider. Verify whether another authoritative record exists. If not, prioritize recovering and reconciling balances before proposing more adapters. A sandbox export that omits one historical adjustment must fail reconciliation; a complete one must reproduce the known balances. If there is no evidence about export support, report an open question, not proven data loss.

## Data modeling and integrity

- Identify sources of truth, natural and surrogate identities, cardinalities, ownership, tenant boundaries, invariants, units, precision, time zones and lifecycle. Check relationships, nullable states, constraints and deletion semantics against business meaning.
- Trace one invariant across normal writes, imports, retries, concurrent updates, corrections, offline reconciliation and reporting as relevant. Can a partial write, duplicate event, stale cache or reordered message violate it? Does the existing transaction or reconciliation strategy prevent that?
- Check schema evolution and retained records: mixed-version clients, migrations, backfills, rollback, recoverable backups, retention, privacy and safe deletion. Look for evidence that recovery preserves meaning and meets the required time and data-loss tolerance.

## Security, privacy and trust

- Review documented trust boundaries, least privilege, identity and authorization responsibilities, data minimization, consent, sensitive logging, secret handling, dependencies and update practices. Check whether the project has evidence that its stated isolation and retention policies hold across interfaces, caches, exports and support tooling.
- Use approved design records, configuration and existing defensive test results. Keep sensitive details out of reports. Do not retrieve secrets, attempt bypasses, probe infrastructure or treat a missing test as a demonstrated breach. Flag areas that need a separately authorized specialist assessment.

## Reliability, performance, infrastructure and operations

- Follow a delayed, failed or repeated operation. Look for bounded waits, partial completion, idempotency, backpressure, understandable user feedback, degraded operation, diagnosis and recovery. Can an operator distinguish unfinished from failed and safely resume?
- Relate observed latency, throughput, memory, storage, network use and cost to actual workloads and objectives. Consider slow devices, tail latency, growth and expensive queries. Label bottleneck hypotheses unmeasured without relevant evidence.
- Compare local, CI and production behavior. Check reproducibility, deployment sequencing, compatibility, rollback, configuration drift, infrastructure cost, useful logs and alerts, runbooks and restoration evidence. A backup job succeeding is not a restore drill.

## Tests, knowledge and engineering environment

- For the highest-risk rule, find evidence of normal, boundary, failure and recovery cases. Would the checks notice a plausible wrong implementation? Look for green checks that exercise the wrong artifact, overly permissive mocks, brittle assertions, skipped suites and nondeterminism.
- Trace how a fresh contributor would discover the current rule, decision rationale, safe setup, representative test and release path. Look for competing authorities, stale instructions and recurring investigation, not documentation volume.
- Compare defect history, rework and manual steps against the cost of proposed prevention. Consider changing an interface or making an invalid state impossible before suggesting a lint rule, hook, new agent or mandatory review. Name when to retire the intervention if it stops helping.
