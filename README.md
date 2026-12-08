# kaizen-studio

Design tools that build a website with Claude and then let you finish it by eye. Show it a site
you like, or describe the one you want, and it builds a working site you own. Then rearrange it,
restyle it and tune its animations on the live page, without writing code.

## What you can do with it

- **Rebuild your own site on a modern stack.** Give it your current website and the workflow
  reliably rebuilds it from scratch as a Next.js site: the layout, the components, and the scroll
  and 3D effects, with a brand template and a brand guide produced along the way. Every component
  it builds can go into a parts library for the next site.
- **Design something new from a brief.** Describe the site you want and it picks a design direction
  and builds that, with SEO metadata and a social share image finished for you.
- **Learn how well-made sites move.** Custom motion forensics study how a page's scroll and 3D
  effects are built and timed, and write up the choreography, so you can design original motion
  with the same craft.
- **Edit the site like a page builder.** Select and arrange sections and components, edit text and
  images in place, choose fonts and set colors, right on the live site in a Claude-connected
  staging environment. Every change can be undone, and earlier versions can be restored.
- **Tune animations by feel.** Point it at an animation in your code and each setting that shapes
  the motion (speed, distance, timing, easing) goes on a slider in a live workbench, played on a
  timeline or tied to scrolling. Drag until it looks right, press Apply, and the values are written
  back into the code. It also flags common animation mistakes that make a page stutter.

## How it works

Three tools that work as one pipeline:

- **Site synthesis** builds a multi-section Next.js site from your existing site or from a brief.
  From an existing site, it reads the brand, layout, components and motion, including scroll-driven
  and WebGL motion, and rebuilds them.
- **The visual builder** runs on the real render of your site, not a canvas copy, and saves every
  change to one file in your repo.
- **Animation rigging configures itself from your code.** It reads a component's props, declares
  the ones that drive motion as variables, and drives the real component through one time-or-scroll
  clock. It flags GSAP motion defects like layout-property animation and easing sprawl, and Apply
  writes the tuned values back to the call site.

The parts:

- **`skills/site-synth/`, `skills/site-harvest/`, `skills/motion-forensics/`, `skills/studio/`** - site
  synthesis. `site-synth` runs the pipeline end to end; `studio` is the entry point for building from
  a brief instead of an existing site. Fonts and artwork it isn't licensed to reuse are swapped for
  free stand-ins, and every swap is disclosed in the footer.
- **`skills/design-patterns/`, `skills/brand-guide/`, `skills/apply-brand/`, `skills/og-and-seo/`,
  `skills/interactive-hero-banner/`** - the design steps site synthesis calls: a design direction,
  a brand guide site, brand application, SEO and share metadata, and a cursor-reactive hero.
- **`skills/site-cms/`** - the visual builder. Click copy or images in the live render to edit them
  in place, drag sections and elements to rearrange them, and set the site's colors and fonts from a
  panel. Every edit is one undo step, everything saves to one `site-content.json`, and a History
  panel restores earlier versions.
- **`skills/animation-rig/`** - a live tuning bench for any animation. It drives the real component
  through a normalized `0→1` clock (time loop or scroll, swappable), auto-wires knobs from the
  component's props, and on **Apply** writes the tune back as call-site props. It never touches the
  component's own defaults.
- **`analyzers/`** - zero-dependency static checks over React/TSX components: motion hygiene,
  prop-to-control inference, and the component's "seam" (the interface a caller changes from outside).

