# Editor kit — inline visual editing for a Next.js site

Drop-in layer that makes a Next.js (app-router) site click-to-edit in `next dev`, persisting to a
single `site-content.json`. See `../CONTEXT.md` for terms and `../docs/adr/0001-*.md` for why.

## What's in here

```
components/cms/
  path.ts              get/set by dotted path ("hero.headline", "x.items[0].y")
  content.server.ts    server read of the canonical JSON via CMS_CONTENT_PATH
  ContentProvider.tsx  client state + optimistic update + debounced save; section order,
                       free-drag offsets, undo/redo history; optional freezeMotion
  Editable.tsx         <Editable as="h1" path="hero.headline" /> — click-to-edit text
  EditableImage.tsx    <EditableImage path="hero.image" /> — click-to-swap image
  Movable.tsx          <Movable movePath="hero.wordmark"> — drag an element anywhere (ADR-0003)
  SortableSections.tsx renders sections in content order; grip drag + up/down reorder (ADR-0003)
  freezeMotion.ts      forces prefers-reduced-motion in edit mode so GSAP sections sit at rest
  controls.tsx         useControls() + <ControlsPanel> — attribute fields/sliders for a
                       component's props (from its <Component>.controls.ts manifest)
  theme.ts             site-wide theme: colour tokens, 20 curated free Google Fonts, themeCss()
  ThemePanel.tsx       <SiteTheme/> applies the theme; <ThemePanel/> edits it (colours + fonts)
  EditToggle.tsx       floating Edit/Done toggle (?edit=1) + undo/redo buttons, Ctrl/Cmd+Z + History
  HistoryPanel.tsx     version list: restore a saved version, or name the current one
  history.server.ts    server-only snapshots in .history/ next to site-content.json
app/api/cms/route.ts        PATCH { path, value } -> one field; PUT { content } -> whole tree (dev only)
app/api/cms/history/route.ts GET versions; POST save (named) / restore (dev only)
app/api/cms/upload/route.ts POST { file, path } -> saves to /public/cms, updates JSON (dev only)
```

## Integration recipe (one-time per project)

1. **Copy** `components/cms/` and `app/api/cms/` into the project (keep the `@/components/cms`
   import paths; the project needs the `@/* -> ./*` tsconfig alias, which create-next-app sets).
