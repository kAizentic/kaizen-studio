# SOTA benchmark — pairwise vs a category exemplar

The **driver** of the Step-4.5 iterate loop (ADR-0002). It answers *"is this as award-grade as the best
in its archetype?"* — the question the absolute craft self-score can't, because it has no external
anchor. Grounded in UI-Bench (pairwise + reference exemplars) and WebDevJudge (pairwise > absolute, but
judge ≈70% reliable → debias + ensemble + human-ratified). Free/local (Playwright + reasoning); no paid
calls enter the loop.

> **Yardstick, not clone target.** The exemplar sets the *quality bar*; we never reproduce its design.
> `design-patterns/references/ip-ethics.md` (distill-not-clone) still holds. This is **not** fidelity —
> fidelity measures reproduction of the *clone source*; the benchmark measures craft against the *field*.

## 1. Pick the exemplar
From `design-patterns/references/curated-sources.md`, choose **one** category-matched award exemplar:
- prefer the directive's own `inspiration[].source` (already chosen for this archetype), else a
  distilled showcase (B) or gallery pick (A) matching the build's **archetype + vibe**;
- it must be genuinely comparable (same archetype/experience type) — a bento SaaS page vs a WebGL
  studio site is not a fair pair. State the exemplar + why it matches.

## 2. Capture both
- Build: Playwright full-page capture — **scroll first** so GSAP reveals fire (`gsap-scroll.md`).
- Exemplar: Playwright screenshot of the live exemplar (a few representative viewports). Yardstick
  only; nothing is lifted.

## 3. Pairwise compare (VLM), debiased + ensembled
Ask the judge which is the more **award-grade execution**, per the Awwwards-weighted dimensions:
**Design 40 · Usability 30 · Creativity 20 · Content 10**. For each: which wins, and the *specific*
reason.
- **Position-swap debias:** run the pair as (build, exemplar) *and* (exemplar, build); average. Discard
  a verdict that flips with order (position bias, not a real gap).
- **Small ensemble (mini-Awwwards):** 3 independent judge passes; drop the outlier verdict, take the
  majority. (Mirrors Awwwards dropping the 3 jurors furthest from the mean.)
- **Fresh eyes:** judge the *artifacts* (screenshots), not the build's own design rationale — don't let
  the generator grade its own homework (self-preference bias).

## 4. Output — a verdict + grounded gaps
Emit to `CRITIQUE.md`:
- **Verdict:** `build ≻ exemplar` (beats), `build ≈ exemplar` (on par), or `build ≺ exemplar` (short).
- **Ranked gaps:** the specific dimensions where the exemplar wins, each tied to a **grounded**,
  actionable fix — a craft rubric dimension, an impeccable `detect` / axe / Lighthouse finding, or a
  named exemplar move ("its hero commits to an asymmetric editorial type moment; ours is centered and
  generic"). **No free-form "make it nicer"** — ungrounded feedback gives the loop an inconsistent
  target and invites reward-hacking.

## 5. Judge is a signal, not the authority
The best design-judges agree with human experts only ~70% of the time (WebDevJudge). So:
- The benchmark gates **iteration**, not shipping. It **cannot self-declare victory** — the pairwise
  verdict decides whether to iterate or stop (`craft.md`).
- The **ceiling call stays human.** In `interactive`, surface a `build ≺ exemplar` result and let the
  operator decide ship-vs-push. In `afk`, ship best-so-far but **flag "below SOTA benchmark — human
  review recommended"** in `SITE-REPORT.md` (ADR-0005's human-judgment-before-shipping principle;
  never let the automated judge be the final ceiling authority).
