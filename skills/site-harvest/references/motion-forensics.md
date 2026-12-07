# Motion forensics — capturing a source site's motion

Step 1 captures the *look* of a reference (screenshot + DOM). It does **not** capture the
*motion*, so the Step-7 "motion feel" score was always an eyeball guess. This reference makes
motion capture structured: drive the source URL's scroll with Playwright, sample what actually
moves, and emit a machine-readable **`motion-spec.json`** that the build (Step 4) and the fidelity
report (Step 7) can both reason about.

**Free.** Playwright MCP only — no paid API, no v0. Run it as a focused sub-agent (an `Explore`/
`general-purpose` agent driving the Playwright MCP) so the frame-by-frame sampling stays out of the
main context; the agent returns only the finished `motion-spec.json` + a short summary.

## When to run
- **Step 1**, when emulating a real site whose motion matters (scroll-forward sites, award sites).
  Skip for a generic branded page or a no-kit effects lab with no emulation target.
- **Step 7**, on the *built* site too — emit its spec the same way, then diff specs instead of
  eyeballing two screenshots.

## Enumerate the surface FIRST — the capture checklist + coverage gate
Before the sweep, run **`motion-forensics/scripts/surface-audit.js`** in the page. It enumerates every
scroll trigger, **click/state control**, hover candidate, and media element — the harvest-side analog of
site-cms's coverage audit. Capture is then driven by that list, and the run isn't done until every item is
**accounted for**: a region in `motion-spec.json`, a state in the interaction pass, or an explicit
"not-captured — why" (outbound link, irreversible, canvas-internal, duplicate). This is the gate that stops
the harvest equivalent of "you missed the footer" — a whole effect/interaction silently absent. A low region
count against a non-empty surface = **under-captured**, not "no motion".

## What it captures → `motion-spec.json`
Per detected animated region, an entry:
```json
{
  "url": "https://example.com/",
  "captured_at": "2026-06-17T12:00:00Z",
  "viewport": { "w": 1440, "h": 900 },
  "regions": [
    {
      "selector": "section.hero",
      "effect_type": "pin-scrub",        // from animation-taxonomy.md vocabulary
      "trigger_start_px": 0,             // scrollY where the region begins changing
      "trigger_end_px": 1440,            // scrollY where it stops
      "scroll_distance_vh": 1.2,         // (end-start)/viewport — the DURATION (match this!)
      "value_from": "660px",             // measured value at start (e.g. width 660 / 46vw)
      "value_to": "1320px",              // measured value at end (e.g. width 1320 / 92vw)
      "swap_progress": null,             // for threshold swaps: fraction of section progress (~0.5)
      "scrubbed": true,                  // progress tracks scroll 1:1 (vs. play-once)
      "pinned": true,                    // element holds viewport during the range
      "transform_deltas": { "rotate": 900, "yPercent": 0, "xPercent": 0, "scale": 0 },
      "opacity_delta": [1, 1],
      "stagger_estimate_s": null,
      "easing_guess": "none"             // "none" for scrubbed; eased for play-once reveals
    }
  ],
  "libraries": ["gsap", "ScrollTrigger", "ScrollSmoother"]
}
```

## Capture procedure (Playwright)
1. **Reduced-motion OFF.** `emulateMedia({ reducedMotion: null })`, set a fixed desktop viewport.
2. **Fingerprint the libraries — name non-GSAP engines too.** Read `window.gsap?.version`, look for
   `ScrollTrigger`, `ScrollSmoother`, `Lenis`; **also** detect **Webflow IX2** (`window.Webflow` /
   `[data-w-id]` count) and **Lottie** (`window.bodymovin`/`lottie` / `[data-animation-type=lottie]`).
   Scrape inline `<script>` for `scrollTrigger:` / `pin:` / `scrub:` / `data-speed` / `SplitText`. The
   point of naming IX2/Lottie: a low region count then reads as "engine present, partially captured",
   not "no motion". (Validated: warhol → `Webflow-IX2:35 + Lottie:7`; gsap.com → neither.)
