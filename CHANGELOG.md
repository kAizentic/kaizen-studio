# Changelog

## 2026-12-08 `33aab7c..bc3c64e`

- Changed: the README describes site synthesis by its uses: rebuilding your own site on a modern stack, designing from a brief, and studying how well-made sites move.

## 2026-12-08 `0dfca8b..c3408c5`

- Changed: the README opens with what you can do with the tools in plain language (rebuild a site in your own brand, start from a brief, edit like a page builder, tune animations by feel), followed by how it works.

## 2026-12-08 `3b9f3c2..e7eeaf0`

### Added
- Site editor version history: every save is snapshotted. The History panel lists versions, names the current one, and restores one (a restore can be undone). The original and named versions are kept; autosaves are capped at 50.

### Changed
- The editor toolbar has a History button; the README and docs describe version history.

## 2026-12-08 `0f0cfb1..3aa4132`

- Changed: the README now describes all three tools up front (site synthesis, the visual website builder, the animation rig), with a Quick start and a comparison section for each.
- Added: site-cms sets the site's colors and fonts from a panel (five color tokens, display and body fonts from a curated free set), rendered server-side so there is no flash.
- Changed: theme changes, drags and edits are each one undo step.

## 2026-12-07 `fd43080..8f9e4df`

- **Added** `design-patterns`: picks a design direction from a catalogue of archetypes and emits a buildable directive.
- **Added** `brand-guide` (a static brand-guide site from a brand kit, with its test suite) and `apply-brand`.
- **Added** `og-and-seo` (metadata, share image, JSON-LD) and `interactive-hero-banner` (a layered, cursor-reactive hero).

## 2026-12-07 `1336086..162b4dd`

- **Added** site synthesis: `site-synth`, `site-harvest`, `motion-forensics`, `studio`. Builds a multi-section site from a source URL or a design brief, rebuilding its layout and motion.
- **Added** `site-cms`, an inline visual editor for the built site, with drag-reorder and undo.
- **Changed** `animation-rig`: a parity check between the bench and the live site; updated bench and write-back server.

## 2026-10-03 `6c03c23..48e5841`

### Added
- README: a "How this differs" section placing the rig and analyzers next to knob panels, timeline editors, write-back tools, motion linters and prop inference.

## 2026-10-03 `root..9a1e513`

### Added
- `animation-rig`: a live tuning bench that drives a component through a normalized 0-1 clock (time or scroll), auto-wires knobs from its props, and on Apply writes the tune back as call-site props.
- `analyzers/`: zero-dependency motion-hygiene lint with 21 paired regression fixtures, prop-to-control inference, and seam inference for React/TSX components.
