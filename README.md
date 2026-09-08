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

1. **Run the installer** (one line, macOS / Linux):

   ```bash
   curl -fsSL https://raw.githubusercontent.com/dryjins/Controlled-AI/main/install.py | python3 -
   ```
   The installer downloads the harness, runs an interactive setup wizard (provider / model / API key), and verifies the resulting config. On Windows or for non-interactive installs, see [Install](#install) below.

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

## Install

The `install.py` script manages the full lifecycle of Controlled-AI in your opencode configuration.

**One-line install** (macOS / Linux):

```bash
curl -fsSL https://raw.githubusercontent.com/dryjins/Controlled-AI/main/install.py | python3 -
```

The installer will:

1. Detect your opencode config directory (`~/.config/opencode/` on macOS/Linux, `%APPDATA%/opencode/` on Windows).
2. Back up any existing Controlled-AI files to `*.bak.YYYYMMDD-HHMMSS`.
3. Download the Controlled-AI tarball from GitHub and extract the curated files.
4. Run a setup wizard: provider (`anthropic` / `openai` / `inferx` / `custom`), model name, and API key (hidden input).
5. Substitute the `student/<your-default-model>` placeholder in `opencode.json` with your chosen model and write your provider credentials.
6. Verify the resulting `opencode.json` parses (using `jq` if available, otherwise `python3 -m json.tool`).

**Modes**:

| Mode | Purpose |
|---|---|
| (default) | First-time interactive install |
| `python3 install.py --update` | Update existing installation to latest release |
| `python3 install.py --verify` | Health check — files exist, JSON valid, model set, no placeholder remaining |
| `python3 install.py --uninstall` | Remove Controlled-AI from opencode config (with backup-restore option) |
| `python3 install.py --yes` | Skip all confirmation prompts (use with env-var overrides for non-interactive installs) |
**Non-interactive install** (env-var overrides):

```bash
CONTROLLED_AI_PROVIDER=anthropic \
CONTROLLED_AI_MODEL=claude-sonnet-4-6 \
CONTROLLED_AI_API_KEY=<your-key> \
CONTROLLED_AI_YES=1 \
curl -fsSL https://raw.githubusercontent.com/dryjins/Controlled-AI/main/install.py | python3 -
```
**Windows**: git clone or download `install.py` from the GitHub release page, then run `python install.py` from a PowerShell / cmd window.

## Skills — Default vs custom

The harness ships with three skill tiers, matched to how much customization each skill needs:

### Default skills (bundled — work out of the box)

- **`explain`** — plain-language explanations with inline charts (d2/plotly). Loaded automatically for "explain how X works" requests. See [`skills/explain/SKILL.md`](skills/explain/SKILL.md).
- **`paper-review`** — literature-grounded manuscript review. Install separately from the opencode skills registry or the [opencode-skills](https://github.com/opencode/opencode-skills) repository.
- **`code-review`** — evidence-first code and architecture review. Install separately.
- **`document-work`** — LaTeX and Word document authoring. Install separately.
- **`perplexity-web-mcp`** — cached search and AI queries via Perplexity. Install separately (requires API key).
### Custom skills (bundled as stubs — students extend)

- **`delegate-dc`** — divide-and-conquer multi-unit implementation. Bundled as a stub with TODO markers — students extend it for their own workflow. See [`skills/delegate-dc/SKILL.md`](skills/delegate-dc/SKILL.md).
- **`visualize`** — chart image review (canvas contrast, CVD-safe palette, layout). Bundled as a stub with TODO markers — students extend it. See [`skills/visualize/SKILL.md`](skills/visualize/SKILL.md).
### Starter template

- **`SKILL-TEMPLATE.md`** — a generic starter scaffold that students fork when authoring new skills. See [`skills/SKILL-TEMPLATE.md`](skills/SKILL-TEMPLATE.md).
### How to add a new skill

1. Copy [`skills/SKILL-TEMPLATE.md`](skills/SKILL-TEMPLATE.md) to `~/.config/opencode/skills/<your-skill-name>/SKILL.md`.
2. Fill in the frontmatter (`name` and `description` with trigger keywords).
3. Replace the TODO placeholders with your skill's workflow, constraints, and self-check.
4. Restart opencode.
The full research-discipline handbook remains in [`AGENTS.md`](AGENTS.md).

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
  studies, and reproducible classroom demonstrations. Students fork the bundled
  `explain`, `delegate-dc`, and `visualize` skills to fit their project workflow,
  then write a `SKILL-TEMPLATE.md`-based skill for any custom workflow they
  repeat across recsys assignments.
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
- **Add a custom skill to a fresh install**: re-run the installer with `python3 install.py --update` after dropping your skill into `skills/<your-name>/SKILL.md` in your local clone — the installer will copy it on the next run.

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
