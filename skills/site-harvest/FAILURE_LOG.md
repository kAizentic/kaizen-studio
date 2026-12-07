# Failure log — site-harvest

Recurring failures and the rules that prevent them. Add an entry only when a gap recurs across
runs or is a reusable technical trap — not for one-off site nits (those live in a project's CRITIQUE.md).

## 2026-07-21 — A `toggleActions:"play"` ScrollTrigger never fires for a HERO at the top (created in-range ≠ onEnter), and a backgrounded tab hides it as a "stuck" reveal
**Symptom:** `EditorialIndexHero` used as the top-of-page hero rendered with its title lines parked
in their from-state — each SplitText line translated `yPercent: 110` (measured `translateY(245px)` on
a 223px line), so the title looked clipped/half-missing. Looked like a font-metric mask clip or a
webfont race; it was neither.
**Cause (the bug):** the load reveal was gated *only* on
`scrollTrigger: { start: "top 80%", toggleActions: "play none none reverse" }`. For a hero whose
section sits at the document top, that trigger is **created already past its start** — i.e. in-range at
creation. ScrollTrigger does **not** fire `onEnter` for a trigger that is already active when created,
so the `gsap.from` never plays and the lines stay at `yPercent: 110` forever. (Distinct from the
2026-07-16 negative-`start` entry below: there a *scrub* loaded part-elapsed; here a *toggleActions*
reveal never starts at all. Same root family — "a trigger authored for entry-from-below misbehaves at
the page top" — different failure mode.)
**Cause (the measurement trap that hid it):** the MCP/automation browser tab runs
`document.visibilityState === "hidden"`, which throttles `requestAnimationFrame`. GSAP's ticker is
rAF-driven, so even a *correctly playing* tween crawls or stalls — sampled `_gsap.yPercent` sat frozen
at **67.5% across 1.6s** of `setTimeout` waits, advancing only during the brief foreground wake-ups a
screenshot causes. A play-once reveal caught this way is pixel-identical to one that never fired, so
the screenshot is the most convincing wrong evidence there is (see the vault `diagnose` doctrine). The
"it's obviously clipped" screenshot sent the first diagnosis toward fonts; the DOM numbers corrected it.
**Rule / fix:** (1) For any above-the-fold entrance reveal, `toggleActions:"play"` alone is insufficient
— create the tween `paused: true`, attach `ScrollTrigger.create({ onEnter: () => rev.play(),
onLeaveBack: () => rev.reverse() })`, **and** play immediately if the section is already within the
start line at mount: `if (section.getBoundingClientRect().top <= innerHeight * 0.8) rev.play()`. Fires
on load for a hero; still plays on scroll-in for a mid-page opener. (2) **Never verdict a play-once
reveal from a single screenshot in a hidden tab.** Prove it *advances*: sample `el._gsap.yPercent` over
a settle window and confirm it moves toward its end (or force the settled state only *after* you've
shown the tween drives it). If a headless/settled read disagrees with what you saw, the instrument was
your eye — suspect the report. Fixed in `components/EditorialIndexHero.tsx`; ported to the runtime
mirror and the public parts-bin repo the same day.

## 2026-07-16 — A ScrollTrigger `start` that resolves NEGATIVE loads the scrub already part-elapsed (and `+=` end silently shortens the span)
**Symptom:** `StickyGrowMedia` as the `oddly-studio-lab` hero painted ~80% off the bottom of the
viewport at scroll 0, already ~2/3 grown. Reported as "the initial position should be centred — right
now it's half off screen."
**Cause:** the trigger was `start: "top 90%"` — *"begin when my top rises to 90% down the viewport."*
That's the correct start for a section entering **from below**, but this is a **hero**: its wrapper sits
at the document top, so that point resolves to a **negative scroll position** (`start: -746` at
1440×900). Scroll can't go below 0, so at load the scrub is already at **progress 0.66** — the card
paints pre-grown (1100px vs its 662px `restWidth`) and pre-translated (`translateY(623.87px)`). The
first two-thirds of the animation is unreachable.
**Second-order trap — do NOT "fix" it with `clamp(top 90%)`:** clamp pins the **start** to 0 but `+=`
still anchors the **end** to the *unclamped* start → measured `start:0, end:384` for an authored
`growDistancePx: 1130`. The span silently becomes `growDistancePx - 746`, i.e. the card grows ~3× too
fast and `growDistancePx` does not mean what its control manifest says. Use `start: "top top"` for a
top-of-page hero: it resolves ≥ 0 naturally, so `+=` anchors correctly (verified `span == 1130`).
**Corrects the 2026-06-18 "Scroll DURATION/DISTANCE is a fidelity dimension" entry below.** That entry
observed this exact symptom ("Mine started ~56%… looked fast + barely grew") and attributed it to
diverging *start-value defaults* + a `max-width` cap, then compensated by inflating the span to
~1500px. The cap finding was real; the "started ~56%" finding was **misattributed** — the cause was
this negative trigger start, never fixed, only padded around. That is why `growDistancePx` defaults to
**1500** while the *measured* source is **~1130**: 1500 − 746 ≈ 754 merely felt closer. The 1500
default and any call-site value tuned before 2026-07-16 were tuned **against the bug** and now mean
~746px more scroll than they used to — re-tune them (`animation-rig`), don't trust them.
**Rule / fix:** for any scrubbed trigger, **assert the resolved numbers, never the authored ones** —
read `st.start`, `st.end`, `st.progress` off the live trigger and check `start >= 0`, `progress === 0`
at rest, and `end - start === <authored distance>`. A negative start is invisible in a screenshot: the
card just looks "wrong-sized and low," which reads as a styling/tuning miss and sends you to the knobs.
Endpoint-only assertions can't see it either — a grow that saturates early still passes "reaches
grownWidth by +N". **Assert the midpoint.** Regression gates: `scripts/hero-rest-position-probe.mjs`
(rest state settled at scroll 0) + `scripts/hero-grow-sweep.mjs` (midpoint + monotonic) in
`oddly-studio-lab`.

## 2026-07-16 — A Japanese webfont via next/font ships EVERY unicode-range subset: 744 files / 11MB, LCP 53s
**Symptom:** `unifiers-lab` scored Lighthouse Performance **57** with **LCP 53.3s** — against
localhost, on a page that is type, CSS and inline SVG only. CLS was 0 and TBT 50ms, so nothing about
the page's own work was slow.
**Cause:** `Shippori_Mincho` (OFL, JP-native) was chosen to serve the editorial **latin** body *and*
the kanji with one face. Google Fonts splits Japanese families into ~250 **unicode-range subsets**;
`next/font` materialises every one, per weight. Three weights → **744 woff2 files, 11MB**.
`subsets: ["latin"]` does **not** prevent it — that option selects which Google subset *definitions*
are requested, not which of a CJK family's ranges get emitted.
**Rule \ fix:** never take a CJK webfont for latin text. Split the roles: a latin OFL serif
(here Newsreader) for the body, and the **system mincho stack** for the handful of kanji
(`"Yu Mincho","Hiragino Mincho ProN","Noto Serif JP", serif`) — every OS ships a real mincho, so it
costs **zero bytes** and renders correctly. **744 files/11MB → 12 files/352K; LCP 53.3s → 3.3s;
Performance 57 → 92.** **Generalise:** after adding any webfont, count the emitted files
(`find .next -name '*.woff2' | wc -l`). A latin family is ~2–12; three digits means a CJK family
leaked in. Cheap check, enormous payoff — and Lighthouse is the only gate that catches it, so
**a build that skips the perf gate ships this invisibly**.

## 2026-07-16 — EditorialIndexHero silently defeated its own composition contract, twice
Two independent defects in one part, both **silent** — the page looked plausible in a screenshot
while doing the wrong thing. Both surfaced only by reading computed values off the DOM.
**(1) Its documented `\n` line-break API is destroyed by its own SplitText.** The component
documents "`use \n` for intentional line breaks" and sets `white-space: pre-line`. That holds until
its SplitText pass re-splits by *rendered* lines: rebuilding the DOM **normalises the newline to a
space**. Measured `h1.textContent` came back `"Unification of Japan"` — the newline simply gone — so
the title re-wrapped at the container edge ("Unification of / Japan" instead of "Unification / of
Japan"). It still looks like a two-line hero, which is why nobody notices. **Fix:** render each
intended line as a **block element**; blocks survive the split (SplitText still sub-splits a line
that wraps). Never rely on `pre-line` under SplitText.
**(2) It hardcoded an opaque background, so nothing can sit behind it.** Composing a crest behind the
opener produced no visible crest: the hero paints `background: var(--site-paper)` — covering **70.9%**
of the art — and because it paints the *same* colour as the band it sits in, there is **no visual tell
that it is painting at all**; the art merely appears not to have rendered. Being an inline `style`, no
className could override it. **Fix:** a `background` prop (default unchanged) so a composition can pass
`"transparent"`.
**Rule \ fix (generalises to the whole bin):** a section component that hardcodes an opaque
background **cannot be composed over anything** — make the background a prop. And when a part's docs
promise an authoring API, verify the API against the **rendered DOM**, not the source: an effect that
rewrites the DOM (SplitText, clones, masks) can quietly eat the very markup the docs tell you to write.

## 2026-07-16 — A studied palette can fail WCAG AA against BOTH its neighbours (a11y beats fidelity)
**Symptom:** cream labels on the source's measured vermilion `#E40038` failed axe at **4.37:1**; the
78%-cream muted tint was **2.99:1**. Reaching for black instead does not help — black on that same red
is **4.34:1**. **Neither ink nor paper clears 4.5:1**, because the red sits almost exactly at the
midpoint of the luminance range. The same red **as an accent on cream** fails identically (4.37:1) —
it fails from both directions.
**Cause:** a mid-luminance saturated red has nowhere to go for *small* text. Display type is fine
(large text needs only 3:1), which is exactly why it slips through an eyeball check — the headline
looks great and the 12px eyebrow is the violation.
**Rule \ fix:** darken the band minimally until it clears — `#DA0035` takes cream to **4.70:1**, a
shift invisible side-by-side — and drop tinted muted text on such a band entirely (any alpha falls
back under 4.5); carry hierarchy with **size and tracking** instead, which suits a brutalist idiom
anyway. Record the deviation in `ASSETS.md` like a font substitution. **This is the fidelity-vs-floor
call, and the floor wins** (`ip-ethics.md`: "an archetype that can't meet the budgets is the wrong
archetype"). A studied source is **not** a source of accessibility truth — measure its palette before
adopting it, and expect award sites to fail here.

## 2026-07-16 — No-kit archival study exposed a real gap: no guidance for a source's BESPOKE non-text centerpiece art
**Symptom / gap:** the `unifiers-lab` no-kit build (a brutalist-archival study of unifiersofjapan,
composing the already-harvested `EditorialIndexHero` + `DossierStatGrid`) needed a per-chapter
visual anchor where the source uses bespoke commissioned character portraits — art that is
definitionally not ours to copy and has no kit field to trace. `guardrails.md`/`assets.md` covered
logos, stock photos, and font substitution, but had **no rule for a bespoke-art centerpiece**.
**Fix:** built three original geometric *mon* (crest) SVGs from public-domain heraldry —
two-tone (`currentColor` mark / `bg`-prop negative space) so a crest re-themes with the band —
placed as ground behind the chapter's display type, with the substitution disclosed in the footer
exactly like a font swap. **Rule / fix (generalises):** when a studied source's centerpiece is
non-text bespoke artwork, substitute an **original flat vector mark** (two-tone, band-recolourable)
rather than omitting the visual anchor or approximating the source's actual art — documented in
`references/guardrails.md`. The chapter composition itself (hero-as-ground + stat-grid + bio/seal
sidebar, entirely delegated reveals, no new effect) generalised into `components/FigureChapter.tsx`
+ an `INDEX.md` row, since Step 4's "genuinely new reusable section" bar is about the composition,
not the (necessarily content-specific) crest artwork inside it.

## 2026-07-16 — The Step-9 Stop hook was DEAD: a fail-closed guard looks healthy while it can't discriminate
**Symptom:** none. That's the entry. `scripts/selfimprove-guard.mjs` blocked on every run with a
breadcrumb, exactly as a working guard would, and had presumably done so for months.
**Cause:** `lastCommitEpoch()` ran `git -C SKILL_DIR log -1` where `SKILL_DIR` is
`~/.claude/skills/site-harvest` — a **compiled artifact, not a git repo**. git always threw, the
`catch { return 0 }` always returned 0, and the exit condition `0 >= breadcrumbMtime` was therefore
**never true**. The "loop is closed, stay silent" branch was **unreachable code**. The guard had
silently degraded from *"block iff the loop wasn't folded back"* to *"block iff a breadcrumb exists"* —
it could not tell a closed loop from an abandoned one, and deleting `.last-run` (the *nothing to fold
back* escape hatch) was the only exit. Step 9's prose carried the same wrong assumption: it instructed
`git -C ~/.claude/skills/site-harvest add -A && git commit` against that non-repo.
**Rule \ fix (generalises well beyond this hook):**
1. **A guard that fails closed emits no signal when it breaks.** It keeps firing, so it looks alive;
   what's gone is its *discrimination*. Failing closed is still the right default — but it converts a
   broken check into a silent always-on.
2. **A `catch` that returns a sentinel merges "genuinely zero" with "the call exploded."** Treat 0 as
   *cannot prove*, never as *proven at the epoch* — and never let it flow into a comparison that
   silently decides the opposite of what you meant.
3. **Test the branch that should stay SILENT, not just the one that fires.** The fail case works by
   accident; the pass case is where death hides. If you can't remember the guard *not* firing after
   doing the right thing, suspect its success path.
4. **The runtime is not the repo.** Commits land in the vault; ask the vault. Resolve source via
   `join(read("~/.claude/skills/.vault-root"), "agent-os", metadata.source)` and **path-scope** the
   query (`git log -1 -- .`) — a bare `git log -1` returns the vault HEAD, so any unrelated vault
   commit would falsely mark the loop closed.
**Fixed:** guard rewritten (asks the vault source, path-scoped, still fails closed); Step 9 rewritten
(vault source + a new explicit **Sync** step + path-scoped staging); `compile-skills.mjs` now stamps
`~/.claude/skills/.vault-root` for **every** skill. Verified 4/4 states, including the previously
unreachable one.

## 2026-07-16 — A component's RESTING pre-tween state can scroll the whole page (ScrubRevealGrid)
**Symptom:** on the `oddly-studio-lab` build the page had ~92px of horizontal scroll
(`documentElement.scrollWidth` 1532 vs viewport 1440) before any scrolling happened. Nothing in the
page composition was oversized.
**Cause:** `ScrubRevealGrid` parks its captions at `{ opacity: 0, xPercent: 20 }` as the scrub's `from`
state. That translate is **live in the layout at rest** — each caption hangs 20% of its own width past
the grid's right edge until the scrub pulls it back. The bin's default gapped grid hides this on inner
columns but hits it on the last column too; a `gap-0` 12-col layout exposes it immediately.
**Second-order trap:** `body { overflow-x: clip }` did **not** contain it, because `html` stayed
`overflow-x: visible` — the viewport still scrolled. Clipping at `body` is not clipping at the page.
**Rule \ fix:** a component that leaves an element **translated at rest** owns the clipping —
`overflow-x: clip` goes on that component's own root section, not on `body`/`html`. Use `clip`, never
`hidden`: `clip` creates no scroll container, so `position: sticky` ancestors keep working (this whole
bin is sticky+scrub). Fixed in `components/ScrubRevealGrid.tsx`. **Generalise:** when adding any part
whose `from` state is a transform, ask "what does this look like *before* the trigger fires" — the
resting frame is a layout state, not a non-state.

## 2026-07-16 — StackingCards: clear the sticky header's BOTTOM, and beat its z-index ramp
**Symptom:** the services section looked broken two different ways at once — the sticky "Services"
header was sliced through mid-glyph, and card 01 was buried under card 02 with only sliced text showing.
**Cause (three compounding, all measurable):**
1. **z-index ramp.** `StackingCards` sets each card `zIndex: 10 + i`. A sticky section header at the
   conventional `z-10` therefore loses to every card after the first — they paint **over** it. The header
   must beat the ramp's top (`z-30` for a 4-card stack), not merely be "on top" of the flow.
2. **`headerClear` is measured to the header's BOTTOM, not the nav.** The prop reads like "space at the
   top", so it gets set to the nav height. Actual requirement: header sticks at 64px and is 194px tall
   → its bottom edge is at **258px**, so `headerClear` must be ≥ 16.1rem. Set to 11rem (176px), card 01
   rested 82px *underneath* the header and its content was invisible.
3. **The peek band must be a deliberate label row.** At `peek: 3.4rem` a card's peek shows whatever its
   top 54px happens to be — here padding plus the top ~14px of a 32px heading, which reads as *broken
   text*, not a peek. Give the card an explicit peek-height header row (number + name, `h-[peek]`) with
   the detail below it — the stacked-file-tab idiom the roll-up is imitating.
**Rule \ fix:** when composing `StackingCards` under a sticky header, measure the header's `bottom` at
stick and set `headerClear` past it; raise the header above `10 + cards.length`; and size the card's
first row to `peek`. All three are invisible to a screenshot and obvious to `getBoundingClientRect` —
measure the section, don't look at it.

## 2026-07-02 — Turbopack persistent cache serves STALE compiled CSS across a full server restart
**Symptom:** after a CSS fix in the `/smooth-scroll` lab, the dev server kept serving the **old** compiled
CSS — two fresh `curl` fetches of the chunk were byte-identical and missing the new rule — and a full
process kill + restart on the same port *still* served the stale chunk. Strictly worse than the pop-lab's
already-known "stale globals.css" case, which a restart alone fixed: `.next/dev/cache` is a **Turbopack
persistent cache** that a plain restart does not invalidate.
**Rule / fix:** when a CSS/style change doesn't show up in the served output, **delete `.next` entirely and
restart** before concluding the change is wrong. Confirm staleness objectively (diff a fetched chunk against
the source file), don't eyeball it.

## 2026-07-02 — Decorative motion overlays must be SAFE BY DEFAULT — hidden via CSS, revealed only inside the no-preference branch
**Symptom:** a zoom-sequence wash overlay was hidden only via `gsap.set(..., {opacity:0})` *inside* the
reduced-motion-gated branch — under `prefers-reduced-motion: reduce` that branch never runs, so the overlay
defaulted to `opacity:1` and **permanently covered live text**. axe did not catch it: a fully-opaque
decorative element occluding text violates no axe rule (the text is still in the DOM). Caught by reasoning
through the "hide via CSS, reveal via GSAP" content pattern + a direct computed-style check under
`reducedMotion:'reduce'`.
**Rule / fix:** every decorative overlay/mask/wash added for a motion effect gets the same discipline as
content: **CSS default = hidden/safe; GSAP only ever raises it inside the `no-preference` branch.** Verify
with a computed-style read under reduced motion — the axe gate won't do it for you.

## 2026-07-02 — Verifying a scrubbed timeline: SHORT settle after `scrollTo({immediate:true})`; trust computed styles over screenshots
**Symptom:** two verification traps. (1) A 1000 ms settle after `scrollTo` sometimes let Lenis/ScrollTrigger
drift the position ~2000 px backward — sampled values matched a *different* progress than the target. A
~400 ms settle after `{immediate:true}` was reliable: with `scrub: 0.6`, waiting much beyond the scrub
duration invites the smoothing to correct away from a target it already reached. (2) A screenshot taken in a
separate tool call occasionally lagged the real state by one visual frame while a same-moment computed-style
read was already correct.
**Rule / fix:** sample scrubbed states with `{immediate:true}` + a settle of roughly the scrub duration —
**shorter beats longer**. When a screenshot and a computed-style read disagree, trust the computed read and
re-screenshot. (Complements the 2026-06-18 "fully-settled" entry: that one judges *layout at rest*; this one
samples a scrub *mid-range*.)

## 2026-07-02 — Full-viewport letter-zoom ("fly through the letter"): measure the origin, force line-height 1, overshoot the scale
**Symptom:** scaling a display word until one letter's fill covers the frame failed across four attempts. A
transform-origin is a *fixed point* — a guessed percentage near a letter edge or inter-letter gap preserves
that gap at **any** scale; and an inline element's `getBoundingClientRect()` reflects the **line-height box,
not glyph ink**, so even a "measured" center can sit outside the stroke. Nested two-phase scales (word then
letter) read as choppy; faking coverage with a padded background was visibly not the letter's own sides.
**Rule / fix (validated live, v12):** **one continuous scale on the whole word**, `transform-origin` computed
once from the *target letter's* measured rect, `line-height: 1` on the word (closes the box-vs-ink gap), and
a scale ceiling well past sufficient (~320x) to absorb residual origin error. For a seamless exit, tween the
word's own `color` to the *next section's background* late in the dive — no separate wash element needed.
Verify gap-free coverage at multiple progress points from the letterform's own fill.

## 2026-07-02 — Automation caveat: rAF-driven animations read as FROZEN under an unfocused window; Lenis can auto-stop
**Symptom:** re-measuring a source's zoom mechanic hit two silent walls. (1) `window.lenis.isStopped` was
`true` — Lenis had auto-paused, silently no-oping `scrollTo()` (scrollY never moved) until `.start()` was
called. (2) `document.hidden` was `true` even with a **single tab open** — the automated Chrome window wasn't
the OS-focused window, so `requestAnimationFrame` was throttled to near-zero and an rAF-polled animation
legitimately measured `scale(1)` across a full sweep that an earlier, differently-focused capture had
measured at 8.5x.
**Rule / fix:** before trusting a "no motion" readback on a smooth-scroll site, check `lenis.isStopped`
(call `.start()`) and `document.hidden`. Conflicting captures across sessions may be **focus throttling, not
bad data** — log the limitation honestly instead of papering over it with a confident re-measurement.

## 2026-06-18 — Scroll DURATION/DISTANCE is a fidelity dimension — capture it, don't just match the effect
**Symptom:** the `/studio` effects were the right *kind* but felt wrong: "the video enlarges but much too
quickly… and too large from the start"; the works next-row "expands quickly" instead of in lockstep with the
previous row's contraction; the about copy swapped at the wrong scroll point. The motion vocabulary matched;
the **scroll timing** didn't.
**Cause:** motion-forensics captured *what* animates and the transform deltas, but not **over how much
scroll** each effect plays. A scrubbed effect's feel is dominated by its scroll **distance** and its
**start value**. Defaults (start near-full, a `max-width` cap that truncates the grow early on wide screens,
arbitrary stagger offsets) diverged from the source.
**Cause specifics, measured by instrumenting a scroll sweep on the live source:**
- Hero video: rests **660px (~46vw)**, grows to **1320px (~92vw)** — a full **2×** — over **~1130px ≈ 1.2vh**
  of scroll, translating **y 0→~110vh**. Mine started ~56% and a `max-w` cap finished the grow at ~49%
  progress on a wide viewport → looked fast + barely grew. Fix: start 46vw, raise the cap, span ~1500px.
- Works: each row's collapse and the **next row's expansion occupy the SAME scroll span** (IX2 expand at
  N·s, contract at N·s+.61, next expand at (N+1)·s≈N·s+.6 → coincident). Fix: place `contract[N]` at the
  same timeline position + duration as `expand[N+1]` (open [t,t+1], close [t+1,t+2]).
- About swap: at **~50% of section progress** (h1 1→0 between 44–57%), not "near the bottom."
**Rule / fix:** **capture scroll duration/distance for every scrubbed effect** — instrument a sweep
(step scrollY, settle ≥ engine+scrub seconds, sample the value), record `start_px`/`end_px` (+ vh),
`value_from`→`value_to`, and threshold `swap_progress`; then the build matches the **distance**, not just the
effect. Folded into `references/motion-forensics.md` (step 2c + spec fields) and exposed as knobs on the
library components (`StickyGrowMedia.growDistancePx`/`yTravelVh`, `StickyScrubGallery` synced open/close,
`XrayBlendCopy` 0.5 threshold). Also this pass: the stylized follow-cursor must be **zone-gated**
(`[data-cursor-zone]`, the source shows it only over the works area), and a sticky stacking header must
**clear its own height** or the SECOND card appears to peek instead of the FIRST.

## 2026-06-18 — A fidelity pass needs the source's SPECIFIC CSS mechanic, incl. type SIZES — not a plausible approximation
**Symptom:** the `/studio` rebuild "captured" sections but a detailed review found ~10 behaviors wrong or
absent: the nav squiggle didn't persist-for-in-view / draw-on-hover; the about copy had no "x-ray"; the
services rows didn't roll up over each other; the works rows didn't expand/contract from specific corners;
the archive had varied sizes but not the connected zig-zag; news had no L→R roll; and **typography sizes
were off** (display set with big `clamp()` where the source uses a flat, mostly-18px scale).
**Cause:** each behavior has a precise CSS/transform mechanic that a "looks about right" rebuild misses.
Reading the source's computed styles/IX2 (not guessing) yields them exactly. Captured this pass:
- **X-ray copy** = `mix-blend-mode: exclusion` on the sticky copy element over images (a `soft`/cutout
  image is radial-masked so only its centre blends). Put it on a **dark** section with light copy so the
  declared contrast passes axe (axe is blind to blend modes — white-on-white would fail).
- **Roll-up stack** = each row `position: sticky` with **staggered `top`** (+~64px) + opaque bg + rising
  z-index → each covers ~90% of the one beneath. Pure CSS.
- **Per-row corner expand/contract** = animate `clip-path: inset()` between a collapsed corner and full
  (TL/BL/TR/BR) per row position. GSAP interpolates `inset()` cleanly.
- **Scroll-spy underline draw** = SVG underline in a wrapper clipped `inset(0 100% 0 0)`; transition to
  `inset(0 0 0 0)` on `:hover` and on the `[data-active]` (scroll-spy) link → L→R reveal, persistent in-view.
- **Swap hysteresis** = a paused swap timeline driven by a `ScrollTrigger.onUpdate` that `play()`s past
  ~0.78 progress and `reverse()`s below ~0.18 (forward near bottom, revert near top) — not a single toggle.
- **Connected zig-zag grid** = explicit grid placement (spans 4/3/2/2/5 on the source) + per-tile scale
  `transform-origin` at the connecting corner + **sequential** (not parallel) stagger so tiles grow out of
  one another. Apply placement only at md+ via a CSS-var + media rule (inline styles can't be breakpoint-scoped).
- **TYPE SIZES are fidelity too:** measure the source's `font-size` per role (here display 96px reserved for
  hero/about/services-header; work/service/label text ~18px, service names 32px) and match — don't default
  the display face to a large `clamp()` everywhere. A flat editorial scale ≠ a SaaS scale.
**Rule / fix:** in a fidelity pass, for each section read the **specific** mechanic (computed `position`/
`mix-blend-mode`/`clip-path`/`transform-origin`/sticky `top` ladder/`font-size`) and reproduce it, rather
than approximating the look. Generalised the new ones into `components/` (`StackingCards`, `XrayBlendCopy`,
`StickyScrubGallery` corner-reveals) + recipes for the scroll-spy underline and L→R roll in `INDEX.md`.

## 2026-06-18 — Scroll-forward "pinned" feel = CSS `position:sticky` + scrub, NOT GSAP `pin:true`
**Symptom:** the `/studio` rebuild used GSAP `pin:true` for the hero media, the about copy, the
services header and the works gallery. Result: the works pinned section was **cut off at the top**
(couldn't see row 01), the **next row only expanded after the previous fully collapsed** (no overlap),
the rollout was **too short/abrupt**, the hero video **shrank to nothing** on first scroll and **didn't
move with the viewport**, the large about copy **didn't move with the viewport**, and after the last
works row the **scroll jumped back up the page**.
**Cause:** the source (`oddlymade.webflow.io`) uses **zero** Webflow/GSAP pin. Re-reading its IX2 +
computed styles: every "pinned" feel is **a CSS `position: sticky; top:0` inner inside a TALL outer
section + a ScrollTrigger `scrub` transform** — confirmed on `works-sticky-wrp` (sticky) in an 8100px
`works-wrapper`, `about-sticky-elem`, `service-header-sticky`, and the hero video (scrub `width 55→110%`
+ `y 0→110vh`). GSAP `pin:true` behaves differently: it injects a pin-spacer (the jump-back on release),
hard-locks the element (`justify-center` then clips the first row), and a short pin distance gives a fast
rollout.
**Rule / fix (validated live, settled-scroll):** for sticky/scroll-forward sections use
**`position:sticky; top:0` on an inner + a tall outer (`min-height: N×100vh`) + ScrollTrigger `scrub`**;
never `pin:true`. Consequences that fixed each bug: sticky inner starting at the top (no `justify-center`)
→ row 01 fully visible; **overlap the open/close** (next row opens at timeline `+1.0` while this closes at
`+0.9`) → next expands as current collapses; **all** rows collapse (no last-row special-case); a **tall
outer** (~1 viewport of scroll per row) → long slow rollout; sticky (no pin-spacer) → **no jump-back**; the
hero grows by animating **`width`** (not a transform) so the **mouse-parallax transform** never fights it,
and an **opacity-only** load intro (not `scale 0.4`) removes the "shrink to nothing". `overflow-x-clip` on
an ancestor is **sticky-safe** (verified) and kills horizontal scroll from oversized display words /
x-sliding media. Generalised into `components/` (`StickyScrubGallery`, `StickyGrowMedia`, `WordSwapSticky`,
`StickyHeaderList`).

## 2026-06-18 — site-harvest must learn LAYOUTS + accumulate reusable components (site-synthesizer)
**Symptom / gap:** the skill captured a source's *motion* (`motion-forensics.md`) but not its *layout*, and
re-authored every section by hand each run — so whole sections were **missed entirely** (services, archive,
news, footer on the oddlymade study) and nothing accreted toward "synthesize a new site from what you've
learned." The user's stated goal: both "recreate this site" **and** "given brand guidelines + references +
a prompt, compose a new experience."
**Rule / fix:** treat the skill as a **site synthesizer with a parts bin.** Added (1) **`components/`** — a
library of token-driven (`--site-*`), brand-agnostic, reduced-motion-safe section components + a
**`components/INDEX.md`** manifest (props, effect_type, reduced-motion, the source pattern each generalises);
(2) **`references/layout-forensics.md`** — capture a `layout-spec.json` (section order/roles, grid
structure, **sticky/scrub wrapper detection**, type roles) and map each section to a library component;
(3) wired **two modes** into `SKILL.md` + `section-catalog.md` — *recreate-a-source* (layout-spec +
motion-spec → compose + match) and *synthesize-from-brief* (archetype + components → style with kit). Step 4
now **composes from the library** and Step 9 **generalises new reusable sections back into it**. Build is
composition over hand-authoring; the components carry the motion + a11y the burn-ins got right.

## 2026-06-18 — Motion replication: READ the source's animation definitions, don't infer the effect from sampled deltas
**Symptom:** the `/studio` "Selected Work" interaction was rebuilt **3×** and rejected each time. Every
attempt was a **hover** image-reveal of a partial right-side panel — because the coarse `motion-spec.json`
(pointer-pass forensics) had labeled `a.work-elem` as `effect_type: hover-reveal` with a `translateX`
image. The real source effect is **none of that**.
**Cause:** the effect was inferred from **sampled transform deltas + a pointer-hover probe**. A hover
happened to be over the works region during sampling, so a **scroll-scrubbed** effect got mislabeled as
**hover**; and a transform sample (`translateX ~1134px`) got mistaken for the mechanic when the real
animation is a **`width` wipe**. Inference from samples can get both the **trigger** (scroll vs hover) and
the **property** (width vs transform) wrong — and you can't tell from screenshots.
**Rule / fix:** when the source exposes its animation **definitions**, read them first — it's the
highest-fidelity, lowest-effort path. For a Webflow site, `fetch()` the page JS bundle and decode the
**IX2 timeline JSON** (`Webflow.require("ix2").init({...})` — `timing`/`stagger`/`ease`, `wf:transform`
keyframes, and the trigger: `wf:scroll`/`wf:hover`/`wf:load`). Here that yielded, in ONE pass, the exact
mechanic for the works gallery (timeline `t-b957a122`: `.work-img width 0%→100%` stagger .6, then
`width 100%→0%`+`x→100vw`, list shifts `y -3rem…-10rem` — a **pinned scroll-scrub, not hover**, image
**full row width**), plus the follow-cursor (`a-8`: ±50vw/50vh over 500ms), about word-swap, marquee
(20s linear), and hero grow — replacing days of guessing. For a GSAP site, read the source/inline scripts
(timeline `.to()` targets, `scrub`, `pin`, easing). **Always classify the effect by its TRIGGER from the
definition, not by whether motion appeared while a pointer was over it.** Treat `motion-spec.json` as a
hint to verify against source, never as ground truth for the mechanic. Folded a "read source animation
definitions" step into `references/motion-forensics.md`.

## 2026-06-18 — Verifying pinned/scrubbed layouts under Lenis: judge only at FULLY-SETTLED scroll
**Symptom:** screenshots of the `/studio` about→works transition showed an alarming **overlap** — the
"Selected Work" header and the works rows colliding, the first work image open over the about heading.
Looked like a broken pin/spacer. It was not.
**Cause:** Lenis smooth-scroll (`duration ~1.1s`) **plus** a `scrub: 1` ScrollTrigger (~1s catch-up) mean
the rendered frame lags the scroll input by ~1–2s. Capturing right after driving the scroll (or even at a
reported `window.scrollY`) shows a **mid-settle** frame where two adjacent pinned sections are transiently
co-resident. `window.scrollY` itself is unreliable mid-settle (reads the input target, not the painted
position). `getBoundingClientRect` told the truth: `introHeader.bottom (646) == stage.top (646)` — the
sections are **adjacent, zero overlap by construction**. An opaque background "fix" changed nothing
(correctly — there was no real overlap).
**Rule / fix:** when verifying pinned/scrubbed layouts under a smooth-scroll engine, only judge at a
**fully-settled** position: drive the scroll, then wait ≥ (engine duration + scrub seconds) before
screenshotting; confirm at a settled rest. Trust **`getBoundingClientRect` adjacency/overlap** over
scroll-position math. A clean settled frame (here: about section alone filling the viewport at its mid-pin,
works full-bleed band alone at its scrub point) is the real signal; mid-settle "collisions" are artifacts,
not bugs. (Driving the engine deterministically — `lenis.scrollTo(y,{immediate:true})` — needs the
instance exposed; if it isn't, settle-and-wait + rects is the reliable fallback.)

## 2026-06-18 — GSAP owns `transform`: co-locating it with a Tailwind translate / inline transform breaks layout
**Symptom:** a `hover-reveal` thumbnail (`/studio` work rows) popped up as a small **displaced** colored
square instead of a frame occupying the row. At rest it looked centered; the moment GSAP animated it, it
jumped out of position.
**Cause:** the element used **three** competing transform sources — Tailwind `-translate-y-1/2` (for vertical
centering), an inline `style={{transform:"translate(14%,-50%)"}}`, AND GSAP `xPercent`/`scale`. `transform`
is a **single CSS property**: GSAP writes the whole matrix (`translate(14%,0) scale(.94)` — no `yPercent`),
which **wipes the `-50%` centering**, so the box drops by half its height.
**Rule / fix:** **let GSAP own the transform outright.** Position with non-transform properties
(`inset-y`/`top`+`bottom`, flex/grid), and animate only via GSAP (`xPercent`/`scale`/`opacity`). Never mix a
Tailwind `translate-*` utility or an inline `transform` on the same element GSAP animates. If you must center
*and* GSAP-translate, do BOTH in GSAP (`gsap.set(el,{xPercent:14,yPercent:-50})` and keep `yPercent:-50` in
the tweens). Validated: thumbnail now sits inside the row (`thumb_within_row:true`), reveals to
`matrix(1,0,0,1,0,0)`. Noted in the `hover-reveal` row of `animation-taxonomy.md` + `gsap-scroll.md`.

## 2026-06-18 — Real axe gate caught contrast that computed spot-checks missed (2 traps)
**Symptom:** the `/studio` build passed hand-rolled `getComputedStyle` contrast spot-checks, but the
**real `@axe-core/playwright` gate** (run under `reducedMotion:'reduce'`) flagged **2 serious
color-contrast** nodes a spot-check never caught.
**Cause / two reusable traps:**
1. **A Tailwind `text-[var(--x)]` utility (specificity 0,1,0) loses to a scoped component class**
   `.studio .studio-eyebrow` (0,2,0). The override silently didn't apply — the eyebrow stayed the base
   accent (`#2a2af5`, 2.42:1 on ink) while the *numerals* (a plain span, no competing class) took the
   override fine. A spot-check that only sampled the numerals missed it.
2. **axe-core does NOT exclude `aria-hidden="true"` text from `color-contrast`.** A decorative outlined
   "ghost" headline (light fill + `-webkit-text-stroke`) reads fine to the eye (the stroke carries it)
   but axe sees only the 1.1:1 fill and flags it — `aria-hidden` does not suppress the rule.
**Rule / fix:** (1) override a scoped component color with an equally-/more-specific **scoped modifier**
(`.studio .studio-eyebrow.on-dark{color:…}`), not a utility — or author the variant in CSS. (2) Outlined/
low-contrast display text must make its **fill** pass (axe can't see the stroke); a light ghost fill can't
meet 3:1 on a light bg — use an accent fill that passes (here `#2a2af5` on bone = 6.3:1) or don't render
it as text. (3) **Run the real axe gate, not a computed spot-check** — install `@axe-core/playwright`,
audit under reduced motion (settled state), `withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa'])`; it must
use `browser.newContext()` (not `newPage()`). Validated: `/studio` 2 serious → **0** after both fixes.

## 2026-06-18 — Motion forensics is scroll-only: blind to pointer/hover/cursor motion
**Symptom:** capturing `oddlymade.webflow.io` (a creative-studio site) the scroll pass found pin/
parallax/scrub/reveal but **0 of the 2 effects that are the site's signature** — a custom "view project"
follow-cursor and hover-reveal work rows that slide an image into frame. The most distinctive motion was
completely missed.
**Cause:** the capture pass steps `scrollY` and samples transforms; it **never fires pointer events**, so
any hover/mousemove-driven motion is invisible. The taxonomy also had no vocabulary for it.
**Rule / fix (validated before commit):** added a **pointer pass** to `scripts/capture-motion.mjs` +
`references/motion-forensics.md`, and `hover-reveal` / `cursor-follow` rows to `animation-taxonomy.md`.
Two hard traps inside it, both validated live: (1) **synthetic `mousemove`/`dispatchEvent` does NOT
trigger GSAP-driven cursors** — they read the real `mousemove`; a pure-`browser_evaluate` pointer pass
falsely reports "no cursor." Use **real Playwright input** (`page.hover`, `page.mouse.move`). (2) In this
MCP env `browser_run_code_unsafe` was unavailable (`__fn__ is not a function` on every shape) — fall back
to the MCP's native **`browser_hover`** + ref-targeted `browser_evaluate`, or the standalone node script.
(3) Overlapping pinned rows share coordinates → only the front 1–2 are hoverable; scroll each into view.
**Validated:** live oddlymade (recovered `.view-project-follow-cursor` + `a.work-elem`) AND a built
`/studio` control with known deltas (hover thumbnail `opacity 0→1, tx 45→22, scale .94→1`; cursor
`opacity→1` + translate tracks pointer).
**End-to-end node-script run (validate-the-actual-artifact, not just the MCP path):** running
`capture-motion.mjs` itself (project `playwright`) reliably auto-detects **hover-reveals** on both live
oddlymade and the built `/studio` (cursor-follow on `/studio`: `mean_pointer_dist 16px`, x-range 533 —
unambiguous). BUT it did **not** auto-detect oddlymade's **hot-zone-gated** cursor from a cold scrape:
the cursor only lights over specific gallery rows, and an unattended candidate-hover probe doesn't reliably
land there (overlapping pinned rows are mostly unreachable). The detection *logic* is sound (proven on the
ungated `/studio` cursor); **auto-detecting an opacity/hot-zone-gated follow-cursor needs the right
candidate hovered** — the guided MCP/sub-agent pass (hover the obvious work rows) catches it, the cold
script is best-effort. Improvements that did help: hover real candidates via `page.hover` (auto-scroll;
raw `mouse.move` to post-scroll-stale coords misses), **spread the probe across all candidates** (the
first few are nav links), and test **combined x+y travel near the pointer** (vertically-stacked rows
barely move the cursor's x).

## 2026-06-18 — Fingerprint per-SITE, not per-platform ("it's Webflow" tells you nothing)
**Symptom:** the IX2/Lottie fingerprint built on `warhol-arts.webflow.io` (IX2:35 + Lottie:7) did **NOT
generalize** to a second Webflow site. `oddlymade.webflow.io` is a Webflow *shell* whose motion is
hand-coded **GSAP 3.15 + ScrollTrigger + SplitText + Lenis**, with only **2 incidental `data-w-id`** nodes
and **zero Lottie**. Assuming "Webflow ⇒ IX2/Lottie" would have looked for the wrong engine.
**Cause:** platform host (`.webflow.io`) is independent of the motion stack — Webflow exports static HTML
that authors freely augment with custom GSAP.
**Rule / fix:** always read the actual fingerprint (gsap/ScrollTrigger/ScrollSmoother/Lenis + IX2-count +
Lottie-count + inline `pin:`/`scrub:`/`SplitText`) before assuming the engine. A **low `data-w-id` count
on a Webflow host means "custom GSAP," not "no motion."** Noted in `references/motion-forensics.md` gotchas.

## 2026-06-18 — cursor-follow build trap: custom cursor hides on a stray pointerout and never returns
**Symptom:** the `/studio` custom follow-cursor tracked the pointer but its **opacity stayed 0** (invisible
in use) — caught by the pre-commit positive-control measurement, not the eye.
**Cause:** a one-shot `shown` flag flipped opacity to 1 on first move, while a `pointerout` listener
(`if (!e.relatedTarget) hide()`) fired on a stray child `pointerout` during normal movement and set
opacity 0 — after which the one-shot never re-showed it.
**Rule / fix:** for a `cursor-follow`, **show on `pointermove`** (re-arm each time the pointer re-enters)
and **hide only when the pointer truly leaves the viewport** (`documentElement` `mouseleave`), never on a
child `pointerout`. Always gate behind `(prefers-reduced-motion: no-preference) and (hover:hover) and
(pointer:fine)` and add `.cursor-live` to hide the native cursor only while driving. Folded into the
`cursor-follow` row in `references/animation-taxonomy.md`.

## 2026-06-16 — Killing the dev server with `taskkill //IM node.exe` nukes the MCP servers
**Symptom:** stopping the Next dev server (to clear a stale CSS cache) with
`taskkill //F //IM node.exe` killed **every** node process — including the stdio MCP servers the
Claude Code client had spawned (Playwright, filesystem, context7). Playwright was then unavailable
mid-run for the very screenshots the verify/compare steps need.
**Cause:** `//IM node.exe` matches by image name, so it targets all node processes, not just the
project's dev server. MCP servers run as node.
**Rule / fix:** never image-name-kill node. Stop only the dev server you started — kill by **port**
or by the background task's **PID**. On Windows:
`for /f "tokens=5" %p in ('netstat -ano ^| findstr :3947 ^| findstr LISTENING') do taskkill /F /PID %p`
or, from Git Bash, `npx kill-port 3947`. Better: end the background task you launched via its task
handle rather than killing processes at all. Also note Turbopack can serve a **stale `globals.css`**
after edits — prefer restarting the dev server (or a production build) over `taskkill` to refresh CSS.

## 2026-06-17 — `fullPage` screenshot leaves off-screen GSAP reveals blank
**Symptom:** a full-page Playwright screenshot of a finished build came back with the hero rendered
but everything below it blank/dark. Looked like reveals were stuck at `opacity:0` (a MUST-not).
**Cause:** `Reveal` uses `gsap.from(..., {opacity:0})` fired by ScrollTrigger; a `fullPage` screenshot
renders the whole page **without scrolling**, so triggers for off-screen elements never fire and they
stay at their initial `opacity:0`. The reveals are actually fine for real users.
**Rule / fix:** before judging or capturing a build, **drive a scroll pass** (step through
`scrollHeight`, dispatching `scroll`) so all ScrollTriggers fire, then assert **0 elements at
`opacity:0`** (`document.querySelectorAll('main *')` → computed opacity) before the screenshot.
Already noted in `references/gsap-scroll.md`; promoted here because it recurred on the Linear build.

## 2026-06-17 — Dark-theme: `/70` muted text on near-black fails AA
**Symptom:** axe flagged 1 serious color-contrast violation (6 nodes) on a dark build — the diff
mockup's line-number gutter and a stats footnote used `text-muted/70`, computing ~3.2–3.4:1 vs the
4.5:1 AA threshold for small text. (Dark-mode sibling of the light-mode brand-accent entry below.)
**Rule / fix:** on dark surfaces, small/secondary text uses the **full** muted token (≈5.6:1), never
an opacity-reduced variant (`/70`, `/60`). Reserve sub-opacity for large/decorative text only. Run
the Step-6 axe gate on the dark build specifically — light-mode contrast intuition under-counts here.

## 2026-06-17 — axe color-contrast is non-deterministic mid-animation
**Symptom:** running the Step-6 axe gate on a GSAP scroll page returned **0, then 1, then 7**
color-contrast violations across runs — same build, different counts. Under `prefers-reduced-motion:
reduce` the same page was **clean** (0 contrast nodes).
**Cause:** axe folds each element's **live rendered `opacity`** into its contrast ratio. While a
`gsap.from(...,{opacity:0})` reveal or a scrubbed tween is in flight, the element is genuinely
low-contrast *at that instant*, so axe flags it — but only transiently. The count depends on which
tweens happen to be mid-flight when axe runs.
**Rule / fix:** audit contrast on the **settled** page — run the axe gate under
`emulateMedia({ reducedMotion: 'reduce' })` (final, stable state), or after driving a full scroll pass
and waiting for all tweens to finish. Never trust a contrast result captured mid-reveal. (Sample motion
*with* motion on for forensics; audit a11y *with* motion off — two separate runs.)

## 2026-06-17 — Pinned/horizontal scroll regions fail keyboard-a11y + can trap scroll
**Symptom:** axe flagged `scrollable-region-focusable` (serious) on a pinned horizontal-scroll
section's track. Separately, pinned sections risk trapping motion-averse users if the pin isn't lifted
under reduced motion.
**Cause:** the reduced-motion fallback for a horizontal section is a native `overflow-x:auto` strip —
a scrollable region with no focusable child is unreachable by keyboard. And a `pin:true` ScrollTrigger
left active under reduced motion holds the viewport with no animation to justify it.
**Rule / fix:** (1) any native-scroll fallback gets `tabIndex={0}` + `role="region"` + an `aria-label`.
(2) **Never pin under reduced motion** — gate pin/scrub/horizontal in the `(prefers-reduced-motion:
no-preference)` `matchMedia` branch only; the reduce branch must leave the section as normal,
fully-reachable flow. Verify: emulate reduce, scroll to the footer, assert it's reachable (no trap).
Captured in `references/animation-taxonomy.md` (horizontal + pin rows).

## 2026-06-17 — Motion forensics: ScrollSmoother pins + coarse step both undercount
**Symptom:** first real `motion-forensics` run (against `gsap.com/scroll`) returned good signal —
libraries `gsap@3.14.2 / ScrollTrigger / ScrollSmoother / data-speed`, and the parallax stack's exact
`data-speed` values (0.8 / 2.0 / 1.2) — but mis-classified the **pinned** windmill as `pinned:false`,
read its **900° rotation as only 346°**, and isolated just 5 regions on a heavily-animated page.
**Cause:** (1) ScrollSmoother transforms one `#smooth-content` wrapper instead of `position:fixed`-
pinning, so the "`rect.top` ≈ 0 held constant" pin heuristic never fired. (2) Step = `scrollHeight/110`
(~152px on a 16.7k-px page) undersampled the large scrubbed rotation. (3) Reveals sharing a transformed
ancestor weren't isolated by per-node opacity (read 1→1).
**Rule / fix (validated against gsap.com/scroll on re-run):**
1. **Drive Smoother via its own API, not `window.scrollTo`.** First fix attempt inferred pins from
   per-pair screen-stability but still drove with `window.scrollTo` — Smoother lagged each step so
   *every* node read held (`held=188/210`): a blanket false positive. Correct: `sm =
   window.ScrollSmoother.get(); sm.scrollTo(y, false)` (instant, lag-free); use `sm.scrollTrigger.end`.
2. **Pin = sustained CONTIGUOUS held run, < ~90% of frames.** Whole-page "held" = the page never
   scrolled (driver bug), not a pin. With (1)+(2): windmill wrapper `#pin-windmill` → held run ~21
   frames (~8%) = pinned ✓; `data-speed` layers → not pinned ✓.
3. **Pin on wrapper, transform on child** — `#pin-windmill` pinned, `#pin-windmill-svg` rotates.
4. **Unwrap rotation** (atan2 wraps at ±180): windmill 346° → true **900°**. Keep rotate as float.
All folded into `references/motion-forensics.md` + `scripts/capture-motion.mjs`. Re-run CONFIRMED the
windmill pin; treat low `regionCount` on a visibly-animated page as under-captured, not motion-free.
5. **Batch-reveal capture (later closed):** jump-scrolling fires `play none none none` before sampling,
   so reveals read 1→1. Fix: take the first sample at **`y=0`** (below-fold reveals sit at their
   `opacity:0` from-state), flag `f0.o<0.1 && peakO>0.9`, and **group ≥3 sibling reveals under one
   parent → `batch-stagger`**. Classify reveals by **opacity only** — a transform-offset test
   false-matches parallax layers (they carry a `y` offset at load). Validated on the /scroll lab
   (6 reveals → batch groups; zero parallax false positives); gsap.com/scroll itself has no
   opacity-reveals (the "community grid fade-in" was an inference that didn't hold).

## 2026-06-17 — Motion forensics is GSAP-centric: blind to Webflow IX2 + Lottie
**Symptom:** probing `warhol-arts.webflow.io` (a Webflow site) the fingerprint reported only
`gsap@3.12.5 / ScrollTrigger / Lenis` and missed two engines carrying real motion: **Webflow IX2**
(`window.Webflow`, 35 `[data-w-id]` interaction nodes) and **Lottie** (bodymovin + lottie-web, 7
instances). IX2 interactions and Lottie vector animation were invisible to the classifier.
**Cause:** the library fingerprint only checks gsap/ScrollTrigger/ScrollSmoother/Lenis/`data-speed`.
Lottie motion is vector-internal (SVG/canvas drawn frame-by-frame) — **not DOM-transform-sampleable**,
like the `canvas-webgl` case. IX2 is a whole interaction engine the tool doesn't name.
**Rule / fix:** fingerprint must also name **Webflow IX2** (`window.Webflow` / `[data-w-id]`) and
**Lottie** (`window.bodymovin`/`lottie` script / `[data-animation-type=lottie]`); add a `lottie`
`effect_type` to `animation-taxonomy.md` flagged **not DOM-replicable → approximate in 2D or embed the
Lottie**. Treat IX2 nodes as "engine present, partially covered" and report it rather than silently
under-capturing. **Implemented + validated** in `scripts/capture-motion.mjs`: warhol → fingerprint
`Webflow-IX2:35 + Lottie:7`, 7 `lottie` regions; gsap.com → neither (negative control). ✓

## 2026-06-17 — `window.scrollTo` silently fails to drive smooth-scroll engines → add a drivenOK guard
**Symptom:** the ScrollSmoother false-positive (everything reads pinned) has a broader root: programmatic
`window.scrollTo` doesn't reliably move a smooth-scroll engine, and the engine's instance often isn't
reachable to drive directly — on warhol, **Lenis was active but not exposed at `window.lenis`**, so the
tool couldn't call `lenis.scrollTo`.
**Cause:** per-engine special-casing (the current ScrollSmoother-only path) doesn't generalize — there's
always another engine or an unreachable instance.
**Rule / fix (CORRECTED after validation — the first framing was wrong):** the real fix is the
**reachable-instance driver** — `ScrollSmoother.get().scrollTo(y,false)` and, added this run,
`window.lenis.scrollTo(y,{immediate:true})` when reachable. A `drivenOK` guard checking that
**`window.scrollY` tracked the target does NOT catch the ScrollSmoother case** — validated: forcing
`window.scrollTo` on gsap.com still moved `scrollY` (drivenOK stayed *true*); the lag is in the
smoother **transform**, not in `scrollY`. So `drivenOK` was kept but **re-scoped honestly**: it only
catches the page **not scrolling at all** (custom/virtual scrollers, an unreachable hijack) → then the
spec is flagged `confidence: low` (pin/parallax unreliable). It is *not* the ScrollSmoother
generalization the earlier CHANGELOG line claimed. **Lesson: validate a guard against the failure it
claims to catch before committing the claim** — here the positive control (gsap.com forced-window)
falsified it. Implemented + validated in `scripts/capture-motion.mjs`.

## 2026-06-16 — Kit lacks social-proof / product-visual fields
**Symptom:** generated sites systematically under-represent customer logos, product screenshots, and
testimonials vs. real marketing pages — because `brand_kit.json` carries none of these. First seen
critiquing the Stripe demo (all three variants scored low on "product mockups"; no logo wall).
**Rule / fix:** do not fabricate logos/metrics/testimonials to close the gap. Recommend extending the
upstream `brand-teardown` kit schema (or a `site-harvest` assets input) to optionally carry
`customers[]`, product imagery, and an attributed `testimonial` — each with licensing caveats — and
render those sections only when real assets are supplied.

## 2026-06-16 — Brand accent fails AA as small text on light
**Symptom:** the measured brand accent used directly as small text (eyebrows, tags, fine print) on
white/near-white fails axe color-contrast (~4.1–4.4 vs the 4.5 AA threshold). Found by the Step-6 axe
gate on the Stripe demo (5 nodes).
**Rule / fix:** derive a darker **`--color-brand-ink`** token for small text on light surfaces (keep the
bright accent for fills/large text), and avoid sub-`text-muted` opacities for fine print. Documented in
`references/design-system.md`; the gate must run before declaring done.

## 2026-06-16 — GSAP ScrollTrigger selector scoped under useGSAP
**Symptom:** a scroll-spy / cross-component ScrollTrigger logs "Element not found" and never fires;
the targeted elements live outside the component.
**Cause:** `useGSAP(fn, { scope: ref })` scopes selector strings (including `ScrollTrigger.create`
triggers) to `ref`.
**Rule / fix:** when targeting elements outside the component, resolve them with
`document.getElementById(...)` and pass the element (or omit `scope`). Documented in `references/gsap-scroll.md`.
**Generalizes to ANY GSAP API taking a selector inside `useGSAP`** — confirmed on the pop lab:
`Draggable.create(el, { bounds: ".play-area" })` resolved `.play-area` *inside* the scoped sticker
(an ancestor), threw `Cannot read properties of undefined (reading 'nodeType')`, and spewed 26
cascading "Invalid scope" warnings. Fix: resolve bounds to an **element** first
(`ref.current.closest(".play-area")`), never pass a selector string into a scoped plugin call.
