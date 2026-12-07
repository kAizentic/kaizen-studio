"use client";
// Controls layer — renders a component's control-manifest (<Component>.controls.ts from the
// site-harvest parts-bin) as attribute fields + sliders in edit mode, persisting each value to
// `<sectionId>.props.<binds>` in site-content.json via useCms(). The runtime companion to
// Editable (copy) / EditableImage (media): this edits a section's tunable PROPS.
//
// Generic on purpose: it consumes any object shaped like a manifest (kind/binds/valueType/…) and
// does NOT import the parts-bin schema types, so the kit stays standalone. serialize/deserialize
// here mirror controls-schema.ts `serialize()`.
import { useState } from "react";
import { useCms } from "./ContentProvider";

type Entry = {
  kind: string; binds: string; title?: string; valueType?: string;
  defaultValue?: any; min?: number; max?: number; step?: number; unit?: string;
  nudge?: number; tier?: string; note?: string;
  options?: { label: string; value: any }[]; routeTo?: string;
};
type Manifest = { component: string; entries: Entry[]; constraints?: { rule: string; note?: string }[] };

const isControl = (e: Entry) => ["number", "enum", "boolean", "color"].includes(e.kind);

/** slider/number → prop value written to JSON (unit-string props get `${v}${unit}`). */
function serialize(e: Entry, v: any) {
  if (e.kind === "number" && e.valueType === "string") return `${v}${e.unit ?? ""}`;
  return v;
}
/** stored prop value → slider number (strip the unit off a unit-string). */
function toNumber(e: Entry, stored: any): number {
  if (stored === undefined || stored === null) return Number(e.defaultValue ?? 0);
  if (e.valueType === "string" && typeof stored === "string") {
    const m = stored.match(/^(-?\d+(?:\.\d+)?)/);
    return m ? parseFloat(m[1]) : Number(e.defaultValue ?? 0);
  }
  return Number(stored);
}

/** Merged prop overrides for a section — spread onto the parts-bin component:
 *  `<StickyGrowMedia {...useControls('hero', manifest)}>`. Returns only overridden keys
 *  (the component keeps its own defaults for the rest). Live: re-derives on every edit. */
export function useControls(sectionId: string, manifest: Manifest): Record<string, any> {
  const cms = useCms();
  const bag = (cms?.get(`${sectionId}.props`) as Record<string, any>) || {};
  const out: Record<string, any> = {};
  for (const e of manifest.entries) if (isControl(e) && bag[e.binds] !== undefined) out[e.binds] = bag[e.binds];
  return out;
}

/** Editor panel for one section's controls. Renders nothing outside edit mode. Mount it inside a
 *  `position:relative` section wrapper (see kit README). */
