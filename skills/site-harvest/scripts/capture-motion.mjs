#!/usr/bin/env node
// capture-motion.mjs — motion forensics for a source URL.
// Drives the page's scroll with Playwright, samples per-node transform/opacity
// deltas at checkpoints, classifies each changing region, and writes motion-spec.json.
//
// Usage: node scripts/capture-motion.mjs <url> [outfile] [stepPx]
//   node scripts/capture-motion.mjs https://gsap.com/scroll/ ./brand/reference/motion-spec.json 60
//
// Requires Playwright available (the project's, or `npx playwright install chromium`).
// This is the standalone form of the recipe in references/motion-forensics.md; the same
// logic can run inside the Playwright MCP via browser_run_code_unsafe.

import { chromium } from "playwright";
import { writeFileSync, mkdirSync } from "node:fs";
import { dirname } from "node:path";

const url = process.argv[2];
const outfile = process.argv[3] || "./motion-spec.json";
if (!url) {
  console.error("usage: node capture-motion.mjs <url> [outfile]");
  process.exit(1);
}

// Step caps scrub fidelity: too coarse and a large scrubbed transform undersamples (gsap.com's
// 900° windmill read as 346° at ~150px steps). Keep it ≤ ~viewport/12; for tall pages prefer a
// fixed small step over scrollHeight/N. Override via argv[4].
const STEP = Number(process.argv[4]) || 60; // px between scroll checkpoints
const SETTLE = 120; // ms to let smoothing (Lenis/ScrollSmoother) catch up

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
await page.emulateMedia({ reducedMotion: null });
await page.goto(url, { waitUntil: "networkidle" });

// 1. Fingerprint animation libraries.
const libraries = await page.evaluate(() => {
  const libs = [];
  if (window.gsap) libs.push("gsap" + (window.gsap.version ? "@" + window.gsap.version : ""));
  if (window.ScrollTrigger || window.gsap?.core?.globals?.().ScrollTrigger) libs.push("ScrollTrigger");
  if (window.ScrollSmoother) libs.push("ScrollSmoother");
  if (window.Lenis || window.lenis) libs.push("Lenis");
  // Non-GSAP engines the DOM-transform sampler only partially covers — name them so a low region
  // count reads as "engine present, partially captured", not "no motion":
  const ix2 = document.querySelectorAll("[data-w-id]").length;
  if (window.Webflow || ix2) libs.push("Webflow-IX2:" + ix2 + " (interaction engine; partial coverage)");
  const lottieCount = document.querySelectorAll("[data-animation-type=lottie]").length;
  if (lottieCount || window.lottie || window.bodymovin) libs.push("Lottie:" + lottieCount + " (vector; NOT DOM-sampleable)");
  const scripts = [...document.scripts].map((s) => s.textContent || "").join("\n");
  if (/data-speed/.test(scripts) || document.querySelector("[data-speed]")) libs.push("data-speed");
  if (/SplitText/.test(scripts)) libs.push("SplitText");
  return [...new Set(libs)];
});

