"""Rig parity check: does the consumer (the site) render the tune the way the bench showed it?

Two conversions sit between the bench and the site, framing (the bench sizes from its canvas, the site
from the recorded frame scaled to its width) and playback speed (the bench plays a loop over its dur,
the site over loopSeconds). Both broke silently on 2026-10-16 (cells 17% small, motion at half speed);
neither shows in a code diff and both survived a look. So this measures, by registration:

  The site runs under a paused fake clock, so after run_for(T) its loop phase is exactly T/loopSeconds.
  The bench page is rendered at that same phase. If both conversions hold, the two images are the same
  field at a known zoom (site px per bench px = the framing rule), so their normalised cross-correlation
  at that zoom is high (measured 0.975 on a correct pair; 0.3 s of phase error drops it to ~0.5).
  A low match then gets diagnosed: a zoom search says whether the cells are off, a phase search says
  whether the speed is.

Usage:
  py parity_check.py <rig dir or rig.config.json> [--consumer URL] [--viewport WxH] [--self-test]
Exit: 0 parity holds | 1 parity broken | 2 could not measure (never "clean").

Config (rig.config.json):
  "parity": { "consumerUrl": "http://localhost:3000/", "consumerCanvas": "#digital-waves canvas",
              "benchPage": "index.html?rig=1", "benchCanvas": "canvas", "viewport": [1440, 900],
              "minMatch": 0.8 }
The tune comes from writes.demoTune (frameW/frameH = the bench canvas, loopSeconds = the bench clock).
"""
import argparse, functools, http.server, io, json, os, socket, sys, threading
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

TIMES = [3.0, 11.0, 26.0]                         # site seconds to compare at (spread through the loop)
WIN = (600, 340)                                  # comparison window, bench CSS px, centred on the field origin
HIDE = "*{visibility:hidden !important;transition:none !important} %s{visibility:visible !important;opacity:1 !important}"
LAUNCH = ["--use-angle=default", "--enable-unsafe-swiftshader"]


def die(msg):
    print("parity: COULD NOT MEASURE - " + msg)
    sys.exit(2)


def gray(png):
    return np.asarray(Image.open(io.BytesIO(png)).convert("L"), dtype=np.float64)


def ncc(a, b):
    a, b = a - a.mean(), b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else 0.0


def window(img, size, scale):
    """The WIN-sized bench-px window around the image centre, sampled from `img` at `scale` img px per bench px."""
    w, h = WIN
    ys = (np.arange(h) - h / 2) * scale + size[1] / 2
    xs = (np.arange(w) - w / 2) * scale + size[0] / 2
    if ys.min() < 0 or xs.min() < 0 or ys.max() >= img.shape[0] or xs.max() >= img.shape[1]:
        return None                                # window leaves the canvas at this scale
    return img[np.ix_(ys.astype(int), xs.astype(int))]


def serve_dir(root):
    s = socket.socket(); s.bind(("localhost", 0)); port = s.getsockname()[1]; s.close()

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("localhost", port), functools.partial(Quiet, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def raf(page, n=3):
    page.evaluate("n => new Promise(r => { let k = 0; const f = () => (++k >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); })", n)


def rect(page, sel):
    return page.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.width, r.height]; }", sel)


class Bench:
    """The target page as the bench drives it: viewport = the recorded frame, phase set directly."""
    def __init__(self, browser, url, sel, frame, knobs):
        self.p = browser.new_page(viewport={"width": frame[0], "height": frame[1]}, device_scale_factor=1)
        self.p.goto(url, wait_until="domcontentloaded")
        self.p.wait_for_function("() => window.__rig && document.querySelector('canvas')", timeout=30000)
        self.p.add_style_tag(content=HIDE % sel)
        self.sel = sel
        self.set(knobs)
        self.size = rect(self.p, sel)

    def set(self, knobs):
        self.p.evaluate("k => window.__rig.render({knobs: k})", knobs)

    def at(self, phase):
        self.p.evaluate("c => window.__rig.render({clock: c})", phase % 1)
        raf(self.p)
        return gray(self.p.locator(self.sel).first.screenshot())


