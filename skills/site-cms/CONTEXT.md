# site-cms

The glossary for editing a site's content directly inside its rendered page. This context exists to
keep one distinction sharp: editing happens **in the render**, not in a side panel or a board.

## Language

**Inline visual editor**:
The product. You click a piece of copy or an image *in the rendered page* and edit it in place;
the change persists to the content file. Used in the browser at the `next dev` URL.
_Avoid_: CMS panel, content board, form editor

**Content board** (rejected):
The superseded v1 — editable copy lived in Obsidian canvas **text nodes** beside a read-only preview
card. Rejected because you edit the board, not the render. Kept here only to name what we moved away
from.
_Avoid_: treating the text-node canvas as the editor

**Production preview**:
The real `next dev` render of the actual project components — the fidelity bar. The thing in the
web card must *be* this, not an approximation of it.
_Avoid_: "preview" unqualified (it used to mean the standalone single-file HTML)

**Editable field**:
A single string (or image-path) leaf in `site-content.json`, addressed by a dotted **path**
(`hero.headline`, `line.items[0].title`). The unit you click to edit. One field ↔ one `<Editable>`
in the render.

**Edit mode**:
The runtime state (entered via `?edit=1` / a floating toggle) in which `<Editable>` fields become
clickable/contenteditable and the save path is live. Off in normal viewing and in production.

**Editor kit**:
The reusable, copy-in layer the skill ships into a Next.js project: the `<Editable>` /
`<EditableImage>` components, the dev-only save route, the edit-mode toggle, and the canvas
web-card generator. Not a dependency — source dropped into the project.

**Content-layer refactor**:
The one-time, per-project change that makes section components read their copy from
`site-content.json` (wrapped in `<Editable>`) instead of inline literals. Prerequisite for the
editor kit.

**Canonical content**:
The single `site-content.json` the editor reads and writes. There is exactly one during an edit
session — the editor resolves `CMS_CONTENT_PATH` (set to the vault's file by the skill) so there is
no copy-to-sync.
_Avoid_: maintaining separate "vault copy" and "project copy" that drift

**Surface**:
Where editing visually happens. The browser at the `next dev` URL (`http://localhost:<port>/?edit=1`).
The Obsidian canvas web-card surface was tried and dropped (see ADR-0002) — Obsidian's canvas renders
a localhost web card blank.
