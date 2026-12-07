# WebGL hero scenes (R3F)

Use only when the `design-patterns` directive sets `hero: "webgl-scene"` / `webgl: true` **and** the
brand can carry spectacle. WebGL is the highest-ceiling, highest-cost option — always ship a 2D fallback.

Install: `three @react-three/fiber @react-three/drei @types/three` (optional `postprocessing` /
`@react-three/postprocessing` for bloom/DOF). Confirm current R3F/drei API via context7.

## Hard rules
- **2D fallback is mandatory.** Render the 2D hero (e.g. `ParallaxMesh`) by default (SSR-safe); upgrade
  to the Canvas only on the client when **both** hold: not `prefers-reduced-motion: reduce` **and**
  WebGL is supported. Reduced-motion / no-WebGL users get the static 2D hero — never a blank canvas.
- **Client + lazy.** R3F is client-only; load the scene via `next/dynamic({ ssr: false })` so it stays
  out of SSR and the initial bundle.
- **Perf budget.** Cap `dpr={[1, 1.5]}`, prefer `frameloop="demand"` or low-rate motion, keep geometry
  light, `alpha: true` so the brand gradient shows through. Pause when offscreen if it scrolls away.
- **Brand, not noise.** Use measured palette colors; the scene is a backdrop behind legible content,
  not a readability hazard. Decorative — mark as such; it carries no claims.

## Pattern: backdrop picker
A `HeroBackdrop` client component decides 2D vs WebGL on mount and renders one:
- default/SSR → `ParallaxMesh` (2D);
- enhanced → a dynamically-imported `HeroScene` (R3F `Canvas`).

## Pattern: a tasteful, cheap scene
A single floating distorted solid (drei `Float` + `Icosahedron` + `MeshDistortMaterial`) or a sparse
points field in brand colors, slow rotation via `useFrame`, soft lights. Avoid heavy postprocessing
unless the perf budget allows. Harvest reusable rig/material patterns from the workspace's
`personal-portfolio-site/spatial-site-template` (already uses `three`/`ogl`).

## Verify
`npm run build` clean; with reduced-motion ON the 2D fallback renders (no Canvas); Lighthouse perf
budget still met (WebGL is the most common budget-buster — downgrade to 2D if it fails).
