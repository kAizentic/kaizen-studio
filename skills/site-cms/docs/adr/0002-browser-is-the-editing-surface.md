# The editing surface is the browser, not the Obsidian canvas

**Status:** accepted (revises the "Obsidian-first" surface choice in ADR-0001)

The inline editor is used in the **browser** at the `next dev` URL (`http://localhost:<port>/?edit=1`).
The original plan surfaced it Obsidian-first by embedding that URL in a canvas **web card**, on the
premise that the card's Electron webview would render the live app. In practice Obsidian's canvas
renders a **localhost web card blank**: enabling the core Web viewer plugin, reopening the vault, and
re-creating the card all failed; the served page has no framing-blocking headers, so the failure is
in Obsidian's canvas web-embedding, not the app.

Editing in the browser is verified and reliable (click-to-edit text + image swap, saving to
`site-content.json`), so we drop the canvas surface entirely rather than keep fighting a finicky,
version-dependent embed.

## Consequences

- No `.canvas` file or canvas generator; no Obsidian Web viewer dependency. The editor opens in the
  browser. The editor-kit (components, save routes, content model) is unchanged — only the surface.
- "Obsidian-first" is no longer a property of this skill; the vault still owns the canonical
  `site-content.json` that the browser editor reads and writes.