class Site:
    """The consumer under a paused fake clock: after run_for, its loop phase is elapsed / loopSeconds."""
    def __init__(self, browser, url, sel, viewport):
        ctx = browser.new_context(viewport={"width": viewport[0], "height": viewport[1]}, device_scale_factor=1)
        self.p = ctx.new_page()
        self.p.clock.install(time=0)
        self.p.clock.pause_at(1000)
        self.p.goto(url, wait_until="domcontentloaded")
        try:
            self.p.wait_for_function("s => { const c = document.querySelector(s); return c && getComputedStyle(c).display !== 'none'; }", arg=sel, timeout=60000)
        except Exception:
            die("consumer canvas %r never became visible at %s (reduced motion? WebGL failed?)" % (sel, url))
        self.p.add_style_tag(content=HIDE % sel)
        self.sel, self.t = sel, 0.0
        self.size = rect(self.p, sel)

    def at(self, t):
        if t > self.t:
            self.p.clock.run_for(int(round((t - self.t) * 1000)))
            self.t = t
        return gray(self.p.locator(self.sel).first.screenshot())


def framing_rule(bench_size, site_size):
    """The INTENT: the bench sizes from its canvas's short side; the site keeps the same fraction of its
    width, floored at its own short side. Measured bench canvas, not the recorded frame, so a frame
    recorded wrong (the bench page has a minimum canvas height) shows up as a failure."""
    bw, bh = bench_size
    W, H = site_size
    bu = min(bw, bh)
    return max(W * bu / bw, min(W, H)) / bu


def match(site_img, site_size, bench_img, scale):
    sw = window(site_img, site_size, scale)
    bw = window(bench_img, [bench_img.shape[1], bench_img.shape[0]], 1.0)
    return ncc(sw, bw) if sw is not None and bw is not None else None


