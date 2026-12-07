---
id: motion-forensics
name: motion-forensics
provenance: authored
slug: motion-forensics
description: Reverse-engineer how motion, images, and 3D models work together on an animated (scroll-driven / WebGL) website, and capture it as an inspectable report. Drives a real browser to detect the animation stack (Lenis, GSAP/ScrollTrigger, Three.js/R3F), scrub the page across scroll offsets, and screenshot a scroll-keyed filmstrip that vision narrates into a choreography breakdown. Use when the user wants to understand, "tear down," or emulate a site's scroll animation, camera flythrough, parallax, or how a 3D object moves on scroll — e.g. pastes an Awwwards/Lenis-showcase URL and asks "how does this work" or "capture the motion." The temporal, WebGL-aware counterpart to brand-teardown (which reads static DOM/brand) — feeds site-harvest / interactive-hero-banner for rebuilds.
version: 1.0.0
category: Coding
status: active
hitl_gate: none
tags: [motion, scroll, webgl, 3d, animation, teardown, gsap, lenis, threejs]
inputs:
  - a URL of an animated / scroll-driven site
outputs:
  - a motion-forensics report (choreography breakdown + stack fingerprint) + a saved scroll-keyed filmstrip
tools: [Bash, Write, mcp__playwright]
triggers:
  - capture the motion
  - how does this animation work
  - reverse engineer this scroll animation
  - motion forensics
  - how does the 3d move on scroll
  - tear down this site's motion
dependencies: []
composes_with: [brand-teardown, site-harvest, design-patterns, interactive-hero-banner, site-synth]
owner: the operator
last_updated: 2026-07-02
---

# Motion Forensics — capture how a site's motion + 3D work on scroll

Award-grade sites (Lenis showcase, Awwwards, Active Theory / Lusion / Studio Freight lineage) build their
experience in **motion over time**, not static layout. A 3D model translating and rotating as scroll
progresses, a camera flying through a 3D world, parallax depth, section-to-section color and scene morphs —
none of it is legible from the DOM or a single screenshot. This skill captures the *temporal* thing.

**Core thesis (proven on the hard cases): the visual half is load-bearing, the code half is a bonus.**
On a modern bundled build, GSAP/Three are minified inside chunks and often not on `window`; on a pure-WebGL
site the DOM is nearly empty because everything lives in one `<canvas>`. Reading source tells you almost
nothing. What *always* works is: detect the scroll engine at runtime → drive scroll to discrete offsets →
screenshot a **filmstrip keyed to scroll %** → let vision narrate the choreography. Build the skill visual-first;
treat code extraction as opportunistic.

## The two archetypes (classify the target first)

| | **A — DOM-composited** | **B — Full-canvas world** |
|---|---|---|
| Example | landonorris.com (Webflow + custom WebGL by OFF+BRAND) | ibi.cash (Next.js + React-Lenis + R3F) |
| What scroll drives | per-section element transforms + background-color tweens; a WebGL hero object composited *over* DOM sections | one fixed full-screen canvas: a **camera path + timeline** through a 3D scene |
| Where the content is | in the DOM (sections, images, headlines) + one canvas | almost entirely inside a single `<canvas>` |
| Tell | many DOM sections; `scrollHeight` ~6–15k px; 1 big WebGL canvas | short DOM; one retina canvas (e.g. 3840×1916); very long `scrollHeight` (20k+ px); an intro/sound gate |
| Capture implication | filmstrip + DOM notes both add value | filmstrip is the **only** source of truth |

Say which archetype it is in the report — it changes what the reader should look at.

## Workflow

### Step 0 — Set up the browser
Use the Chrome MCP tools (`navigate`, `javascript_tool`, `computer` screenshot) or a Playwright script.
Create a fresh tab, navigate to the URL (append `?utm_source=lenis` is harmless), and **wait 3–4 s** for the
WebGL scene and libraries to boot before probing. Read-only throughout — see Hard rules.

### Step 1 — Dismiss any entry gate
Full-canvas sites often gate behind an intro / "click to enable sound" / "ENTER" screen; until dismissed the
document is short and dark and scrubbing captures nothing. Screenshot first; if you see a gate, click its
center once, then wait ~3 s and re-probe. **Only benign entry gates** — never accept terms, consent, OAuth,
or submit anything (Hard rules).