2. **Seed content:** put the site's copy in `site-content.json` (schema: `../references/schema.md`).
   Point the editor at it with `.env.local`:
   ```
   CMS_CONTENT_PATH=C:/…/<VAULT_ROOT>/output/sites/<slug>/site-content.json
   ```
   (Absolute path to the vault's canonical file = single source of truth, no copy to sync.)
3. **Content-layer refactor:** in each section component, replace inline copy literals with
   `<Editable>` / `<EditableImage>` bound to the matching path. Read list lengths/values from the
   content via `useCms()` (client components) — e.g. `cms.get('line.items')`.
4. **Wrap the page** (server component) and add the toggle:
   ```tsx
   export const dynamic = 'force-dynamic';
   export default function Home({ searchParams }: { searchParams: { edit?: string } }) {
     const content = getContent();
     return (
       <ContentProvider initial={content} editing={searchParams?.edit === '1'}>
         {/* sections */}
         <EditToggle />
       </ContentProvider>
     );
   }
   ```

## Component controls (attribute fields + sliders) — optional per section

Beyond copy/images, a section built on a parts-bin component can expose that component's tunable
**props** as editor sliders/fields, driven by the component's `<Component>.controls.ts` manifest
(site-harvest `components/`). Values persist to a per-section **`props`** bag in `site-content.json`
(`sections[id].props.<binds>`), separate from `fields` (copy).

Recipe (per section that wants it):
1. The parts-bin copy brings `<Component>.tsx`, `<Component>.controls.ts`, and `controls-schema.ts`
   into the project's `@/components/`.
2. In the section (a **client** component), read the overrides and mount the panel:
   ```tsx
   "use client";
   import StickyGrowMedia from "@/components/StickyGrowMedia";
   import manifest from "@/components/StickyGrowMedia.controls";
   import { useControls, ControlsPanel } from "@/components/cms/controls";

   export function Hero() {
     const props = useControls("hero", manifest);           // only overridden keys
     return (
       <section style={{ position: "relative" }}>           {/* panel anchors here */}
         <StickyGrowMedia {...props}>{/* media */}</StickyGrowMedia>
         <ControlsPanel sectionId="hero" manifest={manifest} />
       </section>
     );
   }
   ```
3. Open `?edit=1` → a ⚙ button top-right of the section opens the sliders. Edits save through the
   same debounced PATCH route as copy. `serialize()` writes unit-string props back as `"46vw"`.

Notes: the panel renders nothing outside edit mode; the section wrapper must be `position:relative`
(the panel is `position:absolute`). Structure (which sections/how many items) stays JSON-only, per v1.

## Arrange: reorder sections, drag elements (ADR-0003)

- **Sections:** render them through `<SortableSections>` (it reads `sections[]` order). In edit mode each
  section gets a grip (drag) and up/down buttons; the new order is saved as the `sections[]` order.
- **Elements:** wrap an element in `<Movable movePath="hero.wordmark">` to give it a drag handle; the
  offset saves to `content.offsets`. Put `Movable` on a wrapper GSAP does not animate, never on the
  animated node itself, so the offset composes with the motion instead of fighting it.
- **Motion-heavy pages:** `<ContentProvider freezeMotion>` makes edit mode report reduced motion, so
  every GSAP section shows its at-rest layout and can be edited. Guard refs inside `matchMedia`
  callbacks (`if (!ref.current) return`) when edit mode swaps an animated node out.
- Every edit, drag and reorder is **one undo step** (↶/↷, Ctrl/Cmd+Z, Ctrl+Shift+Z, Ctrl+Y). History
  lasts for the editing session.

## Site theme: colours + fonts (optional, whole site)

```tsx
import { SiteTheme, ThemePanel } from "@/components/cms/ThemePanel";
<ContentProvider initial={content} editing={editing}>
  <SiteTheme />          {/* first: renders the theme <style> + font <link>, server-side, no flash */}
  {/* sections */}
  <ThemePanel />         {/* edit mode only: "Theme" button above the Edit toggle */}
  <EditToggle />
</ContentProvider>
```

- **Colours** set the five parts-bin tokens (`--site-paper`, `--site-ink`, `--site-muted`,
  `--site-hairline`, `--site-accent`) on `:root` and on any element marked `data-site-theme`. If the site
  sets its tokens on a wrapper rather than `:root`, add `data-site-theme` to that wrapper, or the
  wrapper's own values win. Sections that deliberately re-set tokens deeper (an inverted band) keep theirs.
- **Fonts** come from a curated list of 20 free Google Fonts in `theme.ts` (never a paid face). The
  display font applies to `.font-display`, `h1`–`h3`; the body font to `body`. A heading that sets its
  own `font-family` through a class is not reached; change that class to use `var(--site-font-display)`.
- Fonts load from Google's CDN in the browser (cached by the browser). Nothing is downloaded into the
  project. While the panel is open it loads all 20 so each option previews in its own face.
- Values save to `theme` in `site-content.json` like any edit; every change is one undo step.

## Version history

Every save also records a snapshot in `.history/` next to `site-content.json` (nothing to wire: it
comes with the save route and the History button in `<EditToggle>`).

- **Original:** the file as it was before the first edit. Kept forever.
- **Autosave:** saves within 2 minutes of each other update one snapshot, so each autosave is the
  state at the end of an editing burst. The newest 50 are kept; older ones are deleted.
- **Named:** "Save version" in the panel names the current state. Kept forever.
- **Restore** (two clicks, no dialog) writes the version back and is one undo step.
- Size: one snapshot is the size of `site-content.json` (typically a few KB), so 50 autosaves stay
  well under 1 MB per site. If the content file lives in git, consider gitignoring `.history/`.

## Notes

- Edits commit on **blur** (not per keystroke) so the caret never jumps; saves are debounced 500ms.
- The save/upload routes are hard-disabled outside `NODE_ENV==='development'`.
- `whiteSpace: pre-wrap` on `<Editable>` renders `\n` as a line break in both view and edit modes.
- Uploaded images land in `/public/cms/` and the path is written back into the JSON.
- **Entrance animations:** (1) add `html[data-cms-editing] .reveal{opacity:1!important;transform:none!important}`
  so editors always see every field; (2) make rAF-based reveals (GSAP/IO) **visibility-resilient** —
  if `document.hidden`, snap to the final state instead of tweening, and add a `setTimeout` safety
  net. `requestAnimationFrame` is paused while a tab/webview is hidden (incl. the Obsidian web card),
  which otherwise freezes a tween mid-flight and leaves content invisible. (See oxide-next `Hero.tsx`.)