def diagnose(site_img, site_size, bench, phase, scale):
    """Which conversion broke? Best zoom at the predicted phase, and best phase (as a speed ratio) at the expected zoom."""
    b = bench.at(phase)
    zooms = [(match(site_img, site_size, b, scale * z) or -1, z) for z in np.linspace(0.6, 1.6, 51)]
    best_z = max(zooms)
    speeds = []
    for r in np.geomspace(0.25, 4.0, 121):
        speeds.append(((match(site_img, site_size, bench.at(phase * r), scale) or -1), r))
    best_s = max(speeds)
    return best_z, best_s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rig")
    ap.add_argument("--consumer")
    ap.add_argument("--viewport")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()

    cfg_path = a.rig if a.rig.endswith(".json") else os.path.join(a.rig, "rig.config.json")
    if not os.path.isfile(cfg_path):
        die("no rig.config.json at " + cfg_path)
    root = os.path.dirname(os.path.abspath(cfg_path))
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    par = cfg.get("parity") or die("rig.config.json has no 'parity' block")
    tune_path = cfg.get("writes", {}).get("demoTune") or die("writes.demoTune is not set: nothing ships, so there is nothing to compare")
    tune_path = tune_path if os.path.isabs(tune_path) else os.path.normpath(os.path.join(root, tune_path))
    tune = json.load(open(tune_path, encoding="utf-8"))
    frame = [tune.get("frameW"), tune.get("frameH")]
    if not (frame[0] and frame[1]):
        die("the tune has no frameW/frameH: Apply once in the rig so the bench framing is recorded")
    L = tune.get("loopSeconds") or die("the tune has no loopSeconds: Apply once in the rig so the bench speed is recorded")
    knobs = {k: v for k, v in tune.items() if k not in ("frameW", "frameH", "loopSeconds")}
    min_match = float(par.get("minMatch", 0.8))
    viewport = [int(x) for x in a.viewport.split("x")] if a.viewport else par.get("viewport", [1440, 900])
    bsel, csel = par.get("benchCanvas", "canvas"), par.get("consumerCanvas", "canvas")

    srv, port = serve_dir(root)
    bench_url = "http://localhost:%d/%s" % (port, par.get("benchPage", "index.html?rig=1"))
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=LAUNCH)
            bench = Bench(br, bench_url, bsel, frame, knobs)

            if a.self_test:
                # The gate must FAIL on each known break, and the diagnosis must name it. The "site" here is a
                # second bench whose cells are 17% small, or whose loop runs at half speed. The small-cell break
                # is a narrower bench canvas (its unit becomes its width), i.e. a pure zoom of the same field,
                # which is the shape the real framing bug had; scaling cellScale is not (the wave events keep
                # their size), so it would test the diagnosis against the wrong thing.
                ok = True
                ref = bench.at(0.2)
                same = match(ref, bench.size, bench.at(0.2), 1.0)
                print("self-test: identical render           match %.3f (must be >= %.2f)" % (same, min_match))
                ok &= same >= min_match
                bu = min(bench.size)
                bad = Bench(br, bench_url, bsel, [int(round(bu * 0.83)), frame[1]], knobs)
                want = min(bad.size) / bu
                img = bad.at(0.2)
                m = match(img, bad.size, bench.at(0.2), 1.0)
                (zm, z), (sm, r) = diagnose(img, bad.size, bench, 0.2, 1.0)
                print("self-test: cells x%.3f               match %.3f (must be < %.2f); diagnosis: zoom %.3f (match %.3f), speed %.2fx" % (want, m, min_match, z, zm, r))
                ok &= m < min_match and abs(z - want) < 0.03
                slow = bench.at(0.2 * 0.5)
                m2 = match(slow, bench.size, bench.at(0.2), 1.0)
                (zm2, z2), (sm2, r2) = diagnose(slow, bench.size, bench, 0.2, 1.0)
                print("self-test: speed x0.5                 match %.3f (must be < %.2f); diagnosis: zoom %.3f, speed %.2fx (match %.3f)" % (m2, min_match, z2, r2, sm2))
                ok &= m2 < min_match and abs(r2 - 0.5) < 0.04
                print("self-test: " + ("ok - both known breaks fail the gate and are named" if ok else "FAILED - this check cannot be trusted"))
                sys.exit(0 if ok else 2)

            consumer = a.consumer or par.get("consumerUrl") or die("no consumer URL")
            site = Site(br, consumer, csel, viewport)
            scale = framing_rule(bench.size, site.size)
            rows, worst = [], None
            for t in TIMES:
                img = site.at(t)
                if img.std() < 1:
                    die("the consumer canvas is blank at t=%gs" % t)
                ph = t / L
                m = match(img, site.size, bench.at(ph), scale)
                if m is None:
                    die("the comparison window does not fit the consumer canvas (%dx%d)" % tuple(site.size))
                rows.append((t, ph, m))
                if worst is None or m < worst[2]:
                    worst = (t, ph, m, img)
    finally:
        srv.shutdown()

    print("parity: %s" % cfg.get("target", "?"))
    print("  bench    canvas %dx%d (recorded frame %dx%d), %gs per loop" % (round(bench.size[0]), round(bench.size[1]), frame[0], frame[1], L))
    print("  consumer canvas %dx%d at %s, expected zoom %.3f site px per bench px" % (round(site.size[0]), round(site.size[1]), consumer, scale))
    for t, ph, m in rows:
        print("  t=%5.1fs  phase %.4f  match %.3f  %s" % (t, ph, m, "ok" if m >= min_match else "LOW"))
    if worst[2] >= min_match:
        print("parity: PASS (every match >= %.2f)" % min_match)
        sys.exit(0)
    # diagnose the worst one in a fresh run (the bench page is gone with the browser)
    with sync_playwright() as pw:
        srv, port = serve_dir(root)
        try:
            br = pw.chromium.launch(args=LAUNCH)
            bench = Bench(br, "http://localhost:%d/%s" % (port, par.get("benchPage", "index.html?rig=1")), bsel, frame, knobs)
            (zm, z), (sm, r) = diagnose(worst[3], site.size, bench, worst[1], scale)
        finally:
            srv.shutdown()
    print("  diagnosis at t=%gs:" % worst[0])
    print("    best zoom  %.3f x expected (match %.3f)%s" % (z, zm, "  -> cells are %+.0f%% off what the bench showed" % ((1 / z - 1) * 100) if abs(z - 1) > 0.04 and zm >= min_match * 0.8 else ""))
    print("    best speed %.2f x bench (match %.3f)%s" % (r, sm, "  -> the consumer moves at %.2fx the bench's speed" % r if abs(r - 1) > 0.04 and sm >= min_match * 0.8 else ""))
    if zm < min_match * 0.8 and sm < min_match * 0.8:
        print("    neither a zoom nor a speed change explains it: something else differs (knobs not shipped? a different tune?)")
    print("parity: FAIL")
    sys.exit(1)


if __name__ == "__main__":
    main()
