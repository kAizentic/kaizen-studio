// Server-only content access. The single canonical site-content.json is resolved from
// CMS_CONTENT_PATH (set by the skill to the vault's file), falling back to an in-project copy.
// There is exactly one source of truth during an edit session — no copy to sync.
// node:fs keeps this server-only (it errors if pulled into a client bundle).
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export function contentPath(): string {
  return process.env.CMS_CONTENT_PATH || join(process.cwd(), 'content', 'site-content.json');
}

export function getContent(): any {
  return JSON.parse(readFileSync(contentPath(), 'utf8'));
}
