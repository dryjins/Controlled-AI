---
name: visualize
description: "Visualization review rules — load when reviewing chart images (PNG) for design quality. Covers canvas contrast, CVD-safety, color encoding verification, layout/label/legibility checks, design quality assessment. Trigger: 'review this chart', 'check this visualization', 'image review'. This is a STUB — students should extend it."
---

# Visualize (stub — extend for your workflow)

This skill is loaded by the **viz sub-agent** when it reviews chart images (PNG). The
viz sub-agent is an *image reviewer*: it reads a saved chart image and assesses visual
quality. It does NOT write chart code or run renders — a code agent handles chart
coding, rendering, and image storage; the viz sub-agent only reviews the resulting
image. This skill is a *stub* — the shape is here, with `TODO(student)` markers where
you extend it.

## Review checklist

1. **Canvas contrast** — `TODO(student):` define the minimum contrast rule for chart
   elements against the background; what you check and what fails.
2. **CVD-safety (color-blind safety)** — `TODO(student):` define how you verify that
   color is never the only channel and that the palette is distinguishable for common
   color-vision deficiencies (e.g., red-green).
3. **Layout / labels / legibility** — `TODO(student):` define checks for axis labels,
   legends, titles, and readability; include minimum dimensions for review.
4. **Color encoding** — `TODO(student):` define how you verify color semantics (role
   colors vs category colors) and that labels/shapes pair with color.

## Verdict

After the checklist, return a verdict of `accept` (PASS), `reject` (FAIL), or `revise`
(NEEDS_FIX), with specific issues found and suggested fixes. `TODO(student):` specify
the exact verdict format and the required `Issues found` field.

## See also
- `explain/SKILL.md` for the model — frontmatter style and mandatory-constraints pattern.
- `SKILL-TEMPLATE.md` for the generic starter to fork when authoring new skills.

This stub gives the shape. Extend with your chart-specific rules — palette, typography,
contrast thresholds, and the exact checklist items that matter for your charts.
