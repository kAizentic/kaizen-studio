# Section catalog (`type` → component + editable fields)

Each `section.type` maps to a section component in the Next.js project (e.g. `Hero`, `SpecSheet`,
`Lineup`, `SiteFooter`). The vocabulary mirrors `site-harvest`'s `references/section-catalog.md`
so a kit-built site and a CMS site speak the same language. Below, the **editable** fields are the
ones bound with `<Editable>` / `<EditableImage>`; everything else (layout, tokens) is presentation.

| `type` | `fields` (editable) | `items[]` (editable) | Component renders |
|---|---|---|---|
| `hero` | `eyebrow`, `headline`, `accent`, `subhead`, `cta_label`, `cta_href`, `image?` | — | Hero: eyebrow + big head (+ brass `accent`) + sub + CTA |
| `spec-list` | `kicker`, `heading`, `image?` | `{ term, value }` | Heading + bordered spec grid |
| `feature-grid` | `kicker`, `heading` | `{ tag, title, body, image? }` | Heading + card grid |
| `cta` | `kicker`, `heading`, `body`, `cta_label`, `cta_href` | — | Centered call-to-action band |
| `footer` | `line1`, `line2` | — | Mono footer (carries disclaimers) |

## Conventions

- Multi-line copy uses real newlines; bind with `whiteSpace: pre-wrap` (the `<Editable>` default) so
  the break shows in both view and edit modes. (Split a two-color heading into two fields — e.g.
  `headline` + `accent` — to keep per-part styling editable, as the oxide hero does.)
- `cta_href` is editable content — point it at `#section-id` or a URL.
- `image?` fields hold a URL string and are bound with `<EditableImage>` (click → swap).
- Keep the section count tight (5–9); alternate roomy (hero) and dense (spec) sections.

## Adding a new section type

1. Decide its `fields` (string scalars) and `items[]` shape — string leaves become editable.
2. In the project, build the section component and bind copy/images with `<Editable>` /
   `<EditableImage path="<id>.<field>">`.
3. Add a row here. No kit changes are needed — the kit is generic over the path scheme (`schema.md`).
