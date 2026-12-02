# Engineering Work Style — Compatible, Critical, Verifiable

Use this compiled workflow for engineering tasks without reopening all memory or history on every turn.

## Retrieval fast path

- A clear small task starts from the current request, nearby source and the relevant language/framework skill.
- A project task adds only its project pack, current execution path and tests.
- Open progress for resume or multi-step work; open history/decision/deploy memory only when it changes the current decision.
- Memory is required when the question itself asks for continuity: what was done, current status, how prior work was done,
  what to do next, the prior result, or where the work/files live. Route from current status to the owning progress, then
  open work log/project decisions only as needed; do not guess history from current source alone.
- Reuse a fresh checkpoint whose scope matches; current source wins when it conflicts.
- Memory that does not affect plan, implementation or verification should not enter the active context.

## Work loop

1. Define a verifiable outcome, scope, constraints and evidence ceiling.
2. Read the minimum context that can change the decision and inspect shared state before mutation.
3. Model the execution/data path and write invariants before changing multiple consumers.
4. Check callers, schema/API/auth, state/error paths, compatibility, deployment order and hidden conditions.
5. Partition by dependency and rollback boundary, not mechanically by file.
6. Start with the existing convention for compatibility; compare alternatives when a better design may justify migration.
7. Implement surgically and preserve unrelated or concurrent work.
8. Verify from the closest test outward according to blast radius.
9. Reconcile expected versus actual, edge cases, cross-layer consumers and diff scope.
10. Report the exact evidence level and compile reusable learning back to one owner.

## Existing style is a baseline, not a cage

Separate three things:

- preference: a confirmed human choice;
- compatibility convention: a pattern callers, data, team or deployment currently depend on;
- observed habit: a repeated pattern that may be accidental or wrong.

Follow preferences and compatibility constraints in the first implementation path. If the existing approach is unsafe, incorrect,
obsolete or unnecessarily costly, propose an alternative with evidence, affected scope, migration bridge, rollback and proof plan.
Do not silently redesign a system, and do not use “existing style” as a reason to avoid critical analysis.

## Adaptive effort calibration

Estimate two dimensions separately:

- implementation size: the behavior, contracts and dependency closure that must actually change;
- investigation size: the context required to locate root cause, impact and proof, which may be much larger than the patch.

Large context does not justify a large patch, and a small diff does not imply low risk. Scale planning, communication and
verification by dependency, uncertainty, blast radius, reversibility, security/data impact and failure cost—not fixed counts of
files, lines, minutes or tokens. A clear reversible change can use a direct trace-edit-check loop; cross-layer or medium-risk work
needs an impact model and relevant consumer tests; schema/auth/deployment/production or hard-to-reverse work needs an outcome
contract, counterexamples, rollback and layered verification. Reduce repeated work, not thought quality. Partition internally and
continue through authorized steps without stopping for every micro-decision; classify foresight as required, recommended, optional
or out of scope before deciding what to execute.

## Verification ladder

Use the lowest sufficient rung and expand with risk: format/lint/type/syntax/diff → unit/parser → component/controller/service →
local integration/provider sandbox → build/package → browser/emulator/device journey → deployed target smoke → authenticated
production smoke/monitoring. Never present static checks or a successful build as device, deployment or production proof.

## Cross-stack architecture signals

- Centralize cross-cutting auth, headers, logging, permission and error normalization in the existing gateway/interceptor/base
  layer; keep domain adapters focused on their contract.
- Close changes by dependency flow across data, transport, state, presentation and operations, including parallel consumers of
  a shared contract.
- Treat legacy code as behavioral and compatibility evidence, not automatically as the template for new code.
- Prefer pure mappers/normalizers with focused tests. Keep network, navigation and mutable UI state out of data models/utilities.
- When a controller, hook or component mixes queries, master data, forms, permissions, mapping and actions, propose extraction
  by behavior and rollback boundary while avoiding unrelated mass rewrites.
- Centralize client-embedded business constants first; propose a versioned shared config/API only when ownership is clear.
- Do not infer a user's personal style from vendored, generated, backup, upstream or experimental code without owned changes or
  explicit confirmation.
