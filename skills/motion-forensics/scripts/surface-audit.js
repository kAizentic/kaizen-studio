// SURFACE AUDIT — the capture checklist + coverage gate for motion-forensics / site-harvest.
//
// The harvest-side analog of site-cms's coverage-audit. Run it in the browser on the SOURCE site
// (Chrome MCP `javascript_tool` / DevTools console) AFTER the page has booted and any entry gate is
// dismissed. It enumerates everything that "does something" — scroll triggers, click/state controls,
// hover candidates, media/canvas — so capture is driven by a CHECKLIST, not by eyeballing. Every
// item it returns must end up accounted for: a region in `motion-spec.json` / a state in
// `interaction-spec.json`, or on an explicit "not-captured — why" list. The residual is what you'd
// otherwise miss (the harvest equivalent of the footer/parallax the CMS pass dropped).
//
// It also reports which dimensions the default passes are BLIND to, so a low count reads as
// "engine present, under-captured" rather than "nothing here".
(() => {
  const vis = (el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return (r.width > 1 || r.height > 1) && s.display !== "none" && s.visibility !== "hidden" && Number(s.opacity) !== 0;
  };
  const sel = (el) => {
    const id = el.id ? `#${el.id}` : "";
    const cls = (el.className || "").toString().trim().split(/\s+/).filter(Boolean).slice(0, 2).map((c) => "." + c).join("");
    return (el.tagName.toLowerCase() + id + cls).slice(0, 64);
  };
  const uniq = (a) => [...new Set(a)];
  const q = (s) => [...document.querySelectorAll(s)].filter(vis);

  // 1. SCROLL triggers — prefer the engine's own registry (exact); else heuristics (approximate).
  let scrollTriggers = [];
  let stSource = "heuristic";
  try {
    const ST = window.ScrollTrigger || (window.gsap && window.gsap.core && window.gsap.core.globals && window.gsap.core.globals().ScrollTrigger);
    if (ST && ST.getAll) {
      stSource = "ScrollTrigger.getAll";
      scrollTriggers = ST.getAll().map((t) => ({
        trigger: sel(t.trigger || (t.vars && t.vars.trigger) || document.body),
        start: Math.round(t.start), end: Math.round(t.end),
        pin: !!t.pin, scrub: t.vars && t.vars.scrub != null ? t.vars.scrub : null,
      }));
    }
  } catch {}
  if (!scrollTriggers.length) {
    // Heuristic net: IX2 (data-w-id), data-speed parallax, reveal/sticky/pin-ish classes.
    scrollTriggers = uniq(q("[data-w-id],[data-speed],[data-scroll],[class*=reveal],[class*=parallax],[class*=sticky],[class*=pin],[class*=scrub]").map(sel));
  }

  // 2. CLICK / STATE targets — the dimension the scroll + hover passes miss ENTIRELY.
  // Class globs use plural/specific stems (`tabs` not `tab`) so they don't match incidental words
  // like `tabular-nums`; roles + aria + details catch the rest.
  const clickSel = "button,[role=button],[role=tab],[role=menuitem],[role=switch],[aria-controls],[aria-expanded],details,summary,[data-toggle],[data-tab],[class*=accordion],[class*=tabs],[class*=modal],[class*=menu],[class*=carousel],[class*=slider],[class*=dropdown],video,audio";
  const clickTargets = uniq(q(clickSel).map(sel));

  // 3. HOVER candidates — links/cards/nav + anything with a real CSS transition/animation.
  const hoverBase = q("a[href],[class*=card],[class*=project],[class*=work],[class*=portfolio],[class*=thumb],[class*=item],nav a,[class*=btn],[class*=button]");
  const hasMotionCss = q("a,button,li,article,figure,[class]").filter((el) => {
    const s = getComputedStyle(el);
    return (s.transitionDuration !== "0s" && s.transitionProperty !== "none") || s.animationName !== "none";
  }).slice(0, 500);
  const hoverCandidates = uniq([...hoverBase, ...hasMotionCss].map(sel)).slice(0, 60);

  // 4. MEDIA / canvas — WebGL/video/Lottie carry motion the DOM can't describe.
  const media = uniq(q("canvas,video,audio,[class*=lottie],[data-animation-type=lottie]").map(sel));

  return JSON.stringify({
    url: location.href,
    scrollRange: document.documentElement.scrollHeight - document.documentElement.clientHeight,
    scrollTriggers: { source: stSource, count: scrollTriggers.length, items: scrollTriggers.slice(0, 40) },
    clickTargets: { count: clickTargets.length, items: clickTargets },
    hoverCandidates: { count: hoverCandidates.length, items: hoverCandidates },
    media: { count: media.length, items: media },
    blindSpots: [
      "click/state (accordions, tabs, modals, menus, video) — needs the interaction pass",
      "hover reveals + follow-cursor — needs the pointer pass (real page.hover, not synthetic)",
      "responsive/breakpoint reflow — single viewport only",
      "canvas/WebGL internals — filmstrip only; not DOM-sampleable",
    ],
  }, null, 1);
})();
