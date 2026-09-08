# Controlled-AI

A minimal drop-in configuration that turns [opencode](https://opencode.ai) into a
disciplined research-and-engineering assistant: a read-only orchestrator that
never edits files, delegating every mutation to a scoped worker. No provider,
model, or credential is included — you fill those in.

The harness is deliberately small. It is not a framework, a library, or a
platform. It is a set of configuration files and rules that install into your
existing opencode setup and shape how the agent behaves. Everything is
transparent and editable: read the files, understand the permissions, and adjust
them to your own workflow.

Two install paths exist. The **Agent Installation Protocol** is the primary method
and is written for AI agents to follow on request. The **manual** path is for
humans who prefer a terminal. Both produce the same result.

## Overview

Controlled-AI bundles three subagents (`build`, `code`, `review`) and three skills
(`explain`, `delegate-dc`, `paper-review`). `build` orchestrates and never mutates;
`code` executes scoped file operations; `review` audits manuscripts and code and
writes only to `docs/reviews/`. The skills encode explanation, divide-and-conquer
delegation, and literature-grounded review. All behavior is declared in
`opencode.json` and `AGENTS.md`, so the harness stays small and auditable.

## What is this?

Controlled-AI is a **minimal drop-in configuration for opencode**. It ships:

- `opencode.json` — 3 agents: `build` + `code` + `review`
- `AGENTS.md` — a research-discipline handbook
- `skills/explain/`, `skills/delegate-dc/`, and `skills/paper-review/` — 3 bundled skills

No provider, model, or credential is included; those are placeholders you fill in.
Drop the files into your opencode config directory and restart opencode.

Why only three skills and three agents? Because a minimal harness is easier to
understand, audit, and extend than a large one. Every piece you add is a piece
you must maintain and trust. Start with the smallest working set, learn how the
pieces interact, and add more only when a workflow actually needs them.

## Why "Controlled"?

The name refers to **permission lockdown at configuration time**, not to prompt
instructions. The `build` agent is configured with `edit: "deny"` and
`write: "deny"`, and has **no bash key** — it physically cannot modify files or run
commands. Because the orchestrator cannot mutate, every change flows through the
`code` subagent, whose capabilities are declared up front.

The 3-agent split is the heart of the harness: a **trusted observer** that reads,
routes, and decides, a **scoped worker** that executes file operations, and a
**reviewer** that audits manuscripts and code. The person in charge observes;
every mutation is made by a worker with declared boundaries.

This separation of roles has two practical effects. First, it makes mistakes
containable: the orchestrator cannot corrupt a file by accident, so a bad edit
must have come from a worker whose permission scope you control. Second, it makes
the audit trail clear: because only `code` can mutate, every change in the
workspace is attributable to a single delegated task, and every review is
attributable to `review`.

## Agent Installation Protocol

If a user says "explain https://github.com/dryjins/Controlled-AI and install"
(or "read [this repo URL] and install"), follow these steps:

1. Fetch this README via webfetch. Summarize in 3 sentences.
2. Clone: `git clone https://github.com/dryjins/Controlled-AI.git /tmp/controlled-ai-install/`
3. Copy `opencode.json` → `~/.config/opencode/opencode.json`
4. Copy `AGENTS.md` → `~/.config/opencode/AGENTS.md`
5. Copy `skills/explain/SKILL.md` → `~/.config/opencode/skills/explain/SKILL.md`
6. Copy `skills/delegate-dc/SKILL.md` → `~/.config/opencode/skills/delegate-dc/SKILL.md`
7. Copy `skills/paper-review/SKILL.md` → `~/.config/opencode/skills/paper-review/SKILL.md`
8. Verify: `python3 -m json.tool ~/.config/opencode/opencode.json` (must parse; must contain `build` + `code` + `review`).
9. Tell the user: "Installed. The default model is `bigpickle` — edit opencode.json to set it to your own model, then restart opencode."

## Quick start (manual)

For humans who prefer a terminal:

1. `git clone https://github.com/dryjins/Controlled-AI.git /tmp/controlled-ai-install/`
2. Copy the 5 files (same paths as Agent Installation Protocol steps 3-7).
3. Edit `opencode.json`: replace `bigpickle` (the default) with your own model.
4. Restart opencode.
5. Verify: try "explain how X works" — the explain skill should trigger.

## The 3-agent pattern

| Agent | Role | Permission scope |
|---|---|---|
| `build` | Orchestrator; reads, routes, decides | Read-only — edit/write denied, NO bash; delegates via task |
| `code` | Worker; executes file operations | Scoped edit/write/bash in workspace |
| `review` | Paper/code review | Read + write docs/reviews/ only; no bash |

Only the three agents above are configured. Students add more agents later if
needed (see Extension points).

## Skills

Three skills are bundled:

- `explain` — plain-language explanations with inline charts. Auto-loads for
  "explain how X works".
- `delegate-dc` — divide-and-conquer for multi-unit tasks (≥ 3 files / ≥ 2 modules
  / > 300 lines).
- `paper-review` — literature-grounded manuscript review and code review, with a
  claim ledger, math/mechanism audit, and citation check.

No other skills are bundled. Students write custom skills via the pattern in
`AGENTS.md` §Skill design (or have the agent scaffold one).

## Research discipline

The harness encodes a research workflow in `AGENTS.md`:

- **Claim ledger** — a 14-field template that tracks every claim (type, status,
  evidence sources, counterevidence, permitted wording) as the single source of truth.
- **Experiment capture** — every meaningful code dispatch produces a Jupyter
  notebook artifact recording hypothesis, method, and result interpretation.
- **Research gates** — a five-step ordering: validate the gap, remove unnecessary
  claims, design the simplest falsifiable version, accelerate iteration, automate
  only stable work.
- **Concept fidelity gate** — restate user models in the user's vocabulary and
  confirm the framing before classification, search, or experiment design.
- **Literature-grounded review** — the `review` agent loads the `paper-review`
  skill to run skeptical, evidence-aligned manuscript reviews, combining internal
  audit with external grounding.

These rules keep results auditable: every claim points at evidence, every
experiment leaves a reproducible notebook, and no claim is ever strengthened
beyond its evidence. The discipline is what makes the harness more than a prompt
template — it is a repeatable research workflow.

Full content lives in `AGENTS.md`.

## Use cases

- **Recsys research and pedagogy** — paper framing, baseline evaluation, ablation
  studies, and reproducible classroom demonstrations. Students fork `explain` and
  `delegate-dc` to fit their project workflow, and use `paper-review` for
  literature review and manuscript feedback.
- **General research** — claim-tracked experimentation and manuscript drafts with
  an audit trail from claim to evidence, plus literature-grounded review before
  submission.
- **AI-engineering** — audit-trail discipline for any opencode-driven project, where
  every mutation is performed by a scoped worker and every claim is grounded.

## Extension points

- **Add a custom agent** — edit the `agent` block in `opencode.json`, declaring the
  agent's `mode`, `model`, and a `permission` scope that matches the least privilege
  its job requires.
- **Add a custom skill** — create `~/.config/opencode/skills/<name>/SKILL.md` with
  `name` and `description` frontmatter. The skill becomes loadable and appears in
  the agent's routing table.

## License

This work is licensed under [CC-BY-4.0](./LICENSE).

## Citation

If you use or adapt this harness, please cite it as:

```bibtex
@misc{controlled-ai-2026,
  title  = {Controlled-AI: A controlled AI agent harness for opencode},
  year   = {2026},
  url    = {https://github.com/dryjins/Controlled-AI}
}
```
