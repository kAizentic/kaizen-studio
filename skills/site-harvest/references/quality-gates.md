# Quality gates — accessibility & performance

Award-grade means it also has to be *good*, not just pretty. Run these before declaring a build done
(and before any deploy). All local/free.

## Accessibility — axe (`@axe-core/playwright`)
Drive the running dev/preview build with Playwright and run axe on each key route/state:
- Zero **critical/serious** violations is the gate. Common catches: contrast (watch brand accent on
  white), missing alt text, unlabeled controls, heading order, focus visibility.
- Re-check the WebGL hero: the `<canvas>` is `aria-hidden` and decorative; ensure content is reachable
  and legible without it (the 2D fallback path).

## Performance — Lighthouse CI (`@lhci/cli`)
Run against the production build. Suggested budgets (tune per project):
- Performance ≥ 90, Accessibility ≥ 95, Best-Practices ≥ 95, SEO ≥ 90.
- **WebGL is the usual budget-buster** — if Performance fails, downgrade the hero to 2D
  (`design-patterns` directive `fallback_2d`) rather than shipping a slow page.
- Watch: image sizes (use `sharp` + responsive `webp/avif`), font loading (`next/font`), bundle from
  R3F/GSAP (lazy-load WebGL), CLS from late-revealing GSAP sections.

## Reduced motion
Verify with OS reduced-motion ON: GSAP/`matchMedia` and the WebGL gate both fall back, and **all
content is visible** (nothing stuck at `opacity:0`, no blank canvas).

## Design-slop detector — impeccable (`npx impeccable detect`)
A **deterministic** (no LLM, no API key) linter for the AI-design tells our LLM critique can miss or
rationalize: Inter-for-everything, purple→blue gradients, cards-nested-in-cards, gray text on colored
backgrounds, the rounded-square icon tile above every heading, bounce/elastic easing. Cheap and
offline — run it **before** the LLM compare-and-critique so the paid/slow pass starts from clean output.

```bash
# built static output, or point at the running preview URL (URL mode needs Puppeteer)
npx impeccable detect ./out --json        # or: npx impeccable detect http://localhost:3000 --json
```

- **Advisory gate, not a hard blocker** (unlike axe critical): every flag must be either *fixed* or
  *explicitly waived*. Waive a deliberate, on-brand choice inline with
  `<!-- impeccable-disable rule-name -->` (e.g. the kit genuinely specifies Inter) — never blanket-disable.
- It reads project config and inline comments, so honor `.impeccable/` if the target repo already has one.
- Fits the free/local-by-default rule: it's an external CLI (Node/`npx`), not a new MCP or paid step —
  no approval gate needed to run it. Do **not** run `npx impeccable install` (that drops a competing
  23-command skill + provider hooks); we only borrow the `detect` engine.

## Motion de-slop — the millisecond motion tells
`detect` (above) is the **static** slop gate; this is its **temporal** sibling. It's the motion analogue
of the prose de-slop pass — strip the machine-*motion* tells a defaulting model leaves behind. Run it
**after** the positive motion direction is built (the `design-patterns` directive + `gsap-scroll.md`),
as a last pass before the gates close.

**Crucially reference-free.** Step 7's motion *fidelity* diff scores how closely the build matches a
**source** (`brand/reference/motion-spec.json`) and only runs when a capture exists. This gate needs
**no reference** — it scores the build's own motion against a fixed rubric, so it also fires on **no-kit /
brand-agnostic effects-lab builds** (Step 0), which have no source to diff against. That's the hole it fills.

**How to run it** (free, Playwright only): capture the *built* site's motion the same way Step 7 does —
`references/motion-forensics.md` → emit the built `motion-spec.json` (scroll the effects so ScrollTrigger
fires; sample transforms/opacity/stagger/easing at checkpoints). Then score each region against the table
below. Report each hit as **name the problem · name the location (selector) · give the value · give the fix** —
a vague "the easing feels off" is rejected; every note carries a number.

**Motion tells** (priority order — stop at the first match per region):

| # | Tell | Fix (with the value) |
|---|---|---|
| 1 | `linear` easing on UI motion | ease-out for arrivals, ease-in for exits, ease-in-out for cycles. Linear = machine/countdown/marquee only. |
| 2 | Everything enters on the same frame | **50–100 ms stagger**: primary → secondary → decorative. |
| 3 | No sense of weight | duration encodes mass: heavy **400–600 ms**, light UI **150–250 ms**. |
| 4 | Fast move with no wind-up | anticipation keyframe **80–120 ms** prior, offset **15–25 px opposite** to travel. |
| 5 | Everything stops on one frame ("PowerPoint change") | offset secondary landings **3–6 frames** after primary, or slight overshoot → settle. |
| 6 | Midpoint looks accidental | screenshot at 50% of the transition — if the frame isn't intentional, fix the path/curve. |
| 7 | Aimless wiggle | justify it (subtle) or replace with deliberate motion. |
| 8 | Speed/weight mismatch | small element > 1 s = broken; heavy logo < 80 ms = glitchy. |
| 9 | Symmetric bounce | physics bounces **decay** in amplitude per cycle, never ping-pong. |
| 10 | Pure fade-in | pair opacity with position or scale — a fade says nothing about direction or weight. |

Plus the two motion **Tier-A banned defaults** `detect` doesn't score: `ease-in-out` (or no transition) on
state changes, and animating anything but `transform`/`opacity` (`top`/`left`/`width`/`height` = jank, not
just slop — though a deliberately scrubbed `width` grow like `StickyGrowMedia` is the sanctioned exception).

- **Advisory gate, same contract as `detect`:** every flag is *fixed* or *explicitly waived* — waive a
  deliberate choice inline with a one-line note (e.g. `linear` on a marquee band is correct, not a tell).
- **Archetype caveat (don't over-apply):** the banned defaults + the millisecond values are **near-universal**;
  a brutalist/utilitarian brief may legitimately want instant, unweighted state changes. Gate hard on the
  timing values; treat "everything must ease + stagger" as archetype-scoped, not law. A gate that fires on
  the build's *intended* signature is mis-calibrated.

_Provenance: *visual deslop motion tells* (the vault rubric), mined from
`leonxlnx/taste-skill` + `LobzyJay/motion-design-with-claude`'s `motion-design-critique`. Mine-don't-depend._

## Record
Note pass/fail + scores in `SYNTH-REPORT.md` (or the project critique). A failing gate blocks deploy;
the two slop gates (`detect`, motion de-slop) are advisory — each flag fixed or waived, not a hard block.
