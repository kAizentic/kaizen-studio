"use client";
// Version history UI (edit mode). Lists saved versions of site-content.json newest first; "Restore"
// writes one back (the restore is itself one undo step, and is recorded as a new version, so nothing
// is lost); "Save version" names the current state so it is never pruned. Rendered by <EditToggle>.
import { useEffect, useState } from 'react';
import { useCms } from './ContentProvider';

type Version = { id: string; savedAt: string; label?: string; kind: 'original' | 'named' | 'auto'; bytes: number };

const when = (iso: string) => {
  const d = new Date(iso);
  return d.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
};

export function HistoryPanel({ onClose }: { onClose: () => void }) {
  const cms = useCms();
  const [versions, setVersions] = useState<Version[] | null>(null);
  const [error, setError] = useState('');
  const [label, setLabel] = useState('');
  const [confirm, setConfirm] = useState<string | null>(null);

  const load = async () => {
    try {
      const r = await fetch('/api/cms/history');
      const j = await r.json();
      if (!r.ok) throw new Error(j.error || 'failed');
      setVersions(j.versions); setError('');
    } catch (e: any) { setError(`Could not load history (${e.message})`); }
  };
  useEffect(() => { load(); }, []);

  const save = async () => {
    const r = await fetch('/api/cms/history', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ action: 'save', label }) });
    if (r.ok) { setLabel(''); load(); } else setError('Could not save version');
  };

  // Two-click restore (first click arms, second confirms) instead of a blocking confirm() dialog.
  const restore = async (id: string) => {
    if (confirm !== id) { setConfirm(id); return; }
    setConfirm(null);
    const r = await fetch('/api/cms/history', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ action: 'restore', id }) });
    const j = await r.json().catch(() => ({}));
    if (r.ok && j.content) { cms?.replaceAll(j.content); load(); } else setError('Could not restore that version');
  };

  return (
    <div data-cms-ui="" className="cms-history" role="dialog" aria-label="Version history">
      <div className="top">
        <span className="hd">Version history</span>
        <button type="button" className="x" onClick={onClose} aria-label="Close history">✕</button>
      </div>
      <div className="saverow">
        <input type="text" value={label} onChange={(e) => setLabel(e.target.value)} placeholder="Name this version" maxLength={80} aria-label="Version name" />
        <button type="button" onClick={save}>Save version</button>
      </div>
      {error && <p className="err">{error}</p>}
      {!versions && !error && <p className="dim">Loading…</p>}
      {versions && versions.length === 0 && <p className="dim">No versions yet. One is recorded on your first edit.</p>}
      {versions && versions.length > 0 && (
        <ul>
          {versions.map((v) => (
            <li key={v.id}>
              <span className="meta">
                <b>{v.label ?? 'Autosave'}</b>
                <i>{when(v.savedAt)}</i>
              </span>
              <button type="button" onClick={() => restore(v.id)} className={confirm === v.id ? 'armed' : ''}>
                {confirm === v.id ? 'Click to confirm' : 'Restore'}
              </button>
            </li>
          ))}
        </ul>
      )}
      <small>Autosaves keep the last 50 editing bursts. Named versions and the original are kept. Restoring can be undone.</small>
      <style>{`
        .cms-history{position:absolute;bottom:48px;right:0;width:min(320px,calc(100vw - 32px));max-height:70vh;overflow:auto;background:#15181b;color:#e8e6dc;border:1px solid rgba(255,255,255,.14);border-radius:8px;padding:12px;box-shadow:0 10px 30px rgba(0,0,0,.5);font:12px/1.4 ui-sans-serif,system-ui,sans-serif}
        .cms-history .top{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
        .cms-history .hd{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#8a887e}
        .cms-history button{background:#2a2f33;color:#e8e6dc;border:1px solid rgba(255,255,255,.14);border-radius:5px;padding:4px 8px;cursor:pointer;font:inherit;white-space:nowrap}
        .cms-history button.armed{background:#C8893A;color:#0a0f11;border-color:#C8893A}
        .cms-history .x{border:0;background:none;padding:2px 4px}
        .cms-history .saverow{display:flex;gap:6px;margin-bottom:10px}
        .cms-history input{flex:1;min-width:0;background:#0e1113;color:#e8e6dc;border:1px solid rgba(255,255,255,.14);border-radius:5px;padding:4px 6px;font:inherit}
        .cms-history ul{list-style:none;margin:0;padding:0}
        .cms-history li{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:6px 0;border-top:1px solid rgba(255,255,255,.08)}
        .cms-history .meta{display:flex;flex-direction:column;min-width:0}
        .cms-history .meta b{font-weight:600;overflow:hidden;text-overflow:ellipsis}
        .cms-history .meta i{font-style:normal;color:#8a887e}
        .cms-history .dim{color:#8a887e}.cms-history .err{color:#e07a5f}
        .cms-history small{display:block;color:#8a887e;margin-top:8px;font-size:11px}
      `}</style>
    </div>
  );
}
