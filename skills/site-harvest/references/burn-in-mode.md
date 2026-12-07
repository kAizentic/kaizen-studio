# Burn-in / training mode

Triggered when the user frames a run as **"burn-in" / "train the skill" / "feed the self-improvement
loop"** (or pastes the template below). The point of such a run is not just a nice artifact — it's to
**improve the skill**. These behaviors make that reliable instead of accidental. (Origin: the
`gsap.com/scroll` burn-in, where every real improvement came from surfacing a limitation, and the one
fix committed without validation shipped wrong.)

## Behaviors the skill enforces in burn-in mode

1. **State a falsifiable success criterion up front.** A burn-in succeeds iff it **surfaces ≥1 reusable
   skill/tooling gap AND either closes it or logs it precisely** (`FAILURE_LOG.md`). "Looks nice" is
   not success — a polished build that taught the skill nothing is a *failed* burn-in.
2. **Take an adversarial stance.** Actively hunt for where the skill or its tooling **breaks** —
   edge inputs, libraries the recipes don't cover, capture/classify blind spots. **Honest limitations
   are a primary deliverable**, reported plainly, not hidden or smoothed over.
3. **Validate before commit.** Every skill change is validated against a **positive control** — a live
   page or a fixture where the behavior is *known* to exist — **before** it's folded back. **Never
   commit an unvalidated fix.** (This is the highest-leverage rule: the ScrollSmoother pin "fix" that
   false-positived shipped unvalidated; a re-run had to catch and correct it. The batch-reveal fix,
   validated against a known control first, landed correct.)
4. **Pre-resolve the standard forks in the `/grill-me` pass** (before building), so the run goes deep
   instead of discovering them mid-build: **source role** (brand to emulate vs. motion/design
   reference), **build mode** (brand site vs. no-kit effects lab), **fidelity-vs-craft priority**,
   **cost authorization** (free path vs. approved paid arms), **scope/budget**, **success criterion**.
5. **Close the loop every run (Step 9):** promote reusable lessons to `FAILURE_LOG.md`, update
   `CHANGELOG.md`, save an `examples/<run>.md` if approved, and **commit the skill repo**.

## Paste-ready invocation template (full)

```
/site-harvest <URL | brief>

ROLE:     treat the source as a {motion/design reference for mechanics | brand to emulate};
          it {is | is NOT} a brand_kit input.
MODE:     {brand site | brand-agnostic effects-lab, no kit}.
PRIORITY: if fidelity vs. craft conflict → {faithful-maximal | tasteful-restraint | tiered (build all, compose few)}.
COST:     free/local path only — gate and SKIP v0 / paid image gen / deploy unless I approve;
          flag any material cost or external egress before incurring it.
BURN-IN:  success = surface ≥1 reusable skill/tooling gap and close-or-log it. Be adversarial —
          hunt for where the skill/tooling breaks; honest limitations are the deliverable.
          Validate every skill change against a positive control BEFORE committing; never commit
          an unvalidated fix.
SETUP:    recommend (don't silently add) any install / MCP / skill / subagent worth connecting; I'll approve.
ALIGN:    /grill-me first — lock ROLE, MODE, PRIORITY, SCOPE, and success criteria before building.
SCOPE:    {one build + close the single biggest gap | exhaust the loop until gaps stabilize}.
CLOSE:    end with the Step-9 self-improvement loop and commit the skill repo.
```

## Paste-ready invocation template (short — relies on this mode being baked in)

```
/site-harvest <URL> — burn-in mode; source = motion reference; effects-lab; free path; /grill-me to lock the rest.
```

Either form is enough; the short form works because the skill carries these defaults. Fill the
`{…}` choices or let the grill resolve them.
