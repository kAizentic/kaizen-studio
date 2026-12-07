# Layout forensics — capturing a source site's LAYOUT (not just its motion)

`motion-forensics.md` captures what *moves*. This captures how a source is *built*:
section order, each section's grid/structure, the sticky/scrub wrappers that drive
its scroll behaviour, and the type roles. The output is a **`layout-spec.json`** that
(with `motion-spec.json`) lets the build **recreate** a site faithfully — and feeds the
reusable `components/` library so the skill can later **synthesize** new sites from
the same vocabulary.

**Free.** Playwright MCP only. Run as a focused sub-agent so DOM walking stays out of
the main context; it returns `layout-spec.json` + a short summary.

## When to run
- **Step 1 / Step 3**, when recreating or closely studying a real site (alongside
  `motion-forensics.md`). It is what makes "match the layout" a diff, not a guess.
- Skip for a generic branded page with no emulation target (use `section-catalog.md`).

## The recurring architecture to look for FIRST: sticky-wrapper + scrub
Most scroll-forward / award sites that feel "pinned" are **not** using GSAP `pin`.
They use **CSS `position: sticky; top: 0` on an inner wrapper inside a TALL outer
section**, plus a ScrollTrigger (or IX2 `wf:scroll`) **`scrub`** transform. Detect it:
```js
// per candidate section: a tall outer whose first meaningful child is sticky
getComputedStyle(inner).position === "sticky"      // the held element
outer.offsetHeight > 1.5 * innerHeight             // tall outer drives the scroll
```
Validated on oddlymade.webflow.io: `works-sticky-wrp` (sticky) in an 8100px
`works-wrapper`; `about-sticky-elem` (sticky); `service-header-sticky` (sticky); hero
video grown by a `width`+`y` scrub. Recreate this with the library's `Sticky*`
components — **never** hard GSAP `pin` (FAILURE_LOG 2026-06-18: pin → top cutoff,
post-section jump-back, short rollout).

## Capture procedure (Playwright)
1. Fixed desktop viewport; reduced-motion off.
2. **Section order + roles.** Walk `main`'s section-level children top→bottom; for
   each capture: a role guess (hero / about / services / works / archive / news /
   testimonials / footer / cta), its `scrollHeight`, and its document `top`.
3. **Per-section structure.** Walk 2–3 levels: tag + class + the repeating unit
   (grid? list? rows?), column count, and asymmetry (offset/`is-2nd`/`is-3rd`
   variants, gap placeholders). Note media aspect ratios.
4. **Sticky/scrub wrappers.** Read computed `position` down the tree; record the tall
   outer + sticky inner pairs (above). Cross-reference the `wf:scroll`
   `scrollTriggerConfig` (`start`/`end`/`scrub`) or GSAP timeline from
   `motion-forensics.md` step 2b so the spec carries the actual scroll range.
5. **Type roles.** Sample the computed `font-family`/`size`/`weight`/`transform` of the
   display heading, body, and small labels → a `{display, body, label}` role map +
   coarse scale. (oddlymade: Instrument Serif display + TASA Orbiter body.)
6. **Map sections → library.** For each section name a `components/INDEX.md` entry that
   fits (e.g. works → `StickyScrubGallery`, services → `StickyHeaderList`, hero →
   `StickyGrowMedia`, about → `WordSwapSticky`, archive/news → `ScrubRevealGrid`).

## `layout-spec.json` shape
```json
{
  "url": "https://example.com/",
  "section_order": ["hero","about","services","works","archive","news","footer"],
  "sections": [
    {
      "role": "works",
      "selector": ".works-wrapper",
      "structure": "rows: label · category · year + full-width media band",
      "sticky": { "inner": ".works-sticky-wrp", "outer_vh": 9 },
      "scroll": { "start": "top 120%", "end": "bottom 5%", "scrub": 0.8 },
      "component": "StickyScrubGallery"
    }
  ],
  "type_roles": { "display": "Instrument Serif", "body": "TASA Orbiter", "scale": "..." }
}
```

## Two modes, one library
- **Recreate-a-source:** capture `layout-spec.json` + `motion-spec.json`, then compose
  the named library components and match tokens/type to the source.
- **Synthesize-from-brief:** skip capture; pick an archetype + components from a
  `design-patterns` directive, style them with the brand kit's tokens, bind kit copy.

Either way the build is **composition over hand-authoring** — the components encode the
motion + reduced-motion + a11y that took the burn-ins to get right.