2b. **READ THE SOURCE'S ANIMATION DEFINITIONS FIRST (highest fidelity — do this before trusting any
   sampled deltas).** When the engine exposes its config, the definition gives you the **exact** mechanic,
   timing, easing, stagger, and — critically — the **trigger** (scroll vs hover vs load), which sampling
   routinely gets wrong. Sampling once mislabeled a scroll-scrubbed full-width `width` wipe as a `hover`
   `translateX` panel and cost 3 failed rebuilds (see FAILURE_LOG 2026-06-18).
   - **Webflow IX2:** `fetch()` the page JS bundle(s) (`document.querySelectorAll('script[src]')` →
     the `…/js/webflow.*.js`), search for `Webflow.require("ix2").init(` and the timeline array
     (`{id:"t-…",actions:[{targets:[["wf:class",["work-img"],…]],timing:{position,stagger,ease},
     properties:{"wf:transform":{width:["0%","100%"],x:["0vw","100vw"]…}}}]}`). The interaction list
     maps each timeline to its trigger (`wf:scroll` / `wf:hover` / `wf:load`) and any
     `scrollTriggerConfig`/continuous `MOUSE_X/Y` action (follow-cursors). One fetch on
     `oddlymade.webflow.io` yielded the works scrub, follow-cursor (±50vw/50vh / 500ms), about word-swap,
     marquee (20s linear) and hero grow exactly.
   - **GSAP sites:** read inline + linked scripts for the `gsap.timeline(...).to()` targets, `scrub`,
     `pin`, `stagger`, `ease`. Also grab Lenis config (`lerp`/`duration`/`wheelMultiplier`) for scroll feel.
   - Treat the sampled `motion-spec.json` as a cross-check, **not** the source of truth for the mechanic.
