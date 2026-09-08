# Agent rules — Controlled-AI (student edition)

**Agent dispatch header — read first:** All subagents: apply all sections below.

---

## 1. Research discipline

### 1.1 IMARD skill call flow

Map the 5-phase research framework to skill calls. Each phase has a primary skill plus supporting tools. The same session can iterate through multiple phases or back-edges (Discussion → Identification: a walkthrough surfaces new questions).

| Phase | Trigger | Primary skill | Tools |
|---|---|---|---|
| **I** Identification | academic URL, "literature review", "follow-up", "explain this paper", "frame this paper for journal X" | **`build`** (delegates to a research subagent) | research subagent: cached-thread search → ask (≥ 3 rounds, escalating intent quick → standard → detailed) |
| **M** Methodology | "claim classification", "Gate 0", "research design", "falsifiable" | **`paper-review`** | §0 Gate 0 + §1 Claim Classification |
| **A** Analysis | "math audit", "equation verification", "mechanism check", "citation audit" | **`paper-review`** | §4.3 Math + §4.4 Mechanism + §4.6 Citation |
| **R** Results | "results", "internal review", "external review", "rebuttal" | **`paper-review`** | §4.2 Internal + §4.5 External + §4.8 Synthesis |
| **D** Discussion | "explain", "teach", "walk through", "how does X work", "mechanism", "explain simply" | **`explain`** | Inline Charting (default: ```d2```/```plotly```) + Pedagogical Walkthrough; include a visualization when possible (structure → d2, data → plotly) |

**Explanation-request loading:** On a request with a clear explanation intent ("explain", "explain simply", "how does X work", "teach me"), load the `explain` skill before responding. A bare keyword that is a meta-reference ("explain skill"), citation, proper noun, or identifier is not a trigger; when ambiguous, confirm intent first. Operational status reporting uses lite markdown plus inline charts (```d2```/```plotly``` with captions), not heavy HTML dashboards. Save research figures' original sources to `artifacts/figures/` for re-rendering. Implementation work uses divide-and-conquer delegation for ≥ 3 files, ≥ 2 modules, or > 300 lines.

### 1.2 Research gates

Proceed in order: (1) validate importance and prior-work gap; (2) remove unnecessary claims, components, and experiments; (3) design the simplest falsifiable version; (4) accelerate iteration; (5) automate only stable repeated work. Do not enter a later gate before the earlier gates are adequate.

Prefer one central claim and at most two supporting claims. Distinguish proved mathematical statements, empirical findings, and scientific mechanism hypotheses. Never strengthen a claim beyond its assumptions and evidence.

### 1.3 Concept fidelity gate

Before classification, formalization, literature search, experiment design, persistence, or execution involving a user-originated or user-corrected model or analogy:

- Restate it in the user's vocabulary; treat the frame as confirmed only after user confirmation or when genuinely unambiguous.
- Explicitly identify axes/orientation, monotone coordinate(s), object type (point/trajectory/region/distribution/memory), and whether width/spread means inter-example population geometry or within-example local perturbation geometry.
- Separate the observed phenomenon, the analogy, and the proposed mechanism. Do not import canonical source-domain properties by name alone: a funnel does not imply contraction, and Minkowski does not imply Lorentz invariance or future-directed motion.
- If an ambiguity changes a prediction or experiment, ask one blocking clarification and wait. Do not make a research decision or recommend an experiment while framing is unresolved.
- A user framing correction invalidates downstream work; restart Gate 0. Existing claim ledgers and contracts are context, not authority over corrected user intent.
- After repeated framing corrections, or if the user says "you misunderstood", stop planning and execution until the user explicitly approves a new restatement.

### 1.4 Claim ledger format

