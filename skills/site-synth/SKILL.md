---
id: site-synth
name: site-synth
provenance: authored
slug: site-synth
description: The single orchestrator for building a website end-to-end — from a URL/brand (clone head) OR a design brief (original head). Chains intake → (brand-teardown | frontend-design + ui-ux-pro-max) → design-patterns → site-harvest → critique → quality gates → optional Netlify deploy, free/local by default with paid steps gated. Runs interactive (default) or afk (front-load all judgment into one Alignment Gate, then execute autonomously). Use to spin up a branded site, build an original design-led experience, or run a site build AFK.
version: 2.0.0
category: Coding
status: active
hitl_gate: grill
unattended: forbidden
unattended_note: "Ends in an optional Netlify deploy. Even afk mode front-loads judgment into a human Alignment Gate rather than removing it; on a timer there is no gate to front-load into."
tags: [site, orchestrator, synthesize, original, afk, framer]
inputs:
  - a URL/brand (clone), a design brief (original), or a reference
outputs:
  - a full site, end to end, + SITE-REPORT.md
tools: [Read, Write, Bash, mcp__playwright, mcp__claude_ai_Netlify, mcp__nanobanana, cli:comfyui, mcp__magic, mcp__claude_ai_Ahrefs]
triggers:
  - site synth
  - spin up a branded site
  - synthesize a website
  - build a unique web experience
  - design-led build
  - internal Framer
  - make something original
  - build a site afk
references: [adr-0002, adr-0005]
composes_with: [brand-teardown, frontend-design, ui-ux-pro-max, design-patterns, site-harvest, interactive-hero-banner, og-and-seo, prototype, site-cms]
owner: the operator
last_updated: 2026-07-02
---

# Site Synth

The **single orchestrator** for building a website. It **orchestrates** existing skills — it does not
re-implement them — and adds intake, a cheap-first budget, quality gates, and an optional gated deploy.
It replaces the former `site-synth`/`studio` split: one pipeline, **two intake heads**, **two run modes**
([ADR-0005](0005-unified-site-orchestrator-and-afk-mode.md)).

**Two intake heads** (auto-detected, confirmed — `references/intake.md`):
- **`clone`** — a URL / brand / existing `brand_kit.json`; fidelity-to-a-brand. → `brand-teardown` head.
- **`original`** — a design brief, "make something distinctive", "internal Framer"; no clone source.
  → `frontend-design` + `ui-ux-pro-max` → `design-system/MASTER.md`, with a 3-variant exploration.

Both heads converge at `design-patterns` and share one spine (`references/pipeline.md`):
`design-patterns` → (`prototype` variants) → asset/component gen → `site-harvest` → critique →
quality gates → (`og-and-seo`) → (gated deploy) → `SITE-REPORT.md`.

**Two run modes** (`references/run-modes.md`):
- **`interactive`** (default) — the operator is in the loop at each fork (vibe, blueprint, variant, cost).
- **`afk`** — **front-load all judgment into one Alignment Gate**, emit a `BUILD-CONTRACT.md`, get one
  explicit approval, then execute autonomously to a gated build. *Human judgment before AFK execution
  is the quality control — afk moves it earlier, never removes it (the `softdev-workflows` shape).*

The built site is **inline-editable** by default (via `site-harvest` Step 4.6 / the `site-cms`
editor kit): its localhost preview opens at `?edit=1` — click any copy/image in the render to edit
in place, saved to the site's `site-content.json`.

**Pattern:** Pull-Orchestrator Pipeline ([ADR-0002](0002-pull-orchestrator-pipeline-pattern.md)).

## Rules

**MUST:**
- Default to **free/local** tools and already-connected MCPs (Playwright, fetch, Canva, `21st.dev magic`, Netlify, context7). State a per-run budget at intake (`references/budget.md`).
- **Gate every paid or outward-facing step** — the v0 handoff, paid image generation, and live deploy — behind explicit approval with the cost stated. (`mcp__nanobanana` is currently **quota-dead** on the free tier — `limit: 0`, re-probed 2026-08-21 — so bespoke generation falls to the **local ComfyUI stack**; see `references/asset-generation.md`.) In `afk`, gated steps are pre-authorized (or not) in the Build Contract; anything unauthorized still stops.
- **Preserve human judgment before autonomous execution.** In `interactive`, surface each fork as it arises. In `afk`, front-load *all* forks into the Alignment Gate and get one explicit approval of the `BUILD-CONTRACT.md` before building — never run gateless (`references/run-modes.md`).
- Delegate to the sub-skills and pass their outputs forward unchanged (`references/pipeline.md`); don't rebuild what they do.
- **Prior art before new parts** (`references/prior-art.md`): before generating or hand-authoring any component, sweep the reuse surfaces — the `site-harvest` parts-bin, the target project's own components, past `examples/` — and carry the **available-parts list** forward. Adapt what's found; generate only what's uncovered.
- Carry all downstream guardrails: claims trace to the kit/brief, font/licensing disclosure, demo/not-affiliated for third-party brands, distill-not-clone, illustrative labeling.

**MUST NEVER:**
- Run a paid step or publish a deploy without explicit approval (contract pre-authorization counts as approval for the named paid steps only — **never** for deploy).
- Run `afk` without an approved Build Contract, or skip a fork the contract didn't resolve — pause and surface a genuinely new decision instead of guessing.
- Wire in the **Ahrefs MCP** (a paid third-party account) for speculative SEO.
- Fabricate brand content (logos, metrics, testimonials) to fill a gap — flag it instead.

