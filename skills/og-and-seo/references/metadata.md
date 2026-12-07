# Metadata (Next.js Metadata API)

Map `brand_kit.json` → `export const metadata: Metadata` in `app/layout.tsx`. Every value comes from
the kit; nothing invented.

## Mapping
| Metadata | Kit source |
|---|---|
| `title` (+ `template`) | brand name + `positioning.value_prop_stated` |
| `description` | `positioning.value_prop_restated` (or stated) — not invented; ~150 chars |
| `metadataBase` | `target.url` (ask if absent) |
| `openGraph.{title,description,url,siteName,type,images}` | the above + `/opengraph-image` |
| `twitter.{card,title,description,images}` | `summary_large_image` + same image |
| `alternates.canonical` | `target.url` |

## Shape
```ts
export const metadata: Metadata = {
  metadataBase: new URL("https://example.com"),
  title: { default: "Brand — value prop", template: "%s · Brand" },
  description: "<from value_prop>",
  openGraph: { type: "website", siteName: "Brand", url: "/", title: "…", description: "…", images: ["/opengraph-image"] },
  twitter: { card: "summary_large_image", title: "…", description: "…", images: ["/opengraph-image"] },
  alternates: { canonical: "/" },
};
```

## robots / sitemap
Add `app/robots.ts` (allow + point to sitemap) and `app/sitemap.ts` (real routes) only if missing.
**Third-party-brand demo:** prefer `robots: { index: false }` so the demo isn't indexed as the real brand.

## Honesty
Title/description use the kit's own words, not marketing you invent. Keep a "demo" signal for third-party brands.
