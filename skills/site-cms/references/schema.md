# `site-content.json` schema

The canonical content layer for a site. One file per site at
`output/sites/<slug>/site-content.json`. It is the **single source of truth**: the running
Next.js editor reads it (via `CMS_CONTENT_PATH`) and writes edits straight back to it.

```jsonc
{
  "meta": {
    "slug": "oxide",                       // site folder + canvas filename
    "title": "OXIDE — the Tarnish",        // <title>; editable (path "meta.title")
    "updated": "2026-06-30",               // stamped automatically on each save
    "fonts": "https://fonts.googleapis.com/css2?family=Anton&...&display=swap",  // optional, for a standalone renderer
    "tokens": {                            // PRESENTATION — not editable
      "bg": "#0E1316", "accent": "#C8893A", "fontHead": "'Anton',system-ui,sans-serif", "...": "..."
    }
  },
  "sections": [
    { "id": "hero", "type": "hero", "fields": { "headline": "Turn the", "accent": "gain.", "...": "..." } },
    { "id": "tarnish", "type": "spec-list",
      "fields": { "kicker": "...", "heading": "...", "image": "/oxide-hero.png" },
      "items": [ { "term": "Circuit", "value": "Discrete JFET" } ] }
  ]
}
```

## The editable-field contract

**Editable** = every string leaf under `meta.title`, `sections[].fields.*`, and
`sections[].items[].*`. Each has a stable, **section-relative path** (resolved against the sections
array by `components/cms/path.ts` — *not* a literal object path):

| Location | Path |
|---|---|
| `meta.title` | `meta.title` |
| `sections[id=hero].fields.headline` | `hero.headline` |
| `sections[id=line].items[0].title` | `line.items[0].title` |

In the Next.js components these paths are bound with `<Editable path="hero.headline" />` (text) or
`<EditableImage path="tarnish.image" />` (image — the field holds the image URL).

`meta.tokens` and `section.type` are **not** editable (presentation/structure); they survive every
edit untouched.

## Image fields

An image is just a string field holding a URL (`"image": "/oxide-hero.png"`). Bind it with
`<EditableImage>`; the swap flow uploads to `PROJECT/public/cms/` and writes the new `/cms/<file>`
path back into the field. Any field name can be an image — what makes it an image is the component
that binds it.

## Component props (controls)

A section can also carry a **`props`** bag holding tunable values for its parts-bin component,
edited via sliders/fields (see the editor-kit README "Component controls"). It is **separate from
`fields`** (copy) so knobs and text never collide:

```jsonc
{ "id": "hero", "type": "hero",
  "fields": { "headline": "Turn the" },
  "props":  { "growDistancePx": 1800, "restWidth": "30vw" } }   // ← control overrides
```

- Path scheme: `hero.props.growDistancePx` (leaf) and `hero.props` (whole bag, for `useControls`),
  resolved by `path.ts`. The bag is **lazily created** on first write; a section with no overrides
  has no `props` key (the component uses its own prop defaults).
- Values are stored **serialized** — a unit-string prop is written as `"30vw"`, a number as `1800`
  (per each control's `valueType`; see `components/controls-schema.ts` `serialize()`).
- Which props are exposed + their ranges come from `<Component>.controls.ts` (site-harvest parts-bin).
  Only perceptual-and-safe props are exposed; structural props stay JSON-only.

## Site theme

An optional top-level **`theme`** object, written by the editor's Theme panel (`ThemePanel.tsx`):

```jsonc
"theme": {
  "colors": { "--site-ink": "#1d3557", "--site-accent": "#e63946" },   // any of the 5 parts-bin tokens
  "fonts":  { "display": "Fraunces", "body": "Manrope" }               // names from theme.ts FONTS
}
```

- Paths: `theme.colors.--site-ink`, `theme.fonts.display`, and `theme` (whole object, read-only use).
  Resolved by `path.ts` before the section rules, so **no section may use the id `theme`**.
- Lazily created on first write; a site never themed has no `theme` key and renders as before.
- Only plain colour values are applied (hex, rgb/rgba, hsl/hsla, a colour name); anything else is ignored.
- `meta.tokens` / `meta.fonts` (above) are separate: they describe the site's own defaults and are not
  touched by the panel.

## Layout: order + offsets (ADR-0003)

- **Section order** is the `sections[]` array order. The editor's grip/up-down reorder rewrites it.
- **`offsets`** (optional, top level) maps a `Movable` key to a pixel offset:
  `"offsets": { "hero.wordmark": { "x": 24, "y": -10 } }`. Keyed by logical path, so it survives reorder.

## Version history

Snapshots live beside the file in `.history/<id>.json` (`{ savedAt, kind, label?, content }`, `kind` =
`original` | `named` | `auto`). They are a record of this file, not part of it; restoring one writes its
`content` back as `site-content.json`. See the kit README "Version history".

## Structure vs copy

The inline editor changes **copy**, **image paths**, a component's **`props`**, the site **`theme`**,
section **order** and element **offsets**. Adding or removing sections or list items is still edited
directly in `site-content.json` (then refresh the page).

## Section IDs

`section.id` must be unique within a site (it's the path prefix). Keep it short and slug-like
(`hero`, `tarnish`, `line`, `cta`, `footer`).
