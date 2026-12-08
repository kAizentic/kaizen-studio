---
id: site-harvest
name: site-harvest
provenance: authored
slug: site-harvest
description: Build a styled multi-section marketing site from a brand_kit.json (produced by brand-teardown) plus optional reference captures of a source site. Use to turn a brand teardown into a website, scaffold a branded landing page, or emulate a site's design in a given brand. Composes with brand-teardown (upstream) and prototype (downstream UI variant exploration).
version: 1.0.0
category: Coding
status: active
hitl_gate: none
tags: [site, build, landing, brand]
inputs:
  - a brand_kit.json + optional references
outputs:
  - a styled multi-section marketing site
tools: [Read, Write, Bash, mcp__playwright, mcp__claude_ai_Netlify]
triggers:
  - build a site from brand kit
  - branded landing page
  - scaffold a site
dependencies: []
composes_with: [brand-teardown, design-patterns, site-synth, og-and-seo, prototype, site-cms, skill-pipeline-sync]
references: [adr-0006]
owner: the operator
last_updated: 2026-07-02
---

# Site Harvest

Turn a brand kit into a real, multi-section marketing site. The kit supplies **tokens + copy**; this skill adds the **experience layer** (layout, motion, product mockups) the kit cannot carry — without inventing claims.

Pipeline: `brand-teardown` (kit) → `design-patterns` (design directive) → **site-harvest** (kit + directive → site) → `prototype` (variants). Orchestrated by `site-synth`.

## Rules

**MUST:**
- Confirm `brand_kit.json` exists before building; if absent, stop and route to `brand-teardown` — **unless** the user explicitly wants a **brand-agnostic effects lab / motion-replication** build (no brand, no claims), which legitimately has no kit. In that mode, skip kit-tracing and source-of-claim rules and build an original design; everything else (craft floor, gates, reduced-motion, loop) still applies. See Step 0.
- Get explicit user approval before any **expensive visual generation** — the v0 handoff, AI image generation, or building batches of UI variants. State the cost and any external data egress, then wait.
- Default to the **fast** path and the canonical stack only: shadcn/ui + Magic UI + GSAP (ScrollTrigger) + Lucide + Lenis.
- Build to the **craft floor** (`references/craft.md`), then run the **SOTA-benchmark iterate loop** (Step 4.5, ADR-0002): a bounded (cap 3), regression-guarded loop driven by the pairwise **SOTA benchmark** (`references/sota-benchmark.md` — build vs a category award exemplar), with the craft rubric + `detect`/axe/Lighthouse as its grounded diagnostic. Keep best-so-far; stop on beat/match-exemplar, no-improvement, or the cap. The automated judge is a signal, not the authority — a still-below-exemplar result is surfaced (interactive) or flagged for human review (afk), never self-declared SOTA.
- Scroll animation uses **GSAP ScrollTrigger** (integrated with Lenis), gated by `gsap.matchMedia()` for reduced motion — never leave content stuck at `opacity: 0`. See `references/gsap-scroll.md`.
- Propose a section blueprint and wait for confirmation before building sections (guided checklist).
- If a **design directive** (from `design-patterns`) is provided, build to it (archetype, hero, motion, type, color); otherwise infer a sensible default and say so.
- Source imagery via free stock (Unsplash/Pexels MCP) + Canva MCP — never fabricated; see `references/assets.md`.
- Trace every visible claim to a `brand_kit.json` field; label inferred copy as inferred.
- Read `references/guardrails.md` before writing the footer / disclaimers.
- **Every run ends by closing the self-improvement loop (Step 9)** — promote recurring lessons and commit the skill repo. Never skip it, even if the user pivots mid-task; if you genuinely can't, say so explicitly.
- In **burn-in / training mode** (the user says "burn-in" / "train the skill" / "feed the loop", or pastes the burn-in template), follow `references/burn-in-mode.md`: state a falsifiable success criterion (surface ≥1 reusable gap and close-or-log it), take an adversarial gap-hunting stance (honest limitations are the deliverable), and **validate every skill change against a positive control before committing — never commit an unvalidated fix**.

