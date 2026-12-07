# Directive schema + stack recipes

## Design-directive JSON (the output)
```json
{
  "archetype": "editorial-asymmetric | bento | swiss-grid | split-screen | full-bleed-immersive | brutalist | magazine",
  "hero": "kinetic-type | webgl-scene | gradient-mesh | image-led | video-led",
  "motion_signature": ["reveal-stagger", "scrub-timeline"],
  "type_system": { "display": "", "body": "", "scale_ratio": "1.25" },
  "color_usage": "high-contrast-mono+accent | duotone | gradient-mesh | dark-luxe",
  "spacing": "generous | dense-editorial | brutalist-tight",
  "webgl": false,
  "stack_recipes": ["see keys below"],
  "inspiration": [{ "source": "Awwwards|Godly|Land-book|FWA|Mobbin|SiteInspire|Refero|Framer-showcase|Webflow-showcase", "principle": "what we borrow", "note": "distilled, not cloned" }],
  "rationale": "why this fits the kit + vibe",
  "fallback_2d": "what renders when reduced-motion or no WebGL"
}
```

> **Sources** — every external source (inspiration allowlist, component libraries, generators, assets)
> lives in one place: `curated-sources.md`. The `inspiration[].source` enum above **is** its section A/B.

## Archetype → canonical-stack recipe
Canonical stack: shadcn/ui + Magic UI + Aceternity / React-Bits · GSAP (ScrollTrigger, SplitText,
ScrollSmoother, Flip) + Lenis · R3F / Three (+ drei, postprocessing) for WebGL.

| Choice | Recipe key | Implementation note |
|---|---|---|
| editorial-asymmetric | `layout:asymmetric-grid` | CSS grid with offset columns; oversized `SplitText` headings |
| bento | `layout:bento` | unequal grid cells; Magic UI bento + hover; `reveal-stagger` |
| swiss-grid | `layout:swiss` | 12-col, hairline borders, no shadows; subtle reveals only |
| split-screen | `layout:split` | sticky left copy / right product; tab crossfade |
| full-bleed-immersive | `layout:fullbleed` | fixed scene layer + floating UI; pair with webgl/video hero |
| brutalist | `layout:brutalist` | mono, hard borders, no radius; marquee + cursor-follow |
| magazine | `layout:reading-column` | sticky TOC scroll-spy + reading column |
| kinetic-type hero | `gsap:SplitText` | per-char/word reveal; respects reduced-motion |
| webgl-scene hero | `r3f:hero-scene` | drei + postprocessing; `frameloop="demand"`; 2D poster fallback. Gen: **shadergradient.co** (`@shadergradient/react` + PNG poster) — see `site-synth/references/asset-generation.md` |
| gradient-mesh hero | `css:mesh + gsap:parallax` | animated blobs + scrub parallax (cheap). Gen: **magicpattern.design** (mesh/blob CSS·SVG) — see `site-synth/references/asset-generation.md` |
| scroll-pinned-story | `gsap:ScrollTrigger pin` | pin + scrub; disable pin on mobile via matchMedia |
| reveal-stagger | `gsap:from stagger` | once-only on `top 85%` |
| scrub-timeline | `gsap:scrub timeline` | section-scoped, scrubbed |

Every directive's `stack_recipes` must use these keys so `site-harvest` can implement them directly.
Confirm exact GSAP/R3F APIs via context7 at build time.
