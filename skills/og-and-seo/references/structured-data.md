# Structured data (JSON-LD)

Inject `Organization` + `WebSite` as a `<script type="application/ld+json">` in the layout. Populate
**only** with kit-known fields; omit unknowns — do not pad.

## Allowed fields (from the kit)
- **Organization:** `name`, `url` (`target.url`), `logo` (local public logo URL).
- **WebSite:** `name`, `url`.

## Shape
```json
{ "@context": "https://schema.org", "@type": "Organization",
  "name": "Brand", "url": "https://example.com", "logo": "https://example.com/logo.svg" }
```

## MUST NEVER
- Add `sameAs` (social profiles), `aggregateRating`, `review`, `founder`, employee counts, or any field
  whose value isn't in the kit or supplied by the user. Fabricated structured data is the most
  penalized kind (and dishonest).
- **Third-party-brand demo:** omit `Organization` (don't assert you *are* the brand) or clearly scope
  it as a demo; pair with `robots: { index: false }` from `metadata.md`.