**MUST NEVER:**
- Invent metrics, customers, logos, or claims not present in the kit.
- Ship a licensed/paid font; substitute a free face and disclose the substitution.
- Emulate a real brand without a prominent "demo · not affiliated · © original owner" disclaimer.
- Auto-generate sections silently from a raw DOM — propose-and-confirm only.
- Present AI-generated (v0) code as final without review.

## Process

### Step 0 — Resolve inputs & flags
Locate `brand_kit.json`. If missing → stop and tell the user to run `brand-teardown` first. Read its `evidence_notes` and surface licensing flags now (paid fonts, free-tier API terms, third-party brand). Detect an existing Next.js app to build into; otherwise plan a fresh scaffold.

**Burn-in / training mode:** if the run is framed as training the skill, read `references/burn-in-mode.md` now and use the `/grill-me` pass to **pre-resolve the standard forks** (source role, build mode, fidelity-vs-craft priority, cost authorization, scope, success criterion) before building — so the run goes deep rather than discovering them mid-build.

**No-kit / effects-lab mode:** if the user explicitly wants a brand-agnostic build — an effects lab, a motion-replication study, a pure design/animation showcase with no brand and no claims — there is no kit to require. Confirm that's the intent, then proceed: pick an **original** design language (state it), build into a **new route** so any existing branded build is preserved, and skip the kit-tracing / claim-sourcing / disclaimer-for-real-brand rules. The craft floor (4.5), quality gates (6), reduced-motion, and the Step-9 loop **still apply**. (Origin: the `gsap.com/scroll` burn-in, which was a motion study, not a brand.)

**Drop the loop breadcrumb now:** write the skill dir's `.last-run` file (this run's timestamp + the project path) so the Step-9 backstop knows a run is open. e.g. `printf '%s\t%s\n' "$(date -Iseconds)" "$PWD" > ~/.claude/skills/site-harvest/.last-run`.

### Step 1 — Capture reference (only when emulating a real site)
Use the Playwright MCP to capture the source homepage — full-page screenshot + DOM snapshot → `<project>/brand/reference/`. This gives the build visual targets, not just hex codes. Skip for a generic branded page.

**Capture motion, not just the still.** When the source's *motion* matters (scroll-forward sites, award sites), also run **`references/motion-forensics.md`** to emit `brand/reference/motion-spec.json` — a structured record of what actually animates (effect type, pin/scrub/stagger, transform deltas), classified with the `references/animation-taxonomy.md` vocabulary. Run it as a focused Playwright sub-agent so the frame sampling stays out of the main context. This is what makes Step 7's motion fidelity a diff instead of a guess. Free (Playwright only).

**Capture LAYOUT, not just motion.** The skill learns layouts as well as motion. When recreating a real site, also run **`references/layout-forensics.md`** to emit a `layout-spec.json` — section order + roles, each section's grid/structure, the **sticky-wrapper + scrub** wrappers that drive its scroll, and type roles — and map each section to a **`components/INDEX.md`** library entry. This + `motion-spec.json` is what turns "match the layout" into composition instead of a guess.

**Two modes, one library (see `components/INDEX.md`, `references/section-catalog.md`):** the skill is a **site synthesizer**. (a) *Recreate-a-source* — capture `layout-spec.json` + `motion-spec.json`, compose the named library components, match tokens/type. (b) *Synthesize-from-brief* — no source; pick an archetype + components from a `design-patterns` directive, style with the brand kit, bind kit copy. Both **compose from `components/`** rather than hand-authoring sections.

### Step 2 — Establish the design system
Read `references/design-system.md`. Map `visual.palette[]` roles → shadcn theme tokens; substitute any paid font (record it for the footer); download and clean the logo into `public/` (match light/dark variant to its background); derive — and label as derived, not measured — neutrals, spacing, and radius.

### Step 3 — Propose the section blueprint (guided checklist)
Read `references/section-catalog.md`. If a `design-patterns` directive is present, let its **archetype** (bento, editorial-asymmetric, split-screen, …) shape the layout and section structure. From the directive + reference capture (or the default SaaS catalog), propose an ordered section list, each mapped to a kit field. Present:
> "Proposed sections: [list, each → kit field]. Confirm, reorder, or drop any?"

