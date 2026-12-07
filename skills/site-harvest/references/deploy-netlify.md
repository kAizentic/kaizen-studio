# Deploy (Netlify) — optional, gated, outward-facing

Publishing is an **outward-facing action**. Get explicit approval before any deploy — a preview deploy
still puts the site on a public URL. Use the **connected Netlify MCP** (or `netlify-cli` fallback).

## Gate (MUST pass first)
State plainly and wait for a yes:
> "Deploy will publish this site to a public Netlify URL on your connected account (free tier).
> Preview (draft) or production? Proceed?"

If the site emulates a third-party brand (e.g. the Stripe demo), reconfirm the demo/not-affiliated
footer is present before publishing, and prefer an obviously non-brand subdomain.

## Steps
1. `npm run build` clean (and quality gates passed — see `quality-gates.md`).
2. Prefer **preview/draft** first (`netlify deploy` without `--prod`) → shareable draft URL.
3. Promote to production only on explicit request (`netlify deploy --prod`).
4. Record the URL + deploy type in `SYNTH-REPORT.md`; note it's a demo if applicable.

## Notes
- Next.js on Netlify uses the official adapter; a static-export site also works on any static host.
- Free tier is fine for demos; flag if the project would exceed it.
- Never deploy with secrets in the bundle; `.env` stays untracked (see brand-teardown's `.env` setup).
