---
id: og-and-seo
name: og-and-seo
provenance: authored
slug: og-and-seo
description: Generate on-page SEO metadata + an OG/social share image + JSON-LD for a built site, sourced from brand_kit.json (no speculative keyword SEO). Use to finalize a site's metadata, add Open Graph / Twitter cards, or a social share image. Composes with site-harvest / site-synth.
version: 1.0.0
category: Writing
status: active
hitl_gate: confirm
tags: [seo, open-graph, metadata, social]
inputs:
  - a built site + brand_kit.json
outputs:
  - on-page SEO metadata, an OG image, and JSON-LD
tools: [Read, Edit, mcp__claude_ai_Ahrefs]
triggers:
  - OG image
  - social share image
  - SEO metadata
  - open graph
dependencies: []
composes_with: [site-harvest, site-synth]
owner: the operator
last_updated: 2026-06-28
---

# OG and SEO

Finalize a synthesized site's discoverability — metadata, a social share image, and structured data —
all sourced from `brand_kit.json`. On-page only; **no keyword/SEO research** here.

Pipeline: `site-harvest` (builds) → **og-and-seo** (finalize metadata) → deploy.

## Rules

**MUST:**
- Trace every metadata value to a `brand_kit.json` field (name, value prop, logo, url, tokens).
- Use the Next.js **Metadata API** (`metadataBase`, `title`, `description`, `openGraph`, `twitter`, canonical); read `references/metadata.md`.
- Render the OG image from kit tokens via `@vercel/og` with the **substituted free font** (not a licensed face); read `references/og-image.md`.
- Emit JSON-LD only with **kit-known** fields; read `references/structured-data.md`.
- For a third-party brand, keep the demo / not-affiliated framing in metadata too — don't impersonate.

**MUST NEVER:**
- Do speculative keyword / SEO research, or wire in the **Ahrefs MCP** (the user's client's account).
- Invent `sameAs`, ratings, review counts, descriptions, or any claim absent from the kit.

## Process

### Step 1 — Read inputs
Load `brand_kit.json` and locate the built Next.js app. Note `target.url` for `metadataBase` / canonical
(or ask). Confirm the demo / not-affiliated status (is this a third-party brand?).

### Step 2 — Metadata
Read `references/metadata.md`. Set `metadata` in `app/layout.tsx` from the kit: title (brand + value
prop), description (`value_prop_*`, not invented), `metadataBase`, `openGraph` (type / site_name / url /
images), `twitter` (summary_large_image), and `alternates.canonical`. Add `robots.ts` / `sitemap.ts` if missing.

### Step 3 — OG image
Read `references/og-image.md`. Add `app/opengraph-image.tsx` using `@vercel/og` `ImageResponse` — brand
background (palette), wordmark / logo, value prop in the substituted font. Reuse it for the Twitter image.

### Step 4 — Structured data
Read `references/structured-data.md`. Inject JSON-LD `Organization` + `WebSite` populated **only** with
kit-known fields (name, url, logo). Omit anything unknown — never pad with invented `sameAs` / ratings.

### Step 5 — Verify
`npm run build` clean; the OG route renders (hit `/opengraph-image`); JSON-LD shape validates; confirm
no metadata value is fabricated and the third-party disclosure (if any) is intact.

## Self-Improvement
- When the user says "never do X": add a MUST NEVER rule immediately.
- Save a shipped metadata + OG set into `examples/` as a reference.

## Cost Class
Moderate — `SKILL.md` + `references/` (metadata, og-image, structured-data) + `examples/` +
`CHANGELOG.md`. No paid calls; the OG image renders locally at build time.