Wait for confirmation before building.

**AFK exception:** when the orchestrator runs `site-synth` in `afk` mode, the blueprint was already
approved up front in the `BUILD-CONTRACT.md` Alignment Gate (`site-synth/references/run-modes.md`).
In that case, use the contract's blueprint and **do not stop to re-confirm** — that's the whole point
of front-loading the judgment. Still pause if a section maps to a gap the contract didn't resolve.

### Step 4 — Build (fast path)
**Compose from the component library first** (`components/INDEX.md`): copy the fitting section components into the project's `app/components/`, set the `--site-*` tokens on an ancestor, and bind copy/items (from the kit in recreate mode, or the brief in synthesize mode). Before hand-authoring anything, also check the **target project's own components** (`app/components/**`, sibling labs in the repo) and — when orchestrated by `site-synth` — the intake **available-parts list** (`site-synth/references/prior-art.md`); only hand-author a section none of these cover. **Use CSS `position:sticky` + ScrollTrigger `scrub`, never GSAP `pin:true`** (FAILURE_LOG 2026-06-18: pin → top cutoff, post-section scroll jump-back, short rollout). When you author a genuinely new reusable section, generalise it back into `components/` (+ an `INDEX.md` row) as part of Step 9. Compose the confirmed sections with the canonical stack, restyled with the brand tokens. Wire copy strictly from the kit. Build to the **craft floor** (`references/craft.md`) — the floor-raising notes now live inline in `design-system.md` (type, color), `section-catalog.md` (composition, hierarchy), and `gsap-scroll.md` (motion taste). Add the experience layer: gradient mesh, product-UI mockups (marked illustrative), and **GSAP scroll animation** (`references/gsap-scroll.md`) — scroll reveals, parallax, count-ups, and per-variant treatments.

**Assets:** source imagery per `references/assets.md` (free stock + Canva, optimized with `sharp`/`svgo`, OG via `@vercel/og`) — labeled illustrative where not real; never fabricate logos/testimonials.

**WebGL hero:** if the directive sets `webgl: true`, build it per `references/webgl-scenes.md` with a **mandatory 2D fallback** (reduced-motion / no-WebGL → 2D, never a blank canvas).

**Optional escalation — high fidelity:** only if the user asks *and* approves the cost/egress (see Rules), follow `references/v0-escalation.md` to hand the kit + screenshots to v0, then import the returned code and re-bind all copy to the kit.

### Step 4.5 — SOTA-benchmark iterate loop
Read `references/sota-benchmark.md` and `references/craft.md`. Run the **bounded iterate loop** (ADR-0002),
free/local, ungated (no paid calls enter it):
1. **Benchmark** — pairwise vs a category award exemplar from `curated-sources.md`, swap-debiased +
   ensembled → verdict (`build ≻/≈/≺ exemplar`) + ranked gaps.
2. **Diagnose** — craft six-dimension scores + impeccable `detect` (static slop) + the **motion de-slop**
   gate (temporal slop — the millisecond tell table, `references/quality-gates.md`) + axe / Lighthouse →
   turn the gaps into **specific, grounded** feedback (never free-form).
3. **Fix** one pass on the top gaps → **re-benchmark**.
Keep **best-so-far**; never ship below a prior. **Stop** on beat/match-exemplar, no-improvement, or the
**3-iteration cap** (research: saturates ~3, degrades at 4). If still `≺ exemplar`, don't self-declare —
surface it (interactive) or flag "below SOTA — human review" in the report (afk). Log every iteration in
`CRITIQUE.md`. Runs **before** the Step-6 gates so they verify the final build.

### Step 4.6 — Inline editing (default, every build)
Make the site **inline-editable** with the `site-cms` editor kit, so its localhost preview *is* a
front-end CMS — click any copy/image in the render and edit in place. Do this on every build (not
just on request):
1. Extract the site's copy into `output/sites/<slug>/site-content.json` (schema: the `site-cms`
   skill's `references/schema.md` — sections with `fields`/`items`, section-relative paths).
2. Run `node "<site-cms>/scripts/install_kit.mjs" <PROJECT> <that site-content.json>` — drops the kit
   into `components/cms/` + `app/api/cms/` and writes `.env.local` (`CMS_CONTENT_PATH`).
