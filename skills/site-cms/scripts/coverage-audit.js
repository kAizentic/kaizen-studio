// site-cms COVERAGE AUDIT — the completeness gate for `init`.
//
// Run this in the browser at the editor URL (…/?edit=1), after the content-layer refactor and with
// the page fully scrolled/settled. It walks the rendered DOM and reports every visible text run that
// is NOT bound to the CMS — i.e. copy the wiring missed. This turns "did I get everything?" from a
// judgement call into a mechanical check, so the FIRST application is complete (no follow-up "you
// missed the footer / parallax" rounds).
//
// HOW TO RUN
//   • Agent: paste this whole file as the body of a browser `javascript_tool` call at ?edit=1.
//   • Human: DevTools console → paste → Enter.
//
// PASS CONDITION (hard gate): `missed` is empty. Every entry is visible text with no <Editable>/
//   <EditableImage> binding and no explicit exclusion — wire it, or mark genuine non-content with
//   `data-cms-ignore` on an ancestor (nav, legal/attribution links, live counters, decorative glyphs).
//   Do NOT clear the gate by ignoring real copy — `data-cms-ignore` is for things a client would never
//   edit, not for copy you didn't get to.
//
// REVIEW (not a hard gate): `notDraggable` lists editable fields that have no <Movable> ancestor.
//   When the stage layer is enabled, confirm each is INTENTIONALLY fixed (sticky headers, an inline
//   fragment wrapping a live counter); otherwise wrap it in <Movable> so every field is repositionable.
//
// Chrome that is skipped automatically: `[data-cms]` (bound), `[data-cms-ui]` (the ✜ handles + the
// Edit toggle), `[data-cms-ignore]` (opt-out), and anything hidden (display:none / 0-size / opacity:0).
(() => {
  const isHidden = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) return true;
    const s = getComputedStyle(el);
    return s.display === "none" || s.visibility === "hidden" || Number(s.opacity) === 0;
  };
  const excluded = (el) =>
    !el ||
    el.closest("[data-cms]") ||
    el.closest("[data-cms-ui]") ||
    el.closest("[data-cms-ignore]");

  const missed = [];
  const seen = new Set();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const text = n.textContent.replace(/\s+/g, " ").trim();
    if (!text) continue;
    const el = n.parentElement;
    if (!el || ["SCRIPT", "STYLE", "NOSCRIPT"].includes(el.tagName)) continue;
    if (excluded(el) || isHidden(el)) continue;
    const key = el.tagName + "|" + text;
    if (seen.has(key)) continue;
    seen.add(key);
    missed.push({ text: text.slice(0, 70), tag: el.tagName, class: (el.className || "").toString().slice(0, 48) });
  }

  const notDraggable = [...document.querySelectorAll("[data-cms]")]
    .filter((e) => !e.closest("[data-cms-movable]"))
    .map((e) => e.getAttribute("data-cms"));

  const report = {
    ok: missed.length === 0,
    editableCount: document.querySelectorAll("[data-cms]").length,
    missedCount: missed.length,
    missed,
    notDraggableCount: notDraggable.length,
    notDraggable,
  };
  try { console.table(missed); } catch {}
  return report;
})();
