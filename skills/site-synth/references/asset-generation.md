# Asset + component generation — wiring the connected libraries

The reason a design-led build feels generic is that components and imagery get hand-rolled instead
of pulled from the libraries you've already connected. This stage makes them **first-class**.
Free-first; gate anything paid (`references/budget.md`). Record provenance in `public/ASSETS.md`
(reuse `site-harvest/references/assets.md` rules — never fabricate, label illustrative).

## Components — check prior art, then `21st.dev magic` MCP (free, default)
**Before generating anything, consume the intake available-parts list (`references/prior-art.md`):**
the `site-harvest` parts-bin, the target project's own components, and past examples. Adapt found parts
(retheme via the `--site-*` token contract; provenance in `public/ASSETS.md`) — run the generation loop
below **only for needs the list left uncovered**.

Use for distinctive section/UI components beyond the shadcn/Magic-UI baseline. The loop:

1. **Inspire** — `mcp__magic__21st_magic_component_inspiration` to browse real-world patterns for
   the section you're building (hero, pricing, bento, testimonial wall, nav). Pull *principles*, not
   a 1:1 copy (carry `design-patterns`' ip-ethics rule).
2. **Build** — `mcp__magic__21st_magic_component_builder` to generate a component from the
   directive's intent + the chosen variant's tokens. Feed it the feeling/mood words and the type/color
   from `design-system/MASTER.md` so it lands on-direction, not on a default.
3. **Refine** — `mcp__magic__21st_magic_component_refiner` to iterate an existing component toward
   the directive (tighten spacing, motion, hierarchy) rather than regenerating from scratch.
4. **Logos** — `mcp__magic__logo_search` for real brand/tech logos when a section legitimately needs
   them (integrations, "as seen in"). Never to imply a fake customer.

Integrate generated components into the `site-harvest` build; keep them in the project's
`components/` parts-bin so `DesignSync` can publish them.

## Generators — produce assets during a build (free)
Standalone tools that *emit* an asset you drop into the build (a background, a type scale),
as opposed to a component library you copy code from. Free; use the export and record
provenance in `public/ASSETS.md`. Pick by what the directive's hero/section needs:

1. **shadergradient.co** — animated WebGL gradient backgrounds. Exports a
   `@shadergradient/react` component + config object (or a static PNG / MP4). Use for a
   `webgl-scene` or atmospheric `gradient-mesh` hero; it sits inside the R3F stack already
   in `design-patterns/references/recipes.md` (`r3f:hero-scene`). **Always ship the 2D
   poster fallback** for reduced-motion / no-WebGL (same rule as `r3f:hero-scene`); prefer
   the exported PNG as that poster.
2. **magicpattern.design** — CSS/SVG background patterns, mesh gradients, blobs, grids.
   Copy the CSS or download SVG/PNG. Use for cheap section backgrounds and textures; feeds
   the `gradient-mesh hero` (`css:mesh`) recipe and any section that wants a non-flat
   ground without a WebGL cost.
3. **spacetypegenerator.com** — modular type + space scale generator. Output is
   `clamp()` / CSS-variable values for a fluid type ramp and spacing steps. Use it to
   populate `type_system.scale_ratio` and the spacing tokens in
   `design-system/MASTER.md` so the scale is intentional, not ad-hoc.

These three are cataloged for humans in `*web design resources*`.

## Imagery — free-first, then the local stack (`nanobanana` is quota-dead)
In order of preference (stop at the first that satisfies the brief).

> **Routing note (2026-08-21).** `mcp__nanobanana` returns `limit: 0` on the free tier (re-probed
> 2026-08-21: `429 ... limit: 0, model: gemini-3.1-flash-image`), so it is **not a working fallback**
> — treat it as unavailable until billing is enabled on the Cloud project. Bespoke generation runs on
> the **local ComfyUI + FLUX stack** instead. A site build is also exactly the case where local is
> correct on confidentiality grounds: a client's unreleased visual direction must not go through
> Google's *Unpaid Services* (their terms: *"Do not submit sensitive, confidential, or personal
> information to the Unpaid Services"*). See the global `CLAUDE.md` image-generation rule and
> `*local image gen comfyui flux stack*`.

1. **Real assets** the user supplied (logo, photos, screenshots).
2. **Pexels** (free) — `site-harvest/scripts/fetch_stock.py "<query>" --download public/stock`
   for backgrounds, lifestyle, abstract textures.
3. **Canva MCP** (already connected, per the user's plan) — `mcp__claude_ai_Canva__generate-design`
   / `export-design` for on-brand graphics, illustrations, and social/OG images that match the
   palette. Good for bespoke-but-cheap vector/branded visuals.
4. **iconify** (`@iconify/react`) for icon breadth.
5. **Local ComfyUI + FLUX — free, unmetered, and the correct path for client work.** For bespoke
   hero imagery, textures, atmospheric backgrounds, or an OG image that nothing free supplies.
   Launch atomically (never any other way):
   `node ~/.claude/hooks/bg-run.mjs --port 8188 --label "ComfyUI" -- powershell -File 'D:\ComfyUI\start-comfyui.ps1'`
   (~20s cold, idempotent), then drive `http://127.0.0.1:8188` (`POST /prompt` -> poll
   `/history/<id>` -> `GET /view`). **Lead with ~704x896 preview sizing and a variant count sized to the request** (more when the direction is open, fewer when pinned; no preset count); full
   resolution only once the composition is agreed. **cfg 1.0 means negative prompts are silently
   ignored** — state every constraint positively. Zero marginal cost, so no approval gate is needed;
   it is a *time* cost (~12-18s/image), not a spend.
6. **`nanobanana` — GATED *and currently unavailable*.** `mcp__nanobanana__generate_image` is the
   quality ceiling for one-of-a-kind visuals, but the free tier is `limit: 0`. If billing is ever
   enabled, it returns as a **paid** step: state the intent and the cost and get explicit approval
   before calling it. Until then, do not route to it and do not treat its failure as a build blocker
   — fall to tier 5.

Label generated visuals as illustrative wherever they stand in for real content.

## Optimization (installs — reuse site-harvest)
`sharp` (responsive `webp/avif`), `svgo` (logos/icons), `@vercel/og`/`satori` (build-time OG from
tokens), `@iconify/react`.

## Output
Optimized assets in `public/` + generated components in `components/`, with provenance (source +
license, real-vs-illustrative) in `public/ASSETS.md`. Reference them from the directive's
hero/section recipes.

> Note: `site-harvest/references/assets.md` carries the same free-first doctrine and points here
> for the `21st.dev magic` + local-ComfyUI wiring, so the libraries are reachable across the whole
> `site-synth` pipeline (both the `clone` and `original` intake heads).
