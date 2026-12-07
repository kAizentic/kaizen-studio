# Editor kit — inline visual editing for a Next.js site

Drop-in layer that makes a Next.js (app-router) site click-to-edit in `next dev`, persisting to a
single `site-content.json`. See `../CONTEXT.md` for terms and `../docs/adr/0001-*.md` for why.

## What's in here

```
components/cms/
  path.ts              get/set by dotted path ("hero.headline", "x.items[0].y")
  content.server.ts    server read of the canonical JSON via CMS_CONTENT_PATH
  ContentProvider.tsx  client state + optimistic update + debounced save
  Editable.tsx         <Editable as="h1" path="hero.headline" /> — click-to-edit text
  EditableImage.tsx    <EditableImage path="hero.image" /> — click-to-swap image
  controls.tsx         useControls() + <ControlsPanel> — attribute fields/sliders for a
                       component's props (from its <Component>.controls.ts manifest)
  EditToggle.tsx       floating Edit/Done toggle (?edit=1)
app/api/cms/route.ts        PATCH { path, value } -> writes JSON (dev only)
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
