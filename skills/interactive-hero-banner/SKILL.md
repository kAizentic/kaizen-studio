---
id: interactive-hero-banner
name: interactive-hero-banner
provenance: authored
slug: interactive-hero-banner
description: Build a layered, cursor-reactive hero banner with a three-phase motion story (landing reveal → settle-to-idle → idle + pointer-parallax) from a layer/phase config. Use when the user wants an "interactive hero", a parallax/depth hero, a cinematic landing banner, a hero that reacts to the cursor, or says "build me a hero like that reel". Works with synthetic CSS/SVG layers OR a sliced ~9-layer PNG set. Prototype-first — validate timing in a throwaway artifact before building into the real project.
version: 1.0.0
category: Coding
status: active
hitl_gate: confirm
tags: [hero, parallax, motion, banner]
inputs:
  - a layer/phase config or a sliced PNG set
outputs:
  - a layered, cursor-reactive hero banner
tools: [Read, Write, Edit, Bash]
triggers:
  - interactive hero
  - parallax hero
  - cinematic landing banner
  - hero that reacts to cursor
dependencies: []
composes_with: [prototype, site-harvest, site-synth]
owner: the operator
last_updated: 2026-06-29
---

# Interactive Hero Banner

A repeatable engine for the "layered interactive hero" archetype (origin: the
`interactive-hero-banner` reel — generate/slice layers → declare phases with exact
timestamps → prototype in an artifact → build → reusable). The reel's insight: **AI
can't infer layer order, depth, or timing — declare every event explicitly.** This
skill is that explicit contract plus a known-good engine shape.

Reference implementation (canonical, working): `site-harvest-testing` →
`app/hero/page.tsx`, `app/components/hero/{InteractiveHero.tsx, layers.ts}`, the `.hero`
block in `app/globals.css`, and `.scratch/hero-banner/{prd.md, prototype.html}`. Read
these before building a variant — copy the engine, swap the config + visuals.

## The four phases (always declare all four)

1. **Assets/layers** — ~8–12 layers, back→front, each with a documented **z-order** and
   a **parallax coefficient that scales with depth** (far ≈ 0, near ≈ 1.2, a topmost
   grain/overlay counter-moves ≈ −0.1). Synthetic CSS/SVG or sliced PNGs. Pick one
   clearly **separable subject** (gets its own landing beat + idle loop).
2. **Landing timeline** — exact per-event schedule: which layer, `from` vars, start time,
   duration, ease. Default feel: world assembles back-to-front; subject punctuates with a
   `back.out` pop; type lands last; grain/overlay last.
3. **Transition-to-idle** — **amplitude ramp**, not a discrete beat: idle loops start with
   amplitude ramping `0→full` over ~0.6s overlapping the landing tail (no seam).
4. **Idle + cursor-parallax** — a few quiet ambient loops (subject float, mist drift, glow
   breath) + pointer-parallax (below).

## Engine architecture (copy this shape)

- **Config-driven `layers.ts`** — one array `{ id, z, coeff, landing: {from, at, dur, ease},
  settleOpacity? }` is the single source of truth that BOTH the landing timeline and the
  pointer handler iterate. Change a coeff/timestamp once.
- **Three-level transform nesting** so the three motion sources never fight over `transform`:
  - outer `.layer` → **pointer-parallax** (`gsap.quickTo` x/y); oversized (`inset:-70px`) for edge-bleed; stage `overflow:clip`.
  - mid `.land` → **landing timeline** (opacity/y/scale).
  - inner `[data-idle]` → **ambient loop** (subject float / drift / breath).
- **Pointer-parallax math:** normalize pointer to center `n = (client/size)*2-1 ∈ [-1,1]`;
  `xOffset = -nx·coeff·BASE`, `yOffset = -ny·coeff·BASE·0.6` (opposite the cursor, y damped);
  `BASE≈50`; one `gsap.quickTo(el,"x"/"y",{duration:0.6,ease:"power3"})` pair per layer, one
  shared `pointermove` listener. No raw rAF loop.

## Procedure

1. **Lock the config** with the user (scene/subject, layer list + z + coeff, landing
   timestamps, idle loops, copy). Use `grill-me` if any branch is open.
2. **Prototype FIRST** (reel phase 3) — a self-contained GSAP HTML artifact in a scratch dir.
   Feel the timing; verify parallax magnitudes; catch art-direction bugs (e.g. subject
   colliding with the headline) **before** touching the real project.
3. **Build** into the project's conventions — route + a client component under `useGSAP`,
   config in `layers.ts`, styles in a scoped root class.
4. **Verify** (see gotcha) and offer to harvest the run.

## Rules

- **Three-tier `gsap.matchMedia()` gating** (mirror it exactly):
  reduced-motion → **static composed scene** (final state, no motion) + optional 0.3s fade;
  `no-preference` → landing + idle; `…and (hover:hover) and (pointer:fine)` → **also** parallax.
  Touch/coarse gets landing+idle, no parallax. `mm.revert()` on cleanup.
- **No fabricated imagery** unless the user supplies/approves assets — synthetic CSS/SVG is the default.
- **Edge-bleed:** oversize every parallaxed layer beyond the viewport by > max shift; clip the stage.
- **Legibility:** keep the bright subject clear of the headline (offset it); scrim behind type if needed.
- **Verification gotcha (critical under browser automation):** GSAP motion **freezes** in a
  background tab (throttled `requestAnimationFrame`) — screenshots look broken. Verify via
  `gsap.globalTimeline.totalTime(t+N)` to fast-forward, a synthetic `pointermove` + reading
  computed `transform` matrices, or forcing composed state with inline styles. Real motion only
  plays in a **focused** tab — tell the user to open it there.

---
Seed skill (2026-06-25), harvested from the `site-harvest-testing` `/hero` build. Hardening
pass (tighten triggers, add a worked config template) → run `skill-builder`. Origin:
`*interactive hero banner*` · `*howto interactive hero banner*`.
