# Controlled-AI

A controlled AI agent harness for [opencode](https://opencode.ai). This repository
packages a sanitized, reusable configuration that turns opencode into a disciplined
research-and-engineering assistant: one primary orchestrator agent that never edits
files, delegating every mutation to scoped subagents.

## What is this?

Controlled-AI is a drop-in configuration for opencode. It ships three files: a
sanitized [`opencode.json`](opencode.json) (agent definitions and permissions), a
research-discipline rules file [`AGENTS.md`](AGENTS.md), and a
[`.gitignore`](.gitignore). To use it, drop these files into your opencode config
directory (or clone them there), then **restart opencode** so it picks up the new
agent and permission definitions. No model provider, model name, or personal
credential is included — those are stripped for portability and are filled in by you.

## Why "Controlled"?

The name refers to **permission lockdown at configuration time**, not to prompt
instructions. The build agent — the primary orchestrator — is configured with
`edit: "deny"` and `write: "deny"`, so it physically cannot modify files. Its
permission block in `opencode.json` grants `bash: "allow"`, but no other rule
permits `bash` mutations; the agent must explicitly authorize every action through
its scoped `task` permission. Because the orchestrator cannot edit or write, all
mutations flow through the `code`, `review`, `ask`, and `viz` subagents, each of
which has its own narrowly scoped permissions. The result is a workflow where the
person in charge observes and decides, and every change is made by a worker whose
capabilities are declared up front in the config.

```json
"build": {
  "permission": {
    "edit": "deny",
    "write": "deny",
    "bash": "allow",
    "task": { "code": "allow", "review": "allow", "ask": "allow", "viz": "allow" }
  }
}
```

## Quick start

1. **Clone the harness into your opencode config directory** (or copy the files in):

   ```bash
   git clone git@github.com:dryjins/Controlled-AI.git ~/.config/opencode/
   ```

2. **Edit `opencode.json`**: replace `student/<your-default-model>` with your default
   model, and fill in the `provider` block (and optionally `mcp`) with your own
   credentials. Provider and model names are intentionally left as placeholders.

3. **Quit and restart opencode** so the new agent and permission definitions load.

4. **Verify**: run a small explanation request (for example, "explain how X works").
   The `explain` skill should auto-load, confirming the harness is active.

## The 5-agent pattern

| Agent | Role | Permission scope |
|---|---|---|
| `build` | Primary orchestrator; reads, routes, decides | Read-only — `edit`/`write` denied; delegates via `task` |
| `code` | Implementation and execution worker | Full `edit`/`write`/`bash` in the workspace |
| `review` | Paper/manuscript review and code/architecture review | Write limited to review/figure output dirs |
| `ask` | External-information lookup (web facts, paper claims, APIs) | No `edit`/`write`, `bash` denied |
| `viz` | Chart authoring (structure/flow and data visualizations) | Full `edit`/`write`/`bash` for chart output |

The `plan` agent is **disabled**; planning and orchestration live in the `build`
agent instead. This split-of-labor is the heart of the harness: a trusted observer
that cannot mutate, delegating to workers that can, each with declared boundaries.

## Skill library

The harness's research discipline is documented in full in
[`AGENTS.md`](AGENTS.md). Beyond the base agents, the workflow relies on a library of
skills that you install separately if you need them: `explain` (plain-language
explanations with inline charts), `paper-review` (literature-grounded manuscript
review), `code-review` (evidence-first code and architecture review),
`delegate-dc` (divide-and-conquer multi-unit implementation), `document-work`
(LaTeX and Word document authoring), `perplexity-web-mcp` (cached search and AI
queries), and `visualize` (chart review rules). See [`AGENTS.md`](AGENTS.md) for how
these skills map to the research phases.

## Visualization pipeline

The inline-render plugin referenced in `opencode.json` substitutes fenced
` ```d2 ` and ` ```plotly ` blocks with an inline `<img>` plus a caption and an
open-diagram link, rendered through a local CSP-aware proxy. Use d2 for structure,
flow, and concept maps; use plotly for numeric data. Charts are drawn with a
colorblind-safe palette in which color is always paired with a label or shape — never
used as the only distinguishing channel. The `visualize` skill provides the chart
review checklist that the chart authors apply before a chart is accepted.

## Research discipline

The harness encodes a research workflow in [`AGENTS.md`](AGENTS.md), including:

- **Claim ledger** — a 14-field template that tracks every claim (type, status,
  evidence sources, counterevidence, permitted manuscript wording) as the single
  source of truth for a research result.
- **Experiment capture** — every meaningful code dispatch produces a Jupyter
  notebook artifact recording hypothesis, method, and result interpretation.
- **Research gates** — a five-step ordering (validate the gap, remove unnecessary
  claims, design the simplest falsifiable version, accelerate iteration, automate
  only stable work).
- **Concept fidelity gate** — restate user models in the user's vocabulary and
  confirm the framing before classification, search, or experiment design.

## Use cases

- **Recsys research and pedagogy** — paper framing, baseline evaluation, ablation
  studies, and reproducible classroom demonstrations.
- **General research** — paper reviews, claim-tracked experimentation, and
  manuscript drafts with an audit trail from claim to evidence.
- **AI-engineering** — audit-trail discipline for any opencode-driven project, where
  every mutation is performed by a scoped worker and every claim is grounded.

## Extension points

- **Add a custom skill**: create `.opencode/skills/<name>/SKILL.md` with `name` and
  `description` frontmatter. The skill becomes loadable and appears in the agent's
  routing table.
- **Add a custom agent**: edit the `agent` block in `opencode.json`, declaring the
  agent's `mode`, `model`, and a `permission` scope that matches the least privilege
  its job requires.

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
