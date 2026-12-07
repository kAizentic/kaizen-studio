# Selection — kit + vibe → archetype

Map the brand kit to an archetype with judgment, not a lookup table. Use these heuristics, then
sanity-check against the kit's tone.

## By industry / tone (starting points, not rules)
| Signal in kit | Lean toward | Avoid |
|---|---|---|
| fintech / B2B / trust, "infrastructure", enterprise | swiss-grid or bento; gradient-mesh hero; high-contrast-mono | brutalist, video-led |
| dev tools / API / technical | bento or magazine; kinetic-type or code-led; mono-accent | image-led glossy |
| agency / studio / portfolio | editorial-asymmetric or full-bleed; webgl or kinetic-type | swiss-grid (too plain) |
| consumer / lifestyle / commerce | image-led or full-bleed; duotone or gradient | brutalist |
| culture / music / fashion / bold | brutalist or full-bleed-immersive; webgl/video | swiss-grid |
| editorial / content / devrel | magazine; image-led; serif-editorial type | full-bleed-immersive |

Tone in `positioning.tone[]` overrides industry: a "plainspoken, calm" fintech → swiss-grid even if a
competitor went immersive. Never pick an archetype that fights the kit's voice unless the user asks.

## 2D vs WebGL gate
Choose `webgl: true` only when **all** hold: constraints include `webgl-ok`; the vibe is
immersive/premium/agency; the brand can carry spectacle; and you can define a **2D poster fallback**
(`fallback_2d`). Otherwise stay 2D (gradient-mesh / kinetic-type) — it's cheaper, faster, and passes
perf budgets more easily. WebGL must still honor reduced-motion (static poster) and a perf budget.

## Vibe inference (when none given)
From the kit, propose 2–3 candidate vibes and confirm with the user before committing. E.g. a premium
AI infra brand → {minimal, dark-luxe, immersive/3D}. Don't silently assume.

## Output discipline
One archetype + one hero + 1–3 motion signatures. More is noise. Every pick must appear in
`stack_recipes` (see `recipes.md`) so the builder can implement it. Record *why* in `rationale`.