// 2. Tag candidate nodes and sample them across a full scroll pass.
const samples = await page.evaluate(
  async ({ STEP, SETTLE }) => {
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const decompose = (m) => {
      // 2D matrix(a,b,c,d,e,f) → rotate/scale/translate
      const match = /matrix\(([^)]+)\)/.exec(m);
      if (!match) return { rotate: 0, scaleX: 1, scaleY: 1, x: 0, y: 0 };
      const [a, b, c, d, e, f] = match[1].split(",").map(parseFloat);
      return {
        rotate: (Math.atan2(b, a) * 180) / Math.PI, // keep float; unwrapped later
        scaleX: +Math.hypot(a, b).toFixed(3),
        scaleY: +Math.hypot(c, d).toFixed(3),
        x: Math.round(e),
        y: Math.round(f),
      };
    };
    // candidates: sections + anything with a transform/opacity worth watching
    // Wide net: include grid/list items so batch-reveal cards are candidates, not just sections.
    const nodes = [...document.querySelectorAll("section, [data-speed], svg, h1, h2, .panel, li, article, [class*=card], [class*=item], [class*=tile], [class*=batch], [class*=grid] > *, [class*=wrap], [class*=flair]")].slice(0, 240);
    const series = nodes.map(() => []);
    // Driver, best-effort: ScrollSmoother and Lenis remap/lag window.scrollTo, so drive via their own
    // instance when reachable (Smoother: sm.scrollTo(y,false); Lenis: lenis.scrollTo(y,{immediate})).
    // IMPORTANT: a `drivenOK` check on window.scrollY does NOT catch the ScrollSmoother *lag* — scrollY
    // tracks fine there; the smoother TRANSFORM lags (that's why we drive via sm.scrollTo). drivenOK
    // only catches the page NOT MOVING AT ALL (custom/virtual scrollers / unreachable hijack), which
    // makes pin/parallax detection unreliable → flag the spec low-confidence. (Validated: forcing
    // window.scrollTo on gsap.com still moved scrollY, so drivenOK stayed true there.)
    const sm = window.ScrollSmoother?.get?.();
    const lenis = window.lenis && typeof window.lenis.scrollTo === "function" ? window.lenis : null;
    const driver = sm ? "ScrollSmoother" : lenis ? "Lenis" : "window.scrollTo";
    const setScroll = (y) => {
      if (sm) sm.scrollTo(y, false);
      else if (lenis) lenis.scrollTo(y, { immediate: true });
      else window.scrollTo(0, y);
    };
    const h = sm?.scrollTrigger?.end ?? document.documentElement.scrollHeight;
    let moved = 0, prevY = 0, steps = 0;
    for (let y = 0; y <= h; y += STEP) {
      setScroll(y);
      await sleep(SETTLE);
      if (Math.abs(window.scrollY - prevY) > 5) moved++;
      prevY = window.scrollY;
      steps++;
      nodes.forEach((n, i) => {
        const s = getComputedStyle(n);
        const r = n.getBoundingClientRect();
        series[i].push({ y, top: Math.round(r.top), t: decompose(s.transform), o: +parseFloat(s.opacity).toFixed(2) });
      });
    }
    const drivenOK = steps > 0 && moved > steps * 0.5;

    // Lottie is vector motion drawn inside SVG/canvas — NOT DOM-transform-sampleable (like canvas-webgl).
    // Emit each as an effect_type:"lottie" region flagged not-replicable, rather than under-capturing.
    const lottieRegions = [...document.querySelectorAll("[data-animation-type=lottie]")].slice(0, 20).map((el) => ({
      selector: el.tagName.toLowerCase() + "." + (el.className?.toString?.().trim().split(/\s+/)[0] || ""),
      effect_type: "lottie",
      dom_replicable: false,
      note: "vector animation (Lottie) — approximate in 2D or embed the Lottie JSON",
    }));

    const regionFrames = nodes.map((n, i) => {
      const p = n.parentElement;
      return {
        selector: n.tagName.toLowerCase() + (n.className?.toString ? "." + n.className.toString().trim().split(/\s+/)[0] : ""),
        // parent signature lets the classifier group sibling reveals into a batch-stagger
        parentSig: p ? p.tagName.toLowerCase() + "." + (p.className?.toString?.().trim().split(/\s+/)[0] || "") : "root",
        frames: series[i],
      };
    });
    return { regionFrames, drivenOK, driver, lottieRegions };
  },
  { STEP, SETTLE },
);

const { regionFrames, drivenOK, driver, lottieRegions } = samples;

// 2b. POINTER PASS — hover/cursor motion the scroll pass is structurally blind to.
// The scroll pass fires zero pointer events, so a custom follow-cursor and hover-reveals (often a
// studio site's signature) go uncaptured. Drive REAL pointer input here — synthetic mousemove does
// NOT trigger GSAP cursors (validated: oddlymade's cursor only moved under page.mouse.move). Best-
// effort + resilient: overlapping pinned rows aren't all hoverable; skip the unreachable ones.
const snapNode = (sel) =>
  page.evaluate((sel) => {
    const root = document.querySelector(sel);
    if (!root) return null;
    const nodes = [root, ...root.querySelectorAll("*")].slice(0, 60);
    let best = { tx: 0, ty: 0, sx: 1, o: 1, mag: -1 };
    for (const n of nodes) {
      const cs = getComputedStyle(n);
      const m = /matrix\(([^)]+)\)/.exec(cs.transform);
      let tx = 0, ty = 0, sx = 1;
      if (m) { const p = m[1].split(",").map(parseFloat); sx = Math.hypot(p[0], p[1]); tx = p[4]; ty = p[5]; }
      const mag = Math.abs(tx) + Math.abs(ty) + Math.abs(sx - 1) * 200;
      if (mag > best.mag) best = { tx, ty, sx: +sx.toFixed(3), o: +cs.opacity, mag };
    }
    const cls = root.className?.toString?.().trim().split(/\s+/)[0] || "";
    return { sel: root.tagName.toLowerCase() + (cls ? "." + cls : ""), rootO: +getComputedStyle(root).opacity, ...best };
  }, sel);

