"use client";
// Floating Edit/Done toggle. Flips the ?edit=1 query param (the whole page re-reads it via the
// server component) and shows the current save status while editing, plus undo/redo controls and
// the version-history panel.
import { usePathname, useRouter, useSearchParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import { useCms } from './ContentProvider';
import { HistoryPanel } from './HistoryPanel';

export function EditToggle() {
  const cms = useCms();
  const router = useRouter();
  const pathname = usePathname();
  const sp = useSearchParams();
  const editing = !!cms?.editing;
  const [historyOpen, setHistoryOpen] = useState(false);

  // Ctrl/Cmd+Z = undo, Ctrl/Cmd+Shift+Z or Ctrl+Y = redo (edit mode only).
  useEffect(() => {
    if (!editing || !cms) return;
    const onKey = (e: KeyboardEvent) => {
      if (!(e.ctrlKey || e.metaKey)) return;
      const k = e.key.toLowerCase();
      if (k !== 'z' && k !== 'y') return;
      e.preventDefault();
      if (k === 'y' || (k === 'z' && e.shiftKey)) cms.redo();
      else cms.undo();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [editing, cms]);

  function toggle() {
    const p = new URLSearchParams(Array.from(sp.entries()));
    if (editing) p.delete('edit'); else p.set('edit', '1');
    const qs = p.toString();
    router.push(qs ? `${pathname}?${qs}` : pathname);
  }

  return (
    <div data-cms-ui="" style={{ position: 'fixed', bottom: 16, right: 16, zIndex: 99999, display: 'flex', gap: 8, alignItems: 'center', fontFamily: 'ui-monospace, monospace', fontSize: 12 }}>
      {editing && <span style={{ color: '#aaa' }}>{cms?.status}</span>}
      {editing && cms && (
        <>
          <button type="button" onClick={() => cms.undo()} disabled={!cms.canUndo} title="Undo (Ctrl/Cmd+Z)" style={toolBtn(cms.canUndo)}>↶</button>
          <button type="button" onClick={() => cms.redo()} disabled={!cms.canRedo} title="Redo (Ctrl/Cmd+Shift+Z)" style={toolBtn(cms.canRedo)}>↷</button>
          <button type="button" onClick={() => setHistoryOpen((o) => !o)} aria-expanded={historyOpen} title="Version history" style={toolBtn(true)}>History</button>
          {historyOpen && <HistoryPanel onClose={() => setHistoryOpen(false)} />}
        </>
      )}
      <button
        type="button"
        onClick={toggle}
        style={{ padding: '9px 16px', borderRadius: 999, border: 0, cursor: 'pointer', fontWeight: 700, background: editing ? '#C8893A' : '#222', color: editing ? '#0a0f11' : '#eee', boxShadow: '0 6px 20px rgba(0,0,0,.4)' }}
      >{editing ? 'Done editing' : 'Edit'}</button>
    </div>
  );
}

const toolBtn = (enabled: boolean): React.CSSProperties => ({
  padding: '9px 12px', borderRadius: 999, border: 0, background: '#222', color: '#eee',
  cursor: enabled ? 'pointer' : 'default', opacity: enabled ? 1 : 0.4, fontWeight: 700,
  boxShadow: '0 6px 20px rgba(0,0,0,.4)',
});
