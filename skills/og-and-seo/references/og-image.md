# OG image (`@vercel/og` / `next/og`)

Render a 1200×630 share image from kit tokens at build. Use Next's built-in `ImageResponse`
(`next/og`) — no extra install on modern Next; otherwise `npm i @vercel/og`.

## Route
`app/opengraph-image.tsx` (add `app/twitter-image.tsx` re-exporting it to reuse for Twitter).
```tsx
import { ImageResponse } from "next/og";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function OG() {
  return new ImageResponse(
    (
      <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column",
        justifyContent: "center", padding: 80,
        background: "linear-gradient(135deg,#635bff,#0a2540)", color: "#fff" }}>
        <div style={{ fontSize: 28, opacity: 0.85 }}>Brand</div>
        <div style={{ fontSize: 64, fontWeight: 700, lineHeight: 1.1 }}>Value proposition headline</div>
      </div>
    ),
    size,
  );
}
```

## Rules
- `background` from the **measured palette**; text from `value_prop_stated`.
- Use a **free** font — load a `.ttf` via `fetch(new URL(...))` + `fonts:[...]`; never embed a licensed face.
- Keep it self-contained (no remote images that can fail); inline the logo as local SVG/PNG if present.
- Decorative gradient hues are illustrative, not brand claims.
- Verify by hitting `/opengraph-image` in the dev server (expect a PNG).