const pointerRegions = [];
try {
  // Tag candidate hover targets. (Cursor candidates are tagged LATER, after activating the
  // hot zone — opacity-gated follow-cursors are 0-size/hidden at rest, so a rest-time scan
  // with `offsetWidth > 0` misses them. Validated: oddlymade's cursor was invisible to a
  // rest scan + arbitrary-viewport sweep; activating + sweeping candidate centers finds it.)
  await page.evaluate(() => {
    [...document.querySelectorAll("a, [class*=card], [class*=project], [class*=work], [class*=portfolio], [class*=thumb], [class*=tile]")]
      .filter((el) => el.offsetWidth > 0 && el.offsetHeight > 0)
      .slice(0, 30)
      .forEach((el, i) => el.setAttribute("data-mf-hover", i));
  });

  // Custom cursor (cursor-follow): the scroll pass parks the page at the bottom, so raw
  // mouse.move to computed centers misses the hot zone. Drive it via `page.hover` on real
  // candidates (auto-scrolls them in + parks the pointer on them); sample the cursor relative
  // to each element's ACTUAL on-screen center. A follow-cursor sits near the pointer and tracks
  // it — the mean pointer-distance test rejects parallax/static nodes that merely move.
  const hoverCount0 = await page.evaluate(() => document.querySelectorAll("[data-mf-hover]").length);
  // Spread the probe across ALL candidates (the first few are usually nav/header links; a
  // hot-zone-gated cursor only lights over the gallery rows further down the list).
  const nProbe = Math.min(hoverCount0, 8);
  const probeIdx = [...new Set(Array.from({ length: nProbe }, (_, k) => Math.floor((k * hoverCount0) / nProbe)))];
  let activated = false;
  for (const i of probeIdx) {
    try { await page.hover(`[data-mf-hover="${i}"]`, { timeout: 800 }); activated = true; break; } catch { /* unreachable */ }
  }
  if (activated) {
    await page.waitForTimeout(160);
    await page.evaluate(() => {
      [...document.querySelectorAll("body *")]
        .filter((el) => {
          const s = getComputedStyle(el);
          return (s.position === "fixed" || s.position === "absolute") && (+s.zIndex || 0) >= 2 && el.offsetWidth < 600;
        })
        .slice(0, 40)
        .forEach((el, i) => el.setAttribute("data-mf-cursor", i));
    });
    const cursorTrack = {};
    for (const i of probeIdx) {
      try { await page.hover(`[data-mf-hover="${i}"]`, { timeout: 800 }); } catch { continue; }
      await page.waitForTimeout(140);
      const snap = await page.evaluate((hi) => {
        const target = document.querySelector(`[data-mf-hover="${hi}"]`);
        const tr = target.getBoundingClientRect();
        const out = { mx: tr.left + tr.width / 2, my: tr.top + tr.height / 2, nodes: {} };
        document.querySelectorAll("[data-mf-cursor]").forEach((el) => {
          const r = el.getBoundingClientRect();
          const cls = el.className?.toString?.().trim().split(/\s+/)[0] || "";
          out.nodes[el.getAttribute("data-mf-cursor")] = { sel: el.tagName.toLowerCase() + (cls ? "." + cls : ""), cx: r.left + r.width / 2, cy: r.top + r.height / 2, o: +getComputedStyle(el).opacity };
        });
        return out;
      }, i);
      for (const k in snap.nodes) (cursorTrack[k] ??= []).push({ mx: snap.mx, my: snap.my, ...snap.nodes[k] });
    }
    for (const k in cursorTrack) {
      const t = cursorTrack[k];
      if (t.length < 3) continue;
      const range = (a) => Math.max(...a) - Math.min(...a);
      const meanDist = t.reduce((s, p) => s + Math.hypot(p.cx - p.mx, p.cy - p.my), 0) / t.length;
      // follows = center stays near the pointer AND moves with it (combined x+y travel, since
      // vertically-stacked rows barely change x); rejects static/parallax nodes (large meanDist).
      const travel = range(t.map((p) => p.cx)) + range(t.map((p) => p.cy));
      const follows = meanDist < 200 && travel > 80;
      if (!follows) continue;
      const os = t.map((p) => p.o);
      pointerRegions.push({
        selector: t[0].sel,
        effect_type: "cursor-follow",
        trigger: "mousemove",
        measured_delta: { mean_pointer_dist_px: Math.round(meanDist), center_x_range: Math.round(range(t.map((p) => p.cx))), opacity_gated: range(os) > 0.4, opacity_range: [+Math.min(...os).toFixed(2), +Math.max(...os).toFixed(2)] },
      });
    }
  }

  // Hover reveals: scroll each candidate into view (page.hover does), snapshot rest→hover, diff.
  const hoverCount = await page.evaluate(() => document.querySelectorAll("[data-mf-hover]").length);
  const hoverBySel = new Map();
  for (let i = 0; i < hoverCount; i++) {
    const sel = `[data-mf-hover="${i}"]`;
    const rest = await snapNode(sel);
    if (!rest) continue;
    try {
      await page.hover(sel, { timeout: 800 });
    } catch {
      continue; // overlapping/offscreen pinned row — not reachable (documented trap)
    }
    await page.waitForTimeout(260);
    const hov = await snapNode(sel);
    await page.mouse.move(4, 4); // leave
    if (!hov) continue;
    const dtx = Math.abs(hov.tx - rest.tx), dty = Math.abs(hov.ty - rest.ty);
    const dsc = Math.abs(hov.sx - rest.sx), dop = Math.abs(hov.o - rest.o) + Math.abs(hov.rootO - rest.rootO);
    if (!(dsc > 0.03 || dtx > 4 || dty > 4 || dop > 0.1)) continue;
    const delta = { translateX: Math.round(hov.tx - rest.tx), translateY: Math.round(hov.ty - rest.ty), scale: +(hov.sx - rest.sx).toFixed(3), opacity: +dop.toFixed(2) };
    const prev = hoverBySel.get(rest.sel);
    // keep the strongest delta per selector class; count siblings
    const strength = (d) => Math.abs(d.translateX) + Math.abs(d.translateY) + Math.abs(d.scale) * 200 + d.opacity * 100;
    if (!prev) hoverBySel.set(rest.sel, { selector: rest.sel, effect_type: "hover-reveal", trigger: "hover", measured_delta: delta, count: 1 });
    else { prev.count++; if (strength(delta) > strength(prev.measured_delta)) prev.measured_delta = delta; }
  }
  pointerRegions.push(...hoverBySel.values());
} catch (e) {
  pointerRegions.push({ effect_type: "pointer-pass-error", note: String(e && e.message ? e.message : e) });
}

