# Run modes — interactive vs afk (the front-loaded-judgment gate)

Two axes describe a run, and they are **orthogonal**:

- **Intake head** — `clone` (URL/brand/kit → `brand-teardown`) or `original` (brief → `frontend-design`
  + `ui-ux-pro-max`). Picks the *front* of the pipeline. See `intake.md`.
- **Run mode** — `interactive` (default) or `afk`. Picks *when the human exercises judgment*. This file.

## Guiding principle
**Human judgment before AFK execution is the primary control that prevents quality degradation.**
`afk` never means "no human." It means the human decides **once, up front, with full context**, then
the agent executes without re-litigating. Same shape as `softdev-workflows` (align/grill → approve PRD
→ AFK implement) — the exemplar. We move the judgment earlier; we never delete it (ADR-0002 invariant 4,
[ADR-0005](0005-unified-site-orchestrator-and-afk-mode.md)).

## `run: interactive` (default)
Today's behavior. The operator is in the loop at each fork as it arises:
- vibe inference (`design-patterns` Step 1, if no vibe given),
- section blueprint confirm (`site-harvest` Step 3),
- variant pick (`original` head's 3-direction exploration),
- any gated cost (v0 / paid image-gen / deploy).

Use when the operator wants to steer as it goes, or the brief is still forming.

## `run: afk` — the Alignment Gate → Build Contract → autonomous execution
Concentrate **all** of the above judgment into **one** checkpoint before any building starts, then run
straight through to a gated build with no further prompts.

### 1. Alignment Gate (a `grill-me` pass)
Before building, run a `grill-me` pass (reuse `site-harvest` burn-in's fork-pre-resolution) that
resolves **every** fork the interactive path would surface:
- intake head (`clone` vs `original`) + the kit/brief, with gaps named honestly (never fabricated);
- vibe + constraints (`2D-only`/`webgl-ok`, perf budget, reduced-motion);
- the **section blueprint** (ordered sections → kit/brief fields) — pre-approved here, so
  `site-harvest` Step 3 does not stop mid-build;
- the **chosen design direction** — in `original` mode, the operator picks from the 3 variants *at the
  gate* (prototype them first if they want to see them) rather than mid-run;
- **budget authorization** — which gated steps (v0, paid image-gen) are pre-approved, with the cost
  stated. Deploy is **excluded** — see below.

### 2. Build Contract (the typed artifact)
Emit `BUILD-CONTRACT.md` (or `.json`) capturing every resolved fork above. This is the durable,
out-of-context record the autonomous run executes against (ADR-0002 invariant 7). Shape:
```json
{
  "intake": "clone | original",
  "kit_or_brief": "path to brand_kit.json or experience-brief.json",
  "vibe": ["mood-word"],
  "constraints": { "render": "2D-only|webgl-ok", "perf": "", "reduced_motion": "always" },
  "blueprint": [{ "section": "hero", "source_field": "kit.tagline" }],
  "direction": "chosen archetype/variant id + why",
  "budget_authorized": ["v0:no", "paid-image-gen:no", "…"],
  "deploy": "gated-separately (never pre-authorized here)"
}
```

### 3. One explicit approval
Present the Build Contract and get **one** yes. That yes is the human-in-the-loop judgment. On yes,
proceed autonomously.

### 4. Autonomous execution (no further prompts)
Run `design-patterns` → `site-harvest` build → **SOTA-benchmark iterate loop** (bounded ≤3,
regression-guarded; `site-harvest/references/sota-benchmark.md`) → quality gates → `og-and-seo` →
report, reading the contract for every decision. Do **not** re-ask a fork the contract already resolved.
Two things still stop an afk run: an *unforeseen* fork (a gap the gate didn't cover — honest-gaps rule:
pause and surface it), and the **ceiling call** — if the iterate loop ends with the build still
`≺ exemplar`, ship best-so-far but **flag "below SOTA benchmark — human review recommended"** in
`SITE-REPORT.md`. The automated judge (~70% reliable) never gets to self-declare SOTA.

### 5. Deploy stays gated — always
Approving the Build Contract is **not** approval to publish. The live-demo/deploy offer is still made
explicitly at the end (`site-harvest` Step 8), and publishing still needs its own yes. The
irreversible, outward-facing step never rides on the up-front contract (ADR-0002 invariant 5).

## Run mode vs. the quality ceiling
`afk` is a *path* choice (when the human decides), not a *ceiling* change. The quality ceiling is set by
the Step-4.5 critique, which was raised separately (`site-harvest` ADR-0002): the old one-pass/no-re-score
self-scored cap is now a **bounded (≤3) iterate loop driven by a pairwise SOTA benchmark** vs a category
award exemplar, regression-guarded. Both run modes use it identically — the only difference is that the
`≺ exemplar` ceiling call is surfaced live in `interactive` and flagged in the report in `afk`. The judge's
~70% reliability gap remains the open limit (revisit if a cheap local design-aesthetics scorer appears).
