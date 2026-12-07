# IP & ethics — distill, don't clone

> The vetted source allowlist (galleries, showcases, libraries, generators, assets) with per-source
> IP tags lives in `curated-sources.md`. This file is the *rule of record* it points back to.

Award galleries (Awwwards, Godly, Land-book, FWA, Mobbin, SiteInspire, **Refero**) are
**inspiration**, not source material to copy. The value is the *principle*, which is not
protectable; a specific site's bespoke layout, assets, copy, and code are.

**Framer / Webflow showcases** (individual published sites — e.g. unifiersofjapan.framer.website,
oddlymade.webflow.io, trionn.com) are a sharper case of the same rule: a single bespoke site is
*more* identifiable than a gallery aggregate, so the distilled principle must be genuinely abstract
(an archetype + motion signature), never that site's exact hero/grid/assets. Distilled teardowns of
these live in `*web design resources*` with raw captures in
`sources/design-captures/`.

## Rules
- **Distill principles, never clone.** "Oversized kinetic headline + generous negative space + one
  bold accent" is a principle. Reproducing a named site's exact hero, grid, or assets is not allowed.
- **Cite inspiration.** Each `inspiration[]` entry names a source and the *distilled principle*
  borrowed, with a `note: "distilled, not cloned"`. Inspiration is a direction, not an attribution of authorship.
- **No lifted assets.** Never copy fonts (respect licensing — substitute + disclose per site-harvest
  guardrails), images, SVGs, Lottie files, or code from a reference site.
- **Honesty carries over.** The directive must not imply fabricating brand content (copy, logos,
  metrics, testimonials) to fit an archetype — flag a gap instead (see site-harvest `guardrails.md`).
- **Accessibility & perf are non-negotiable.** An archetype that can't meet reduced-motion + perf
  budgets in its target context is the wrong archetype; pick a lighter one or define the fallback.

## When unsure
If a chosen archetype would require copying a specific site to execute, it's too specific — step back
to the principle and implement it from the canonical stack independently.
