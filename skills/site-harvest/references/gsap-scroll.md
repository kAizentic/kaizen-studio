# GSAP scroll design

The canonical scroll/animation engine is **GSAP + ScrollTrigger**, smooth-scrolled by **Lenis**.
React integration uses **`@gsap/react`'s `useGSAP`** (auto-cleanup + scoping). GSAP is fully free
(Webflow, 2025 — includes ScrollTrigger/SplitText). Confirm the current API via context7 if unsure.

Install: `npm install gsap @gsap/react` (keep `lenis`; **remove `motion`** — one scroll engine only).
All GSAP plugins are free as of 3.13+ (confirmed 3.15.0): `SplitText` (`gsap/SplitText`), `DrawSVGPlugin`
(`gsap/DrawSVGPlugin`), `MorphSVGPlugin`, `ScrollSmoother` — no Club license. For the **named effect
catalog** (pin, scrub, parallax-depth, horizontal+snap, batch-stagger, draw, split-text, marquee, …),
each with recipe + reduced-motion fallback + craft caution, see **`references/animation-taxonomy.md`**.

## Lenis ↔ ScrollTrigger (mount once, e.g. a `SmoothScroll` client component)
```ts
gsap.registerPlugin(ScrollTrigger);
const lenis = new Lenis({ duration: 1.1, smoothWheel: true });
lenis.on("scroll", ScrollTrigger.update);
const ticker = (t: number) => lenis.raf(t * 1000);
gsap.ticker.add(ticker);
gsap.ticker.lagSmoothing(0);
// cleanup: gsap.ticker.remove(ticker); lenis.destroy();
```
Lenis drives native window scroll, so **no `scrollerProxy` is needed**.

## Reduced motion — MUST gate everything
Wrap animation setup in `gsap.matchMedia()`; only animate under `(prefers-reduced-motion: no-preference)`.
Never set a static `opacity: 0` in CSS that GSAP must clear — reduced-motion users must see content.
Prefer `gsap.from(...)` (only hides while animating) so the no-preference-miss path leaves content visible.
```ts
const mm = gsap.matchMedia();
mm.add("(prefers-reduced-motion: no-preference)", () => {
  gsap.from(el, { opacity: 0, y: 28, duration: 0.7, scrollTrigger: { trigger: el, start: "top 85%" } });
});
return () => mm.revert();
```

## ⚠️ Scoping gotcha (recorded in FAILURE_LOG)
Under `useGSAP(() => {...}, { scope: ref })`, **selector strings are scoped to `ref`** — including
`ScrollTrigger.create({ trigger: "#x" })`. To target elements **outside** the component (e.g. a
table-of-contents scroll-spy hitting page sections), resolve them directly:
`document.getElementById(id)` and pass the element, or omit `scope`. Otherwise GSAP logs
"Element not found" and the trigger silently never fires.

## ⚠️ Transform ownership (recorded in FAILURE_LOG)
`transform` is **one** CSS property — GSAP rewrites the whole matrix each tick, so any Tailwind
`translate-*`/`-translate-*` utility or inline `transform` on the **same element** GSAP animates is
**silently wiped** (e.g. a `-translate-y-1/2` centering vanishes the instant GSAP sets `xPercent`, and the
element jumps out of place). Rule: **let GSAP own the transform.** Position with non-transform props
(`inset-y`, `top`/`bottom`, flex/grid); if you must center *and* GSAP-translate, do both in GSAP
(`gsap.set(el,{xPercent,yPercent:-50})` and keep `yPercent` in the tweens).

## Per-variant treatment catalog
Reusable building blocks (each its own reduced-motion-gated client component):
- **Reveal** — `gsap.from` opacity/`y` on a per-element ScrollTrigger (`start: "top 85%"`, `toggleActions: "play none none none"`).
- **CountUp** — tween a proxy `{v:0}` → target, write `textContent` on update; SSR + reduced-motion render the final value.
- **ParallaxMesh** — `scrub` a decorative mesh `yPercent` against the hero's scroll range.
- **ScrollSpyNav** — one `ScrollTrigger.create` per section (resolved elements, no scope), `onToggle` sets the active link.
- **Entrance timeline / tab crossfade** (single-screen variants) — `gsap.from(".reveal", {stagger})` on mount; `gsap.fromTo` on a state-dependency change.

Map to variants: **scroll layouts** → reveals + parallax + count-up + stagger; **single-screen/app**
→ entrance timeline + state-change crossfades + light ScrollTrigger on the mobile stacked flow;
**editorial** → reveals + count-up + scroll-spy TOC.

## Motion taste (raise the floor — see `craft.md`)
Restraint and choreography beat quantity. Prefer a few well-chosen moves over animating everything.
- Stagger related elements (`stagger: 0.06–0.12`) so a group reads as one gesture, not N twitches.
- Use eased, slightly longer durations (`0.6–0.9s`, `power2/3.out`) over snappy linear pops.
- Reserve `scrub` for one or two signature parallax/pin moments; don't scrub every section.
- Motion should support hierarchy (reveal the primary element first), never compete with it.

## Screenshot note
ScrollTrigger reveals start hidden, so a full-page screenshot must **scroll the page first** (fire
the once-only triggers) before capturing — otherwise below-fold sections shoot blank.
