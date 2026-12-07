// Dev-only content save. PATCH { path, value } -> writes the value into the canonical
// site-content.json (CMS_CONTENT_PATH). Disabled outside development so a production build
// can never write content from the browser.
import { NextResponse } from 'next/server';
import { readFileSync, writeFileSync } from 'node:fs';
import { contentPath } from '@/components/cms/content.server';
import { setPath } from '@/components/cms/path';

export const dynamic = 'force-dynamic';

export async function PATCH(req: Request) {
  if (process.env.NODE_ENV !== 'development') {
    return NextResponse.json({ error: 'editing disabled outside dev' }, { status: 403 });
  }
  const { path, value } = await req.json();
  if (typeof path !== 'string') return NextResponse.json({ error: 'bad path' }, { status: 400 });

  const file = contentPath();
  const content = JSON.parse(readFileSync(file, 'utf8'));
  if (!setPath(content, path, value)) return NextResponse.json({ error: `unknown path: ${path}` }, { status: 400 });
  if (content.meta) content.meta.updated = new Date().toISOString().slice(0, 10);
  writeFileSync(file, JSON.stringify(content, null, 2));
  return NextResponse.json({ ok: true });
}
