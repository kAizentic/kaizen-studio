---
id: studio
name: studio
provenance: authored
slug: studio
description: THE default entry for any design-LED web build — invoke automatically (don't wait to be named) whenever the ask is to build, design, or explore a site / landing page / web experience / distinctive UI from a brief rather than a clone source ("make something distinctive", "internal Framer", "design me a site/hero/section", "build a page for X"). Scope guard — this is for BUILD-scale design work; a small in-place tweak to existing UI goes to `frontend-design` / `ui-ux-pro-max` directly, not here. The pipeline lives in `site-synth` as its `original` intake head; this skill routes straight there.
version: 2.0.1
category: Coding
status: active
hitl_gate: none
tags: [design, alias, original, framer]
inputs:
  - a design brief (experience type, audience, feeling) — not a URL to clone
outputs:
  - routes to site-synth (original head)
tools: [Read, Write, Bash]
triggers:
  - build a unique web experience
  - design-led build
  - explore design directions
  - internal Framer
  - make something original
  - distinctive landing page
dependencies: []
composes_with: [site-synth]
references: [adr-0005]
owner: the operator
last_updated: 2026-07-02
---

# Studio — merged into `site-synth`

`studio` is no longer a separate orchestrator. As of 2026-07-02
([ADR-0005](0005-unified-site-orchestrator-and-afk-mode.md)) the design-led pipeline is the **`original`
intake head** of the single `site-synth` orchestrator. This alias exists only so the original-build
triggers still route correctly.

**What to do:** invoke **`site-synth`** and pick the **`original`** head (a design brief / "make
something distinctive" / "internal Framer" — no clone source). That runs the exact former-`studio`
flow: `frontend-design` + `ui-ux-pro-max` → `design-system/MASTER.md` → `design-patterns` →
3-variant exploration (`prototype`) → asset/component generation → `site-harvest` no-kit build →
critique → quality gates → (`og-and-seo`) → (gated deploy) → `SITE-REPORT.md`.

Everything studio used to own now lives in `site-synth`:
- intent intake + the `original` head → `site-synth/references/intake.md`
- asset/component wiring (21st.dev magic, generators, imagery) → `site-synth/references/asset-generation.md`
- the shared spine → `site-synth/references/pipeline.md`
- run modes (interactive vs afk) → `site-synth/references/run-modes.md`

Historical run reports remain under `examples/`.
