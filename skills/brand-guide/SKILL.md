---
id: brand-guide
name: brand-guide
provenance: authored
slug: brand-guide
description: Build a self-contained static brand-guide website from a brand_kit.json (produced by brand-teardown) — Color System, Typography, Design Principles, Components, and Logo Assets, each section rendered only when the kit actually carries that data. Use when the user wants to turn a brand kit or brand teardown into a shareable brand guide, generate a brand style guide / brand book / brand documentation site, or produce a deliverable from extracted colors, fonts, and logos. Composes with brand-teardown (upstream, produces the kit).
version: 1.0.0
category: Coding
status: active
hitl_gate: none
tags: [brand, brand-guide, style-guide, brand-book, static-site]
inputs:
  - a brand_kit.json (from brand-teardown), with optional local font/logo files it references
outputs:
  - a self-contained static brand-guide folder (index.html + assets/, no server, no build step)
tools: [Read, Write, Bash, mcp__playwright]
triggers:
  - build a brand guide
  - brand style guide
  - brand book
  - turn this brand kit into a guide
  - generate brand documentation
dependencies: []
composes_with: [brand-teardown, apply-brand, site-harvest, design-patterns]
owner: the operator
last_updated: 2026-08-02
---

# Brand Guide

> Turn a `brand_kit.json` into a shareable, self-contained brand-guide website — one linear HTML page plus assets, no server and no build step.

## Purpose
`brand-teardown` extracts a brand into a `brand_kit.json`; this skill renders that kit as a human-facing **brand guide** a client can open, read, and copy hexes from. It is the presentation surface for the kit — the sibling of `site-harvest` (which builds a marketing *site* from the same kit).

## When to use
- The user has a `brand_kit.json` and wants a brand guide / style guide / brand book out of it.
- The user wants a shareable deliverable of a brand's colors, fonts, logos, and principles.
- Closing the loop after a `brand-teardown` run: "now make me a guide from this."

## When NOT to use
- No kit yet → run `brand-teardown` first (it produces the `brand_kit.json` this consumes).
- The user wants a *marketing site* (hero, sections, CTAs) rather than a reference guide → `site-harvest`.
- The user wants to *apply* a brand to an existing artifact → `apply-brand`.

## Inputs
- `brand_kit.json` from `brand-teardown`. Free/bundled font files and logo sources are read relative to the kit's own folder.

## Outputs
- A static guide folder: `index.html`, `assets/guide.css`, `assets/guide.js`, plus bundled `assets/fonts/` and derived `assets/` logo variants when the kit carries them. Fully offline — openable via `file://` or any static host.

## Required context
- Python 3 (stdlib only for the build; the live e2e test additionally needs Playwright + network).

## Workflow
1. Confirm `brand_kit.json` exists; if not, route to `brand-teardown`.
2. Build: `python scripts/build_guide.py <kit.json> -o <out-dir> [--include-voice]`.
3. Each section (Color System → Typography → Design Principles → Components → Logo Assets) renders **only** when the kit carries its data; section numbers are assigned by presence order, so a sparse kit still yields a clean guide.
4. Guide chrome (background/surface/text/accent) is derived by `chrome.derive_chrome` from a *measured* surface, not from `primary` — see *brand surface vs foreground color*.
5. Voice & Positioning is off by default; pass `--include-voice` and only renders if the kit carries positioning.
6. Offer the user a live preview URL of the built folder (static host), publishing stays gated.

## Examples
**Worked walkthrough:** `examples/graceful-degradation-sparse-kit.md` — a sparse kit yields a one-section guide (graceful degradation, not a bug), using the real `sparse` fixture.

See `tests/fixtures/` for representative kits (full, sparse, neutral-only, garish, commercial-font, one-logo) that double as worked inputs. Run `pytest` in the skill folder for the offline suite; `BRAND_GUIDE_E2E=1 pytest -m e2e` for the live stripe.com end-to-end.

## Failure modes
- **Dark-navy guide on a light-first brand** — the top brand color is a *foreground*, not the page background. Chrome derivation keys off a measured surface's luminance to avoid inverting the brand. Guarded by `test_chrome`; rationale in *brand surface vs foreground color*.
- **Commercial fonts redistributed** — licensed faces are never bundled; the guide links to the foundry instead. Free/bundled faces are copied and `@font-face`'d locally.
- **Missing kit data** — never fabricated; the section simply doesn't render (graceful degradation, covered by `test_degradation`).

## Optimization opportunities
- Register new sections in the `SECTIONS` table in `build_guide.py` (slug, title, has_data, render_body) — presence-gated by design.
- No `SKILL.md`-owned ADRs yet; design decisions (static-no-build; data-driven sections) live in the git history.

## Dependencies
- None hard. Consumes the output of `brand-teardown` when present.

## Related skills
- `brand-teardown` — upstream; produces the `brand_kit.json` this renders.
- `site-harvest` — sibling; builds a marketing *site* from the same kit (this builds the *guide*).
- `apply-brand` — applies a kit to an arbitrary artifact rather than documenting it.