// 3. Classify each region from its sample series.
const regions = [];
const revealRegions = []; // collected for batch-stagger grouping below
for (const { selector, parentSig, frames } of regionFrames) {
  const f0 = frames[0], fN = frames[frames.length - 1];
  const maxO = Math.max(...frames.map((f) => f.o)); // peak opacity across the pass
  const rotated = Math.abs(fN.t.rotate - f0.t.rotate) > 15;
  const scaled = Math.abs(fN.t.scaleX - f0.t.scaleX) > 0.1;
  const movedX = Math.abs(fN.t.x - f0.t.x) > 20;
  const movedY = Math.abs(fN.t.y - f0.t.y) > 20;
  // f0 is the y=0 snapshot — a below-fold reveal sits at its un-triggered opacity:0 from-state there,
  // so comparing f0 against the PEAK opacity catches reveals that jump-scrolling would otherwise miss.
  const fadedIn = f0.o < 0.1 && maxO > 0.9;
  const changes = rotated || scaled || movedX || movedY || fadedIn;
  if (!changes) continue;
  // pinned: screen-top holds for a SUSTAINED CONTIGUOUS run while scroll advances — a real pin
  // *window*, not the whole page. Works for native pins AND ScrollSmoother (provided you drove it via
  // its own api above). Whole-page "held" (≥90%) means the page never actually scrolled (driver bug),
  // not a pin → guard against it. NB: the pin often sits on a WRAPPER while the animated transform
  // (rotate/scale) sits on a CHILD — classify them per-node, don't expect both on one element.
  let run = 0, heldRun = 0;
  for (let j = 1; j < frames.length; j++) {
    const dY = Math.abs(frames[j].y - frames[j - 1].y) || 1;
    const dTop = Math.abs(frames[j].top - frames[j - 1].top);
    if (dTop / dY < 0.2) { run++; heldRun = Math.max(heldRun, run); } else run = 0;
  }
  const heldFrac = heldRun / (frames.length - 1);
  const pinned = heldRun >= 4 && heldFrac < 0.9;
  // cumulative unwrapped rotation (atan2 wraps at ±180; a 900° spin needs unwrapping, else it caps ~360)
  let cumRot = 0;
  for (let j = 1; j < frames.length; j++) {
    let d = frames[j].t.rotate - frames[j - 1].t.rotate;
    if (d > 180) d -= 360; else if (d < -180) d += 360;
    cumRot += d;
  }
  const rotatedBig = Math.abs(cumRot) > 90;
  // scrubbed: transform varies smoothly across many frames (not a 0→1 step)
  const movingFrames = frames.filter((f, i) => i > 0 && (Math.abs(f.t.rotate - frames[i - 1].t.rotate) > 1 || Math.abs(f.t.x - frames[i - 1].t.x) > 2)).length;
  const scrubbed = movingFrames > 8;
  let effect_type = "reveal";
  if (rotatedBig && pinned) effect_type = "pin-scrub";
  else if (rotatedBig) effect_type = "scrub-rotate";
  else if (movedX && pinned) effect_type = "horizontal";
  else if (movedY && !pinned && scrubbed) effect_type = "parallax-depth";
  else if (fadedIn) effect_type = "reveal";
  regions.push({
    selector,
    effect_type,
    pinned,
    scrubbed,
    held_run: heldRun,
    cumulative_rotate_deg: Math.round(cumRot),
    trigger_start_px: frames.find((f) => f.o > 0.05 || Math.abs(f.t.rotate) > 1 || Math.abs(f.t.x) > 2)?.y ?? 0,
    trigger_end_px: fN.y,
    transform_deltas: { rotate: Math.round(cumRot), x: fN.t.x - f0.t.x, y: fN.t.y - f0.t.y, scale: +(fN.t.scaleX - f0.t.scaleX).toFixed(3) },
    opacity_delta: [f0.o, maxO],
    easing_guess: scrubbed ? "none" : "power2.out",
  });
  if (effect_type === "reveal") {
    revealRegions.push({ parentSig, revealY: (frames.find((f) => f.o > 0.5) ?? f0).y });
  }
}