3. **Bind copy through the content layer instead of inline literals:** every section component reads
   its copy from `site-content.json` and wraps it in `<Editable path="…">` / `<EditableImage path="…">`;
   wrap the page in `<ContentProvider initial={getContent()} editing>` + `<SiteTheme>` (first) +
   `<ThemePanel>` + `<EditToggle>` with `export const dynamic = 'force-dynamic'`, so the site's colours
   and fonts are editable too (site-cms kit README "Site theme"). (This replaces "wire copy into JSX" from Step 4.)
4. Entrance animations must not hide content while editing: add
   `html[data-cms-editing] .reveal{opacity:1!important;transform:none!important}` and make rAF-based
   reveals visibility-resilient (snap to final state when `document.hidden`; see the kit README).
5. **The local preview always opens at `?edit=1`** — the site is editable on sight.

See the `site-cms` skill for the full recipe; it owns the kit and the content model.

### Step 5 — Explore vs. commit (optional)
If the user wants options rather than one design, hand off to the `prototype` skill (UI branch): N structurally-different variants on one route via `?variant=`, all reading the same kit. Fold the winner back in.

### Step 6 — Verify (on the fixed build)
Read `references/guardrails.md`; build the footer and disclaimers from `evidence_notes`. Run the project build (the **post-Step-4.5 fixed** build) and open the local preview at **`?edit=1`** (inline-editable per Step 4.6), capture a screenshot, and confirm every visible section traces to a kit field. Then run the **quality gates** (`references/quality-gates.md`): axe (no critical/serious a11y violations) + Lighthouse budgets + reduced-motion check — these are the objective **floor**, not the quality signal; a failing gate blocks deploy.

