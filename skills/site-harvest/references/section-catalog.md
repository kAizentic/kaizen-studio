# Section Catalog & Blueprint (guided checklist)

The blueprint is **proposed, then confirmed** — never auto-generated silently from a raw
DOM. If a reference capture exists, read its screenshot/DOM to choose and order sections;
otherwise use the default SaaS order below. Present the list with each section mapped to
its kit field, then wait for the user to confirm/reorder/drop.

## Default SaaS section order

| # | Section | Kit field → content | Notes |
|---|---|---|---|
| 1 | Hero | `positioning.value_prop_stated` (H1) + `value_prop_restated` (sub) + CTA | Brand gradient/mesh bg; logo top-left |
| 2 | Logo strip / social proof | proof points in `positioning.tone[].evidence` | Customer logos are illustrative unless in the kit |
| 3 | Feature bento | `positioning.messaging_themes[]` | Asymmetric grid, not uniform cards |
| 4 | Stats band | quantified claims from `tone[].evidence` | Dark section, glowing numbers |
| 5 | Product mockups / code | inferred visual treatment | **Mark illustrative**; no fake data |
| 6 | Target-buyer band | `positioning.target_buyer` | Dark or accent band |
| 7 | Insights / editorial | `content_angles[]` (+ confidence tag) | Show confidence for transparency |
| 8 | CTA | `value_prop_*` restated | Primary + secondary action |
| 9 | Mega-footer | `target`, `evidence_notes` | Carries all disclaimers (see guardrails) |

## Rules for blueprint selection

- Every section must bind to a kit field. If a candidate section has no kit backing
  (e.g. pricing, testimonials) either **omit it** or fill it only with content the user
  supplies — never fabricate.
- Prefer alternating light ↔ dark section rhythm for visual cadence.
- Map reference sections to this catalog rather than copying a competitor's exact DOM;
  the goal is the brand's *experience language*, not a pixel clone.
- Keep the count tight (6–9). More sections ≠ better; each must earn its place from a
  kit field.

## Composition & hierarchy (raise the floor — see `craft.md`)

- **Spatial composition:** use one consistent spacing scale for section padding and intra-section
  rhythm. Vary section *density* deliberately (a roomy hero vs. a tight stats band) — don't pad every
  section identically. Introduce grid tension: asymmetric splits, offset columns, intentional
  alignment to a grid — not everything centered in a single column.
- **Hierarchy & focus:** each section has one dominant element and one primary action; secondary and
  tertiary content visibly recede (size, weight, color). The hero must make *one* message land, not
  three competing ones.

## Reusable component library (compose, don't hand-author)

The skill carries a growing library of token-driven, brand-agnostic, reduced-motion-safe
section components in **`components/` (see `components/INDEX.md`)**, generalised from real
sites it has recreated. **Prefer composing from the library over hand-writing a section
from scratch:** copy the component into the project's `app/components/`, set the `--site-*`
tokens on an ancestor, and bind copy/items. Current entries cover scroll-forward / editorial
archetypes: `StickyScrubGallery` (selected work), `StickyGrowMedia` (hero), `WordSwapSticky`
(about), `StickyHeaderList` (services), `ScrubRevealGrid` (archive/news), `FollowCursor`.

When you build a genuinely new section worth reusing, **generalise it back into `components/`**
(strip brand specifics → `--site-*` tokens + props) and add a row to `components/INDEX.md`.

## Two modes (both draw on the library)
- **Recreate-a-source:** capture a `layout-spec.json` (`references/layout-forensics.md`) +
  `motion-spec.json` (`references/motion-forensics.md`), map each captured section to a library
  component, and match tokens/type to the source.
- **Synthesize-from-brief:** no source — pick an archetype + components from a `design-patterns`
  directive, style them with the brand kit's tokens, bind kit copy.

## Worked mapping example

See `examples/stripe-brand-demo.md` for a real kit-field → section mapping (Stripe).
