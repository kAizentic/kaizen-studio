# Absolute craft as the primary quality measure; fidelity demoted

> **⚠ Amended by `0002-sota-benchmark-and-bounded-iterate-loop.md` (2026-07-02).** Craft is no longer
> the *driver* of the fix loop — it is the **diagnostic** inside a bounded iterate loop now **driven by
> the SOTA benchmark** (pairwise vs a category award exemplar). Craft stays always-on and
> reference-independent; fidelity stays demoted/report-only. The SOTA exemplar is a *quality yardstick*,
> **not** a re-introduction of fidelity (a clone target) — see ADR-0002's distinction.

## Context

`site-harvest` historically measured output quality only via `compare-and-critique.md`'s
**fidelity rubric** — how closely a build reproduces a captured reference site. That rubric is
capped by the original, conflates emulation with quality, and doesn't exist at all for the common
no-reference (generic branded page) case.

## Decision

**Absolute craft quality** (a reference-independent rubric: typographic craft, spatial composition,
color sophistication, hierarchy & focus, motion taste, distinctiveness) becomes the **primary,
always-on** quality measure. It lives in `references/craft.md` and is the only rubric that drives
the bounded critique→fix loop. **Fidelity is kept but demoted** to a secondary, reference-only
*report* that runs only when emulating a real site and never triggers the fix loop.

## Why this is recorded

A future reader will find two quality rubrics and reasonably wonder why — or "simplify" by deleting
one. The split is deliberate: fidelity answers "did we capture this brand's design language?" (real,
but only when there's a reference); craft answers "is this site well-made?" (always). See the
`Design quality` vs `Fidelity` distinction in `CONTEXT.md`.

## Consequences

- The fix loop reads **craft only**. Fidelity output is report-only, in `CRITIQUE.md`.
- The two must not be re-merged; the `CONTEXT.md` `_Avoid_` notes guard against the drift.