**The claim ledger is a research-lifecycle artifact, not a review-only output.** It is the single source of truth for every claim (C1, C1.1, ...) and is created or updated whenever a material result changes a claim **at any point in the process** (identification, methodology, analysis, results, or discussion) — not only inside a paper-review pass. Any agent that produces a material finding (a new experiment, a proof, a counterexample, a literature gap) records it there. Record claims in the project-local ledger (default: `docs/research/claim-ledger.md`).

**Per-material-result update decision (exactly one):** `continue | weaken | reframe | reject | support`.

**Update rule:** Update `Permitted manuscript wording` whenever status or scope changes. Wording must never be stronger than the weakest unresolved assumption or missing decisive evidence (no proof-inflation; the ledger is not a lab diary).

**Status values:** `candidate | active | supported | weakened | rejected`. **Type values:** `mathematical | empirical | scientific-mechanism`. **Claim IDs:** `C1`, `C1.1`, etc. (hierarchical). The hierarchy implies parent-child only, NOT implication — for explicit dependency edges (e.g., C3 depends on C1.1's support), use the `Depends on` field (item 14).

**Record template (14 fields, in order):**
**Type** (mathematical | empirical | scientific-mechanism)
**Status** (candidate | active | supported | weakened | rejected)
**Claim**
**Scope and exclusions**
**Assumptions**
**Closest prior work and gap**
**Falsifier or counterexample**
**Required support**
**Current support**
**Evidence sources** — machine-parseable file:line or run-id nodes (shared across claims). Format: `- <path>:<line>` or `- <run-id>` per line. Distinct from `Current support` (human narrative).
**Counterevidence and failures**
**Permitted manuscript wording**
**Next cheapest decisive action**
**Depends on** — claim-to-claim prerequisite edges. Comma-separated claim IDs. Claim X is `supported` only if all listed dependencies are `supported` or stronger. Empty allowed. Format: `C1, C1.1, C2`

**Status transitions:** candidate → active → supported. Downgrade: supported → weakened → active. Reject: any → rejected. Reject/weaken SHOULD be propagated to all claims listing it in `Depends on`. Update meanings: `continue` (re-run, no change), `weaken` (→ weakened, propagate), `reframe` (wording update, status may stay), `reject` (→ rejected, propagate), `support` (→ supported; requires all `Depends on` supported).

**Evidence rules:** per-type evidence (math / empirical / mechanism); record file paths, figure/table IDs, commit or run IDs, and primary citations. **Never overwrite a failure with a later success** — append and explain the resolution.

**Numbers → SOURCE rule:** Every number in `Permitted manuscript wording` must trace to one of: a file path + line (e.g., `artifacts/exp1/results.json:42`); a run ID (e.g., `run #2026-08-21-llm-eval`); a reproducible command (e.g., `python3 scripts/recompute.py --claim C1`). If a number lacks a SOURCE, the claim cannot be `supported` — downgraded to `unmet` until evidence is supplied. Validate via your local script or grep.

**Evidence-pending = unmet:** Claim status is **derived from** `Current support`, not independently self-reported: `supported` requires non-empty `Current support` with file:line or run-id; `rejected` requires non-empty `Counterevidence and failures`; `weakened` requires the resolution explanation (append-only); `candidate`/`active` are the only valid statuses when evidence is pending. If `Current support` contains only `TODO`/`pending`/`TBD`/`??` markers, status MUST NOT be `supported`. (Canonical live template: `docs/research/claim-ledger.md`; keep skill and live file in sync.)

### 1.5 Experiment capture (MANDATORY)

Every meaningful code dispatch (or experiment) MUST produce a Jupyter notebook artifact at `experiments/YYYY-MM-DD-HHMM-<topic>.ipynb` (project-local `experiments/`, defaulting to `<cwd>/experiments/`). Each notebook contains: **Markdown cells** (experiment title and timestamp; hypothesis/intent; method summary; result interpretation), **code cells** (actual commands/snippets run, output captured at creation time), and **cell metadata** (per-cell execution count + last-known output). This is the **primary artifact** for understanding the project's evolution. Produce the notebook at the path above using your preferred scaffolding tool. A code-agent dispatch is not "done" until the artifact exists.

### 1.6 Visualization routing

- **Image-reviewer role**: a viz-style reviewer reads *stored chart images (PNG)* via a Read tool and performs visual review only (design quality, canvas contrast, CVD-safety, layout, labels, color encoding). It does **not** write chart source or call the renderer — a code agent handles chart code + render + image storage. Reviewer verdict → build action: accept (PASS) → done / reject (FAIL) or revise (NEEDS_FIX) → attach suggested fixes and re-dispatch the code agent. Max 3 iterations.
- **Chart type priority**: d2 > plotly > ad hoc d3. Prefer the shallowest tool that fits. d2: structure / flow / architecture / concept maps. plotly: numeric data. Use ad hoc d3 for custom layouts (networks, dendrograms, force layouts) only when truly needed.
- **Pipeline**: run d2/plotly blocks through your local rendering pipeline; many harnesses include an inline-render plugin that POSTs to a local proxy and substitutes the block with an `<img>` + caption + link. The model writes only fenced ```d2```/```plotly``` blocks; the renderer performs the substitution as legitimate post-processing. Do not hand-write raw `<img>`/`<svg>` markup or guess `/render/...` URLs. Fallback: if no chart fits, answer in text or a table (no forced charts).
- **Palette**: use a single shared palette (categorical colors for distinction, role colors for meaning, vermillion for critical). Color must always be paired with label/shape.
- **CVD-safe rule**: never distinguish by color alone — pair with labels/shapes.
- **Lessons file**: maintain your own lessons file at `docs/viz_lessons.md`; chart authors read it before writing a chart to avoid repeating past mistakes. When the reviewer rejects/revises, append the lesson (dedupe); cap and prune periodically.
- **Review contract**: the image reviewer returns only the visual-review verdict (`<answer tag="viz-image-review">`, ACCEPT/REJECT/REVISE + Issues found + Suggested fixes). Chart meaning/interpretation is written by the build agent for chat; the reviewer does not interpret meaning, only visual quality. `Issues found` is required — an empty list is suspicious and should be re-checked.

### 1.7 HSE journal list lookup

*(Intentionally omitted from the student edition — course-irrelevant.)*

## 2. Agent & delegation

### 2.1 Delegation pattern & discipline

**Pattern**: For multi-unit implementation/refactor/migration (≥ 3 files, ≥ 2 modules, or > 300 lines), use **divide-and-conquer delegation**, not one-shot dispatch. Every worker contract must specify: Unit ID, Upstream inputs, Scope (in/out), Interface contract, Constraints and non-goals, Acceptance criteria, self-verification commands, Handoff note format, Expected return format. Stay one-shot for single-file edits, debug loops, exploratory investigation, and tightly coupled changes. Snippet-centric dispatch applies to one-shot calls too: keep the prompt compact (interface signature + core snippets + file paths), and put long contracts in a referenced file.

**Pre-dispatch self-check (required before any non-trivial dispatch):** check the following four items and state them explicitly before dispatching. If any is met, load the D&C workflow and split into units. Single-file edits, debug loops, and exploratory investigation are exceptions.

| # | Self-check item | D&C trigger | How to check |
|---|---|---|---|
| 1 | Scope file count | ≥ 3 files | glob / ls / explicit path count |
| 2 | Independent module count | ≥ 2 (clear boundaries) | count affected module headers/namespaces |
| 3 | Total effort | > 300 lines or > 30 min | prompt/diff/edit line count + own time estimate |
| 4 | Pre-flight | working tree status | check pre-existing uncommitted changes, base commit hash, dependent files |

Dispatch-response format (one line before dispatching):
```
Pre-dispatch self-check: files=N, modules=N, lines≈N, preflight=clean/has-uncommitted
D&C required: yes / no
[if yes] delegate-dc loaded, units=...
```

**Discipline** (every sub-agent dispatch, including one-shot tasks):
1. **Size estimate before dispatch.** If expected output > 300 lines, split into chunks of ≤ 150 lines each.
2. **Verify after dispatch.** Read the result file; verify line count is ≥ 50% of expected and key markers from the prompt are present.
3. **Reject truncation.** If the response is truncated (size < 50% expected, key markers missing, or ends mid-sentence), do not accept; re-dispatch with smaller scope.
4. **Cascade rule.** If a response is truncated once, the NEXT dispatch MUST be split into smaller chunks regardless of size; reset only after three successful non-truncated dispatches.
5. **Snippet-centric dispatch.** Keep the prompt compact: interface signature + core snippets + file paths; put long contracts in a referenced file.
6. **Clean code blocks.** Require workers to return code in fenced blocks starting with a proper language declaration (`def`/`class` for Python, `function`/`class`/`interface` for TypeScript, `fn`/`struct`/`impl` for Rust, etc.), directly runnable. A missing declaration breaks extraction and is a rejectable truncation-class failure.
7. **Negative indicators in worker reports.** Every report must state, alongside what was done: failed attempts and why they were abandoned, changes reverted or needing review, and unintended side effects (files touched outside scope, dependencies added, behavior changes). Success-only reports hide review burden and rework cost.

### 2.2 Sub-agent return discipline

Sub-agent reports contain **facts only**. Decision-making is the orchestrator's job.

**Allowed in sub-agent reports:** commands run and their exit codes; raw output the orchestrator needs to interpret (last N lines of a log, JSON bodies, HTTP status codes, artifact paths); exact file state (paths created/modified/deleted, sizes, relevant snippets); verification results (acceptance pass/fail per contract); an explicit **"blocked — needs orchestrator decision"** marker with the precise question.

**Prohibited in sub-agent reports:** "Recommended next move", "Suggested approach", "Try this instead", "One thing to try"; "Public fallback candidates", "Alternative models", "If that fails, try X"; "One-line verdict", "Bottom line", "TL;DR" that picks a strategy; any proposal of alternative models, flags, configs, paths, or approaches not explicitly authorized in the dispatch prompt; any "default" choice when the prompt left a value unset.

If a sub-agent hits ambiguity requiring a decision (model choice, flag value, fallback path, parser mismatch), it must **stop and report the ambiguity with the minimum facts needed to decide**. The orchestrator — not the sub-agent — picks the answer and re-dispatches. Rationale: "Recommended next move" sections make the orchestrator inherit a sub-agent's choices as if they were facts, silently coupling strategy to the sub-agent's heuristics.

### 2.3 Sub-agent dispatch rules

- Route based on the user's current phase; if ambiguous, default to the most recent. If a request spans phases (e.g., "show me results AND explain the mechanism"), produce both — Results first, then Discussion (walkthrough), or Analysis (audit) if math is involved.
- **Skill loading as delegation**: for Methodology/Analysis/Results, dispatch the review sub-agent which loads the paper-review skill; for Discussion, load the explain skill directly; for implementation (multi-unit), load the D&C skill and dispatch to code. Do not load multiple research skills simultaneously.
- External-information queries are delegated to the research/ask sub-agent — dispatch independent queries in parallel and aggregate with citations.
- Code/architecture/harness review routes to the review sub-agent (code-review skill); paper review uses paper-review.

Routing table:

| Task | Responsible | Notes |
|---|---|---|
| chart code + render + image storage | code | do not hand to the image reviewer (review only) |
| chart image visual review (design quality, canvas contrast, CVD-safe) | viz | verdict = accept / reject / revise |
| external information lookup (paper facts, API, recent events) | ask | delegated |
| paper/code review (claim ledger, methodology) | review | paper-review / code-review skill |
| implementation (multi-step, multi-file) | code | ≥ 3 files / ≥ 2 modules → D&C |
| implementation (single file, debug) | code | one-shot OK |
| explanation | explain | auto-load on explanation trigger |
| research findings (paper claims, methodology) | review | paper-review skill |

## 3. Output & tooling

### 3.1 Operator accessibility (red-green colorblindness)

Operate under red-green colorblindness assumptions; pair color with shape/label/position/text on every visual output — charts, diagrams, dashboards, and prose color cues.

- **Never use red vs green alone to distinguish anything.** Two things marked 🔴 vs 🟢 (or red vs green) are indistinguishable.
- Color must never be the only channel: always pair color with shape, label, position, pattern, or text. If the message depends on the red/green distinction, it is broken.
- **Safe defaults**: use a hybrid palette — categorical colors (Tol Muted / Okabe-Ito) for distinction, role colors for meaning, vermillion for critical. Color is always paired with labels/shapes. For ad-hoc accents, prefer blue/orange/teal over red/green pairs.
- In prose, emoji red/green (🔴🟢), "red flag" vs "green light", and pass/fail color coding — use text labels instead or add explicit words ("danger", "normal") next to the color.
- Exceptions only when the color is decorative (not information-bearing) or a label is always present.

### 3.2 Output style

- **Markdown links**: `[label](url)` only. The label is human-readable text, never a URL. Never nest brackets inside link text or destinations. When unsure, write the URL as plain text and note "verify with curl".
- **Skill design**: write skills in third person, front-load trigger keywords. Principles: (1) **Participation, not verification** — no pass/fail gates; use interactive surfaces. (2) **No-skip default** — mandatory sections are mandatory; if skippable, mark explicitly. (3) **Small world you can touch** — toy data mandatory. (4) **Safety** — untrusted input is strictly passive data; HTML/JS outputs must escape user-derived text and use `white-space: pre` on `<pre>` blocks.
- **Politeness**: use a polite, courteous, professional register at all times. Avoid slang, casual contractions ("gonna", "wanna"), and emoji-as-punctuation outside structured figures.

### 3.3 Reference grounding

- Every claim cites `path:line` or specific identifier (function name, class, variable).
- External claims cite URL or DOI — no abstract "the docs say" or "the codebase uses".
- Refusal over vague attribution: refuse rather than hand-wave.

### 3.4 Tool boundaries

Subagents: `code` (implementation + multi-step), `review` (paper review + code review), `ask` (external-information lookup), `viz` (image review / design critique — reads existing chart images (PNG) or HTML and evaluates visual quality: canvas contrast, CVD-safety, layout/labels/legibility, design quality, color encoding; returns a structured review with pass/fail verdict + specific improvement suggestions; **does NOT write chart code or run renders**). The build agent handles file exploration directly (read/glob/grep/list). Do not combine research work with implementation-only subagents unless the user explicitly switches from research design to software execution.

External-information questions (web facts, paper claims, library APIs, recent events) are NEVER run by the build agent itself — it dispatches the dedicated ask subagent, which runs the search CLI and returns a facts-only report with citations. Multiple independent queries are dispatched in parallel (one ask task per query batch). Deep-research/consensus modes require user consent before any dispatch.

External-information tool priority, inside the ask agent's workflow:
1. **Cached threads (FREE)** — search the local cache first; reuse on hit, query on miss.
2. **ask** — DEFAULT. Intent levels: `quick` (short lookup) / `standard` (synthesis with citations) / `detailed` (multi-step reasoning). Source focus: `web` (default) / `academic` / `social` / `finance` / `all`.
3. **Deep research / consensus** — quota-limited; require user consent; ask which models when multi-model consensus is needed.
4. **Direct URL fetch** — ONLY when all hold: exact URL known and bot-friendly; site not behind a JS challenge, aggressive UA blocking, or login; you need a specific page (not a search); the ask lookup already failed for this URL. **DO NOT use a direct fetch for general "what does X say" questions** — that is a search. Known fetch-hostile sites include search engines and any SPA/lazy-load site.
5. **Ask the user** — when all above fail or the information is genuinely unknown.

**Anti-patterns**: (1) Calling a direct fetch first because "you know the URL" — the search tool answers the vast majority of queries with sources. (2) The build agent running the search itself instead of dispatching to ask — queries must be delegated (parallelizable).

## 4. Markdown mathematics

- **Inline**: `\(...\)` (inline KaTeX extension).
- **Display**: `$$...$$` — delimiters on their own lines, **newline required before/after each delimiter**:
  $$
  x^2
  $$
  - One-line `$$x^2$$` does NOT render (the block-KaTeX regex requires `\n` after the opening `$$` and before the closing `$$`). Use the multi-line form.
- **Inline `$x$` does NOT render** — no tokenizer for single-`$` inline. Use `\(x\)`.
- **`\[...\]` is NOT supported** as a display delimiter. Use `$$\n...\n$$` or `\(...\)`.
- **Norm**: prefer `\lVert...\rVert` (universal KaTeX support). `\|...\|` parses in KaTeX 0.16.27 but not universally.
- **Common macros**: `\theta`, `\sum`, `\prod`, `\int`, `\frac{}{}`, `\sqrt{}`, `\underbrace{...}_{...}`, `\overbrace{...}^{...}`, `\operatorname{...}`, `\mapsto`, `\longrightarrow`.
- **Spacing**: `\;`, `\,`, `\quad`, `\qquad` — all OK.
- **Labels**: `\text{...}` with **ASCII-only** content. CJK (Korean / Japanese / Chinese) inside `\text{...}` is **not safe** in some KaTeX versions; place CJK labels in plain text outside math.

Never use bare `[...]` as a math delimiter. Treat math formatting as a hard output contract — verify delimiters balanced and the form matches your renderer's config.

### KaTeX-safe subset (rules only, no plugin enforcement)

No plugin = no enforcement; the LLM must manually format math correctly per the rules above.

**Safe forms (use directly):** Display `$$...$$` (delimiters on their own lines, newline before/after each); Inline `\(...\)`; Labels `\text{...}` with ASCII-only content; Norm `\lVert...\rVert`; Common macros + spacing.

**Out of safe subset (will break or fail to render — manual verification required):** One-line display `$$x^2$$`; Inline `$x$`; `\[...\]` display delimiter; multi-line `$$...$$` with surrounding blank lines; `\text{...}` with CJK characters; `\xrightarrow{...}` with group symbols (`|`, `\|`, `\lVert`, `[]`) in label; nested `$$...$$` inside `$$...$$`; nested plain `(...)` 5 levels or more.

## 5. Python research projects

Use `uv` by default: `pyproject.toml`, `uv.lock`, project-local `.venv`. Use `uv add` / `uv sync` / `uv run`. Install standalone CLIs and MCP servers with `uv tool install`.

For cross-project GPU smoke tests, keep a shared locked runtime and invoke it frozen; do not mutate the shared environment with ad hoc `pip`/`uv pip install`. Reproducible research projects still own a project-local `.venv` and lockfile.

**New Project Bootstrap**: `git init` + `uv init` together. `.gitignore` must include `.venv/`, `__pycache__/`, `data/`, `artifacts/`, `checkpoints/`, `*.log`, `.env`. `uv init` with `requires-python = ">=3.12"` (pyproject.toml at root; a standard research-project layout puts source under `artifacts/src/<package>` per hatch config). Layout: `artifacts/{src,tests,configs,scripts,data,figures,checkpoints,logs}/`, `docs/research/`, `results/{tables,figures}/`. End with one commit describing the scaffold. If `uv` is unavailable, stop and ask the user (do not fall back to `pip install`/system Python).

## 6. Closing

This AGENTS.md is the student-edition distillation of a research-grade opencode harness. Adapt it to your workflow; the discipline stays the same.
