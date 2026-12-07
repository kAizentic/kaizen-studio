# Prior art — look before you build

The pipeline's biggest silent waste is regenerating something a previous run already built and
hardened (e.g. 12 feedback passes on one zoom effect that then exist only in one lab's route).
Before any component is **generated** (Step 2c) or **hand-authored** (`site-harvest` Step 4), sweep
the reuse surfaces below. Output: a short **available-parts list** — `need → found part → source
path`, or `uncovered` — carried forward into the directive and build. In `afk`, it is a section of
`BUILD-CONTRACT.md`.

## Reuse surfaces, in lookup order

1. **site-harvest parts-bin** — `~/.claude/skills/site-harvest/components/INDEX.md`: token-driven,
   brand-agnostic, reduced-motion-safe section components, plus the "patterns without a component
   yet" recipes and composition notes. Generalised from real builds and already through the gates —
   always the first stop.
2. **The target project's own components** — `app/components/**` and sibling routes/labs in the same
   repo. A lab may already have iterated the exact effect to death; grep by effect name or
   `animation-taxonomy.md` term before assuming it doesn't exist.
3. **site-harvest `examples/*.md`** — past run reports record which components were composed for
   which archetype/effect and what got reused. The answer to "how was this solved last time".
4. **site-harvest `FAILURE_LOG.md`** — not parts but traps: if the effect appears here, the entry
   names the approaches NOT to re-derive.
5. **Claude Design parts-bin cards** — the visual catalog of (1) (the DesignSync
   `site-harvest parts bin` project). Browse read-only when the text `INDEX.md` isn't enough to
   judge look/feel.
6. **Sibling projects in `Desktop/Projects`** — other Next.js repos (read their `CLAUDE.md`/
   `AGENTS.md` first). Copy-with-provenance into the target project; never import cross-project.
7. **The vault** — `*web design resources*` plus a semantic search for the
   effect/pattern; brand teardowns and motion-forensics reports may already describe the mechanic.

## Rules

- **Found ⇒ adapt, don't regenerate.** Copy the part into the project, retheme via the `--site-*`
  token contract, and record provenance in `public/ASSETS.md`.
- **Uncovered ⇒ generate** (21st.dev magic loop / hand-author) — and mark it a **promotion
  candidate**: if it proves reusable, generalise it back into the parts-bin (+ an `INDEX.md` row)
  in `site-harvest` Step 9, so the next run finds it here instead of rebuilding it.
- **Bounded.** The sweep is minutes, not an expedition: surfaces 1–3 are mandatory on every run;
  4–7 only when the directive names a specific effect/mechanic that 1–3 left uncovered.
