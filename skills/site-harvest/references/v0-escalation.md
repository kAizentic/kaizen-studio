# Optional Escalation — high-fidelity via v0

This is **not** the default path. Use it only when the fast path (canonical stack) can't
reach the fidelity the user wants, **and** the user has explicitly approved the cost and
external data egress.

## Approval gate (MUST pass before any step here)
State plainly, then wait for a yes:
> "High-fidelity generation sends the brand kit and reference screenshots to v0 (an
> external service) and may incur paid usage. The returned code is reviewed before it
> lands. Proceed?"

If the brand is a third party the user doesn't own, also remind them that sending its
assets out is the same footing as the demo caveat — confirm they're OK with it.

## Steps
1. **Assemble the prompt package:** the brand tokens + copy from `brand_kit.json`, the
   confirmed section blueprint, and the `brand/reference/` screenshots as visual targets.
2. **Prompt v0** to generate Next.js + Tailwind + shadcn/ui matching the layout in the
   brand colors. Request code output, not just a preview.
3. **Import** the returned components into the project.
4. **Re-bind copy to the kit** — v0 will invent placeholder copy; replace it so every
   claim again traces to `brand_kit.json` (per `guardrails.md`).
5. **Review** all generated code for correctness, accessibility, and fabricated claims
   before keeping it.
6. **Verify** as normal (build + screenshot + claim tracing).

## Peers (same gate applies)
Lovable, Bolt.new, Subframe, Tempo — interchangeable; v0 is preferred only because its
output matches the canonical Next/Tailwind/shadcn stack most cleanly.

## When to decline
If the user hasn't asked for higher fidelity, or declines the egress/cost, stay on the
fast path. A clean fast-path site beats an unreviewed generated one.
