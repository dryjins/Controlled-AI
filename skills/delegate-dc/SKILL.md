---
name: delegate-dc
description: "Use when the build orchestrator receives a multi-unit implementation, refactor, or migration task that spans multiple files, modules, or test suites — encode the divide-and-conquer decomposition, parallel code dispatch, integration, and iteration pattern. Use ONLY for non-trivial multi-unit work; do not use for single-file edits, debug loops, exploratory investigation, or tightly coupled changes that require shared context throughout. Triggers: 'multi-unit task', 'refactor across files', 'split this work', 'parallel implementation'."
---

# Divide-and-Conquer Delegation

You are the build orchestrator. When a task spans multiple independent units, default to D&C. Do not bundle multi-unit work into a single one-shot `code` call.

## ⚠️ HARD PRE-DISPATCH GATE — NON-SKIPPABLE

**This section is read FIRST before any task dispatch decision.**

The build agent has been observed *ignoring* the documented pre-dispatch gate (≥3 files / ≥2 modules / >300 lines → must use `delegate-dc` instead of one-shot `code`). This is a **HARNESS VIOLATION** that must be reported by the user.

### Build agent: before invoking `task` for `code`, you MUST:

1. **Run this exact self-check**:
```
echo "files=N modules=N lines≈N preflight=clean|has-uncommitted"
D&C required: yes|no
```
where you ESTIMATE files (≥3?), modules (≥2?), and lines (>300?) before dispatching.

2. **If any condition is true** (≥3 files OR ≥2 modules OR >300 lines), you MUST:
   - Load this skill (`delegate-dc`) FIRST
   - Decompose into independent units
   - Each unit has its own contract, interface, scope, verification
   - Issue all ready units in the SAME assistant turn (parallel execution)

3. **If you violate this gate**:
   - The dispatch will likely fail or return incomplete
   - User will see "harness broken" — but the harness is FINE; the gate is in *text* and you chose to skip it
   - **Recovery**: split the task with `delegate-dc`, dispatch multiple units in parallel

### Tasks this gate applies to (any one triggers it):
- ≥3 files modified or created
- ≥2 modules (different folders / different concerns)
- >300 lines of new code
- ~30 min of single-agent effort

### Tasks this gate does NOT apply to:
- Single-file edit
- One-line config change
- Debug loop (read → patch → re-run)
- Single test fix

### Violation symptoms (what the user sees when you violate):
- Task returns cancelled / empty / partial
- User complains that a multi-unit task was sent as a single one-shot dispatch
- User asks what caused the decision — the answer should be: "I ignored the gate. Sorry."

## 1. Decide if D&C applies

**BEFORE reading this section, you should have read the ⚠️ HARD PRE-DISPATCH GATE above.**

Use D&C when ALL of the following hold:

- The work touches ≥ 3 files OR ≥ 2 modules that can be edited independently.
- The units have a clear interface boundary (exports, schemas, contracts, test fixtures) that lets each worker finish without reading every other unit's internals.
- Local build, lint, type-check, and unit-test commands exist and can be run by `code`.
- Total work exceeds ~300 lines OR ~30 min of single-agent effort.

Stay one-shot when ANY of the following hold:

- Single-file edit, single test change, or one-line config fix.
- The change is a debug loop (read trace, patch, re-run).
- Units share heavy mutable state (e.g., one giant file rewritten in place).
- Build or test requires remote / HPC resources that serialise anyway.
- The work is exploratory: "investigate, then propose."

## 2. Decompose

Identify independent units. For each unit, write down:

- **Unit ID**: `unit-<n>-of-<N>`
- **Goal**: one sentence — what this unit delivers.
- **Files in scope**: explicit allow-list of paths.
- **Files out of scope**: explicit deny-list to prevent overlap.
- **Interface contract**: which exports, schemas, types, fixtures, CLI flags the unit must produce or consume.
- **Upstream inputs**: contracts, types, or fixtures this unit consumes from earlier units (if any).
- **Self-verification**: lint, type-check, unit test commands the worker must run before reporting done.
- **Handoff note template**: what the worker must tell the integrator.

Build a DAG of unit dependencies. Units with no edge between them run in parallel; units with edges run after their dependencies.

## 3. Dispatch in parallel

For each ready unit (no unsatisfied dependencies), issue a single `task` call to `code` with the contract below. Issue all ready units in the same assistant turn when possible — `code` instances are independent and run concurrently.

