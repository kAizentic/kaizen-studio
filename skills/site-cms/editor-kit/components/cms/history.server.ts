// Server-only version history for site-content.json. Snapshots live next to the content file in
// `.history/` (one small JSON each, the size of site-content.json: a few KB). Every save calls
// snapshotAfterWrite(); saves within BURST_MS of the newest auto snapshot overwrite it, so one
// snapshot = how the site looked at the end of an editing burst, not one per keystroke.
//   - "Original": the pre-edit state, captured on the very first save. Never pruned.
//   - named: saved from the History panel with a label. Never pruned.
//   - auto: capped at MAX_AUTO per site; the oldest are deleted first.
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, unlinkSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { contentPath } from './content.server';

export const MAX_AUTO = 50;
const BURST_MS = 2 * 60 * 1000;

export type SnapshotMeta = { id: string; savedAt: string; label?: string; kind: 'original' | 'named' | 'auto'; bytes: number };
type Snapshot = { savedAt: string; label?: string; kind: SnapshotMeta['kind']; content: any };

export function historyDir(): string {
  return join(dirname(contentPath()), '.history');
}

/** Filename-safe, sortable id: 20261208-161503-123-auto (Windows forbids ':' in names). */
function newId(kind: SnapshotMeta['kind'], at = new Date()): string {
  const p = (n: number, w = 2) => String(n).padStart(w, '0');
  return `${at.getFullYear()}${p(at.getMonth() + 1)}${p(at.getDate())}-${p(at.getHours())}${p(at.getMinutes())}${p(at.getSeconds())}-${p(at.getMilliseconds(), 3)}-${kind}`;
}

const isId = (id: string) => /^\d{8}-\d{6}-\d{3}-(original|named|auto)$/.test(id);

function write(id: string, snap: Snapshot) {
  mkdirSync(historyDir(), { recursive: true });
  writeFileSync(join(historyDir(), `${id}.json`), JSON.stringify(snap, null, 2));
}

function ids(): string[] {
  const dir = historyDir();
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5)).filter(isId).sort();
}

/** Call BEFORE overwriting the content file: keeps the untouched original once. */
export function captureOriginal(previous: any) {
  if (ids().length) return;
  write(newId('original'), { savedAt: new Date().toISOString(), label: 'Original', kind: 'original', content: previous });
}

/** Call AFTER writing the content file. Coalesces a burst into one auto snapshot; prunes to MAX_AUTO. */
export function snapshotAfterWrite(content: any) {
  const now = new Date();
  const autos = ids().filter((i) => i.endsWith('-auto'));
  const newest = autos[autos.length - 1];
  if (newest) {
    const age = now.getTime() - statSync(join(historyDir(), `${newest}.json`)).mtimeMs;
    if (age < BURST_MS) {
      write(newest, { savedAt: now.toISOString(), kind: 'auto', content });
      return;
    }
  }
  write(newId('auto', now), { savedAt: now.toISOString(), kind: 'auto', content });
  const all = ids().filter((i) => i.endsWith('-auto'));
  for (const old of all.slice(0, Math.max(0, all.length - MAX_AUTO))) unlinkSync(join(historyDir(), `${old}.json`));
}

export function saveNamed(content: any, label: string): SnapshotMeta {
  const id = newId('named');
  const clean = label.trim().slice(0, 80) || 'Saved version';
  write(id, { savedAt: new Date().toISOString(), label: clean, kind: 'named', content });
  return meta(id);
}

function meta(id: string): SnapshotMeta {
  const file = join(historyDir(), `${id}.json`);
  const s = JSON.parse(readFileSync(file, 'utf8')) as Snapshot;
  return { id, savedAt: s.savedAt, label: s.label, kind: s.kind, bytes: statSync(file).size };
}

/** Newest first. */
export function listHistory(): SnapshotMeta[] {
  return ids().reverse().map(meta);
}

export function readSnapshot(id: string): any | undefined {
  if (!isId(id)) return undefined;
  const file = join(historyDir(), `${id}.json`);
  if (!existsSync(file)) return undefined;
  return (JSON.parse(readFileSync(file, 'utf8')) as Snapshot).content;
}

/** Write the content file and record history. Every save path (PATCH, PUT, restore) goes through here. */
export function writeContent(content: any) {
  const file = contentPath();
  captureOriginal(JSON.parse(readFileSync(file, 'utf8')));
  if (content.meta) content.meta.updated = new Date().toISOString().slice(0, 10);
  writeFileSync(file, JSON.stringify(content, null, 2));
  snapshotAfterWrite(content);
}
