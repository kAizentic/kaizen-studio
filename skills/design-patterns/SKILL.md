---
id: design-patterns
name: design-patterns
provenance: authored
slug: design-patterns
description: Select award-grade web design archetypes for a brand kit + vibe and emit an implementable design directive (layout, hero, motion, type, color) mapped to the build stack. Use to pick a design direction before building a site, or when asked to make something look award-winning. Composes with brand-teardown / site-harvest / site-synth.
version: 1.0.0
category: Coding
status: active
hitl_gate: none
tags: [design, archetypes, direction, award]
inputs:
  - a brand kit + vibe
outputs:
  - an implementable design directive
tools: [Read, Write]
triggers:
  - pick a design direction
  - award-winning design
  - design archetype
dependencies: []
composes_with: [brand-teardown, site-harvest, site-synth]
owner: the operator
last_updated: 2026-07-14
---

# Design Patterns

Turn a brand kit + a target vibe into an **implementable design directive** — the award-grade
direction a builder skill executes. Distill principles from great design; never clone a specific site.

Pipeline: `brand-teardown` (kit) → **design-patterns** (kit + vibe → directive) → `site-harvest` (builds it).

## Input adapter — kit OR a design brief
The "kit" this skill consumes can be **either** a `brand_kit.json` (from `brand-teardown`, the
`site-synth` path) **or** an intent-first **`experience-brief.json` + `design-system/MASTER.md`**
(from `site-synth`'s intent-first / original intake head — the kit-free path; formerly `studio`). They are equivalent inputs: both supply the tone, palette, type,
and positioning the archetype selection needs. When only a brief is given, read the feeling/mood and
the `ui-ux-pro-max` design-system as the kit-equivalent and synthesize a minimal palette/type token
set if one isn't present — then proceed exactly as below. The directive schema and rules are unchanged.

## Rules

**MUST:**
- Emit a **design-directive JSON** (schema in `references/recipes.md`), not prose — every field must map to a real stack recipe.
- Match the archetype to the kit's industry / tone / positioning; read `references/selection.md` before choosing.
- Cite inspiration as **distilled principles** with sources (`references/ip-ethics.md`); keep a 2D fallback and respect reduced-motion / perf budgets.
- Pick a WebGL hero only when constraints allow (`webgl-ok`); otherwise stay 2D.

**MUST NEVER:**
- Reproduce a specific award site's bespoke layout or assets 1:1.
- Recommend fabricating brand content (copy, logos, metrics) to fit an archetype.
- Override the kit's tone with an off-brand archetype unless the user explicitly asks.
- **Average references into a safe middle.** Synthesis means *choosing* one primary direction and preserving its signature traits, never intersecting several strong references into the least-risky compromise. The tell: dark canvases become cream, acid accents become muted clay, sharp zero-radius UI becomes soft rounded cards. When references conflict, pick one dominant direction and keep it sharp; secondary references contribute 1–2 bounded details only. (Mined from refero-design's anti-averaging discipline.)

## Process

### Step 1 — Read inputs
Load `brand_kit.json` (industry, tone, positioning, tokens). Note the target **vibe** (minimal,
editorial, brutalist, corporate-clean, immersive/3D, playful, dark-luxe) and **constraints**
(`2D-only` vs `webgl-ok`, perf budget, reduced-motion priority). If no vibe is given, infer 2–3
candidate vibes from the kit and confirm before choosing.

### Step 2 — Select an archetype
Read `references/catalog.md` (the ~7 layout archetypes + hero / motion / type / color families) and
`references/selection.md` (kit + vibe → archetype mapping; the 2D-vs-WebGL gate). Choose one layout
archetype + hero treatment + motion signature + type pairing + color usage that fit the brand.

**Choose, don't average.** Commit to one dominant direction and preserve its signature traits — do not
blend competing archetypes/palettes into a safe middle (the anti-averaging MUST NEVER rule). When two
directions both appeal, pick the one that fits the kit's voice and let the other contribute at most 1–2
bounded details; a bold kit should stay bold or be rejected, never softened into generic taste.

### Step 3 — Map to stack recipes
Read `references/recipes.md`. Translate the choices into concrete recipes against the canonical stack
— shadcn/ui + Magic UI + Aceternity / React-Bits, GSAP (ScrollTrigger / SplitText / ScrollSmoother /
Flip) + Lenis, and R3F / Three for WebGL. Each hero / motion choice names the recipe that implements it.

### Step 4 — Emit the directive + rationale
Read `references/ip-ethics.md`. Output the directive JSON with `inspiration[]` (distilled principles +
sources) and a `rationale` tying the choice to the kit. Hand to `site-harvest`, which builds to the
directive at its blueprint/build steps.

## Self-Improvement
- When the user says "never do X": add a MUST NEVER rule immediately.
- When a directive produces a site that lands well: save it to `examples/` as a reference directive.

## Cost Class
Moderate — `SKILL.md` + `references/` (catalog, recipes, selection, ip-ethics) loaded per-step +
`CHANGELOG.md` + an `examples/` directive. No paid calls; pure design judgment + recipe mapping.
