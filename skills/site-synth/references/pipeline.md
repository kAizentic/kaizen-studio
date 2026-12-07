# Pipeline — handoffs

`site-synth` is glue. Each stage is an existing skill; pass artifacts forward unchanged. The **front**
of the pipeline depends on the intake head (`intake.md`); both heads converge at stage 2
(`design-patterns`) and share everything after.

**If `run: afk`:** the Alignment Gate runs *before* stage 1 and pre-resolves the forks these stages
would otherwise ask about (head, vibe, blueprint, variant, budget) into `BUILD-CONTRACT.md`; the
stages then read the contract instead of prompting (`run-modes.md`). Deploy stays separately gated.

## Clone head (stage 1a)
| Stage | Skill | Input | Output (artifact) |
|---|---|---|---|
| 1a | `brand-teardown` | URL/domain (+ BRANDFETCH_API_KEY) | `brand/brand_kit.json` (+ `brand_brief.md`, reference capture) |

## Original head (stage 1b — replaces teardown)
| Stage | Skill | Input | Output (artifact) |
|---|---|---|---|
| 1b | `frontend-design` + `ui-ux-pro-max` | design brief (type, audience, feeling) | `design-system/MASTER.md` + `experience-brief.json` |

## Shared spine (both heads)
| Stage | Skill | Input | Output (artifact) |
|---|---|---|---|
| 2 | `design-patterns` | `brand_kit.json` **or** `experience-brief.json`+design-system, + vibe + constraints | **design directive JSON** (archetype/hero/motion/type/color/recipes) |
| 2b | `prototype` (variant loop) | directive | 3 directions on `?variant=` → operator picks. **Central to `original`, optional in `clone`.** In `afk`, picked at the Alignment Gate. |
| 2c | asset/component gen | chosen direction + directive | components + imagery (`references/asset-generation.md`) — 21st.dev magic / generators / assets |
| 3 | `site-harvest` | kit-or-brief + directive (+ reference) | a runnable Next.js app (`app/`, components, assets) |
| 4 | `site-harvest` critique + gates | built site (+ `brand/reference/`) | `CRITIQUE.md` + axe/Lighthouse results |
| 4c | `og-and-seo` | built site + kit/brief | metadata + `app/opengraph-image.tsx` + JSON-LD |
| 5 | `site-harvest` deploy (gated) | clean, gates-passed build | Netlify preview URL |
| 6 | `site-synth` | all of the above | `SITE-REPORT.md` |

## Rules of handoff
- Do **not** transform a sub-skill's output beyond what the next stage's input needs.
- **Interactive:** if a stage asks a question (blueprint confirm, vibe inference, variant pick),
  surface it to the user, don't answer on their behalf. **Afk:** those forks are pre-resolved in
  `BUILD-CONTRACT.md`; read it instead of prompting, and only pause for a genuinely *new* fork the
  contract didn't cover (`run-modes.md`).
- If a stage produces a gap (e.g. kit lacks logos), carry the gap forward honestly — never fabricate to
  smooth the pipeline (see each skill's guardrails / `FAILURE_LOG.md`).
- Skip stages already done (kit exists → skip teardown; directive supplied → skip patterns).
- A blocked gate (stage 4) stops the pipeline before deploy — in **either** run mode.

## Where artifacts live
Inside the target project: `brand/` (kit, brief, reference) or `design-system/` (original head),
`app/` (the site), `CRITIQUE.md`, `BUILD-CONTRACT.md` (afk runs), `SITE-REPORT.md`,
`public/ASSETS.md` (asset provenance).
