# Critique — craft loop (primary) + fidelity report (reference-only)

Two distinct things happen here; keep them separate (ADR-0001):

- **SOTA-benchmark iterate loop (primary, always-on).** The quality driver. Pairwise vs a category
  exemplar (`sota-benchmark.md`) with `craft.md` as its diagnostic; runs at **Step 4.5** as a
  bounded loop (ADR-0002). The **only** critique that drives a fix.
- **Fidelity report (secondary, reference-only).** Runs at **Step 7**, only when emulating a real
  site. It is a **report**, never a fix trigger.

## SOTA-benchmark iterate loop (Step 4.5) — primary

Driven by `sota-benchmark.md` (pairwise vs a category award exemplar), with `craft.md`'s six-dimension
rubric as the diagnostic that localizes *which* dimension is weak. Runs on *every* build (generic
no-reference pages included — any build has a category exemplar).

- **Bounded loop (cap 3):** benchmark → diagnose (craft + `detect`/axe/Lighthouse) → one grounded fix →
  re-benchmark. Full mechanics in `craft.md`.
- **Regression-guarded:** keep best-so-far; never ship a version the benchmark rates below a prior.
- **Stops** on beat-or-match exemplar, or no-improvement, or the 3-cap. **Ceiling call stays human**
  (judge ≈70% reliable): a still-`≺ exemplar` result is surfaced (interactive) or flagged in the report
  (afk) — the model never self-declares SOTA.
- **Automatic + ungated:** edits the same build with **no paid cost** (Playwright + reasoning), so no
  confirm gate. Runs **before** the Step-6 floor gates so axe/Lighthouse verify the final build.
- **Log** every iteration in `CRITIQUE.md` (exemplar, per-iteration verdict + scores, gaps fixed,
  best-so-far, stop reason).

## Fidelity report (Step 7) — secondary, reference-only

Only when a `brand/reference/` capture exists. Answers "did we capture this brand's *design
language*?" — a real question craft can't, but **bounded by the original and never a quality signal.**

### Method — qualitative, not pixel-diff
The build carries the brand's tokens/copy but **intentionally different content/structure** from the
original, so pixel diffing is meaningless. Do a **visual + structural** comparison:
1. Ensure `brand/reference/` exists (full-page screenshot + DOM from Step 1). If not, capture it.
2. Capture the built site with Playwright — **scroll first** so GSAP reveals fire (see `gsap-scroll.md`).
3. Score fidelity to the original's **design language** on the rubric below (1–5), report-only.

### Fidelity rubric (1–5 = closeness to the original's design language)
| Dimension | What to judge |
|---|---|
| Mesh / gradient | presence + richness of the signature background treatment |
| Product mockups | how product-visual-rich vs. the original |
| Density / whitespace | section count and information density match |
| Motion feel | scroll reveals/parallax/transitions vs. the original's motion |
| Information hierarchy | does the primary message land the same way |
| Section coverage | are the original's major section types represented |

State plainly when a build **intentionally diverges** (an app/console or docs layout is a deliberate
choice, not a failure). **Do not** start a fix pass off the fidelity report — that's the craft loop's job.

## Site-level vs skill-level lessons
- **Site-level** gaps (this build only) → noted in `CRITIQUE.md`. Don't touch the skill.
- **Skill-level** lessons = a gap that **recurs across runs** or a reusable technical fix → promote to
  `FAILURE_LOG.md` (failure + the rule that prevents it) and note in `CHANGELOG.md`.

## Honesty
Both rubrics are judgment, not measurement — say so. Never recommend fabricating logos, metrics, or
testimonials to "close a gap"; recommend sourcing real assets (with licensing caveats) or omitting.