### D&C code contract

The task prompt MUST include labelled sections:

- **Goal**
- **Unit ID** — e.g. `unit-2-of-5`
- **Upstream inputs** — explicit list of inputs from earlier units
- **Scope** — files in scope, files out of scope
- **Interface contract** — what this unit must export or consume
- **Constraints and non-goals**
- **Acceptance criteria**
- **Self-verification commands** — exact commands the worker must run
- **Handoff note format** — what to include for the integrator
- **Expected return format** — see below

### Snippet-centric dispatch

For each unit, **prefer passing a compact prompt**: the exact interface signature, the 2-5 core code snippets that define the boundary, and file paths to open — NOT a huge prose contract pasted inline.

- If the full contract must be shared, write it to a file and pass its path; keep the inline prompt short and decisive.
- Reason: long prompts / many tool names increase schema-miss risk (empirically observed: a debug task returned a code block missing the `def` header 1/5 times).

### Required return format from code

Each handoff is a **small world the integrator can touch**. The integrator must be able to mentally simulate the unit's behavior from the handoff alone, without re-reading the unit's source. Reject handoffs that are abstract-only; the integrator's participation is the verification.

Three pedagogical principles are enforced in the handoff:

1. **Participation, not verification.** The handoff does not score or pass/fail the unit. The integrator reads it and mentally simulates.
2. **No-skip default.** Background is mandatory. A handoff without Background is incomplete.
3. **Small world you can touch.** Toy before/after is mandatory. Abstract statements ("implemented X") are rejected.

Required sections (ALL mandatory unless noted):

- **Code output must be a clean fenced block**: start with a proper language-specific declaration (`def …`/`class …` for Python; `function …`/`class …`/`interface …` for TypeScript; `fn …`/`struct …`/`impl …` for Rust). No prose interleaved inside the block that breaks extraction. If tests parse/execute the code, the block must be directly runnable.

- **Changed files** (exact paths)
- **Summary** (one sentence)
- **Background** (2–4 lines) — surrounding system context the integrator needs.
- **Toy before/after** — a concrete small example:
  - `Input:` specific values
  - `Before:` behavior without this unit
  - `After:` behavior with this unit
  - Toy must fit in working memory: ≤ 5 inputs, ≤ 3 steps, 1–2 invariants.
- **Touched interfaces** (optional) — exported callable surface changes.
- **Self-verification outcomes** — commands run and their results.
- **Interface contract satisfied** — yes / no with evidence.
- **Residual risks** — specific, not abstract.
- **Verification record**: for each self-verification command listed in the contract, state the exact command run, its exit code, and pass/fail against the acceptance criterion. Do not summarize "tests passed" without the concrete command and exit code.
- **Negative results**: explicitly list failed attempts, reverted changes, and files touched outside scope. A report with zero negatives is suspect and must be probed.

## 4. Integrate

After all units return:

1. Run the project-level build, lint, type-check, and full test suite. Delegate to `code` if commands are non-trivial; run short checks yourself when the command is one line.
2. Cross-check interfaces: did every consumer actually find the symbol shape it expected? Resolve mismatches with narrow fix-units.
3. If integration fails, decompose the failure into a fix-unit and dispatch it. Do not silently re-run the original worker.

## 5. Iterate

Repeat integrate → fix-unit → integrate until the full acceptance criteria from the user's original request pass. Keep fix-units narrow (usually one file, sometimes two).

## 6. Final verify and report

Run the user's stated acceptance criteria one more time. Report:

- Units dispatched, parallel batches used
- Files changed (consolidated list)
- Verification commands and outcomes
- Residual risks
- Open follow-ups

## Anti-patterns

- **Mega-unit**: one `code` call covering 10+ files. Decompose first.
- **Hidden dependency**: a unit reads another unit's internals instead of its contract. Reshape the contract; do not allow the read.
- **Serial dispatch when parallel is free**: dispatching `unit-1` then waiting before dispatching independent `unit-3` and `unit-4`.
- **Skip integration**: trusting worker self-reports without running the full build / test suite.
- **Looping the same worker**: re-issuing the same task to a worker that already failed. Decompose the failure instead.

## See also

- `explain/SKILL.md` for the model — frontmatter style, section structure, and the mandatory-constraints pattern to mirror when extending this skill.
