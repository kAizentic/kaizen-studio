"use client";
// Site-wide theme: <SiteTheme/> applies the stored theme (colours + fonts) in every mode, and
// <ThemePanel/> is the edit-mode UI that changes it. Values persist to `theme` in
// site-content.json through useCms().set, so every change is one undo step and debounce-saved
// like any other edit. The button sits bottom-right above <EditToggle> (bottom-left is taken by
// Next's dev-tools badge, and editing only happens in dev). Place both once, inside <ContentProvider>:
//   <ContentProvider ...><SiteTheme /> ...page... <ThemePanel /><EditToggle /></ContentProvider>
import { useState } from "react";
import { useCms } from "./ContentProvider";
import { COLOR_TOKENS, FONTS, fontsHref, themeCss, type Theme } from "./theme";

/** Renders the theme's <style> + font <link>. Server-rendered on first paint, so no flash. */
export function SiteTheme() {
  const cms = useCms();
  const theme = (cms?.get("theme") ?? null) as Theme | null;
  const css = themeCss(theme);
  const href = fontsHref([theme?.fonts?.display, theme?.fonts?.body]);
  return (
    <>
      {href && <link rel="stylesheet" href={href} data-cms-theme-fonts="" />}
      {css && <style data-cms-theme="">{css}</style>}
    </>
  );
}

const isHex = (v: string) => /^#[0-9a-fA-F]{6}$/.test(v);

/** Read a token's current value from the page (what the site renders before any theme). */
function liveToken(binds: string, fallback: string): string {
  if (typeof window === "undefined") return fallback;
  const el = document.querySelector("[data-site-theme]") ?? document.documentElement;
  return getComputedStyle(el).getPropertyValue(binds).trim() || fallback;
}

export function ThemePanel() {
  const cms = useCms();
  const [open, setOpen] = useState(false);
  if (!cms?.editing) return null;

  const theme = (cms.get("theme") ?? {}) as Theme;
  // While the panel is open, load every curated font so each option previews in its own face.
  const previewHref = open ? fontsHref(FONTS.map((f) => f.family)) : null;

  const color = (binds: string, fallback: string) => theme.colors?.[binds] ?? liveToken(binds, fallback);
  const setColor = (binds: string, v: string) => cms.set(`theme.colors.${binds}`, v);
  const setFont = (role: "display" | "body", family: string) => cms.set(`theme.fonts.${role}`, family || undefined);

  return (
    <div data-cms-ui="" className="cms-theme">
      {previewHref && <link rel="stylesheet" href={previewHref} />}
      <button type="button" className="toggle" onClick={() => setOpen((o) => !o)} aria-expanded={open}>
        Theme
      </button>
      {open && (
        <div className="body" role="dialog" aria-label="Site theme">
          <div className="hd">Colours</div>
          {COLOR_TOKENS.map((t) => {
            const v = color(t.binds, t.fallback);
            return (
              <label key={t.binds} className="row">
                <span>{t.title}</span>
                <span className="pair">
                  <input type="color" value={isHex(v) ? v : "#000000"} onChange={(e) => setColor(t.binds, e.target.value)} aria-label={`${t.title} picker`} />
                  <input type="text" defaultValue={v} key={v} size={12} onBlur={(e) => e.target.value.trim() !== v && setColor(t.binds, e.target.value.trim())} aria-label={`${t.title} value`} />
                </span>
              </label>
            );
          })}
          {(["display", "body"] as const).map((role) => (
            <label key={role} className="row col">
              <span className="hd">{role === "display" ? "Display font (headings)" : "Body font"}</span>
              <select value={theme.fonts?.[role] ?? ""} onChange={(e) => setFont(role, e.target.value)}>
                <option value="">Site default</option>
                {FONTS.filter((f) => f.role === role).map((f) => (
                  <option key={f.family} value={f.family} style={{ fontFamily: `"${f.family}", ${f.fallback}` }}>{f.family}</option>
                ))}
                <optgroup label={role === "display" ? "Body faces" : "Display faces"}>
                  {FONTS.filter((f) => f.role !== role).map((f) => (
                    <option key={f.family} value={f.family} style={{ fontFamily: `"${f.family}", ${f.fallback}` }}>{f.family}</option>
                  ))}
                </optgroup>
              </select>
            </label>
          ))}
          <small>Free Google Fonts only. Changes save automatically; Ctrl+Z undoes.</small>
        </div>
      )}
      <style>{`
        .cms-theme{position:fixed;bottom:64px;right:16px;z-index:99999;font:12px/1.4 ui-sans-serif,system-ui,sans-serif}
        .cms-theme .toggle{display:block;margin-left:auto;padding:9px 16px;border-radius:999px;border:0;cursor:pointer;font-weight:700;background:#222;color:#eee;box-shadow:0 6px 20px rgba(0,0,0,.4)}
        .cms-theme .body{position:absolute;bottom:44px;right:0;width:min(300px,calc(100vw - 32px));max-height:70vh;overflow:auto;background:#15181b;color:#e8e6dc;border:1px solid rgba(255,255,255,.14);border-radius:8px;padding:12px;box-shadow:0 10px 30px rgba(0,0,0,.5)}
        .cms-theme .hd{display:block;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#8a887e;margin:4px 0 8px}
        .cms-theme .row{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}
        .cms-theme .row.col{flex-direction:column;align-items:stretch;margin-top:8px}
        .cms-theme .pair{display:flex;gap:6px;align-items:center}
        .cms-theme input[type=color]{width:28px;height:24px;border:0;padding:0;background:none;cursor:pointer}
        .cms-theme input[type=text],.cms-theme select{background:#0e1113;color:#e8e6dc;border:1px solid rgba(255,255,255,.14);border-radius:5px;padding:4px 6px;font:inherit;min-width:0}
        .cms-theme select{font-size:14px}
        .cms-theme small{display:block;color:#8a887e;margin-top:6px;font-size:11px}
      `}</style>
    </div>
  );
}