### Step 2 — Fingerprint the stack (runtime, not source)
Run the probe (below). It resolves: the smooth-scroll engine, WebGL presence, the true scroll range, and the
build. Key detail: **Lenis is not always on `window`.** Webflow/vanilla builds expose `window.__lenis`;
React-Lenis instead just stamps `class="lenis"` on `<html>` and keeps the instance internal. Detect both.

### Step 3 — Resolve the scroll driver (cascade)
1. If `window.__lenis` (or `window.lenis`) exists → `L.scrollTo(y, {immediate:true})`. Cleanest; no easing lag.
2. Else (React-Lenis / native mode) → `window.scrollTo(0, y)`. Lenis runs in native-scroll mode, so the real
   `window.scrollY` *is* the position and this drives it correctly.
3. Verify each jump by reading back `scrollY` / `L.progress` before screenshotting.

### Step 4 — Scrub and shoot the filmstrip
Step across scroll offsets and screenshot each. Defaults:
- **Archetype A:** `[0, 20, 40, 60, 80, 100]` % (sections are discrete).
- **Archetype B:** `[0, 10, 25, 40, 55, 70, 85, 100]` % (continuous camera path — sample denser; frame 0 is
  often the dark pre-scene, so 10% is usually the first real beat).
- **Settle time is mandatory:** wait **1.2–1.4 s** after each jump so WebGL camera easing + post-processing
  (bloom, chromatic aberration, grain) resolve before the shot. Too-short waits capture mid-tween mush.
- Label every frame with its scroll % **and any scroll-driven state readout** you can find (e.g. a HUD
  timecode, a progress counter) — those reveal what variable the scroll is really mapping to.

### Step 5 — Narrate the choreography (vision)
Feed the ordered, labeled filmstrip to your own native vision and write, per frame: what's on screen, what the
**hero object / camera** did since the previous frame, and the motion mechanic (scroll-scrubbed timeline,
camera flythrough, parallax layer, color tween, portal/wipe transition, morph). Then state the **arc** — the
one story the whole scroll tells (e.g. Lando: a wireframe helmet resolves to the painted helmet worn;
ibi.cash: a full day/night flythrough where the real forest morphs into a wireframe = "nature onchain").

### Step 6 — Opportunistic code forensics (skip if minified)
Only if the build is unminified/readable: grep loaded scripts for `ScrollTrigger`, `gsap.timeline`, `scrub`,
`useScroll`, camera-path splines. On bundled/obfuscated sites this yields little — say so and lean on the
visual read. (External MCPs do AST extraction but hit the same wall on minified code — see Prior art.)

### Step 7 — Emit the report
Write `motion-forensics-<domain>-<date>.md` using the template below, and keep the saved filmstrip frames
alongside it. If the user is heading toward a rebuild, hand the arc + mechanics to `interactive-hero-banner`
(hero) or `site-harvest` / `site-synth` (full site).

## The reusable probe (the load-bearing ~40 lines)