Some components built with these tools:
**[mrmichael-parts-bin.netlify.app](https://mrmichael-parts-bin.netlify.app/)**.

## What's here

| Path | What it is |
|---|---|
| `skills/animation-rig/SKILL.md` | The rig as an agent skill: workflow, rules, and the Apply contract. |
| `skills/animation-rig/templates/rig-bench.html` | The bench UI: scrubbing timeline, knob panel, Time/Scroll playhead, content tracks. |
| `skills/animation-rig/templates/serve.py` | The local write-back server behind Apply (stdlib only). |
| `skills/animation-rig/references/` | The binding model (how props become knobs) and the clock-agnostic runtime. |
| `skills/animation-rig/FAILURE_LOG.md` | Traps that cost real debugging time, and the rules that now prevent them. |
| `analyzers/motion-checks.mjs` | Per-component motion lint: layout-property animation, duration/easing sprawl, uniform scale-to-zero, timer-driven animation, removed focus rings, `will-change` overuse, undecorated canvases. |
| `analyzers/infer-controls.mjs` | Reads a component's props and emits a candidate control manifest (widget kind, value type, unit, range guess). |
| `analyzers/infer-seam.mjs` | Derives the component's token seam (`--site-*` vars) and prop seam, and flags seam smells. |
| `analyzers/controls-schema.ts` | The control-manifest type the inferred manifests target. |
| `skills/site-synth/` | The orchestrator: intake, design direction, build, critique, quality gates, optional deploy. Free and local by default; paid steps ask first. |
| `skills/site-harvest/` | The build engine: section catalog, motion and layout forensics, craft and quality gates, its own ADRs and `FAILURE_LOG.md`. |
| `skills/motion-forensics/` | Scrubs a live page across scroll offsets, detects the animation stack, and narrates the choreography from a filmstrip. |
| `skills/studio/` | The entry point for building from a brief instead of an existing site. |
| `skills/site-cms/editor-kit/` | The inline editor that `scripts/install_kit.mjs` drops into a Next.js app router project. |
| `skills/site-cms/docs/adr/` | Why the editor runs on the real render rather than a canvas board, and how the drag/reorder/undo layer works. |
| `skills/design-patterns/` | Picks a design direction for a brand and a vibe from a catalogue of award-grade archetypes, and emits a buildable directive: layout, hero, motion, type, color. |
| `skills/brand-guide/` | Builds a static brand-guide site from a brand kit: color system, typography, principles, components, logos. Each section renders only when the kit has the data. |
| `skills/apply-brand/` | Applies a full brand identity (neutrals, accents, cycling rules, typography) to any artifact. |
| `skills/og-and-seo/` | On-page SEO metadata, an Open Graph share image and JSON-LD for a built site, taken from the brand kit. |
| `skills/interactive-hero-banner/` | A layered, cursor-reactive hero with a landing reveal, a settle, and idle pointer parallax. |

The site pipeline calls a few skills that aren't in this repo. `brand-teardown` and `site-crawl` are
in [kaizen](https://github.com/kAizentic/kaizen). `frontend-design` and `ui-ux-pro-max` are
third-party skills; install them from their own repos. The component library the pipeline builds
into isn't included either; [the demo site](https://mrmichael-parts-bin.netlify.app/) shows it.

## Quick start

Requires Claude Code, Node 18+ and Python 3 (the rig's write-back server). No npm install.

**Build a site.** Copy the folders under `skills/` into `~/.claude/skills/`, then in Claude Code:

```text
/site-synth https://your-site.com            # rebuild your current site
/studio a portfolio site for a ceramics studio, warm and editorial   # or start from a brief
```

Both run an intake first and ask before any paid step.

**Edit it visually.** Drop the editor into the Next.js project the build produced, then run
`next dev` and click Edit on the page:

```bash
node skills/site-cms/scripts/install_kit.mjs <project-dir> <abs-path-to>/site-content.json
```

**Tune and lint motion.**

```bash
node analyzers/motion-checks.test.mjs                 # 21 paired regression fixtures
node analyzers/motion-checks.mjs path/to/Hero.tsx     # human report; add --json for machines
node analyzers/infer-controls.mjs path/to/Hero.tsx --stdout
node analyzers/infer-seam.mjs path/to/Hero.tsx --stdout
```

The analyzers parse one idiom exactly, `export default function Name({ a = d, ... }: { a?: T; ... })`,
rather than being a general TypeScript parser. Anything outside that shape is flagged, not guessed.

## Two ideas the rig rests on

**The clock is the only thing the rig owns.** Every animation is driven by one normalized `0→1`
value, so swapping a time loop for scroll position is nearly free, and the rig never re-implements
the animation it's tuning. It moves the playhead and nothing else.

**A screenshot of motion is not evidence.** A still of a mid-flight animation is pixel-identical
to one that never started, and a throttled cross-site iframe will freeze a preview while it still
looks composed. The rig verifies motion by sampling computed style and position after a settle
window. `FAILURE_LOG.md` has the two cases that made this a rule.

## Unique Characteristics & Features

### Site synthesis and the builder

**Prompt-to-site generators** ([v0](https://v0.dev), [Lovable](https://lovable.dev),
[Bolt](https://bolt.new)) start from a description. Site synthesis can start from one too, and it
can also start from your live site: it scrubs the page across scroll offsets, detects the animation
stack (GSAP, ScrollTrigger, Lenis, Three.js), and carries the motion over rather than only the
static look. Fonts and artwork it isn't licensed to reuse are swapped for free stand-ins, and every
swap is disclosed in the built site's footer.

**Visual builders** ([Webflow](https://webflow.com), [Framer](https://www.framer.com)) host the site
and keep the design in their own editor. `site-cms` runs on your own Next.js code: you edit the real
render at your dev URL, and every change saves to one `site-content.json` in your repo. There is no
canvas copy of the page to drift from the code.

### The animation rig

**Knob panels** ([Leva](https://github.com/pmndrs/leva), [Tweakpane](https://github.com/cocopon/tweakpane),
[lil-gui](https://github.com/georgealways/lil-gui)) give you live controls, but the tuned values stay
in the browser. Copying them back into code is your job. The rig's Apply writes them for you.

**Timeline editors** ([Theatre.js](https://github.com/theatre-js/theatre)) are built for authoring:
you build the animation in the editor and load its state at runtime. The rig works the other way
round. The animation is already written in code, and the bench only drives its clock and tunes its
props.

**Write-back tools** are the closest relatives, and each makes a different trade:

| | Setup in your component | What gets written | Engine |
|---|---|---|---|
| [tweakr](https://github.com/angelolibero/tweakr) | declare levers with `defineTweaks()` | the literal inside the component | React + Vite |
| [transitions.dev `refine`](https://github.com/Jakubantalik/transitions.dev/tree/main/refine) | none (injected into the running app) | transition timings, by a coding agent | CSS / Motion transitions |
| [loupe](https://github.com/arinze-clinton/loupe-motion) | wrap scenes in a `TimelineProvider` | notes for you or an agent, not code | Framer Motion |
| **animation-rig** | none (knobs are read from existing props) | **call-site props** in a `<Component>.usage.tsx`, never the component's defaults | GSAP, canvas, WebGL; time *or* scroll playhead |

Writing to the call site is deliberate. A component in a library has many callers, and a tune is
almost always about one of them, so it belongs where that caller lives.

**Motion linters.** [react-doctor](https://github.com/millionco/react-doctor) flags layout-property
animation and permanent `will-change` in React (on Motion element props and `element.animate()` calls), and
[stylelint-high-performance-animation](https://github.com/kristerkari/stylelint-high-performance-animation)
does the same for CSS. `motion-checks` reads the vars inside GSAP tween calls (`gsap.to/from/fromTo`),
which neither covers. It also adds per-component duration and easing sprawl, and every check ships
with a legitimate twin it must not flag.

**Prop inference.** [react-docgen](https://github.com/reactjs/react-docgen) (what Storybook uses) is
the general-purpose version of `infer-controls` and handles far more TypeScript. `infer-controls`
parses one component shape exactly and adds what a tuning panel needs on top: units read from prop
names, a range guess, and whether the prop is safe to expose.

## Credits

`analyzers/motion-checks.mjs` takes its central idea, that motion hygiene is greppable, from
[AThevon/genjutsu](https://github.com/AThevon/genjutsu)'s `design-audit` (MIT). The implementation
is a re-authored pass, not a copy.

## License

Source-available, not open source. See [LICENSE](LICENSE).