export function ControlsPanel(
  { sectionId, manifest, title }: { sectionId: string; manifest: Manifest; title?: string },
) {
  const cms = useCms();
  const [open, setOpen] = useState(false);
  if (!cms?.editing) return null;

  const controls = manifest.entries.filter(isControl);
  const basic = controls.filter((e) => e.tier !== "advanced");
  const advanced = controls.filter((e) => e.tier === "advanced");
  const geq = (manifest.constraints || []).map((c) => /^(\w+)\s*>=\s*(\w+)$/.exec(c.rule)).filter(Boolean) as RegExpExecArray[];

  const num = (binds: string, e?: Entry) => {
    const entry = e || controls.find((c) => c.binds === binds);
    return entry ? toNumber(entry, cms.get(`${sectionId}.props.${binds}`)) : 0;
  };

  const write = (e: Entry, raw: any) => {
    let v = raw;
    // enforce simple `A >= B` constraints against the OTHER control's current value
    for (const [, A, B] of geq) {
      if (e.binds === A && typeof v === "number" && v < num(B)) v = num(B);
      if (e.binds === B && typeof v === "number") {
        const other = controls.find((c) => c.binds === A);
        if (other && num(A) < v) cms.set(`${sectionId}.props.${A}`, serialize(other, v)); // bump A up
      }
    }
    cms.set(`${sectionId}.props.${e.binds}`, serialize(e, v));
  };

  const field = (e: Entry) => {
    const cur = cms.get(`${sectionId}.props.${e.binds}`);
    if (e.kind === "number") {
      const n = toNumber(e, cur);
      return (
        <label key={e.binds} className="ctl">
          <span className="lab"><b>{e.title || e.binds}</b><i>{n}{e.unit || ""}</i></span>
          <input type="range" min={e.min} max={e.max} step={e.nudge ?? e.step} value={n}
            onChange={(ev) => write(e, parseFloat(ev.target.value))} />
          {e.note && <small>{e.note}</small>}
        </label>
      );
    }
    if (e.kind === "enum") {
      const v = cur ?? e.defaultValue;
      return (
        <label key={e.binds} className="ctl">
          <span className="lab"><b>{e.title || e.binds}</b></span>
          <select value={String(v)} onChange={(ev) => {
            const raw = ev.target.value; const asNum = Number(raw);
            write(e, !isNaN(asNum) && raw.trim() !== "" && (e.options || []).some((o) => o.value === asNum) ? asNum : raw);
          }}>
            {(e.options || []).map((o) => <option key={String(o.value)} value={String(o.value)}>{o.label}</option>)}
          </select>
          {e.note && <small>{e.note}</small>}
        </label>
      );
    }
    if (e.kind === "boolean") {
      const v = cur ?? e.defaultValue;
      return (
        <label key={e.binds} className="ctl row">
          <input type="checkbox" checked={!!v} onChange={(ev) => write(e, ev.target.checked)} />
          <b>{e.title || e.binds}</b>
          {e.note && <small>{e.note}</small>}
        </label>
      );
    }
    // color
    const v = (cur ?? e.defaultValue) as string;
    return (
      <label key={e.binds} className="ctl row">
        <input type="color" value={/^#/.test(v) ? v : "#000000"} onChange={(ev) => write(e, ev.target.value)} />
        <b>{e.title || e.binds}</b>
      </label>
    );
  };

  return (
    <div className="cms-controls" data-open={open || undefined}>
      <button className="gear" onClick={() => setOpen((o) => !o)} aria-expanded={open}
        title={`Controls — ${title || manifest.component}`}>⚙ {open ? "×" : title || manifest.component}</button>
      {open && (
        <div className="body">
          <div className="hd">{title || manifest.component}</div>
          {basic.map(field)}
          {advanced.length > 0 && <details><summary>Advanced</summary>{advanced.map(field)}</details>}
        </div>
      )}
      <style jsx>{`
        .cms-controls{position:absolute;top:8px;right:8px;z-index:40;font:12px/1.4 ui-sans-serif,system-ui,sans-serif}
        .gear{background:#15181b;color:#e8e6dc;border:1px solid rgba(255,255,255,.14);border-radius:6px;
          padding:5px 9px;cursor:pointer;letter-spacing:.04em}
        .body{margin-top:6px;width:250px;max-height:70vh;overflow:auto;background:#15181b;color:#e8e6dc;
          border:1px solid rgba(255,255,255,.14);border-radius:8px;padding:12px 12px 14px}
        .hd{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#8a887e;margin-bottom:8px}
        .ctl{display:block;margin:10px 0}
        .ctl.row{display:flex;align-items:center;gap:8px}
        .lab{display:flex;justify-content:space-between;align-items:baseline}
        .lab i{font-style:normal;font-variant-numeric:tabular-nums;color:#d97757}
        .ctl input[type=range]{width:100%;accent-color:#d97757;margin-top:4px}
        .ctl select{width:100%;margin-top:4px;background:#0e1113;color:#e8e6dc;border:1px solid rgba(255,255,255,.14);border-radius:5px;padding:4px}
        .ctl small{display:block;color:#8a887e;margin-top:3px;font-size:11px}
        details summary{cursor:pointer;color:#8a887e;text-transform:uppercase;letter-spacing:.1em;font-size:10px;margin-top:8px}
      `}</style>
    </div>
  );
}
