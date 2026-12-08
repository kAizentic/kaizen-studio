// Resolve a logical content path against the site-content.json shape. Paths are
// section-relative, NOT literal object paths:
//   "meta.title"               -> content.meta.title
//   "hero.headline"            -> sections[id=hero].fields.headline
//   "line.items[0].title"      -> sections[id=line].items[0].title
// Pure (no node/browser deps) so it is safe in both client and server bundles.
export type Json = any;

function section(content: Json, id: string): Json {
  return (content?.sections || []).find((s: Json) => s.id === id);
}

// Resolve a path to its { container, key } so callers can read or write the leaf.
// `create` lazily initializes the optional `.props` bag on write (component control values).
function resolve(content: Json, path: string, create = false): { container: Json; key: string } | undefined {
  const meta = /^meta\.(.+)$/.exec(path);
  if (meta) return content?.meta ? { container: content.meta, key: meta[1] } : undefined;

  // Site-wide theme (ThemePanel), a top-level `theme` object, not a section:
  //   "theme"                       -> content.theme (whole object; read-only use)
  //   "theme.colors.--site-ink"     -> content.theme.colors["--site-ink"]
  //   "theme.fonts.display"         -> content.theme.fonts.display
  // Must precede the field rule below, which would otherwise read "theme" as a section id.
  // Lazily created on write, so a site that never touches the theme has no `theme` key.
  if (path === "theme") return content ? { container: content, key: "theme" } : undefined;
  const theme = /^theme\.(colors|fonts)\.(.+)$/.exec(path);
  if (theme) {
    if (!content) return undefined;
    if (!content.theme) { if (!create) return undefined; content.theme = {}; }
    if (!content.theme[theme[1]]) { if (!create) return undefined; content.theme[theme[1]] = {}; }
    return { container: content.theme[theme[1]], key: theme[2] };
  }

  // Component control values live in a per-section `props` bag, separate from copy `fields`:
  //   "hero.props.growDistancePx" -> sections[id=hero].props.growDistancePx
  //   "hero.props"                -> sections[id=hero].props  (whole bag; for useControls)
  const propLeaf = /^([^.]+)\.props\.(.+)$/.exec(path);
  if (propLeaf) {
    const s = section(content, propLeaf[1]);
    if (!s) return undefined;
    if (!s.props) { if (!create) return undefined; s.props = {}; }
    return { container: s.props, key: propLeaf[2] };
  }
  const propBag = /^([^.]+)\.props$/.exec(path);
  if (propBag) {
    const s = section(content, propBag[1]);
    return s ? { container: s, key: "props" } : undefined;
  }

  const item = /^([^.]+)\.items\[(\d+)\]\.(.+)$/.exec(path);
  if (item) {
    const s = section(content, item[1]);
    const el = s?.items?.[Number(item[2])];
    return el ? { container: el, key: item[3] } : undefined;
  }

  // Whole items array: "hero.items" -> sections[id=hero].items (so a component
  // can read list length/values via useCms). Must precede the field rule below,
  // which would otherwise mis-resolve "items" as fields.items.
  const itemsArr = /^([^.]+)\.items$/.exec(path);
  if (itemsArr) {
    const s = section(content, itemsArr[1]);
    return s ? { container: s, key: "items" } : undefined;
  }

  const field = /^([^.]+)\.(.+)$/.exec(path);
  if (field) {
    const s = section(content, field[1]);
    return s?.fields ? { container: s.fields, key: field[2] } : undefined;
  }
  return undefined;
}

export function getPath(content: Json, path: string): Json {
  const r = resolve(content, path);
  return r ? r.container[r.key] : undefined;
}

export function setPath(content: Json, path: string, value: Json): boolean {
  const r = resolve(content, path, true);
  if (!r) return false;
  r.container[r.key] = value;
  return true;
}
