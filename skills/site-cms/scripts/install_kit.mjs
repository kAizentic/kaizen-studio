// install_kit.mjs — make a Next.js (app-router) project inline-editable by dropping in the
// site-cms editor kit and pointing it at a canonical site-content.json. The deterministic half
// of `site-cms init`; the content-layer refactor (wiring copy to <Editable>) is the agent's job.
// Usage: node install_kit.mjs <project-dir> <content-json-path>
//   e.g. node install_kit.mjs ".../oxide-next" ".../output/sites/oxide/site-content.json"
import { cpSync, mkdirSync, existsSync, writeFileSync, readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const project = process.argv[2];
const contentPath = process.argv[3];
if (!project || !contentPath) {
  console.error('usage: node install_kit.mjs <project-dir> <content-json-path>');
  process.exit(1);
}
const KIT = fileURLToPath(new URL('../editor-kit', import.meta.url));

// 1. copy the kit (components/cms + app/api/cms), preserving structure
mkdirSync(join(project, 'components', 'cms'), { recursive: true });
mkdirSync(join(project, 'app', 'api', 'cms', 'upload'), { recursive: true });
cpSync(join(KIT, 'components', 'cms'), join(project, 'components', 'cms'), { recursive: true });
cpSync(join(KIT, 'app', 'api', 'cms'), join(project, 'app', 'api', 'cms'), { recursive: true });

// 2. point the editor at the canonical content file (single source of truth)
const envFile = join(project, '.env.local');
const line = `CMS_CONTENT_PATH=${contentPath.replace(/\\/g, '/')}`;
let env = existsSync(envFile) ? readFileSync(envFile, 'utf8') : '';
if (/^CMS_CONTENT_PATH=.*$/m.test(env)) env = env.replace(/^CMS_CONTENT_PATH=.*$/m, line);
else env = (env && !env.endsWith('\n') ? env + '\n' : env) + line + '\n';
writeFileSync(envFile, env);

// 3. ensure a project-local fallback copy exists (used by production builds)
const fallback = join(project, 'content', 'site-content.json');
if (existsSync(contentPath) && !existsSync(fallback)) {
  mkdirSync(dirname(fallback), { recursive: true });
  writeFileSync(fallback, readFileSync(contentPath, 'utf8'));
}

console.log(`editor kit installed in ${project}`);
console.log(`  CMS_CONTENT_PATH -> ${contentPath}`);
console.log('next: wire each section\'s copy/images to <Editable>/<EditableImage> (editor-kit/README.md),');
console.log('      wrap the page in <ContentProvider> + <EditToggle>, then open ?edit=1.');
