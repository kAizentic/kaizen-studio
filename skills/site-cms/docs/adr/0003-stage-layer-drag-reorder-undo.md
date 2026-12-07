# v3 stage layer: free-drag reposition, section reorder, undo/redo, motion freeze

**Status:** accepted (extends ADR-0001; the editing surface is still the browser per ADR-0002)

v2 was click-to-edit text/images only; structure and layout were "edit `site-content.json`, then
refresh." v3 makes three more things inline — **free-drag reposition of any element**, **section
reorder**, and **undo/redo** — while keeping v2's model intact (section-relative paths, one canonical
`site-content.json`, dev-only saves, edits commit on blur).

Validated on a motion-heavy Next.js site (GSAP + ScrollTrigger + Lenis) before folding in — a throwaway
`/cms-edit` tracer proved every decision below in the browser.

## Decisions

1. **Free position = a stored `translate` offset, not absolute coordinates.** A `<Movable movePath>`
   stores an `{x,y}` px delta in `content.offsets[key]` and applies it as a `transform: translate` on
   top of the element's own layout. `translate` is layout-neutral (siblings don't reflow) and a delta
   survives responsive resizes far better than absolute coords. Rejected: converting elements to an
   absolute canvas (that's a design tool, and it throws away the responsive flow — the same reason Puck
   was rejected in the tracer).

2. **Transform ownership — never offset the node GSAP animates.** A scroll-animated element's
   `transform` is owned by GSAP; a drag offset on the same node collides. So `<Movable>` goes on a
   **static** element (A) or on a **wrapper/parent GSAP leaves alone** (B): a fan card's static tilt
   slot while GSAP animates the inner card; a span around a scaled word; a card riding a track GSAP
   translates. Then the drag and the scroll motion compose. (This is the codebase's own pre-existing
   rule — see any "static transform on a wrapper, animated on the inner" component.) Genuinely sticky/
   pinned elements are left out of `<Movable>` entirely (moving them fights the pin); they stay
   `<Editable>`-only. The drag `translate` is composed **outermost** so it's screen-space even on
   rotated elements.

3. **Reorder = the `sections[]` array order.** No new field — `<SortableSections>` permutes the array
   and persists it. Section-relative paths are unaffected (they key off `section.id`, not position).

4. **Undo/redo over the whole tree, coalesced per gesture.** History holds snapshots of the content
   tree (immutable updates → snapshots are cheap references). A drag fires hundreds of position
   updates, so a gesture snapshots **once** at pointerdown (`beginGesture` → `pending`) and commits
   that single pre-state on the first move — one undo step per drag. Text edits and ↑/↓ nudges are
   discrete (one step each; a no-op blur adds nothing).

5. **Two save shapes.** Field edits keep the lightweight debounced `PATCH { path, value }`. Structural
   ops (offset, reorder, undo/redo) write the whole tree via `PUT { content }`, debounced so a drag
   coalesces to one write. Both are dev-only.

6. **Motion freeze is opt-in, applied in render.** For GSAP/ScrollTrigger/Lenis sites,
   `<ContentProvider freezeMotion>` patches `window.matchMedia` to report `prefers-reduced-motion:
   reduce` while editing, so every scroll pin/scrub/reveal renders at its at-rest layout — visible and
   positionable — with **zero per-component change** (each component already gates motion behind a
   `no-preference` query, and its reduced-motion state IS its at-rest layout). It's called during
   render (not an effect) so it takes hold before the sections' effects run. Plain sites don't need it
   and keep using the `data-cms-editing` CSS hook.

7. **Completeness is a mechanical gate, not a judgement call.** Applying the editor by eyeballing the
   page reliably misses copy that lives inside components (a footer, a parallax caption, a marquee) and
   applies drag to only a subset of fields. So `init` ends with a **coverage audit**
   (`scripts/coverage-audit.js`, run in-browser at `?edit=1`) that walks the rendered DOM and reports
   every visible text run not bound to `[data-cms]` — `missed` must be empty before it's "done".
   Genuine non-content is opted out with `data-cms-ignore` (nav, attribution links, live counters); the
   editor's own chrome carries `data-cms-ui`; `<Movable>` stamps `data-cms-movable` so the audit can
   also list editable-but-not-draggable fields for review. This exists because the first real
   application missed the footer and parallax copy and had to be patched up interactively.

## Consequences

- New kit files: `Movable.tsx`, `SortableSections.tsx`, `freezeMotion.ts`. `ContentProvider` gains
  offsets/order/history + a bulk save; `EditToggle` gains ↶/↷ + keyboard; `api/cms/route.ts` gains
  `PUT`. `install_kit.mjs` copies `components/cms/` + `app/api/cms/` wholesale, so these ship with no
  installer change.
- `site-content.json` gains an optional `offsets` map; section order becomes editor-writable. Older
  files without `offsets` work unchanged (absent = no offset).
- Structure that's still file-only: adding/removing sections or list items, and `tokens`.