2c. **CAPTURE SCROLL DURATION/DISTANCE — not just *what* animates, but over *how much scroll*.** This is
   a first-class fidelity dimension (a build can use the right effect yet feel wrong because it plays over
   the wrong scroll distance — "the video grows but much too quickly"). For every scrubbed/scroll-driven
   effect, **instrument a sweep**: step `scrollY` through the effect's range, sampling the animated value at
   each step, and record where it **starts** changing, where it **ends**, and the **value range** — as
   absolute px AND as a fraction of the viewport (vh). Examples captured on oddlymade:
   - **Hero video:** rests at **660px (~46vw)**, grows to **1320px (~92vw)** — a full **2×** — over
     scrollY ~125→1260 (**~1130px ≈ 1.2 vh** of scroll), while translating **y 0→~110vh**. (Mine grew too
     fast because it started near-full and a `max-width` cap truncated the grow early on wide screens —
     fix: start small, raise the cap, span the measured distance.)
   - **About swap:** the heading flips at **~50% of the section's scroll progress** (h1 opacity 1→0
     between 44–57%), reverting at ~50% on the way up — a single mid-section threshold, not "near the end."
   - **Works rows:** each row's **collapse shares the exact scroll span as the next row's expansion**
     (IX2: expand at position N·s, contract at N·s+0.61, next expand at (N+1)·s ≈ N·s+0.6 — collapse and
     next-expand coincide). Reproduce by placing `contract[N]` at the SAME timeline position + duration as
     `expand[N+1]`.
   To sample under a smooth-scroll engine, drive real wheel events (or the engine's `scrollTo`) and **settle
   ≥ (engine duration + scrub seconds)** between samples so the scrubbed value catches up (a `scrub` value
   lags). Record these as `start_px`/`end_px` (+ `start_vh`/`end_vh`) and `value_from`/`value_to` in the
   spec; the build then matches the **distance**, not just the effect.
3. **Checkpoint scroll + sample.** Step `scrollY` from 0 → `scrollHeight` in ~40–60px increments. At
   each checkpoint record, for every candidate node, its `getBoundingClientRect()` + computed
   `transform` (decompose the matrix → rotate/scale/translate) + `opacity`. A node whose transform/
   opacity changes **while its document position is held** (rect.top ≈ constant across checkpoints
   despite scrolling) is **pinned**; one whose change tracks scrollY linearly is **scrubbed**; one
   that jumps from 0→1 over a short range is a **play-once reveal**.
4. **Classify** each changing region against `references/animation-taxonomy.md` and fill the entry.
5. **Write** `<project>/brand/reference/motion-spec.json`.

A reference capture script lives at `scripts/capture-motion.mjs` (Playwright; run via the MCP's
`browser_run_code_unsafe` or a node Playwright context). Keep it resilient: canvas/WebGL motion
can't be DOM-sampled — record `effect_type: "canvas-webgl"` and note it's not DOM-replicable.

## Pointer pass — hover/cursor motion (the scroll pass is BLIND to it)
The scroll pass above steps `scrollY` and **fires zero pointer events**, so any motion driven by
hover or mousemove is invisible to it. On many creative/studio sites that's the *signature* motion
(portfolio-card hover reveals, a custom "view project" follow-cursor). After the scroll pass, run a
**pointer pass** (validated on `oddlymade.webflow.io`, where scroll-only captured **0 of 2** pointer
effects):

1. **Custom cursor (`cursor-follow`).** Move the **real** pointer (`page.mouse.move(x,y)`) across
   several viewport points. Find a `position:fixed`/`absolute`, high-z element whose `transform`/
   `left`/`top` tracks the pointer; note whether it opacity-gates over a hot zone. (oddlymade:
   `.view-project-follow-cursor`, opacity 0→1 over the works area, inner translate follows.)
2. **Hover reveals (`hover-reveal`).** For each candidate (`a, [class*=card], [class*=project],
   [class*=work], [class*=portfolio], [class*=thumb]`): **scroll it into view**, snapshot the rest
   transform/opacity of it + descendants, **real-hover** it (`page.hover(sel)`), settle ~250ms,
   snapshot again, diff. Flag a reveal on a meaningful delta (scale > 0.03, |Δtranslate| > 4px,
   |Δopacity| > 0.1, or a clip-path/filter change). (oddlymade `a.work-elem`: hovering slides that
   project's `work-img` ~1134px into frame + lights the cursor.)
3. **Click / state (`click-toggle`) — hover is not the only interaction.** For each `clickTargets` entry
   from the surface audit (accordion, tab, `<details>`, modal/menu opener, carousel arrow, video play):
   scroll into view, snapshot at rest, **real-click** it, settle ~300 ms, snapshot the opened/switched
   state, diff, then **revert** (click again / `Escape`) so the next target starts clean. Emit a region
   with `trigger: "click"` + the state delta. **Dedupe** repeated components (one accordion row) and
   **never** click outbound/irreversible controls (`target=_blank`, cross-origin `href`, send/submit/buy/
   delete) — record those as "not exercised — outbound/irreversible" (still accounted-for at the gate).
4. Emit each as a region with `trigger: "hover"`/`"mousemove"`/`"click"` and the measured delta.

**Pointer-pass traps (all validated this run):**
- **Synthetic `mousemove`/`dispatchEvent` does NOT fire GSAP-driven cursors** — they listen to the
  real `mousemove` (+ internal rAF). A pure-`browser_evaluate` pointer pass **falsely reports "no
  cursor."** Use **real Playwright pointer input** (`page.mouse.move`, `page.hover`).
- **`browser_run_code_unsafe` may be unavailable** (this MCP env errored `__fn__ is not a function`
  on every input shape). Fall back to the MCP's native **`browser_hover`** + ref-targeted
  `browser_evaluate` snapshots, or run the standalone node script (real `page` API). 
- **Overlapping pinned layouts**: stacked rows share coordinates, so only the front 1–2 are hoverable
  ("element outside viewport" on the rest) — hover by index / scroll each into view; don't expect all
  reachable.
- **Auto-detecting a hot-zone-gated follow-cursor is best-effort.** A cursor that only lights over a
  specific zone (e.g. oddlymade's over the gallery) won't show unless you hover *that* zone. The cold
  script (`capture-motion.mjs`) hovers spread-out candidates and tests *combined x+y travel near the
  pointer* (`mean_pointer_dist`), which catches an always-on cursor (validated on `/studio`) but can miss
  a gated one. For a gated cursor, **hover the obvious gallery/work rows yourself** (the guided sub-agent
  pass) — that reliably triggers it.

## Gotchas (see FAILURE_LOG)
- **Fingerprint per-SITE, not per-platform.** "It's Webflow" tells you almost nothing about the motion
  stack. The IX2/Lottie fingerprint (built on warhol-arts) **did NOT generalize**: `oddlymade.webflow.io`
  is a Webflow *shell* whose motion is hand-coded **GSAP 3.15 + ScrollTrigger + SplitText + Lenis**, with
  only **2 incidental `data-w-id`** nodes and **zero Lottie**. Always read the actual fingerprint
  (gsap/ScrollTrigger/ScrollSmoother/Lenis/IX2-count/Lottie-count + inline `pin:`/`scrub:`/`SplitText`)
  before assuming the engine — a low `data-w-id` count on a `.webflow.io` host means "custom GSAP," not
  "no motion."
- **Sample with motion ON, audit a11y with motion OFF.** axe contrast folds live `opacity` into its
  math, so it false-flags mid-tween; the forensics pass (motion on) and the contrast gate
  (reduced-motion) are separate runs.
- Lenis/ScrollSmoother smoothing means a checkpoint reads the *in-flight* value — settle briefly
  (~80–150ms) after each `scrollTo` before sampling, or the deltas lag the scroll position.
- **ScrollSmoother: drive it via its own API, then detect pins as contiguous held runs.** Two traps,
  both validated against gsap.com/scroll:
  1. **`window.scrollTo` does not faithfully position a Smoother page** — Smoother lags each step, so
     per-step screen-tops barely move and a per-pair stability check reads *everything* as held/pinned
     (a blanket false positive — observed: all nodes `held=188/210`). **Drive it lag-free:**
     `const sm = window.ScrollSmoother.get(); sm.scrollTo(y, false)` (the `false` skips smoothing →
     instant jump). Use `sm.scrollTrigger.end` as the scroll max.
  2. A pin is a **sustained contiguous run** where screen-top holds while scroll advances — **not the
     whole page**. Guard: held ≥ ~90% of frames means the page isn't actually scrolling (driver bug),
     not a pin. With proper driving, the gsap.com windmill wrapper `#pin-windmill` reads a held run of
     ~21 frames (~8% of page) = **pinned**; the `data-speed` parallax layers correctly read *not* pinned.
  3. **Pin sits on a WRAPPER, animation on a CHILD.** The pin was on `#pin-windmill`; the 900° rotation
     on its child `#pin-windmill-svg`. Classify per-node — don't expect pin + transform on one element.
- **Lenis: drive its instance when reachable; the `drivenOK` flag is narrow.** Lenis also remaps scroll,
  so drive via `window.lenis.scrollTo(y, { immediate: true })` when the instance is global (on warhol
  it was a local var = unreachable, so we fell back to `window.scrollTo`). A `drivenOK` check (did
  `window.scrollY` move?) **does NOT catch the ScrollSmoother lag** — validated: forcing `window.scrollTo`
  on gsap.com still moved `scrollY`; the *transform* lags, not `scrollY`. So `drivenOK` only flags the
  page **not scrolling at all** (custom/virtual scrollers, unreachable hijack) → `confidence: low`. Don't
  rely on it to detect smoother lag; the reachable-instance driver is what fixes that.
- **Unwrap rotation.** `atan2` wraps at ±180, so a continuous spin caps at ~360 (gsap.com's 900°
  windmill first read as 346°). Keep the decomposed rotate as a **float** (don't pre-round) and sum
  per-step deltas with wrap correction (`if d>180 d-=360; else if d<-180 d+=360`) for true cumulative
  degrees. A finer step (≤ ~viewport/12, 60–80px) still helps general fidelity and keeps per-step
  rotation deltas < 180 so the unwrap stays correct.
- **Batch reveals: snapshot the y=0 from-state, classify by opacity, group by parent.** Jump-scrolling
  fires `toggleActions: play none none none` before you sample, so reading opacity *while passing* an
  item misses its `from` state (reads 1→1). Fix (validated): take the **first sample at `y=0`** — a
  below-fold reveal sits at its un-triggered `opacity:0` there — then flag a reveal where
  `f0.opacity < 0.1 && peakOpacity > 0.9`. **Classify reveals by opacity only**, never by transform
  offset (a transform-y test false-matches parallax layers, which carry a `y` offset at load). Then
  **group ≥3 sibling reveals under one parent into a `batch-stagger`** region. Caveats: widen the
  candidate net to grid/list items (`li, article, [class*=card], [class*=item], [class*=grid] > *`);
  `stagger_spread_px` reads ~0 at coarse steps (a batch fires within one viewport — step finer to
  resolve the sub-second offset); slide-up-only reveals (no opacity change) aren't captured, by design,
  to avoid the parallax false-positive. Treat low `regionCount` on a visibly-animated page as
  "under-captured," not "no motion."

## Reusable sub-agent prompt (paste into an Agent call)
> Drive `<URL>` with the Playwright MCP. Set viewport 1440×900, reduced-motion off. Fingerprint the
> animation libraries (gsap/ScrollTrigger/ScrollSmoother/Lenis). **First run `surface-audit.js` to
> enumerate the scroll/click/hover/media surface — that's your capture checklist and the coverage gate.**
> Step scrollY 0→scrollHeight in ~50px
> increments, settling ~120ms each; at every checkpoint sample each candidate node's rect + computed
> transform (decomposed) + opacity. Classify each changing region using the site-harvest
> animation taxonomy (reveal / pin / scrub / parallax-depth / horizontal / batch-stagger / draw /
> split-text / snap / marquee / count-up / canvas-webgl), inferring pinned vs scrubbed vs play-once
> from how the change relates to scroll. **Then run a pointer pass** (real `page.hover` / `page.mouse.move`,
> NOT synthetic events): detect a custom follow-cursor (`cursor-follow`) and hover-driven reveals
> (`hover-reveal`) the scroll pass cannot see — scroll each candidate into view first. **Then a
> click/state pass** over the surface-audit `clickTargets` (accordions/tabs/details/modals/menus/
> carousels/video): click → snapshot new state → revert; emit `trigger:"click"` regions. Skip
> outbound/irreversible controls. Emit `motion-spec.json` per the schema, **reconcile every surface-audit
> item (captured | not-captured-why) — that residual is the coverage gate**, and return it plus a 5-line
> summary. Do not screenshot every frame.
