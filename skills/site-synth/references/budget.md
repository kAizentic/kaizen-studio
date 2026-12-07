# Budget — cheap-first cost policy

"Cheap synthesizer" is a hard constraint, not a vibe. Default to **free/local**; never silently spend.

## Free / local (default — no approval needed)
- `brand-teardown` extraction (Brandfetch **free tier** ~50/mo; Playwright/static fallbacks).
- `design-patterns`, `prototype`, compare-and-critique — pure reasoning + local Playwright captures.
- `site-harvest` fast path — shadcn/Magic UI/Aceternity, GSAP (free), Lenis, R3F/Three, local build.
- Assets: **Unsplash/Pexels** (free) + **Canva MCP** (per the user's Canva plan) + `sharp`/`svgo`/`@vercel/og`.
- Components: **`21st.dev magic`** MCP (free) — inspiration → builder → refiner → logo_search.
- Quality gates: axe + Lighthouse (local).
- Netlify **free tier** for preview deploys.

## Gated (state cost + get explicit approval before running)
- **v0 / external UI generators** — paid + external data egress.
- **`nanobanana` / paid image-gen MCP** (fal/Replicate/Recraft/Ideogram) — per-image cost; bespoke hero/OG only when nothing free fits.
- **Live deploy** — outward-facing publish (even preview is public).
- **Tailwind Plus / Spline paid / premium fonts** — license cost.

## Excluded
- **Ahrefs MCP** — a paid third-party account; do not use for speculative SEO.

## Per-run cost note
At intake, tell the user: "Default run uses only free/local + your already-connected MCPs (Canva,
Netlify free tier). The only steps that would cost money or publish externally are: [list]. I'll ask
before any of those." Record the actual steps taken + any cost in `SITE-REPORT.md`. In **afk** mode the
authorized gated steps are named up front in `BUILD-CONTRACT.md`; anything not pre-authorized still stops.
