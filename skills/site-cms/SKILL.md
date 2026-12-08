---
id: site-cms
name: site-cms
provenance: authored
slug: site-cms
description: Inline visual editor for a Next.js site — in the live render (in the browser, at the next dev URL) click copy or images to edit them in place, drag sections and elements to rearrange them, and set the site's colours and fonts, with undo/redo and restorable version history, persisting to a single site-content.json in the vault. Use when the user wants to edit a site's content in place, "edit it like a front-end CMS", click-to-edit a built site, set up inline/visual editing for a Next.js project, or edit site copy with the real production preview.
version: 3.2.0
category: Coding
status: active
hitl_gate: confirm
tags: [cms, inline-editor, nextjs, visual-editing, content]
inputs:
  - a Next.js (app-router) project + a site-content.json of its copy
outputs:
  - an inline-editable site (next dev, in the browser) writing to output/sites/<slug>/site-content.json
tools: [Read, Write, Edit, Bash]
triggers:
  - edit the site content in place
  - inline / visual editing for my site
  - click-to-edit the built site
  - edit site copy like a CMS with the real preview
  - set up the inline editor for my site
dependencies: []
composes_with: [site-harvest, site-synth, brand-teardown]
owner: the operator
last_updated: 2026-12-08
---

# site-cms

An **inline visual editor** for a Next.js site: in the browser at the `next dev` URL you click a
headline or image **in the real render** and edit it in place; the change saves to a single canonical
`site-content.json` in the vault. It is a hand-rolled thin layer — the **editor kit** in
`editor-kit/` — not a third-party CMS.

Read `CONTEXT.md` (terms) and `docs/adr/` (0001 the architecture; 0002 why the browser is the
surface — an Obsidian canvas web card was tried and dropped: Obsidian renders a localhost card blank;
0003 the arrange layer: reorder, free drag, undo/redo, motion freeze; 0004 component controls).

```
browser → http://localhost:<port>/?edit=1   (next dev — the real render)
   click text/image in the render ─▶ optimistic update + PATCH /api/cms
                                             │
                                             ▼
                       output/sites/<slug>/site-content.json   (one source of truth)
```

Below: `SITE` = `output/sites/<slug>`, `PROJECT` = the Next.js project
(e.g. `Desktop/studio-runs/<name>-next`).

## Prerequisites

- A Next.js **app-router** project with the `@/* -> ./*` tsconfig alias.

## Command: `init <slug>` — make a site inline-editable

1. **Seed content.** Create `SITE/site-content.json` from the project's current copy (or a
   `brand_kit.json` / site-synth intent-first directive). Schema + the editable-field/path scheme: `references/schema.md`,
   `references/section-catalog.md`.
2. **Install the editor kit** into the project:
   `node "SKILL/scripts/install_kit.mjs" <PROJECT> <abs path to SITE/site-content.json>` — copies
   `components/cms/` + `app/api/cms/` and writes `PROJECT/.env.local` (`CMS_CONTENT_PATH`).
3. **Content-layer refactor** (one-time, per the `editor-kit/README.md` recipe): in each section
   component replace inline copy literals with `<Editable path="…">` / `<EditableImage path="…">`,
   read list lengths via the content, and wrap the page in `<ContentProvider>` + `<EditToggle>`
   (`export const dynamic = 'force-dynamic'`). Add `<SiteTheme />` first inside the provider and
   `<ThemePanel />` before `<EditToggle />` for the site-wide colours/fonts panel; render sections
   through `<SortableSections>` and wrap draggable elements in `<Movable>` for the arrange layer
   (kit README). If the site has entrance animations that hide content
   (e.g. a `.reveal` class), add `html[data-cms-editing] .reveal{opacity:1!important;transform:none!important}`
   and make rAF-based animations visibility-resilient (see the kit README) so editors always see
   every field.
4. **Run + verify:** `npm run dev` in `PROJECT`, then `npx tsc --noEmit` to catch type errors.
5. **Open the editor:** `http://localhost:<port>/?edit=1` in the browser.
6. **Completeness gate — do not skip.** With the editor open and the page fully scrolled/settled, run
   `scripts/coverage-audit.js` (paste the whole file as a browser `javascript_tool` call at `?edit=1`,
   or into the DevTools console). It mechanically lists every visible text run the wiring missed — the
   hard gate is `missed` empty. Wire each miss (or mark genuine non-content with `data-cms-ignore` —
   never clear the gate by ignoring real copy). This is what makes an `init` complete on the first pass.
   Full walkthrough: `examples/init-with-coverage-gate.md`.

Tell the user: click the **Edit** toggle, click any text/image in the render, type / swap, click
away. Edits save automatically (debounced) to `site-content.json`.

## Command: `edit <slug>` — resume editing

Ensure `next dev` is running in `PROJECT` (start it if not), then open
`http://localhost:<port>/?edit=1` in the browser. Nothing to rebuild — edits are live.

## Command: `sync <slug>` — durability / production

The vault's `site-content.json` is already the source of truth (the app reads/writes it via
`CMS_CONTENT_PATH`), so there is nothing to copy. For a production build, also write a project-local
`PROJECT/content/site-content.json` (the kit's default fallback) and run `next build`; the save/upload
routes are hard-disabled outside dev.

## How it works (the kit)

- `<Editable>` renders the value and, in edit mode (`?edit=1`), becomes contentEditable; it commits
  on **blur** (caret never jumps) and `ContentProvider` debounce-PATCHes `/api/cms`.
- `<EditableImage>` shows a **swap** button → file picker → `POST /api/cms/upload` saves to
  `PROJECT/public/cms/` and writes the new path back.
- **Arrange (ADR-0003):** `<SortableSections>` gives each section a grip + up/down to reorder (saved
  as the `sections[]` order); `<Movable>` gives an element a drag handle (saved to `offsets`).
  `freezeMotion` holds GSAP sections at rest while editing.
- **Theme:** `<ThemePanel>` sets the five `--site-*` colour tokens and a display/body font from 20
  curated free Google Fonts (saved to `theme`); `<SiteTheme>` renders it server-side in every mode.
- **Undo/redo:** every edit, drag, reorder and theme change is one step (↶/↷, Ctrl/Cmd+Z), for the
  editing session.
- **Version history:** every save also snapshots to `.history/` beside the content file (original +
  last 50 editing bursts + named versions). The **History** button lists them and restores one
  (restores are undoable). `history.server.ts` + `app/api/cms/history/`.
- Paths are **section-relative** (`hero.headline`, `line.items[0].title`), resolved against the
  sections array by `components/cms/path.ts` — not literal object paths.
- The save routes only run when `NODE_ENV==='development'`.

## Scope

- **Editable inline:** text, images, component props (opt-in controls), site colours + fonts,
  section order, element position.
- **Not inline yet:** adding/removing sections or list items — edit `site-content.json`, then refresh.
- Fonts are limited to the curated free list (no paid faces, by rule).
- Single Next.js project per site; `next dev` must be running to edit.

## Files

- `editor-kit/` — the copy-in layer (`components/cms/*`, `app/api/cms/*`) + integration `README.md`
  (edit, arrange, controls and theme recipes).
- `scripts/install_kit.mjs` — drop the kit into a Next.js project + wire `.env.local` in one command.
- `references/schema.md`, `references/section-catalog.md` — content model, path scheme, section types.
- `CONTEXT.md`, `docs/adr/` — glossary and the architecture decisions (0001–0004).
