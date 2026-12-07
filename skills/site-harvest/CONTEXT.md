# Site Harvest

The skill that turns a `brand_kit.json` (+ optional reference captures) into a styled multi-section
marketing site. This glossary fixes the language we use when reasoning about the skill's *output
quality* and its *cost*, so design and cost trade-offs stay precise.

## Language

**Design quality**:
The absolute craft quality of the output site, judged against a reference-independent rubric
(typographic craft, spatial composition, color sophistication, hierarchy & focus, motion taste,
distinctiveness). It is *not* how closely the build resembles a source site.
_Avoid_: fidelity (a different, narrower idea — see below)

**Fidelity**:
How closely a build reproduces the *design language of a specific reference site*. A bounded,
reference-dependent measure used only when emulating a real site. Distinct from design quality:
a build can be high-fidelity to a mediocre original and still be low-quality.
_Avoid_: using "fidelity" as a synonym for quality

**SOTA benchmark**:
Whether the build is as award-grade as the **best in its archetype**, measured by *pairwise* comparison
against a category-matched award **exemplar** (ADR-0002, `references/sota-benchmark.md`). The **driver**
of the Step-4.5 iterate loop. Distinct from both other lenses: unlike **fidelity** it does not reproduce
a specific brand; unlike **craft** it is anchored to an external exemplar, not self-scored in isolation.
_Avoid_: conflating with fidelity (the exemplar is a quality yardstick, never a clone target — ip-ethics
distill-not-clone still holds); treating the automated verdict as ground truth (judge ≈70% reliable — a
human ratifies the ceiling call)

**Exemplar**:
A category-matched award-grade site (from `curated-sources.md`) used as the SOTA benchmark's quality
yardstick. Compared against, never copied.
_Avoid_: calling it a "reference" (that word means the clone source in fidelity)

**Distinctiveness**:
The degree to which a build escapes the generic "AI/shadcn-default" template look. A dimension of
design quality, scored as **judgment**, never a pass/fail gate.

**Cost**:
New paid external spend (v0 handoff, AI image generation, paid API/egress, hosting) — held at
**zero** by default. Token/compute cost is held only *roughly* flat, not strictly. Wall-clock and
built-page runtime cost are governed by existing gates, not what we mean by "cost" here.
_Avoid_: conflating token cost with paid spend; they move independently

**Expensive lever**:
Any of the gated, quality-raising-but-costly paths: the v0 high-fidelity handoff, AI image
generation, WebGL heroes, and building batches of UI variants. The opposite of the **fast path**.

**Fast path**:
The default, free, local build on the canonical stack (shadcn/ui + Magic UI + GSAP + Lenis), with
no paid calls. The surface on which design-quality gains must be found under this plan.

**Verified** (of a parts-bin component):
The **human** Step-5 judgment from `graduate-to-partsbin-sop`: a person mounted the component in the
harness and confirmed all four properties — it *renders*, it *scrubs*, it *recolours from the token
seam*, and it *falls back legibly under reduced-motion*. Recorded as `verified:<date>` in the INDEX
row marker. Only a human gate grants it; a machine check can **contradict** it but can never confer
it. The canonical Step-5 catch shows why: `DiagonalBorderSweep` ramping strokes from `--site-paper`
(invisible dark-on-dark) mounts, throws nothing, and paints — every machine check passes it.
_Avoid_: "verified by the harness" / using it for a **machine check** (they are different properties,
and the collapse is lossy in the direction that matters)

**Machine check**:
What `harness/verify.mjs` mechanically proves about a component: it mounts, throws nothing, paints,
its reveal resolves once scrolled, and its content is *present* under `prefers-reduced-motion: reduce`.
Necessary but never sufficient for **verified** — it raises confidence, it does not resolve provenance
(the *constraint collapse fork resolution* dual-flag gate: corroboration raises confidence,
only the human gate resolves provenance). Recorded in the generated `components/verify-results.json`,
never in the INDEX marker.
_Avoid_: treating a PASS as **verified**; reading *presence* under `reduce` as *legibility* (presence
is mechanical, legibility is judgment)