## Process

### Step 0 — Intake (pick head + run mode)
Read `references/intake.md`. **Pick the head:** URL/brand/kit → `clone`; design brief / "make something
original" / "internal Framer" → `original`. Capture **vibe** + **constraints** (`2D-only` / `webgl-ok`,
perf budget, "cheapest possible"). State the budget (free vs gated). **Pick the run mode:** default
`interactive`; if the user wants it hands-off, go `afk` → read `references/run-modes.md`, run the
**Alignment Gate** (a `grill-me` pass that pre-resolves head, vibe, kit gaps, blueprint, variant, and
budget), emit `BUILD-CONTRACT.md`, and get **one** explicit approval before any building. Deploy is never
pre-authorized here.

**Prior-art sweep** (`references/prior-art.md`): still at intake, sweep the reuse surfaces — the
`site-harvest` parts-bin (`components/INDEX.md`), the target project's own `app/components/**`, past
`site-harvest` examples; deeper surfaces (Design cards, sibling projects, vault) only for a named effect
those left uncovered — and emit the **available-parts list** (`need → part → path | uncovered`). It feeds
Step 2c and the Step 3 build; in `afk` it is a `BUILD-CONTRACT.md` section.

### Step 1 — Kit or design-system (head-dependent)
- **`clone`:** invoke `brand-teardown` → `brand_kit.json` (skip if a kit exists; for a bare brief,
  synthesize a minimal kit and confirm gaps).
- **`original`:** invoke `frontend-design` (anti-templated point of view — pin the subject, reject the
  slop defaults) + `ui-ux-pro-max` (palette/font/style/UX-rule selection) → `design-system/MASTER.md` +
  `experience-brief.json`. No teardown.

### Step 2 — Design direction (+ variants)
Invoke `design-patterns` with the kit **or** brief+design-system + vibe → a **design directive**
(archetype, hero, motion, type, color, `inspiration[]` from `design-patterns/references/curated-sources.md`).
Then invoke `prototype` for the **3-variant exploration** — **central to `original`** (operator picks a
direction), optional in `clone`. In `afk`, the direction is already chosen in the contract.

### Step 2c — Asset + component generation
Read `references/asset-generation.md`. **Consume the intake available-parts list first**
(`references/prior-art.md`): adapt found parts (retheme via `--site-*` tokens, provenance recorded) —
then generate **only what the list left uncovered**: the chosen direction's components (`21st.dev magic`)
and imagery **free-first** (Pexels/Canva/iconify), then the **local ComfyUI stack** for bespoke visuals; `nanobanana` is quota-dead and stays gated. Provenance → `public/ASSETS.md`.

### Step 3 — Build
Invoke `site-harvest` to build to the directive (clone: kit-traced; original: no-kit/effects-lab mode),
assets from Step 2c, GSAP, optional WebGL hero with a 2D fallback. For hero-centric experiences invoke
`interactive-hero-banner` (prototype its timing first). In `afk`, the section blueprint is the contract's —
`site-harvest` Step 3 does not stop to re-confirm it.

### Step 4 — Critique + gates
1. **Slop floor** — run the **impeccable design-slop detector** (`npx impeccable detect` — deterministic,
   free/local, no API key; Inter/purple-gradient/nested-card/gray-on-color/bounce-easing tells), fix or waive.
2. **SOTA-benchmark iterate loop** — run `site-harvest`'s Step 4.5 bounded loop
   (`site-harvest/references/sota-benchmark.md` + `craft.md`): pairwise vs a category award exemplar from
   `design-patterns/references/curated-sources.md`, ≤3 regression-guarded iterations, best-so-far. The
   automated judge is a **signal, not the authority** — if the build stays `≺ exemplar`, surface it here
   (interactive) or flag "below SOTA — human review" in the report (afk); never self-declare SOTA.
3. **Floor gates** — `site-harvest` quality gates (axe + Lighthouse + reduced-motion,
   `site-harvest/references/quality-gates.md`). A failing accessibility/perf gate blocks deploy; downgrade
   WebGL → 2D if perf fails.

### Step 5 — Finalize, deploy (optional, gated) + report
Run `og-and-seo` to add metadata + OG image + JSON-LD (third-party brands → `index:false`, omit
Organization; an original experience can carry its own). **Always offer the live demo URL** here as an
explicit yes/no option — don't wait to be asked. State the effort/cost; on **yes**, deploy a Netlify
**preview** (a persistent URL the user can share on demand) via `site-harvest/references/deploy-netlify.md`;
on **no**, skip and note it. Deploy stays gated **even in afk** — offering is automatic, publishing needs
its own approval. Write `SITE-REPORT.md`: head, run mode, inputs, chosen directive, variants explored,
measured-vs-illustrative, gate scores, cost, and URL. Auto-open any HTML report.

## Self-Improvement
- When the user says "never do X": add a MUST NEVER rule immediately.
- Fold recurring cross-run failures (a step that repeatedly misfires) into `FAILURE_LOG.md` + `CHANGELOG.md`.

## Cost Class
Moderate (coordinates Heavy resources) — `SKILL.md` + `references/` (intake, pipeline, run-modes,
asset-generation, budget, prior-art) + `examples/` (a run report) + `CHANGELOG.md` + `FAILURE_LOG.md`.
Free/local by default; bespoke imagery runs on the local ComfyUI stack; `nanobanana`, paid generators, and deploy are gated.
