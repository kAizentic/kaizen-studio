# Craft — the absolute-quality rubric + distinctiveness

The **always-on, reference-independent** craft rubric: it asks "is this site well-made?", not "does it
resemble a source?" (that's *fidelity* — `compare-and-critique.md`, reference-only, never drives a fix).
Read at **build** (Step 4, raise the floor) and at **critique** (Step 4.5).

**Role change (ADR-0002):** craft is no longer the *driver* of the fix loop — it is the **diagnostic**
inside it. The loop is driven by the **SOTA benchmark** (`sota-benchmark.md`, pairwise vs a category
award exemplar); craft localizes *which* dimension is weak so the fix is specific. The three lenses stay
distinct: **craft** (well-made?, diagnostic) · **fidelity** (reproduces the clone source?, report-only)
· **SOTA benchmark** (as award-grade as the field?, loop driver). See `CONTEXT.md`.

## The rubric (score 1–5 — absolute craft, no reference)

| Dimension | What good looks like |
|---|---|
| Typographic craft | deliberate scale/rhythm, sensible measure (~60–75ch), tracking on display sizes, one or two faces used with intent |
| Spatial composition | a real spacing scale, generous and *consistent* whitespace, grid tension (not everything centered), aligned edges |
| Color sophistication | derived neutrals/tints with depth, restrained accent use, dark sections that feel intentional — not flat gray-on-white |
| Hierarchy & focus | one dominant message per viewport, one primary action, clear second/third tiers |
| Motion taste | restraint and choreography over quantity; easing and stagger feel designed, not defaulted |
| Distinctiveness | escapes the generic AI/shadcn-default look (see below) — **judgment, never a pass/fail gate** |

## Composite score — 0–1 + a paragraph (LOOPS.md Rule VI)

Alongside the per-dimension 1–5s, every scoring pass outputs **one weighted 0–1 composite plus a
one-paragraph justification**, logged per iteration in `CRITIQUE.md`. The pairwise SOTA benchmark
stays the loop *driver* (ADR-0002 — pairwise beats absolute judging); the composite is the
**trend line**: comparable across iterations and across builds, which a pairwise verdict is not.
A composite that falls while the benchmark says "improved" is a contradiction worth reading, not
rounding away.

**Weights (provisional defaults — retune deliberately, in a commit, never mid-critique):**
typographic craft 0.20 · spatial composition 0.20 · hierarchy & focus 0.20 · color 0.15 ·
distinctiveness 0.15 · motion taste 0.10. Composite = Σ(weight × (dim − 1)/4).

**Calibration anchors — the score means nothing without them:**
- **1.0-anchor (good):** the category **award exemplar** already chosen by `sota-benchmark.md` —
  score it mentally on the same six dimensions before scoring the build, and say so in the
  paragraph. Don't invent a separate "good" reference set; the exemplar *is* it.
- **0-anchor (slop):** the generic-AI tells below plus *visual deslop motion tells* —
  a page exhibiting mostly those tells scores ≤0.2 by construction. Name which tells are present.

The model won't invent taste; it converges toward the taste described — so the paragraph must cite
the anchors ("weaker than the exemplar's type rhythm because…", "clears the centered-card-grid
tell but…"), never free-floating adjectives.

## Distinctiveness — escaping the generic look

The default failure mode is a competent-but-anonymous shadcn/Tailwind page. Concrete tells to avoid:
- uniform centered card grids; everything in the same `rounded-2xl border bg-card` box
- the default neutral gray ramp with one accent; no committed dark or branded surface
- evenly-sized sections with identical padding rhythm; no hero/secondary contrast
- generic gradient blobs as the only "design"; stock icon-in-circle feature rows

Lean instead on the kit's own tokens for at least one **committed, branded move** (an asymmetric
hero, an editorial type moment, a deep branded dark band, a bespoke section transition). This is
judgment — score it, name the specific tell, but never block on it.

## How the critique uses this — the bounded iterate loop (Step 4.5, ADR-0002)

Craft scoring feeds a **bounded, regression-guarded iterate loop** driven by the SOTA benchmark. This
replaces the old "one pass, no re-score" cap (which held a quality ceiling). Free/local; **no paid calls
enter the loop** (paid levers stay gated). This loop is the reference instance of the **Bounded
Pairwise-Refinement Loop** pattern ([ADR-0006](0006-bounded-pairwise-refinement-loop.md)) — its seven
invariants (pairwise-over-absolute, grounded feedback, cap-3, best-so-far, real stop, debias/ensemble,
human-ratifies-ceiling) are what the steps below implement.

**Each iteration (hard cap 3):**
1. **Benchmark** — run `sota-benchmark.md` (pairwise vs the category exemplar, swap-debiased + ensembled)
   → a verdict + ranked gaps.
2. **Diagnose** — score the six craft dimensions here to localize *which* are weak, and pull the
   grounded deterministic signals (impeccable `detect`, axe, Lighthouse). These sharpen the gaps into
   **specific, actionable** feedback — never free-form "make it nicer" (ungrounded feedback gives the
   loop an inconsistent target and invites reward-hacking).
3. **Fix** — one targeted pass on the top grounded gaps only.
4. **Re-benchmark** — capture + re-run the pairwise benchmark. **Re-scoring is now required** (the old
   no-re-score rule prevented measuring convergence).

**Best-so-far / regression guard:** keep the highest-benchmarked version; **never ship one the benchmark
rates below a prior** (guards against over-refinement's "hallucinated corrections").

**Stop when any holds:**
- the build **matches or beats** the exemplar (`build ≈` / `≻ exemplar`), or
- an iteration **fails to improve** on the previous (no-gain → stop, keep best), or
- the **3-iteration cap** is reached (research: quality saturates ~3, degrades at 4).

**Ceiling call stays human** (the judge is ~70% reliable): if after the loop the build is still
`≺ exemplar`, don't let the model declare victory — `interactive` surfaces it for a ship-vs-push
decision; `afk` ships best-so-far and flags "below SOTA benchmark — human review" in `SITE-REPORT.md`.

Log every iteration in `CRITIQUE.md`: exemplar chosen, per-iteration verdict + craft scores + the
0–1 composite (with its paragraph), the grounded gaps fixed, best-so-far, and why the loop stopped.
