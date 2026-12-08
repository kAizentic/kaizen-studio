"use client";
// Holds the content tree on the client for optimistic in-place updates, and saves to the dev-only
// API. Seeded from the server-read content so SSR and hydration match. Beyond click-to-edit text it
// also drives: free-drag reposition (content.offsets), section reorder (sections[] order), and
// undo/redo over the whole tree. Field edits use the lightweight per-path PATCH; structural ops
// (offset, reorder, undo/redo) save the whole tree via PUT — both debounced.
import { createContext, useContext, useState, useCallback, useRef, useEffect } from 'react';
import type { ReactNode } from 'react';
import { getPath, setPath } from './path';
import { installMotionFreeze } from './freezeMotion';

export type XY = { x: number; y: number };

type Cms = {
  editing: boolean;
  status: string;
  get: (path: string) => any;
  set: (path: string, value: any) => void;
  // structure + free position (persist to the same site-content.json)
  sections: any[];
  reorder: (from: number, to: number) => void;
  getOffset: (key: string) => XY;
  setOffset: (key: string, xy: XY) => void;
  // history
  beginGesture: () => void;
  undo: () => void;
  redo: () => void;
  canUndo: boolean;
  canRedo: boolean;
  // version restore: the server already wrote `content`; swap it in as one undo step
  replaceAll: (content: any) => void;
};

const CmsContext = createContext<Cms | null>(null);
export function useCms(): Cms | null { return useContext(CmsContext); }

export function ContentProvider(
  { initial, editing, freezeMotion = false, children }:
  { initial: any; editing: boolean; freezeMotion?: boolean; children: ReactNode },
) {
  // Motion-heavy sites (GSAP/ScrollTrigger/Lenis): freeze scroll motion the moment we render in edit
  // mode — BEFORE the section effects run — by forcing prefers-reduced-motion. Each section's
  // reduced-motion branch IS its full at-rest layout, so this needs ZERO per-component change.
  // Opt-in + idempotent. (Plain sites use the data-cms-editing CSS below instead.) See freezeMotion.ts.
  if (typeof window !== 'undefined' && freezeMotion) installMotionFreeze(editing);

  const [content, setContent] = useState(initial);
  const [status, setStatus] = useState('');
  const timers = useRef<Record<string, ReturnType<typeof setTimeout>>>({});
  const saveAllTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  // ── History over the whole content tree. All mutations are immutable (structuredClone), so a
  // snapshot can just hold the reference. `latest` mirrors the committed tree and is updated
  // synchronously in each mutation so rapid drag updates read the right base. A drag snapshots ONCE
  // at gesture start (beginGesture → pending) and commits it on the first move — one step per drag.
  const undoStack = useRef<any[]>([]);
  const redoStack = useRef<any[]>([]);
  const pending = useRef<any | null>(null);
  const latest = useRef<any>(initial);
  const [canUndo, setCanUndo] = useState(false);
  const [canRedo, setCanRedo] = useState(false);
  useEffect(() => { latest.current = content; }, [content]);
  const syncFlags = () => { setCanUndo(undoStack.current.length > 0); setCanRedo(redoStack.current.length > 0); };
  const pushHistory = () => { undoStack.current.push(latest.current); redoStack.current = []; syncFlags(); };
  const commitPending = () => {
    if (!pending.current) return;
    undoStack.current.push(pending.current); redoStack.current = []; pending.current = null; syncFlags();
  };

  // Flag edit mode on <html> so a plain site can neutralize entrance animations while editing
  // (an editor must see every field). See the kit README "entrance animations" note.
  useEffect(() => {
    const el = document.documentElement;
    if (editing) el.setAttribute('data-cms-editing', '1'); else el.removeAttribute('data-cms-editing');
    return () => el.removeAttribute('data-cms-editing');
  }, [editing]);

  const get = useCallback((path: string) => getPath(content, path), [content]);

  // Save the WHOLE tree (structural/position ops). Debounced so a drag coalesces to one write.
  const saveAll = (next: any) => {
    setStatus('saving…');
    if (saveAllTimer.current) clearTimeout(saveAllTimer.current);
    saveAllTimer.current = setTimeout(async () => {
      try {
        const r = await fetch('/api/cms', {
          method: 'PUT', headers: { 'content-type': 'application/json' },
          body: JSON.stringify({ content: next }),
        });
        setStatus(r.ok ? 'saved ✓' : 'save failed');
      } catch { setStatus('save failed'); }
    }, 500);
  };
  const commit = (next: any) => { latest.current = next; setContent(next); };

  const set = (path: string, value: any) => {
    if (getPath(latest.current, path) === value) return; // no-op edit → no history, no save
    pushHistory();
    const next = structuredClone(latest.current); setPath(next, path, value); commit(next);
    // Field edits keep the lightweight per-path debounced PATCH.
    setStatus('saving…');
    clearTimeout(timers.current[path]);
    timers.current[path] = setTimeout(async () => {
      try {
        const r = await fetch('/api/cms', {
          method: 'PATCH', headers: { 'content-type': 'application/json' },
          body: JSON.stringify({ path, value }),
        });
        setStatus(r.ok ? 'saved ✓' : 'save failed');
      } catch { setStatus('save failed'); }
    }, 500);
  };

  const getOffset = useCallback((key: string): XY => (content?.offsets?.[key] ?? { x: 0, y: 0 }), [content]);
  const setOffset = (key: string, xy: XY) => {
    commitPending(); // first move of the gesture commits the pre-drag snapshot
    const next = structuredClone(latest.current);
    next.offsets = { ...(next.offsets || {}), [key]: xy };
    commit(next); saveAll(next);
  };

  // Every reorder initiator (grip pointerdown, ↑/↓ click) calls beginGesture first, so commitPending
  // records exactly ONE history step per gesture — a drag across several slots stays one undo.
  const reorder = (from: number, to: number) => {
    commitPending();
    const next = structuredClone(latest.current);
    const arr = next.sections || [];
    const [x] = arr.splice(from, 1); arr.splice(to, 0, x);
    commit(next); saveAll(next);
  };

  const beginGesture = () => { pending.current = latest.current; };
  const undo = () => {
    if (!undoStack.current.length) return;
    redoStack.current.push(latest.current);
    const snap = undoStack.current.pop(); commit(snap); saveAll(snap); syncFlags();
  };
  const redo = () => {
    if (!redoStack.current.length) return;
    undoStack.current.push(latest.current);
    const snap = redoStack.current.pop(); commit(snap); saveAll(snap); syncFlags();
  };

  // A restored version was already written by the server, so no save here; undo puts the
  // pre-restore tree back (and that undo saves normally).
  const replaceAll = (next: any) => { pushHistory(); commit(next); setStatus('version restored ✓'); };

  const sections = content?.sections || [];

  return (
    <CmsContext.Provider value={{ editing, status, get, set, sections, reorder, getOffset, setOffset, beginGesture, undo, redo, canUndo, canRedo, replaceAll }}>
      {children}
    </CmsContext.Provider>
  );
}
