// Freeze scroll/GSAP/Lenis motion while editing a motion-heavy site, so every field is visible and
// positionable at rest. It forces `prefers-reduced-motion` to report "reduce" by patching
// window.matchMedia. This works with ZERO per-component change because a well-built motion component
// already gates its animation behind `matchMedia('(prefers-reduced-motion: no-preference)')` and its
// reduced-motion state IS its full at-rest layout — so freezing = rendering that at-rest layout and
// skipping every scroll pin/scrub/reveal.
//
// Opt in via <ContentProvider freezeMotion>. It must be applied BEFORE the sections' effects run, so
// ContentProvider calls it during render (not in an effect). Idempotent; restores native matchMedia
// when turned off. Plain (non-GSAP) sites don't need this — the `data-cms-editing` CSS hook covers
// simple entrance reveals; see the kit README.
let original: typeof window.matchMedia | null = null;

export function installMotionFreeze(on: boolean) {
  if (typeof window === 'undefined') return;
  if (on) {
    if (original) return; // already frozen
    original = window.matchMedia.bind(window);
    const orig = original;
    window.matchMedia = ((q: string) => {
      if (typeof q === 'string' && q.includes('prefers-reduced-motion')) {
        // Force "user prefers reduced motion": the reduce/bare query matches, the no-preference
        // query does not. NB: can't test `includes('reduce')` — the feature name
        // "prefers-reduced-motion" itself contains "reduce", so that matches BOTH queries and the
        // no-preference branch (where motion lives) would still run. Test for no-preference instead.
        return {
          matches: !q.includes('no-preference'), media: q, onchange: null,
          addEventListener() {}, removeEventListener() {},
          addListener() {}, removeListener() {}, dispatchEvent() { return false; },
        } as MediaQueryList;
      }
      return orig(q);
    }) as typeof window.matchMedia;
  } else if (original) {
    window.matchMedia = original;
    original = null;
  }
}
