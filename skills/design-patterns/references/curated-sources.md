# Curated sources — the single allowlist

The one place the site pipeline's external sources live, keyed by **role** and tagged with
**license + IP posture**. Consolidates what used to be scattered across `recipes.md` (the directive
`inspiration[].source` enum), `ip-ethics.md` (gallery list), `site-synth/references/asset-generation.md`
(generators + imagery), `site-harvest/references/assets.md` (assets), and the human catalog
`*web design resources*`. Those files now point here.

**Rule of record:** `design-patterns/references/ip-ethics.md` (distill-don't-clone). Nothing here is
invented — grow it only with vetted sources, and keep the IP tag honest.

## IP tags
- **distill-only** — inspiration; borrow the *principle* (archetype + motion signature), never the
  site's hero/grid/assets/code/copy. A directive `inspiration[].source` **must** be one of these.
- **copy-OK** — permissively licensed component code; copy into the project (verify per-component
  where noted). Distill, don't 1:1 clone a whole page.
- **mcp-generative** — produced on demand via a connected MCP; carry ip-ethics + never-fabricate.
- **asset-license** — stock/generated imagery under the provider's terms; never fabricate proof
  (customers, logos, testimonials, metrics); label illustrative.

---

## A. Inspiration galleries — `inspiration[].source` allowlist (distill-only)
Aggregator galleries. The directive may cite any of these as a source; borrow the principle only.

| Source | What | IP tag |
|---|---|---|
| [Awwwards](https://www.awwwards.com/) | Award gallery | distill-only |
| [Godly](https://godly.website/) | Curated web design | distill-only |
| [Land-book](https://land-book.com/) | Landing-page gallery | distill-only |
| [FWA](https://thefwa.com/) | Award gallery | distill-only |
| [Mobbin](https://mobbin.com/) | Real-app UI/screens reference | distill-only |
| [SiteInspire](https://www.siteinspire.com/) | Curated showcase | distill-only |
| [Refero](https://styles.refero.design/) | UI/screens reference (Mobbin-like) | distill-only |

Directive enum values: `Awwwards | Godly | Land-book | FWA | Mobbin | SiteInspire | Refero | Framer-showcase | Webflow-showcase`.

## B. Distilled showcases — individual sites (distill-only, sharper)
A single bespoke site is *more* identifiable than a gallery aggregate, so the distilled principle
must be genuinely abstract. Full teardowns live in `*web design resources*`;
raw captures in `sources/design-captures/`.

| Source | Type | Distilled into | IP tag |
|---|---|---|---|
| [unifiersofjapan.framer.website](https://unifiersofjapan.framer.website/) | Framer showcase (Tofu Design) | brutalist-editorial / kinetic-type principle (web-design-resources) | distill-only |
| [trionn.com](https://trionn.com/) | Creative-studio (heavy WebGL) | full-bleed-immersive + ember-accent restraint principle | distill-only |
| [oddlymade.webflow.io](https://oddlymade.webflow.io/) | Webflow showcase | **already** → parts-bin (StickyScrubGallery, StackingCards, XrayBlendCopy — `site-harvest/components/INDEX.md`) | distill-only |

---

## C. Component libraries — copy-paste code (copy-OK)
Browsable by intent via `ui-ux-pro-max` (`py scripts/search.py "<intent>" --domain components`,
backed by `data/component-libraries.csv`). **Vendoring rule:** framer-motion libs are copied into
the *project* at build time (install deps), **not** forced into the GSAP `site-harvest` parts-bin;
only pure-CSS uiverse atoms are vendored into the parts-bin.

| Source | Stack / deps | Signature | Reach for it | License |
|---|---|---|---|---|
| [ui.aceternity.com](https://ui.aceternity.com/) | React + Tailwind + framer-motion | Aurora, Beams, Spotlight, Lamp, 3D Card, Bento, Sparkles | High-impact marketing heroes + dramatic backgrounds (canonical in `recipes.md`) | MIT |
| [cult-ui.com](https://www.cult-ui.com/) | React + Tailwind (shadcn-style) + framer-motion | Texture Card, Dynamic Island, Dock, Animated Number, Expandable | Polished SaaS/app micro-interactions next to shadcn primitives | MIT |
| [skiper-ui.com](https://skiper-ui.com/) | React + Tailwind + framer-motion | Scroll Stack Cards, Carousel, Marquee, Text Reveal, Page Transition | Quick framer-motion scroll prototypes (prefer GSAP parts-bin for token-driven scroll) | Free (verify per-component) |
| [uiverse.io](https://uiverse.io/) | HTML/CSS or Tailwind, **no JS** | Buttons, Loaders, Toggles, Inputs, Tooltips, Cards | Small tactile CSS-only atoms, no JS cost (vendored → parts-bin) | MIT |

**Canonical-stack baseline** (named in `recipes.md`, the default build kit — not distilled rows):
[shadcn/ui](https://ui.shadcn.com/) · [Magic UI](https://magicui.design/) · [React-Bits](https://reactbits.dev/) — all MIT / copy-OK.

## D. Generative components — MCP (mcp-generative, free)
`21st.dev magic` MCP — distinctive components beyond the shadcn/Magic-UI baseline. Loop:
`mcp__magic__21st_magic_component_inspiration` → `…_builder` → `…_refiner` → `mcp__magic__logo_search`
(real logos only; never to imply a fake customer). Doctrine: `site-synth/references/asset-generation.md`.

---

## E. Generators — emit an asset during a build (asset-license, free)
Standalone tools that *produce* a background / gradient / type scale. Catalog home:
`site-synth/references/asset-generation.md`.

| Source | Emits | Feeds recipe | License |
|---|---|---|---|
| [shadergradient.co](https://shadergradient.co/) | Animated WebGL gradient bg → `@shadergradient/react` + config, or PNG/MP4 | `webgl-scene` / atmospheric hero (`r3f:hero-scene`); PNG = reduced-motion poster | Free |
| [magicpattern.design](https://www.magicpattern.design/) | CSS/SVG patterns, mesh gradients, blobs | `gradient-mesh` hero (`css:mesh`), cheap section textures | Free / freemium |
| [spacetypegenerator.com](https://spacetypegenerator.com/) | Modular type + space scale → `clamp()` / CSS vars | `type_system.scale_ratio` + spacing tokens in `design-system/MASTER.md` | Free |

## F. Imagery / assets — free-first (asset-license)
Order of preference; stop at the first that satisfies the brief. Never fabricate proof; label
illustrative. Provenance → `public/ASSETS.md`.

| Source | Use | Gate | License |
|---|---|---|---|
| Brand's own assets | Real logo / photos / screenshots the user supplies | — | user-owned |
| [Pexels](https://www.pexels.com/) | Free stock — backgrounds, lifestyle, textures (`site-harvest/scripts/fetch_stock.py`) | free | Pexels terms |
| Canva MCP (`mcp__claude_ai_Canva__*`) | On-brand graphics, illustrations, social/OG images | free (connected) | Canva terms |
| [iconify](https://iconify.design/) (`@iconify/react`) | Icon breadth beyond Lucide | free | per icon-set |
| `nanobanana` (`mcp__nanobanana__generate_image`) | Bespoke hero/texture/OG when nothing free fits | **GATED — approval + cost first** | generated |

---

## How a build reaches these
1. `ui-ux-pro-max --domain components "<intent>"` → recommends a **library (C)**.
2. `site-synth/references/asset-generation.md` → a **generator (E)** or **MCP component (D)**.
3. `design-patterns` directive cites an **inspiration source (A/B)** + the distilled principle.
4. `site-harvest` builds — vendors CSS atoms from `components/`, copies framer-motion libs into the
   project, pulls **assets (F)** — then Step 4's slop detector + quality gates lint the output.
