# Asset sourcing (cheap-first)

Fill the imagery / social-proof gap the critique flagged — **without fabricating** anything. Default
to free + already-connected MCPs; gate anything paid.

## Sources, in order of preference
1. **Brand's own assets** — logo (already downloaded), any real screenshots/photos the user supplies.
2. **Free stock (Pexels)** — run `scripts/fetch_stock.py "<query>" --download public/stock` (reads
   `PEXELS_API_KEY`; saves images + writes `ASSETS.md` attribution). Or add a Pexels MCP (see Setup).
   Licensed + free; use for backgrounds, lifestyle, abstract textures — never to imply a fake customer
   or product.
3. **Canva MCP** (already connected) — generate/compose on-brand graphics, illustrations, social/OG
   images, and export PNG/SVG. Good for bespoke-but-cheap visuals that match the palette.
4. *(gated, optional)* **`nanobanana`** (`mcp__nanobanana__generate_image`) or another paid image-gen
   MCP — bespoke hero imagery / textures / OG, only with explicit approval + cost stated.

## Generative components — `21st.dev magic` MCP (free)
Beyond stock imagery, generate distinctive components instead of hand-rolling them:
`mcp__magic__21st_magic_component_inspiration` (browse patterns) →
`mcp__magic__21st_magic_component_builder` (build from the directive's tokens) →
`mcp__magic__21st_magic_component_refiner` (iterate) → `mcp__magic__logo_search` (real logos).
Full library-wiring doctrine (shared across the site pipeline): `site-synth/references/asset-generation.md`.

## Generation rules (carry site-harvest guardrails)
- **Never fabricate** customer logos, testimonials, product screenshots, or metrics. If the kit lacks
  them, omit the section or use clearly-labeled **illustrative** placeholders (this is the recurring
  gap in `FAILURE_LOG.md`).
- Label generated/illustrative visuals as such; keep real vs. illustrative legible.
- Respect licensing: Unsplash/Pexels per their terms; Canva exports per Canva terms; disclose in the
  footer alongside the font-substitution note.

## Optimization (installs)
- `sharp` — resize/compress raster; generate responsive sizes + `webp/avif`.
- `svgo` — optimize SVGs (logo, icons).
- `@vercel/og` or `satori` — generate the OG/social image from kit tokens at build time.
- `@iconify/react` — icon breadth beyond Lucide when an archetype needs it.

## Setup (Pexels key)
Free key: https://www.pexels.com/api/ . Two ways to wire it:
- **Script (default, auditable):** put the key in the skill's gitignored `.env`
  (`site-harvest/.env` → `PEXELS_API_KEY=...`), then export before running —
  `set -a; source ~/.claude/skills/site-harvest/.env; set +a` (bash) or
  `$env:PEXELS_API_KEY="..."` (PowerShell). `scripts/fetch_stock.py` reads `os.environ`.
- **MCP (optional):** `claude mcp add pexels --env PEXELS_API_KEY=<key> -- npx -y <reviewed-pexels-mcp>`
  (community servers only — review before trusting; no official one). Then call its search tool.

## Output
Place sourced assets in `public/` (optimized), record provenance (source + license) in a short
`public/ASSETS.md`, and reference them from the directive's hero/section recipes.
