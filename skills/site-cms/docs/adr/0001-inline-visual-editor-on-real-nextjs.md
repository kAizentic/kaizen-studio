# Inline visual editor on the real Next.js render, not a canvas content board

**Status:** accepted (supersedes the v1 canvas text-node board shipped 2026-06-30; the
Obsidian-first **surface** below is revised by ADR-0002 — editing is done in the browser)

We will edit a site's content by clicking copy/images **inside the real `next dev` render** of the
actual project, persisting to a single canonical `site-content.json`. The editor is a **hand-rolled
thin layer** ("editor kit": an `<Editable>`/`<EditableImage>` component, a dev-only save API route
that writes the content file, and an edit-mode toggle), dropped into the project after a one-time
**content-layer refactor** (components read `site-content.json`). It is surfaced **Obsidian-first**
by embedding the dev URL in a canvas web card; the webview is interactive, so editing happens inside
Obsidian with the app handling persistence.

## Considered options

- **Canvas text-node board + read-only preview card (v1, rejected).** You edit a board, not the
  render — too indirect; the user called it "poor." Obsidian markdown cards strip scripts, so the
  render itself can never be made editable there.
- **TinaCMS / Builder / Plasmic (rejected).** Purpose-built and robust, but they impose their own
  content model and runtime, take a quarter to swap out, and (heavier platforms) pull in paid/cloud
  dependencies — against the vault's free/local, zero-paid-spend default. We already have a canonical
  `site-content.json`; a third-party tool would reshape it.
- **Upgraded standalone single-file renderer (rejected as primary).** No Next.js dependency, but it
  is not the production build, so it fails the "same experience as the Next.js production preview"
  requirement. Demoted to an optional quick-preview at most.

## Consequences

- Each editable site must be a Next.js project with the content-layer refactor and a running
  `next dev`; there is no editing without the dev server. The standalone HTML path is no longer the
  product.
- One source of truth: the editor resolves `CMS_CONTENT_PATH` to the vault's `site-content.json`, so
  there is no project-vs-vault copy to sync.
- The editor kit is copied into each project, so improvements to it must be re-applied per project
  (acceptable; the kit is small and the projects are few).
- The Obsidian web card requires the core **Web viewer** plugin enabled and the dev server up; a cold
  open shows a connection error until `next dev` is running.
