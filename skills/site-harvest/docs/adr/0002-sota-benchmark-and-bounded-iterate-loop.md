# 0002 — SOTA benchmark (pairwise-vs-exemplar) + bounded iterate loop

- Status: accepted
- Date: 2026-07-02
- Amends: `0001-absolute-craft-as-primary-quality-measure.md`

## Context
The critique loop (Step 4.5) scored the build on the **absolute craft rubric** (self-graded 1–5) and,
if any dimension ≤3, ran **one** fix pass with **no re-score** (ADR-0001). That cap was a deliberate
cost/termination control, but it imposes a hard **quality ceiling**: the build is graded by a single
absolute self-score with no external anchor, and it gets at most one corrective pass with no way to
tell whether the pass actually improved anything. This is exactly the "very good, single-pass,
self-graded" ceiling that keeps one-shot output short of state-of-the-art.

External research on evaluating and improving AI-generated UIs points to a better shape:

- **Pairwise-vs-exemplar beats absolute self-scoring.** UI-Bench (arXiv 2508.20410) ranks text-to-app
  design with *pairwise* comparison + a TrueSkill rating, anchored to curated high-quality reference
  designs — not absolute rubric scores. WebDevJudge (arXiv 2510.18560) finds pairwise beats
  single-answer grading by ~8pts. LLM-as-judge work broadly: comparative judgment aligns better with
  model capability than absolute calibration.
- **The judge is a strong signal, not ground truth.** WebDevJudge's best judge (GPT-4.1, pairwise)
  reaches only **70.3% agreement with human experts vs an 84.6% human baseline** (~15pt gap), and
  judges show position/self-preference bias. So an automated SOTA check must be *debiased*, *ensembled*,
  and treated as a signal that a human ratifies — never an autonomous ceiling authority.
- **Iterate 2–3×, then stop.** Self-Refine/RefineCoder/ReVeal converge on: quality saturates after
  ~3 feedback loops and the **4th iteration consistently degrades** (over-refinement, correlated
  errors → "hallucinated corrections"). Feedback *quality* (specific, grounded) matters more than
  count; free-form critiques give inconsistent targets and prevent convergence; ungrounded verifiers
  invite reward-hacking.
- **Awwwards gives a ready weighted rubric** for what "award-grade" means: Design 40% / Usability 30% /
  Creativity 20% / Content 10%, juried by ≥18 with the 3 outliers dropped.

## Decision
Add a **SOTA benchmark** and lift the one-pass cap to a **bounded iterate loop**, keeping the absolute
craft rubric as a *diagnostic* inside it.

1. **SOTA benchmark = pairwise vs a category exemplar** (`references/sota-benchmark.md`). Pick a
   category-matched award exemplar from `design-patterns/references/curated-sources.md` (the archetype's
   `inspiration[]` source or a distilled showcase), capture both it and the build (Playwright), and run
   a **VLM pairwise comparison** on the Awwwards-weighted dimensions with **position-swap debias** and a
   small **ensemble (drop the outlier)**. Output: a verdict (build ≻ / ≈ / ≺ exemplar) + ranked,
   **specific** gaps. This is the loop's driver.
2. **Bounded iterate loop (≤3), regression-guarded.** Each iteration: run the SOTA benchmark + the
   craft rubric (now a **diagnostic** to localize *which* dimension is weak) + the grounded deterministic
   signals (impeccable `detect`, axe, Lighthouse) → synthesize **specific actionable** feedback → one
   targeted fix → **re-benchmark**. Keep **best-so-far**; never ship a version the benchmark rates below
   a prior. **Stop** when the build matches-or-beats the exemplar, OR an iteration fails to improve on
   the previous, OR the hard cap of **3** is reached (research-backed).
3. **Anti-reward-hacking + judge-as-signal.** Feedback must tie to a grounded criterion (a rubric
   dimension, a `detect`/axe/Lighthouse finding, or a named exemplar gap) — never free-form "make it
   nicer." The benchmark **cannot self-declare victory**; the pairwise verdict decides. And because the
   judge is ~70% reliable, the *ceiling call* stays human: interactive surfaces a below-SOTA result;
   afk ships best-so-far and **flags "below SOTA benchmark — human review recommended"** in the report.

## The exemplar is a yardstick, not a clone target (guard against ADR-0001 drift)
ADR-0001 demoted **fidelity** (reproducing *the clone source's* design language) and made **craft**
(reference-independent) primary. The SOTA benchmark introduces a *reference* again, so state the
distinction plainly to stop a future reader from "simplifying" it back into fidelity:

- **Fidelity** — reproduce **this specific brand's** design language (clone source). Report-only.
- **SOTA benchmark** — measure craft against **any category-matched award exemplar** (a quality
  yardstick). The exemplar is never copied — `ip-ethics.md` distill-not-clone still holds; we borrow the
  *quality bar*, not the design. A build can be perfectly faithful to a mediocre clone source yet lose
  the SOTA benchmark — that's the point.

So ADR-0001 is amended, not reversed: craft stays reference-independent and always-on (now as the
loop's diagnostic); the loop is **driven** by the pairwise SOTA benchmark; fidelity remains a separate,
report-only, clone-source measure.

## Considered options
- **Keep the one-pass cap (status quo).** Rejected: it *is* the ceiling this work targets.
- **Absolute self-score, more iterations.** Rejected: absolute self-scoring is the least reliable
  paradigm (UI-Bench/WebDevJudge) and unbounded self-refine degrades after ~3 (Self-Refine). More of a
  weak signal isn't the fix; a better-anchored signal is.
- **Fully automate the SOTA verdict as a hard gate.** Rejected: 70% judge agreement + reward-hacking
  risk. The benchmark gates *iteration*, not shipping; the human ratifies the ceiling (ADR-0005's
  human-judgment principle).

## Extracted as a reusable pattern
The shape here is not site-specific. Its domain-agnostic invariants were lifted into
[ADR-0006](0006-bounded-pairwise-refinement-loop.md) (**the Bounded Pairwise-Refinement Loop**) so the
next subjective-quality loop instantiates them instead of re-deriving them. This ADR is that pattern's
**reference instance**.

## Consequences
- The loop now has an external anchor (award exemplar) and a real termination signal (pairwise
  no-improvement / beat-exemplar / cap-3), replacing "one pass, no re-score."
- Cost stays bounded and free/local: ≤3 iterations, each using Playwright captures + reasoning +
  the already-run deterministic signals; **no paid calls** enter the loop (paid levers stay gated).
  Wall-clock rises (up to ~3× critique) — acceptable for a SOTA target; interactive can stop early.
- Three quality lenses now coexist (craft diagnostic / fidelity report / SOTA benchmark driver) — the
  `CONTEXT.md` glossary is extended so they don't get re-merged.
- Open: the benchmark inherits the judge's ~15pt reliability gap; revisit if a stronger design-judge
  (or a specialized aesthetics model, e.g. a Webthetics/NIMA-style scorer) becomes cheap to run locally.

---
_Provenance: 2026-07-02 deep-research pass (UI-Bench, WebDevJudge, Self-Refine/RefineCoder/ReVeal,
Awwwards evaluation system) commissioned to raise the one-shot quality ceiling identified in
[ADR-0005](0005-unified-site-orchestrator-and-afk-mode.md)._