// 3b. Batch-stagger: ≥3 sibling reveals under one parent collapse to a single batch region. The
// individual reveals stay too; the batch row is what a build/fidelity diff actually reasons about.
// (stagger_spread_px reads ~0 at coarse steps — a batch fires within one viewport; step finer to
// resolve the sub-second offset.)
const byParent = new Map();
for (const r of revealRegions) {
  if (!byParent.has(r.parentSig)) byParent.set(r.parentSig, []);
  byParent.get(r.parentSig).push(r.revealY);
}
for (const [parentSig, ys] of byParent) {
  if (ys.length < 3) continue;
  ys.sort((a, b) => a - b);
  regions.push({
    selector: `${parentSig} > * (×${ys.length})`,
    effect_type: "batch-stagger",
    pinned: false,
    scrubbed: false,
    child_count: ys.length,
    reveal_window_px: [ys[0], ys[ys.length - 1]],
    stagger_spread_px: ys[ys.length - 1] - ys[0],
    easing_guess: "power2.out",
  });
}

// Lottie regions are vector motion the sampler can't classify — append them as-is, flagged.
regions.push(...lottieRegions);
// Pointer-pass regions (hover-reveal / cursor-follow) the scroll pass is blind to.
regions.push(...pointerRegions);

const spec = {
  url,
  captured_at: new Date().toISOString(),
  viewport: { w: 1440, h: 900 },
  driver,
  // drivenOK=false ⇒ the page didn't actually scroll under our driver (custom/virtual scroller or an
  // unreachable hijacking engine) ⇒ pin/parallax detection is unreliable. (Does NOT flag Smoother lag.)
  confidence: drivenOK ? "ok" : "low — page did not scroll under the driver; pin/parallax unreliable",
  libraries,
  regions,
};

mkdirSync(dirname(outfile), { recursive: true });
writeFileSync(outfile, JSON.stringify(spec, null, 2));
const pointerCount = pointerRegions.filter((r) => r.effect_type === "hover-reveal" || r.effect_type === "cursor-follow").length;
console.log(
  `wrote ${regions.length} regions (${pointerCount} from the pointer pass; driver: ${driver}, confidence: ${spec.confidence})\n→ ${outfile}\nlibraries: ${libraries.join(", ")}`,
);
await browser.close();
