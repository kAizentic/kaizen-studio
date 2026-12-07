# Animation taxonomy — scroll effect vocabulary

A shared vocabulary for naming scroll motion, so capture (`motion-forensics.md`), build
(`gsap-scroll.md`), and the fidelity report (`compare-and-critique.md`) all use the same terms.
Each effect: how to **recognize** it from a reference, the canonical **GSAP recipe**, the **reduced-
motion fallback** (mandatory — never a blank/trapped state), and **craft cautions**.

Reference build of every primitive below lives at `examples/gsap-scroll-lab.md` →
`app/components/scroll/` in the site-harvest-testing project.

| effect_type | Recognize it by | GSAP recipe | Reduced-motion fallback | Craft caution |
|---|---|---|---|---|
| **reveal** | element fades/rises once as it enters; doesn't reverse | `gsap.from(el,{opacity:0,y:28,ease:"power2.out"})` + `toggleActions:"play none none none"` | render visible (only set `opacity:0` inside the no-preference branch) | the default everyone reaches for — don't let the whole page be only this |
| **count-up** | number tweens 0→N when in view | tween a proxy `{v:0}`, write `textContent` on update | SSR/render the **final** value | tabular-nums to avoid width jitter |
| **parallax-depth** | layers drift at different rates; background lags | per-layer scrubbed `y`/`yPercent` keyed off `data-speed` | static layers | keep deltas subtle; big parallax reads as jank, not depth |
| **pin** | element holds the viewport while you keep scrolling | `scrollTrigger:{pin:true, end:"+=..."}` | **do not pin** — section scrolls normally | pinning lengthens the page; budget it |
| **scrub** | animation progress tracks the scrollbar 1:1 (scrolls back too) | `scrollTrigger:{scrub:1}` on a timeline, `ease:"none"` | run the end-state static, no scrub | reserve for 1–2 signature moments (craft floor) |
| **horizontal** | vertical scroll moves content sideways, often pinned + snapped | pin + `xPercent:-100*(n-1)` track tween + `snap:1/(n-1)` | **native `overflow-x:auto` strip**, `tabIndex=0`+`role=region`+label (keyboard) | the scrollable fallback MUST be focusable (axe `scrollable-region-focusable`) |
| **batch-stagger** | grid/list items rise in scroll-ordered waves | `ScrollTrigger.batch(items,{onEnter:b=>gsap.to(b,{...,stagger:0.08})})` | items visible (hide only in no-preference branch) | one observer for many — don't make N triggers |
| **draw** | SVG path "writes itself" along scroll | `DrawSVGPlugin`: `gsap.to(path,{drawSVG:"100%",scrub})` | path rendered fully drawn | needs a stroked path; fills don't draw |
| **split-text** | headline reveals by line/word/char | `SplitText` (`mask:"lines"`) + staggered `gsap.from` lines | render plain text, never split, never hidden; split **after** `document.fonts.ready` | over-splitting (per-char on body copy) reads as gimmick |
| **snap** | scroll settles to discrete stops | `scrollTrigger:{snap:...}` — safest **inside** a pinned scrubbed timeline (e.g. horizontal panels) | no snap | page-level scroll-snap fights Lenis — prefer snap within a pinned timeline |
| **marquee** | continuous strip, often speeds up with scroll velocity | infinite `xPercent:-50` loop; modulate `timeScale` by `self.getVelocity()` in a ScrollTrigger `onUpdate` | static single copy, no loop | seamless loop needs duplicated content |
| **scroll-spy** | nav highlights the section in view | one `ScrollTrigger` per section, `onToggle` sets active | nav still works as anchor links | resolve cross-component targets with `getElementById`, not scoped selectors (FAILURE_LOG) |
| **canvas-webgl** | motion lives in a `<canvas>`, not the DOM | R3F/Three per `webgl-scenes.md` | **mandatory 2D fallback**, never a blank canvas | not DOM-replicable from a reference — note and approximate in 2D |
| **lottie** | vector animation in an SVG/canvas Lottie container (`bodymovin`/`lottie-web`, `[data-animation-type=lottie]`) | embed a Lottie JSON (`lottie-web`/`@lottiefiles/react-lottie-player`) or approximate the key moments in 2D/GSAP | render the final frame statically (no autoplay loop) | **not DOM-transform-sampleable** (like canvas-webgl) — forensics flags it `dom_replicable:false`; recreate the *gesture*, don't expect to extract it |
| **hover-reveal** | element changes **on pointer hover/focus, not on scroll** (image slides into frame, caption bar rises, media scales) and **reverses on leave** | `gsap.quickTo(el,"yPercent"\|"xPercent"\|"scale",{duration:0.35,ease:"power3.out"})` bound to `pointerenter`/`pointerleave` **and** `focusin`/`focusout`; seed the from-state with `gsap.set` inside the no-preference branch | render the **revealed/final** state at rest (caption visible, image in frame) — never a hidden from-state; element stays **keyboard-focusable** | must fire on `focus` too (`tabIndex`+`focusin/out`) or it's mouse-only and fails a11y; never hide essential content behind hover. **Position the revealed node with non-transform props** (`inset-y`/flex) — a Tailwind `translate-*` or inline `transform` on the GSAP-animated node gets wiped by GSAP's matrix (displaced box). For a **large panel that wipes in to occupy the row** (vs a tiny floating thumb), clip with an `overflow-hidden` container and slide the **inner** element `xPercent:100→0` — it travels its full width without overflowing the row or clipping the focus ring. **Scroll-only forensics cannot see this** — needs a pointer pass |
| **cursor-follow** | a `position:fixed/absolute`, high-z element (label/disc, e.g. "view project") that **tracks the pointer**; often opacity-gates over a hot zone; the native cursor may be hidden | `const xT=gsap.quickTo(c,"x",{duration:0.4,ease:"power3"}),yT=gsap.quickTo(c,"y",{...}); addEventListener("mousemove",e=>{xT(e.clientX);yT(e.clientY)})`; gate `opacity` on enter/leave of the hot zone | **hide the custom disc entirely; never hide the native cursor.** Gate the whole effect behind `(hover:hover) and (pointer:fine)` + no-preference — never on touch/coarse pointers | hiding the native cursor without the fine-pointer guard traps touch/keyboard/AT users; **only real pointer input triggers it** — synthetic `mousemove` does not (see motion-forensics) |

## Using it
- **Capture (Step 1):** label each region in `motion-spec.json` with an `effect_type` from this table.
- **Build (Step 4):** for each effect the directive/spec calls for, use the recipe + its
  reduced-motion fallback. Every effect is `gsap.matchMedia()`-gated.
- **Fidelity (Step 7):** compare reference vs built `effect_type` coverage + scrub/pin/stagger
  attributes — a structured diff, not "feels about right."
