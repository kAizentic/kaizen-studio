# Failure log — site-synth

Cross-run orchestration failures and the rules that prevent them. Add an entry when a failure recurs
across runs (not one-off project nits).

## 2026-06-16 — Seeded from the pipeline's known traps
- **Social-proof gap (inherited).** `brand_kit.json` lacks customer logos / product imagery /
  testimonials, so synthesized sites under-represent social proof. *Rule:* never fabricate; flag the
  gap and recommend supplying real assets or extending the teardown schema. (See `site-harvest/FAILURE_LOG.md`.)
- **WebGL perf budget.** A WebGL hero is the most common Lighthouse-perf failure. *Rule:* if the
  Step-4 perf gate fails, downgrade hero WebGL → 2D (`design-patterns` `fallback_2d`) before deploy.
- **Accidental spend / publish.** *Rule:* v0, paid image gen, and any deploy are gated — state cost +
  get approval first; default runs stay free/local. Never wire the client-owned Ahrefs MCP for SEO.
