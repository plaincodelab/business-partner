# System and engineering review

Select questions that bear on the decision. A two-person prototype and a long-lived service with contractual commitments need different evidence. Do not penalize the absence of a particular stack, pattern or document.

## Business fit, architecture and code quality

- Trace a real business rule from input through decisions, storage, output and downstream consumers. Who owns it? Compare the language domain experts use with names in code, schemas and UI. Within a context, do units, identities, transitions and invariants agree? Across contexts, can a term such as “customer” mean different things? Check translation at that boundary rather than forcing one universal model. Distinguish duplicated business decisions from coincidentally similar code.
- Compare intended boundaries with actual imports, data access, configuration and runtime dependencies. Check architectural conformance against live decisions, not a preferred style. Look for erosion through cycles, reversed dependency direction or cross-boundary writes. Check cohesion: do related rules change together while unrelated features can evolve separately? Distinguish an intentional exception from repeated drift. What happens when one part changes or is unavailable?
- Examine a representative difficult change. Check separation of concerns and information hiding: can callers bypass invariants, mutate private state or depend on incidental storage details? Look for hidden side effects, mixed responsibilities, implicit preconditions, fragmented error handling, inconsistent defaults and unnecessary abstractions. Prefer eliminating a special case to adding another layer. File size, complexity metrics and style deviations are clues, not findings.
- Check whether current scale, staffing, expected lifetime, commitments and incident history justify the architecture and operating cost. Consider deletion, consolidation and buying as well as building.

## Evolvability, extensibility and third parties

Pick a likely change supported by product plans or history, such as a second pricing policy. Trace which modules, contracts, data and deployments must change together. Look for change amplification: would a local decision require edits across unrelated features? Compare the cost of adapting when needed against maintaining an extension point today. Do not demand speculative abstractions.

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

- Check isolation and controllability. Can the test hold time, randomness, shared state and external responses constant, substitute a dependency and reproduce a failure without production access? Does a contract check keep the substitute faithful? Distinguish accidental flakiness from real concurrency risks.
- For the highest-risk rule, find evidence of normal, boundary, failure and recovery cases. Would the checks notice a plausible wrong implementation? Look for green checks that exercise the wrong artifact, overly permissive mocks, brittle assertions, skipped suites and nondeterminism.
- Trace how a fresh contributor would discover the current rule, decision rationale, safe setup, representative test and release path. Look for competing authorities, stale instructions and recurring investigation, not documentation volume.
- Compare human and agent workflows. Look for repeated context reconstruction, irrelevant mandatory reads, manual handoffs and tools that cannot verify the actual delivery. Use available traces to separate useful exploration from recurring waste. Distinguish repeated cached input from new context; fewer tokens do not prove better outcomes.
- Compare defect history, rework and manual steps against the cost of proposed prevention. Consider changing an interface or making an invalid state impossible before suggesting a lint rule, hook, new agent or mandatory review. Name when to retire the intervention if it stops helping.

## Delivery flow and coordination overhead

Optional; use when delivery feels slow, gates or handoffs recur, or a team of agents works in parallel. Ask whether coordination, integration and recovery are displacing useful product delivery.

- Gather cheap signals from available history only: `git log`, and PR, issue and review history, handoffs and status notes already provided or locally readable. Signals include useful product outcomes delivered, Owner interventions, time blocked, duplicate assignments, unnecessary handovers, repeated reviews or checks, delivery-infrastructure vs product changes, defects caught before vs after integration and recovery effort (reverts, re-lands, stale gates).
- Sample a recent period. Classify a handful of changes by purpose and follow one blocked or reworked change end to end. Distinguish a one-off incident from a recurring pattern.
- Compare observed practice with the integration playbook at `.agents/skills/delivery/references/integration.md` if present: controlled integration, serialized final gates, a lock held through merge, validation of the landed candidate, evidence reuse when main moves, stale-gate recovery and revert/re-land.
- Prefer removing a gate, handoff or parallel stream over adding tooling. No telemetry, dashboards or scores; don't propose new tracking to answer this question.
