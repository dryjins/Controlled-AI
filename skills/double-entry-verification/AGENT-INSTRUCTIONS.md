# Standalone double-entry verification

`SKILL.md` can be used on its own. In OpenCode, the project-local installation path is `.opencode/skills/double-entry-verification/SKILL.md`. No Controlled-AI config, bundled agents, provider names, or permission changes are required. In other skill-aware clients, use their normal skill directory. Ask the agent to load `double-entry-verification` for a material claim or consequential decision.

For persistent agent instructions, merge the block below into the project's existing agent instructions or the lead agent's prompt. Do not replace existing tool or permission policy. The block also works as a prompt in clients without skills; the skill just supplies the full record format and examples.

```text
For material research claims, consequential acceptance decisions, or explicit independent-verification requests, load double-entry-verification if it is available. Otherwise use this procedure:

1. Lead: Before inspecting the verification outcome, record C with the exact claim, scope, and fixed criteria. Give each criterion an ID and state what evidence would pass or fail it. Do not silently rewrite a criterion after seeing the result.
2. Perform or verify: Produce any needed artifact using the normal authorized workflow. Have a separate verifier, when available and authorized, apply the fixed criteria to primary evidence, not to the performer's summary. For each criterion return V with its ID, linked C criterion, exact source location and version, check performed, actual observation, and pass, fail, or not-verified. The verifier does not change the work under review or decide the final claim status.
3. Lead: Inspect the cited evidence, link C and V in both directions, and decide what wording the evidence supports. Preserve failed or stale records. If an approved separate verifier is unavailable, run a self-check where possible and state that independent verification was not performed. A self-check may support a scoped claim but cannot satisfy an explicit requirement for independent verification.

Use the project's existing tools, permissions, and record locations. Do not introduce a new provider, private-data transfer, or extra ledger just to use this workflow. Routine edits still use ordinary acceptance checks.
```
