// Site-wide theme: the 5 parts-bin colour tokens + a display/body font pair, stored in
// site-content.json under `theme` and turned into CSS here. Pure (no node/browser deps) so the
// same CSS can be rendered on the server (no flash) and live on the client while editing.
//
// Fonts are a CURATED list of free Google Fonts only. Licensed/paid faces are never offered
// (site-harvest MUST NEVER ship a paid font). Fonts load from Google's CDN in the visitor's
// browser; nothing is downloaded into the project.

export type Theme = {
  colors?: Record<string, string>;
  fonts?: { display?: string; body?: string };
};

/** The parts-bin token set (mirrors site-harvest components/controls-schema.ts SITE_TOKENS). */
export const COLOR_TOKENS: { binds: string; title: string; fallback: string }[] = [
  { binds: "--site-paper", title: "Paper (background)", fallback: "#faf9f5" },
  { binds: "--site-ink", title: "Ink (text / marks)", fallback: "#141413" },
  { binds: "--site-muted", title: "Muted (secondary)", fallback: "#6b6b6b" },
  { binds: "--site-hairline", title: "Hairline (dividers)", fallback: "rgba(0,0,0,0.15)" },
  { binds: "--site-accent", title: "Accent (highlight)", fallback: "#d97757" },
];

export type FontDef = { family: string; role: "display" | "body"; fallback: string; weights: string };

/** 20 free Google Fonts. `weights` is the exact css2 axis spec each family supports. */
export const FONTS: FontDef[] = [
  // display
  { family: "Oswald", role: "display", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "Bebas Neue", role: "display", fallback: "sans-serif", weights: "" },
  { family: "Anton", role: "display", fallback: "sans-serif", weights: "" },
  { family: "Archivo", role: "display", fallback: "sans-serif", weights: "wght@400;700;900" },
  { family: "Space Grotesk", role: "display", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "Syne", role: "display", fallback: "sans-serif", weights: "wght@400;700;800" },
  { family: "Unbounded", role: "display", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "Bricolage Grotesque", role: "display", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "Fraunces", role: "display", fallback: "serif", weights: "wght@400;700" },
  { family: "Playfair Display", role: "display", fallback: "serif", weights: "wght@400;700" },
  { family: "DM Serif Display", role: "display", fallback: "serif", weights: "" },
  { family: "Instrument Serif", role: "display", fallback: "serif", weights: "" },
  // body
  { family: "DM Sans", role: "body", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "Manrope", role: "body", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "IBM Plex Sans", role: "body", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "Work Sans", role: "body", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "Figtree", role: "body", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "Karla", role: "body", fallback: "sans-serif", weights: "wght@400;700" },
  { family: "Source Serif 4", role: "body", fallback: "serif", weights: "wght@400;700" },
  { family: "Lora", role: "body", fallback: "serif", weights: "wght@400;700" },
];

const byFamily = (f?: string) => FONTS.find((x) => x.family === f);

/** One Google Fonts css2 URL for the given families (unknown names are dropped). */
export function fontsHref(families: (string | undefined)[]): string | null {
  const defs = [...new Set(families)].map(byFamily).filter(Boolean) as FontDef[];
  if (!defs.length) return null;
  const q = defs
    .map((d) => `family=${d.family.replace(/ /g, "+")}${d.weights ? `:${d.weights}` : ""}`)
    .join("&");
  return `https://fonts.googleapis.com/css2?${q}&display=swap`;
}

function stack(f?: string): string | null {
  const d = byFamily(f);
  return d ? `"${d.family}", ${d.fallback}` : null;
}

/** Accept only plain colour values, so a stored string can never inject extra CSS. */
const SAFE_COLOR = /^(#[0-9a-fA-F]{3,8}|rgba?\([0-9.,\s%]+\)|hsla?\([0-9.,\s%deg]+\)|[a-zA-Z]+)$/;

/**
 * CSS for the theme. Colours go on `:root` and on any element marked `data-site-theme`
 * (put that attribute on the ancestor where the site sets its own --site-* tokens, or the
 * theme cannot override them). Fonts set --site-font-display / --site-font-body and point
 * the site's `.font-display` utility, headings and body text at them.
 * Returns "" when nothing is themed, so an untouched site renders exactly as before.
 */
export function themeCss(theme?: Theme | null): string {
  if (!theme) return "";
  const decls: string[] = [];
  for (const t of COLOR_TOKENS) {
    const v = theme.colors?.[t.binds];
    if (typeof v === "string" && SAFE_COLOR.test(v.trim())) decls.push(`${t.binds}:${v.trim()}`);
  }
  const display = stack(theme.fonts?.display);
  const body = stack(theme.fonts?.body);
  if (display) decls.push(`--site-font-display:${display}`);
  if (body) decls.push(`--site-font-body:${body}`);
  if (!decls.length) return "";

  let css = `:root,[data-site-theme]{${decls.join(";")}}`;
  if (body) css += `html body{font-family:var(--site-font-body)}`;
  if (display) css += `html .font-display,html h1,html h2,html h3{font-family:var(--site-font-display)}`;
  return css;
}
