// Dev-only image upload. POST multipart { file, path } -> saves the file under /public/cms,
// updates the image path in site-content.json, returns the new public URL.
import { NextResponse } from 'next/server';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { contentPath } from '@/components/cms/content.server';
import { setPath } from '@/components/cms/path';

export const dynamic = 'force-dynamic';

export async function POST(req: Request) {
  if (process.env.NODE_ENV !== 'development') {
    return NextResponse.json({ error: 'uploads disabled outside dev' }, { status: 403 });
  }
  const form = await req.formData();
  const file = form.get('file') as File | null;
  const fieldPath = String(form.get('path') || '');
  if (!file || !fieldPath) return NextResponse.json({ error: 'file and path required' }, { status: 400 });

  const buf = Buffer.from(await file.arrayBuffer());
  const safe = file.name.replace(/[^a-z0-9._-]/gi, '_');
  const name = `${Date.now()}-${safe}`;
  const dir = join(process.cwd(), 'public', 'cms');
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, name), buf);
  const url = `/cms/${name}`;

  const cfile = contentPath();
  const content = JSON.parse(readFileSync(cfile, 'utf8'));
  setPath(content, fieldPath, url);
  if (content.meta) content.meta.updated = new Date().toISOString().slice(0, 10);
  writeFileSync(cfile, JSON.stringify(content, null, 2));

  return NextResponse.json({ url });
}
