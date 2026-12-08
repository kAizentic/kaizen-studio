// Dev-only content save. Two shapes, both writing the canonical site-content.json (CMS_CONTENT_PATH):
//   PATCH { path, value }  -> one field (click-to-edit text/image; lightweight, debounced).
//   PUT   { content }      -> the whole tree (structural ops: reorder, free-drag offsets, undo/redo).
// Disabled outside development so a production build can never write content from the browser.
import { NextResponse } from 'next/server';
import { readFileSync, writeFileSync } from 'node:fs';
import { contentPath } from '@/components/cms/content.server';
import { setPath } from '@/components/cms/path';

export const dynamic = 'force-dynamic';

function devOnly(): NextResponse | null {
  if (process.env.NODE_ENV !== 'development') {
    return NextResponse.json({ error: 'editing disabled outside dev' }, { status: 403 });
  }
  return null;
}

export async function PATCH(req: Request) {
  const blocked = devOnly(); if (blocked) return blocked;
  const { path, value } = await req.json();
  if (typeof path !== 'string') return NextResponse.json({ error: 'bad path' }, { status: 400 });

  const file = contentPath();
  const content = JSON.parse(readFileSync(file, 'utf8'));
  if (!setPath(content, path, value)) return NextResponse.json({ error: `unknown path: ${path}` }, { status: 400 });
  if (content.meta) content.meta.updated = new Date().toISOString().slice(0, 10);
  writeFileSync(file, JSON.stringify(content, null, 2));
  return NextResponse.json({ ok: true });
}

export async function PUT(req: Request) {
  const blocked = devOnly(); if (blocked) return blocked;
  const { content } = await req.json();
  if (!content || typeof content !== 'object' || !Array.isArray(content.sections)) {
    return NextResponse.json({ error: 'bad content (expected { content: { sections: [...] } })' }, { status: 400 });
  }
  if (content.meta) content.meta.updated = new Date().toISOString().slice(0, 10);
  writeFileSync(contentPath(), JSON.stringify(content, null, 2));
  return NextResponse.json({ ok: true });
}
