# 0004 — Component control manifests (attribute fields + sliders)

## Status
Accepted — 2026-07-11.

## Context
The editor edited **copy** (`<Editable>`) and **images** (`<EditableImage>`) but not a component's
tunable **props** — the sliders/fields a designer expects (grow distance, drift speed, parallax…).
The parts-bin components (site-harvest) already declare rich, typed props; there was no way to expose
a curated, safe subset of them in the live editor. The hard part is not the widget — it's deciding
*which* props to expose and their ranges, which is taste, not mechanism.

## Decision
Two-layer, three-part.

1. **Manifest** — each parts-bin component gets a sibling `<Component>.controls.ts` (schema:
   site-harvest `components/controls-schema.ts`). It separates the widget **kind** (slider/select/
   toggle/color) from the prop **valueType** (number vs unit-string), so `serialize()` writes the
   right value back. Which props + ranges are the curated (taste) layer, seeded from
   `visual-deslop-motion-tells`; an inference script auto-drafts the rest.
2. **Storage** — control values live in a per-section **`props`** bag in `site-content.json`,
   separate from `fields` (copy). `path.ts` gains `X.props.Y` (leaf) + `X.props` (bag) rules with
   lazy-create on write; a section with no overrides has no `props` key.
3. **Kit** — `components/cms/controls.tsx` adds `useControls(sectionId, manifest)` (merged prop
   overrides to spread onto the component) and `<ControlsPanel>` (the edit-mode sliders/fields UI),
   persisting through the existing debounced PATCH route. The kit is generic over manifest shape —
   it does not import the parts-bin schema types.

## Consequences
- New kit file `controls.tsx`; `path.ts` gains the `props` rules (copy/items paths unchanged —
  validated: fields are not polluted by props). `install_kit.mjs` copies `components/cms/` wholesale,
  so this ships with **no installer change** (as with ADR-0003).
- `site-content.json` gains an optional `props` map per section; older files without it work unchanged.
- Opt-in per section: a section wires `useControls` + `<ControlsPanel>` only if it wants knobs; its
  wrapper must be `position:relative` (the panel is `position:absolute`).
- Structure (sections/items/order) and site-level `--site-*` tokens remain out of scope here; the
  theme-token panel (`SITE_TOKENS` in the schema) is a follow-up.
