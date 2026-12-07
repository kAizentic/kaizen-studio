# Intake — head (clone/original), vibe, constraints

## Step A — pick the intake head
Auto-detect from the input, then confirm:
- **`clone`** — a URL / brand / existing `brand_kit.json` is given, or fidelity-to-a-brand is the goal.
  → the URL-vs-brief-vs-kit logic below (`brand-teardown` head).
- **`original`** — no source site; the ask is design-led/distinctive ("internal Framer", "make
  something original", a design brief). → the **original head** (skip teardown): run `frontend-design`
  (anti-templated point of view) + `ui-ux-pro-max` (palette/font/style/UX-rule selection) →
  `design-system/MASTER.md`, capture an `experience-brief.json` (type, subject, audience, feeling/mood,
  optional brand inputs, constraints), and add the **3-variant exploration** step before build. The
  `experience-brief.json` + design-system is the kit-equivalent `design-patterns` consumes.

Both heads converge at `design-patterns` and share one spine (`pipeline.md`). The choice is also a
field in the Build Contract when `run: afk` (`run-modes.md`).

## URL vs brief (clone head)
- **URL / domain** → run `brand-teardown` to extract a real `brand_kit.json` (measured visuals + read
  positioning). Best fidelity.
- **Brief** (no site yet — a new brand) → assemble a **minimal kit** from what the user gives
  (name, one-line value prop, audience, any colors/font/logo) into the `brand_kit.json` shape, mark
  everything `inferred`/`source: user`, and **confirm gaps** before building. Never invent positioning
  the user didn't state.
- **Existing kit** → skip teardown; validate it has the fields the directive needs.

## Capture vibe
Offer the `design-patterns` vibe vocabulary: minimal · editorial · brutalist · corporate-clean ·
immersive/3D · playful · dark-luxe. If unspecified, infer 2–3 candidates from the kit and confirm —
don't assume.

## Capture constraints
- `2D-only` vs `webgl-ok` (WebGL needs a perf-budget + 2D fallback).
- Performance priority / "cheapest possible".
- Deploy intent (Netlify preview? none?) — remember it's gated.
- Reduced-motion is always honored regardless.

## Prior-art sweep (before any generation)
Run the `prior-art.md` lookup now: the `site-harvest` parts-bin (`components/INDEX.md`) → the target
project's own `app/components/**` (and sibling labs in the repo) → `site-harvest` `examples/*.md`.
Deeper surfaces (FAILURE_LOG, Design cards, sibling projects, vault) only for a named effect still
uncovered. Emit the **available-parts list** (`need → part → path | uncovered`) — it feeds Step 2c and
the `site-harvest` build, and in `afk` becomes a `BUILD-CONTRACT.md` section. Bounded: minutes, not an
expedition.

## Output of intake
A one-paragraph plan back to the user: **head (clone/original)**, input type, vibe (confirmed/candidate),
constraints, the budget note (free vs gated steps), the **available-parts list** (prior-art sweep), the
**run mode** (`interactive` default, or `afk` → go to `run-modes.md` and build the Alignment Gate + Build
Contract next), and the stages that will run. Then proceed through `pipeline.md`.
