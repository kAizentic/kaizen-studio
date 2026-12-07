# Guardrails — honesty, licensing, disclosure

A brand site built from a teardown gets scrutinized. A fabricated claim or an undisclosed
licensing issue destroys trust. These rules are non-negotiable.

## Claim integrity
- Every visible headline, stat, and section maps to a `brand_kit.json` field. If it isn't
  in the kit and the user didn't supply it, it does not go on the page.
- Copy taken from `value_prop_restated` or any `confidence: inferred` field is **labeled
  inferred** (a footnote or a small tag), not presented as the brand's own claim.
- Product-UI mockups, customer logos, and screenshots are **illustrative** and labeled as
  such unless they come from the kit or the user. Never imply real data.

## Licensing & affiliation
- **Fonts:** a licensed/paid face is substituted with a free near-match and the swap is
  disclosed in the footer (see `design-system.md` for the substitution table).
- **Extraction terms:** if the kit's `evidence_notes` flag a free-tier API
  ("personal use and testing", etc.), surface that limitation in the footer.
- **Third-party brand:** if the site emulates a real brand the user doesn't own, the
  footer MUST carry a prominent: *"Demo · not affiliated with or endorsed by [brand] ·
  all names, logos, and copy © [brand]."*
- **Bespoke non-text artwork (portraits, illustrations, custom vector art):** when a
  studied source's centerpiece visual is commissioned art, not ours to copy, don't
  omit the visual anchor or fabricate a lookalike — substitute an **original flat
  vector mark** (two-tone: `currentColor` for the mark, a `bg` prop for the negative
  space, so it re-themes with the band) drawn from public-domain motifs, and disclose
  the substitution the same way as a font swap. (unifiers-lab: three original
  geometric *mon* crests standing in for the source's bespoke character portraits.)

## Footer construction (from `evidence_notes`)
Build the footer transparency block directly from `evidence_notes` + `target`:
1. The demo / not-affiliated line (if third-party brand).
2. What is **measured** vs **inferred** (visual = measured via extraction; positioning =
   read from live site on `analyzed_at`; angles = web-search/inference).
3. The font substitution note.
4. Any API/licensing caveat.

## AI-generated code
- v0 / external-generator output is **reviewed before it lands** — never committed as
  final unread. Treat the handoff as third-party data egress (see `v0-escalation.md`).
