# Frontend and UI/UX review

Start with a person, a task and a consequence. Choose one high-value journey and a realistic interruption or mistake. For example: a returning customer changes an address on a small screen, loses connectivity during save, then resumes. Can they tell what was saved and recover without losing work? Assess the whole journey, not just the component or happy-path screenshot.

## Match claims to evidence

- Record the actual screen, state, build, viewport, input method and evidence where known. Use authorized artifacts: source, design decisions, screenshots, recordings, accessibility trees, prior interaction tests, usability observations and anonymized support evidence. Respect the skill's read-only limits.
- **Source alone** can show semantics, state transitions and missing branches. It does not show rendered clipping, actual focus behavior, perceived speed or user comprehension. **Screenshots** support layout observations at the captured size, not keyboard operation, announcement order or workflow completion. **Interaction evidence** covers only exercised paths and conditions. Separate observed user difficulty from a heuristic prediction.
- If evidence is insufficient, name the smallest useful capture or controlled walkthrough, including fixtures, action and expected result. Never claim device coverage, accessibility conformance or customer impact from an automated score or static inspection.

## Follow the journey

- **Entry and navigation:** Can the intended user find the task, understand the current state and predict what an action does? Check grouping, labels in the user's language, primary vs secondary actions, navigation history, deep links, cancellation and resumption. Identify unnecessary steps, repeated entry and hidden prerequisites.
- **Visual communication:** Check hierarchy, alignment, spacing, typography, line length, contrast, density, affordances, imagery and consistency with established components and brand. Does the visual emphasis match importance? Prefer evidence of misreading or blocked action over taste. Do not recommend a redesign for novelty.
- **Content and decisions:** Check terminology, dates, currency, fees, help, consent, defaults, irreversible actions, confirmation and undo. Are choices informed and reversible where appropriate? Is sensitive information exposed unnecessarily? Avoid patterns that improve conversion by misleading or excluding people.
- **Interaction and recovery:** Cover relevant loading, empty, partial, valid, invalid, offline, timeout, conflict, permission, failure and success states. Check validation timing, error placement, retained inputs, progress, duplicate submission, stale results and recovery after interruption. Can users tell whether an operation actually completed?
- **Accessibility and inclusion:** Check semantic structure, accessible names and roles, keyboard reachability, logical focus order and restoration, visible focus, screen-reader status announcements, non-color cues, target size, alternatives to gestures, motion preferences and text scaling. Use applicable accessibility requirements; identify specific unmet criteria only when the evidence supports them.
- **Responsive and international use:** Check constrained widths, zoom, touch vs pointer, orientation, long translations, right-to-left content, locale formats, high contrast and reduced motion where relevant. Include slow devices and connections. For non-web products adapt to platform conventions, physical controls and actual use conditions.
- **Frontend engineering:** Trace the interaction through component boundaries, data ownership, server/client validation, cache invalidation, optimistic updates and retry semantics. Compare patterns across views for inconsistent behavior or duplicated state. Consider rendering delays, layout shifts, input responsiveness and bundle cost using real evidence rather than arbitrary thresholds.

## Make improvement verifiable

For each finding show the step, affected users, evidence type, expectation, observed or predicted failure, and cost of recovery. Connect it to an outcome such as completion, errors, repeat work or support contacts. Mention a guardrail such as accidental submissions or accessibility regressions. Use a user study or appropriately collected outcome evidence to validate uncertain explanations; do not propose tracking by default.

Example: after a rejected save, the UI clears entered values and announces success. Cite the response path and the actual recording if available. Correct the state transition, preserve edits and make the error perceivable. Prevent recurrence by sharing the save-state contract if the same defect exists elsewhere. A failed save must retain input and offer recovery without claiming success; after retry, one confirmed change should be visible. Check keyboard focus and status announcement as well as the visible message. Separately assess whether affected users can resume unaided.
