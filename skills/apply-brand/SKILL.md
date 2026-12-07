---
id: apply-brand
name: apply-brand
provenance: authored
slug: apply-brand
description: Apply a company's COMPLETE official brand identity — full color system (neutrals + multiple accents with cycling rules) and typography — to an artifact with brand fidelity. This is the full-fidelity path, for client/company deliverables where being on-brand actually matters. Reads the authoritative, hand-correctable brand file at knowledge/brands/<company>.md (or a fresh brand-teardown). For a quick palette+font look-and-feel from the theme library (presets / brand-derived / on-the-fly) that does NOT need full brand correctness, use apply-theme instead. Use when brand colors, style guidelines, company design standards, or an on-brand client deliverable apply.
version: 1.0.0
category: Writing
status: active
hitl_gate: confirm
tags: [brand, apply, design, identity]
inputs:
  - an artifact + a brand kit/guidelines
outputs:
  - the artifact restyled in the brand
tools: [Read, Edit, Write]
triggers:
  - apply brand
  - apply company brand
  - use companys look and feel
dependencies: []
composes_with: [brand-teardown, apply-theme, pptx, docx, pdf, site-harvest, site-synth, og-and-seo]
supersedes: brand-guidelines
owner: the operator
last_updated: 2026-06-28
---

# Brand Styling

## Overview

To access a company's official brand identity and style resources, use this skill.

> **Scope boundary vs. `apply-theme`** (split by fidelity, not intent): **this skill owns full official-identity fidelity** — a company's complete brand system (full neutral+accent color rules, typography, accent cycling) applied with brand correctness, for client/company deliverables — read from the hand-correctable `knowledge/brands/<company>.md` (or a fresh teardown). `apply-theme` owns the *lightweight theme-library path only* (a ≈4-color palette + font pairing from a preset / brand-derived theme / on-the-fly), for when a good look-and-feel is enough and exact brand correctness is not the point. Both are fed by `brand-teardown`. If a request is just "make it look good/consistent," it's `apply-theme`; if being *on-brand* matters, it's this skill.

**Keywords**: branding, corporate identity, visual identity, post-processing, styling, brand colors, typography, [company] brand, visual formatting, visual design

## Brand Guidelines

### Colors

**Main Colors:** (defaults - update from brand-teardown or existing company file)

- Dark: `#141413` - Primary text and dark backgrounds
- Light: `#faf9f5` - Light backgrounds and text on dark
- Mid Gray: `#b0aea5` - Secondary elements
- Light Gray: `#e8e6dc` - Subtle backgrounds

**Accent Colors:** (defaults - update from brand-teardown)

- Orange: `#d97757` - Primary accent
- Blue: `#6a9bcc` - Secondary accent
- Green: `#788c5d` - Tertiary accent

### Typography (defaults - update from brand teardown)

- **Headings**: Poppins (with Arial fallback)
- **Body Text**: Lora (with Georgia fallback)
- **Note**: Fonts should be pre-installed in your environment for best results

## Documents vs pages — the surface decides the mechanism, not the fidelity

Added 2026-08-21 after an audit measured that **brand fidelity stopped at the web boundary**:
`brand-teardown` reached `site-harvest` / `site-synth` / `og-and-seo` / `brand-guide`, while
`docx` / `pptx` / `pdf` had **zero** inbound edges from any brand skill — so a client deliverable
built as a *page* inherited the brand automatically and the same deliverable built as a *deck or a
PDF* did not, unless it happened to route through `consulting-proposal-template`'s private wiring.
The operator's standing rule is that actionable reports ship as their own subfolder **with a PDF**, so the
unbranded path was the one his deliverables actually land on.

**The brand kit is the single source for both surfaces.** What changes is only how tokens are applied:

| Surface | Route through | Brand applied as |
|---|---|---|
| Page / site / HTML report | `site-harvest`, `site-synth`, `og-and-seo` | `--site-*` CSS custom properties on an ancestor |
| Deck (`.pptx`) | `pptx` | theme fonts + `RGBColor` fills per shape/run |
| Doc (`.docx`) | `docx` | named styles (heading/body), table + rule colors |
| PDF | `pdf` (usually rendered *from* docx/pptx) | inherit from the source document; do not re-style at PDF stage |

**Order of operations:** build the artifact first, apply the brand last. Restyling a finished deck
is reliable; generating a deck through a brand filter is not, and it makes the un-branded original
unrecoverable. For a PDF, brand the **source** document and re-render — never post-process the PDF.

**Fidelity is unchanged by surface.** This is still the full-fidelity path: neutrals + the complete
accent set with cycling rules, read from `knowledge/brands/<company>.md`. If the job only needs a
palette-and-font look, that is `apply-theme`, on any of these surfaces.

## Source precedence — and the gate that stops a wrong brand shipping

**Resolve the brand in this order, and say out loud which one you used:**

1. `knowledge/brands/<company>.md` — the authoritative, hand-correctable file. Always wins.
2. A `brand_kit.json` from a fresh `brand-teardown` run.
3. **Nothing else.** There is no acceptable third source for a client deliverable.

**STOP if 1 and 2 are both missing. Do not fall through to the values in this file.**
Say so plainly — *"no brand file exists for <company>; run `brand-teardown` on their site, or point me
at their guidelines"* — and wait. Applying *a* brand is not the job; applying *theirs* is.

**Why this is a hard gate, measured 2026-08-21.** `knowledge/brands/` exists and is **empty** — no
company file has ever been created — and no `brand_kit.json` exists anywhere in the vault. So on every
run to date, resolution reached step 3. The values below are **Anthropic's palette** (`#141413`,
`#faf9f5`, `#d97757`) with Poppins/Lora, inherited from this skill's vendored origin. Falling through
silently means a client deliverable ships in *Anthropic's* brand while the skill reports success —
a wrong-brand deliverable is worse than an unstyled one, because nobody looks twice at it.

**The sections below are the FALLBACK and the MECHANISM, never the brand.** Read their colour and
font values as a worked example of the shape a resolved brand takes; read their *technique*
(python-pptx runs and fills, named styles, accent cycling) as the real content. When a brand file
resolves, every literal value below is overridden by it.

## Features

> Every font and colour named below is **the resolved brand's**, not a literal. Where an example
> value appears it is the fallback scheme, shown only to make the shape concrete.

### Smart Font Application

- Applies the brand's **display/heading** face to headings (24pt and larger)
- Applies the brand's **body** face to body text
- Falls back to the brand file's declared fallback stack, or Arial/Georgia if it declares none
- Preserves readability across all systems
- *(Fallback scheme, when no brand resolves — but see the gate above, which says stop instead:
  Poppins headings, Lora body.)*

### Text Styling

- Headings (24pt+): brand display face
- Body text: brand body face
- Smart colour selection: pick the brand neutral that actually contrasts against the shape's
  background — never assume light-on-dark or dark-on-light
- Preserves text hierarchy and formatting

### Shape and Accent Colors

- Non-text shapes use the brand's **accent set**
- Cycles through the accents **in the order the brand file declares**, honouring any cycling rule it
  states (some brands reserve an accent for a single role — respect that over even distribution)
- Where the brand declares no cycling rule, cycle in declared order
- Maintains visual interest while staying on-brand
- *(Fallback scheme, when no brand resolves: orange → blue → green.)*

## Technical Details

### Font Management

- Uses the brand's system-installed faces when available
- Falls back to the stack the brand file declares, else Arial (headings) / Georgia (body)
- No font installation required - works with existing system fonts
- **Check availability before applying, and report substitutions.** A brand face silently replaced by
  Arial is a fidelity failure that looks like success; name every substitution in the run summary so
  the gap is visible rather than discovered by the client

### Color Application

- Uses RGB color values for precise brand matching
- Applied via python-pptx's RGBColor class
- Maintains color fidelity across different systems
