// Dev-only version history for site-content.json (see components/cms/history.server.ts).
//   GET                                   -> { versions: SnapshotMeta[] }  newest first
//   POST { action: 'save', label }        -> names the current state as a version (never pruned)
//   POST { action: 'restore', id }        -> writes that version back as the current content
//                                            (itself recorded, so a restore can be undone)
import { NextResponse } from 'next/server';
import { getContent } from '@/components/cms/content.server';
import { listHistory, readSnapshot, saveNamed, writeContent } from '@/components/cms/history.server';

export const dynamic = 'force-dynamic';

function devOnly(): NextResponse | null {
  if (process.env.NODE_ENV !== 'development') {
    return NextResponse.json({ error: 'editing disabled outside dev' }, { status: 403 });
  }
  return null;
}

export async function GET() {
  const blocked = devOnly(); if (blocked) return blocked;
  return NextResponse.json({ versions: listHistory() });
}

export async function POST(req: Request) {
  const blocked = devOnly(); if (blocked) return blocked;
  const body = await req.json().catch(() => ({}));
  if (body.action === 'save') {
    const v = saveNamed(getContent(), typeof body.label === 'string' ? body.label : '');
    return NextResponse.json({ ok: true, version: v });
  }
  if (body.action === 'restore') {
    const content = typeof body.id === 'string' ? readSnapshot(body.id) : undefined;
    if (!content || !Array.isArray(content.sections)) {
      return NextResponse.json({ error: 'unknown version' }, { status: 404 });
    }
    writeContent(content);
    return NextResponse.json({ ok: true, content });
  }
  return NextResponse.json({ error: "expected action 'save' or 'restore'" }, { status: 400 });
}
