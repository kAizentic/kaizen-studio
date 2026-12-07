"use client";
// Floating Edit/Done toggle. Flips the ?edit=1 query param (the whole page re-reads it via the
// server component) and shows the current save status while editing.
import { usePathname, useRouter, useSearchParams } from 'next/navigation';
import { useCms } from './ContentProvider';

export function EditToggle() {
  const cms = useCms();
  const router = useRouter();
  const pathname = usePathname();
  const sp = useSearchParams();
  const editing = !!cms?.editing;

  function toggle() {
    const p = new URLSearchParams(Array.from(sp.entries()));
    if (editing) p.delete('edit'); else p.set('edit', '1');
    const qs = p.toString();
    router.push(qs ? `${pathname}?${qs}` : pathname);
  }

  return (
    <div style={{ position: 'fixed', bottom: 16, right: 16, zIndex: 99999, display: 'flex', gap: 10, alignItems: 'center', fontFamily: 'ui-monospace, monospace', fontSize: 12 }}>
      {editing && <span style={{ color: '#aaa' }}>{cms?.status}</span>}
      <button
        type="button"
        onClick={toggle}
        style={{ padding: '9px 16px', borderRadius: 999, border: 0, cursor: 'pointer', fontWeight: 700, background: editing ? '#C8893A' : '#222', color: editing ? '#0a0f11' : '#eee', boxShadow: '0 6px 20px rgba(0,0,0,.4)' }}
      >{editing ? 'Done editing' : 'Edit'}</button>
    </div>
  );
}
