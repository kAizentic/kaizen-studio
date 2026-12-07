"use client";
// An editable image bound to a content path (the path stores the image URL). In edit mode a
// "swap" button opens a file picker; the file is uploaded to /public/cms and the path updated.
import { useRef, type ChangeEvent } from 'react';
import { useCms } from './ContentProvider';

export function EditableImage(
  { path, initial = '', alt = '', className }:
  { path: string; initial?: string; alt?: string; className?: string },
) {
  const cms = useCms();
  const src = cms ? (cms.get(path) ?? initial) : initial;
  const editing = !!cms?.editing;
  const inputRef = useRef<HTMLInputElement>(null);

  if (!src && !editing) return null;

  async function onPick(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    fd.append('path', path);
    const r = await fetch('/api/cms/upload', { method: 'POST', body: fd });
    if (r.ok) { const { url } = await r.json(); cms!.set(path, url); }
    e.target.value = '';
  }

  return (
    <span style={{ position: 'relative', display: 'inline-block' }} data-cms={path}>
      {src
        ? <img src={src} alt={alt} className={className} />
        : <span className={className} style={{ display: 'inline-block', minWidth: 160, minHeight: 100, border: '1px dashed #888' }} />}
      {editing && (
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          style={{ position: 'absolute', top: 8, right: 8, fontSize: 11, padding: '4px 10px', borderRadius: 6, background: 'rgba(0,0,0,.72)', color: '#fff', border: 0, cursor: 'pointer' }}
        >swap image</button>
      )}
      <input ref={inputRef} type="file" accept="image/*" hidden onChange={onPick} />
    </span>
  );
}