### Step 7 — Fidelity report (reference-only) & self-improve
Read `references/compare-and-critique.md`. **Only when a `brand/reference/` capture exists:** capture the built site (Playwright, scroll first so ScrollTrigger fires), compare to `brand/reference/` on the **fidelity rubric**, and append the scores to `CRITIQUE.md`. This is a **report** — it never triggers a fix (that was Step 4.5's job, ADR-0001). Any recurring, skill-general lessons get folded back in **Step 9** (below), not here.

**Motion fidelity (when a `motion-spec.json` exists):** emit the built site's spec the same way (`references/motion-forensics.md`) and **diff specs** — reference vs built `effect_type` coverage and scrub/pin/stagger attributes — instead of eyeballing the "motion feel" score. Split two things:
- **Coverage = a GATE (not a taste score).** Every source region/interaction from the capture (`motion-spec.json` + `layout-spec.json` + the surface-audit's click/hover items) must have a counterpart in the built spec, or an explicit waiver. A whole effect or interaction **missing** from the rebuild is a defect — the reconstruction residual, and it blocks "done" the way axe/Lighthouse do. This is the reconstruction-oracle discipline (*reconstructive teardown oracle*): rebuild → diff → the residual enumerates what the capture-and-build dropped. It exists because eyeballing "looks about right" is exactly how the footer/parallax got missed on the CMS side.
- **Fidelity SCORE = a report** (how *closely* the present effects match — distance/easing/timing): append to `CRITIQUE.md`, never auto-triggers a fix (that was Step 4.5's job, ADR-0001).

### Step 8 — Deploy (optional, gated) — always offer the live demo URL
**Always offer the live demo URL** at the end of a build as an explicit yes/no option — don't wait to be asked. Outward-facing, so publishing stays gated on explicit approval: on **yes**, follow `references/deploy-netlify.md` to publish a Netlify **preview** URL the user can share on demand (production only if asked), keeping the demo/not-affiliated footer for third-party brands, and record the URL; on **no**, skip and note it. Offering is automatic; publishing needs the approval.

### Step 9 — Close the loop (MUST, every run)
The skill only improves if each run feeds back. Do this before declaring done — even if the user pivoted mid-task.

**Work in the VAULT SOURCE, never the runtime.** `~/.claude/skills/site-harvest/` is a **compiled artifact** — not a git repo, and overwritten by the next `skill-pipeline-sync`. Edits there are silently lost. The authoritative dir is `<vault>/agent-os/Skills/Coding/site-harvest/`; resolve it as `join(<~/.claude/skills/.vault-root>, "agent-os", <this skill's metadata.json `source`>)`. The one file that legitimately lives in the runtime is the `.last-run` breadcrumb (the Stop hook reads it there).

1. **Capture** — confirm this run's findings are written to the project's `CRITIQUE.md` (craft scores, gate results, fidelity report).
2. **Promote** — diff those findings against `FAILURE_LOG.md`. Add an entry for each **new reusable technical trap** or **recurring cross-run gap**. Keep the bar from `references/compare-and-critique.md`: skill-general lessons only, never one-off site nits (those stay in the project `CRITIQUE.md`).
3. **Sync card(s) — AUTO, every run:** if you promoted or changed a `components/` entry (or its `INDEX.md` row), re-emit + sync its Claude Design card per `references/design-sync.md` (`ds:gen <slug>` + `ds:check`, then `DesignSync write_files` that one card). **Push automatically — no per-run approval** (standing user authorization, 2026-07-04); the only blocker is a failing render check (`bad > 0`). A failed push goes in the run summary, never silently skipped. Keeps the **visual** parts-bin catalog in step with the bin so future runs can *see* it. Skip only if no component changed.
4. **Example** — if the build was approved, save a trimmed `examples/<brand>.md`.
5. **Changelog** — add a dated `CHANGELOG.md` line iff any skill file changed.
6. **Rules** — if the user said "never do X", add a MUST NEVER rule immediately.
7. **Sync** — run `skill-pipeline-sync` (`node "<vault>/agent-os/compiler/compile-skills.mjs" all`) to propagate the source edits into the runtime. **Without this the fix never reaches a future run** — it sits in the vault while every invocation keeps loading the old compiled copy. Expect `0 errors` and this skill among the rebuilt; verify the runtime now matches source.
8. **Commit the VAULT** — stage **path-scoped to the skill dir**, never `add -A`: the vault routinely carries a hundred-plus unrelated pending changes, and `-A` would sweep them into your commit. If on the default branch, branch first.
   ```bash
   V=<vault>; git -C "$V" checkout -b skill/site-harvest-<topic>   # if on main
   git -C "$V" add -- "agent-os/Skills/Coding/site-harvest"
   git -C "$V" diff --cached --name-only                            # confirm scope before committing
   git -C "$V" commit -F <message-file>                             # conventional, e.g. learn(site-harvest): …
   ```
   If nothing was worth folding back, **delete `.last-run`** instead of committing.

On success the breadcrumb is stale — the source commit is newer — so the Stop-hook backstop (`scripts/selfimprove-guard.mjs`) stays silent; deleting the breadcrumb also silences it. If you skip this, that hook blocks the stop and reminds you. The hook asks git about the **vault source** (path-scoped), because that is where commits actually land; it **fails closed**, so if it cannot resolve the source it blocks rather than passing. (It queried the runtime dir until 2026-07-16, which is not a repo — so its "closed" branch was unreachable and it blocked unconditionally. See FAILURE_LOG.)

## Self-Improvement
Now enforced as **Step 9** above (a MUST every run), backstopped by the `Stop` hook
`scripts/selfimprove-guard.mjs` (gated on the `.last-run` breadcrumb).

## Cost Class
Moderate — `SKILL.md` + `references/` loaded per-step (design-system, section-catalog, gsap-scroll, animation-taxonomy, motion-forensics, craft, sota-benchmark, webgl-scenes, assets, guardrails, compare-and-critique, quality-gates, deploy-netlify, design-sync, v0-escalation, burn-in-mode) + `CHANGELOG.md` / `FAILURE_LOG.md`. Motion forensics runs as a Playwright sub-agent (free, frame sampling kept out of main context). The craft floor adds no paid cost; the Step-4.5 SOTA-benchmark loop is bounded to **at most 3** iterations, regression-guarded, all free/local (Playwright captures + reasoning — **no paid calls enter the loop**). The v0 escalation and any paid image generation incur external/paid cost and are gated behind explicit user approval.
