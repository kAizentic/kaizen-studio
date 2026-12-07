"use client";
// Holds the content tree on the client for optimistic in-place updates, and debounce-saves
// each edit to the dev-only API. Seeded from the server-read content so SSR and hydration match.
import { createContext, useContext, useState, useCallback, useRef, useEffect } from 'react';
import type { ReactNode } from 'react';
import { getPath, setPath } from './path';

type Cms = {
  editing: boolean;
  status: string;
  get: (path: string) => any;
  set: (path: string, value: any) => void;
};

const CmsContext = createContext<Cms | null>(null);
export function useCms(): Cms | null { return useContext(CmsContext); }

export function ContentProvider(
  { initial, editing, children }: { initial: any; editing: boolean; children: ReactNode },
) {
  const [content, setContent] = useState(initial);
  const [status, setStatus] = useState('');
  const timers = useRef<Record<string, ReturnType<typeof setTimeout>>>({});

  // Flag edit mode on <html> so the site can neutralize entrance animations while editing
  // (an editor must see every field). See the kit README "entrance animations" note.
  useEffect(() => {
    const el = document.documentElement;
    if (editing) el.setAttribute('data-cms-editing', '1'); else el.removeAttribute('data-cms-editing');
    return () => el.removeAttribute('data-cms-editing');
  }, [editing]);

  const get = useCallback((path: string) => getPath(content, path), [content]);

  const set = useCallback((path: string, value: any) => {
    setContent((prev: any) => { const next = structuredClone(prev); setPath(next, path, value); return next; });
    setStatus('saving…');
    clearTimeout(timers.current[path]);
    timers.current[path] = setTimeout(async () => {
      try {
        const r = await fetch('/api/cms', {
          method: 'PATCH',
          headers: { 'content-type': 'application/json' },
          body: JSON.stringify({ path, value }),
        });
        setStatus(r.ok ? 'saved ✓' : 'save failed');
      } catch { setStatus('save failed'); }
    }, 500);
  }, []);

  return <CmsContext.Provider value={{ editing, status, get, set }}>{children}</CmsContext.Provider>;
}
