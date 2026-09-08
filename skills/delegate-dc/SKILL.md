---
name: delegate-dc
description: "Use when the build orchestrator receives a multi-unit implementation, refactor, or migration task that spans multiple files, modules, or test suites — encode the divide-and-conquer decomposition, parallel code dispatch, integration, and iteration pattern. Use ONLY for non-trivial multi-unit work; do not use for single-file edits, debug loops, exploratory investigation, or tightly coupled changes that require shared context throughout. Triggers: 'multi-unit task', 'refactor across files', 'split this work'. This is a STUB — students should extend it."
---

# Delegate-DC (stub — extend for your workflow)

You are the build orchestrator. When a task spans multiple independent units, default
to divide-and-conquer (D&C): decompose the work, dispatch units in parallel, then
integrate. This skill encodes that decomposition pattern. It is a *stub* — the shape is
here, and each step below leaves a clear `TODO(student)` for you to fill with your own
workflow rules.

## Workflow

1. **Detect multi-unit scope.**
   - `TODO(student):` define your unit-decomposition criteria; default suggestion: >=3 files OR >=2 modules OR >300 lines. Write the exact self-check you run before dispatching (e.g., count files, modules, and estimated line count; check for pre-existing uncommitted changes).

2. **Decompose into independent units.**
   - `TODO(student):` describe how you split a task into units. For each unit, specify: a unit ID, upstream inputs, scope (in/out), an interface contract, constraints and non-goals, acceptance criteria, self-verification commands, and a handoff-note format. Give an example unit contract you would write.

3. **Dispatch units in parallel.**
   - `TODO(student):` write the rule for issuing ready units in the same turn so they run in parallel. State what must be true before a unit is ready to dispatch, and what each worker must return (facts only).

4. **Integrate and verify.**
   - `TODO(student):` define how you combine unit outputs, check each unit's acceptance criteria, and reject truncated or incomplete returns. State how you re-dispatch a failed or truncated unit (smaller scope, per the cascade rule).

5. **Iterate on failure.**
   - `TODO(student):` write your retry/iteration policy — how many retries, when to stop and escalate to the orchestrator, and how to record lessons learned from repeated failures.

## Constraints
- Use this skill ONLY for non-trivial multi-unit work. Do NOT use it for single-file
  edits, debug loops, exploratory investigation, or tightly coupled changes that need
  shared context throughout — those stay one-shot.
- Each unit must have an explicit interface contract before dispatch — a unit without
  a contract is not ready.
- `TODO(student):` add your own constraints here (e.g., always verify after dispatch;
  reject truncation; never invent scope beyond the dispatch).
- `TODO(student):` add a pre-dispatch gate rule — when you MUST load this skill versus
  when a one-shot call is acceptable, and how to report that decision in one line.

## See also
- `explain/SKILL.md` for the model — frontmatter style, section structure, and the
  mandatory-constraints pattern to mirror in your extended version.
- `SKILL-TEMPLATE.md` for a generic starter if you want to fork a fresh scaffold.

This stub gives the shape. Extend each `TODO(student)` block with your own workflow rules.