Detection:
```js
const g = window, cs = [...document.querySelectorAll('canvas')];
const biggest = cs.slice().sort((a,b)=>b.width*b.height-a.width*a.height)[0];
const scripts = [...document.querySelectorAll('script[src]')].map(s=>s.src);
let lenis=null; try{const L=g.__lenis||g.lenis; if(L)lenis={limit:Math.round(L.limit),progress:+L.progress.toFixed(3)};}catch(e){}
JSON.stringify({
  archetypeHint: cs.length<=2 && document.documentElement.scrollHeight>20000 ? 'B (full-canvas world)' : 'A (DOM-composited)',
  lenisOnWindow: !!(g.__lenis||g.lenis), lenisClass: document.documentElement.classList.contains('lenis'), lenis,
  gsap: !!g.gsap, three: !!g.THREE, threeRev: g.THREE&&g.THREE.REVISION,
  webglCanvases: cs.filter(c=>{try{return !!(c.getContext('webgl2')||c.getContext('webgl'))}catch(e){return false}}).length,
  biggestCanvas: biggest?{w:biggest.width,h:biggest.height}:null,
  scrollRange: document.documentElement.scrollHeight-document.documentElement.clientHeight,
  fp: {webflow:scripts.some(s=>/website-files|webflow/i.test(s)), next:scripts.some(s=>/_next\//.test(s)),
       three:scripts.some(s=>/three|drei|fiber/i.test(s)), gsap:scripts.some(s=>/gsap|greensock/i.test(s)),
       lenis:scripts.some(s=>/lenis/i.test(s))},
}, null, 2);
```
Scrub one frame (call per offset, then screenshot):
```js
const max = document.documentElement.scrollHeight - document.documentElement.clientHeight;
const L = window.__lenis || window.lenis;
const y = Math.round(max * PCT/100);
if (L) L.scrollTo(y, {immediate:true}); else window.scrollTo(0, y);
await new Promise(r=>setTimeout(r, 1300));   // settle: WebGL easing + post-fx
JSON.stringify({pct:PCT, scrollY:Math.round(window.scrollY)});
```

## Report template
```markdown
# Motion Forensics — [Brand] ([domain])
*Captured [date] · archetype: [A DOM-composited | B full-canvas world]*

## Stack fingerprint
- **Build:** [Webflow/jQuery · Next.js/Vercel · …]   **Smooth scroll:** [Lenis on window | React-Lenis (html.lenis) | none]
- **3D:** [WebGL canvas WxH · Three/R3F · none]   **Scroll range:** [px (~N viewports)]
- **Post-fx / motifs:** [chromatic aberration, grain, hex-portal wipes, bg color tweens, …]

## Choreography (scroll 0 → 100%)
| Scroll | Scene | Hero/camera move since last | Mechanic | Scroll-driven readout |
|---|---|---|---|---|
[one row per filmstrip frame]

## The arc
[The single story the whole scroll tells — the payoff and the visual metaphor.]

## Capture notes / gotchas
[Gate dismissed? scroll driver used? settle time? anything that would trip a re-run.]

## Rebuild handoff
[Which mechanics a rebuild would need; hand to interactive-hero-banner / site-harvest / site-synth.]
```

## Capture gotchas (encode these — each cost a re-run to learn)
1. **Entry gates** — full-canvas sites gate on sound/ENTER; dismiss before scrubbing or you capture a black frame.
2. **Lenis not on `window`** — React-Lenis hides the instance; detect `html.lenis` and fall back to `window.scrollTo`.
3. **Settle time** — 1.2–1.4 s/frame; WebGL easing + post-processing are not instant.
4. **Canvas sizing** — probe *after* entering; canvases report a default 300×150 until the scene mounts.
5. **Frame 0 is often empty** on archetype B (pre-scene / intro) — start real sampling at ~10%.

## Prior art / escalation (external, optional)
- **`mcp-animation-inspector`** (Ak0096, MIT) — MCP that does discover→capture→extract→describe; near-turnkey but new/single-author. Mine, don't depend.
- **`mcp-scroll-analyzer`** (rob-kingsbury, MIT) — AST extraction of GSAP/ScrollTrigger/Lenis + export to vanilla/React/Vue; only useful on unminified builds.
- **`awwwards-3d`** (tsogjavklann) — a *build* skill (Three r170 + GSAP + Lenis) with archetype templates (coin-scroll, spline camera, glass-product); the generative counterpart once you've captured a choreography.

## Hard rules (vault + safety contract)
- **Read-only observation.** Navigate, scroll, screenshot, read runtime globals only. Never submit a form,
  accept terms/consent/OAuth, click send/publish/delete, or make purchases. Dismiss only benign entry/sound gates.
- **Don't reproduce copyrighted assets.** Capture the *mechanics and structure*, describe imagery — don't rip and re-host the site's images/models.
- **One report per target.** Keep the filmstrip frames with the report; don't dump them into the vault's `sources` unless the user asks.

---
Consumes a URL like `brand-teardown`; where brand-teardown reads the static brand, motion-forensics reads the
motion. Feeds `interactive-hero-banner` (hero rebuilds) and `site-harvest` / `site-synth` (full rebuilds).
