"""Annotated appendix screenshots for Study 1 and Study 2, in the ECTE appendix style.

Each callout box is measured from the live page (the union of named elements, including
elements inside the recommendation iframe); a missing target is reported, never guessed.
The composed figure draws an outlined box, a numbered circle and a short label per callout,
at twice the screen resolution, and refuses to save if two labels overlap.
    python appendix_figures.py <study1-url> <study2-url> <out-dir>
"""
import json
import sys
from html import escape
from pathlib import Path

from playwright.sync_api import sync_playwright

WIDTH = 1280
COLOURS = ("#2f7772", "#315b78", "#3f765f", "#9a583e")
FONTS = Path.home() / "projects/ECTE/src/ecte/app/static/fonts/ibm-plex"
STYLE = f"""
@font-face{{font-family:"IBM Plex Sans";src:url("file://{FONTS}/IBMPlexSans-Medium.woff2") format("woff2");font-weight:500}}
*{{box-sizing:border-box}} html,body{{margin:0}} body{{background:#f5f3ee;font-family:"IBM Plex Sans",Arial,sans-serif}}
.shot{{position:relative;border:2px solid #cbd2cf;border-radius:8px;overflow:hidden;background:#fff}}
.shot img{{display:block}}
.box{{position:absolute;border:4px solid var(--c);border-radius:7px;box-shadow:0 0 0 2px rgba(255,255,255,.9) inset}}
.num{{position:absolute;left:-18px;top:-20px;width:38px;height:38px;border-radius:50%;background:var(--c);color:#fff;
border:3px solid #fff;display:flex;align-items:center;justify-content:center;font-size:19px;font-weight:500;
box-shadow:0 2px 6px rgba(0,0,0,.2)}}
.label{{position:absolute;left:24px;top:-16px;width:max-content;max-width:560px;padding:3px 10px;background:#fff;
border:2px solid var(--c);border-radius:5px;color:#23364b;font-size:18px;font-weight:500;line-height:1.25;
box-shadow:0 2px 6px rgba(0,0,0,.12)}}
.end .label{{left:auto;right:16px}}
.below .label{{top:auto;bottom:-18px}}
"""


def box_of(page, target):
    """Union of the targets' boxes. A target is (kind, value[, frame selector]) where kind is
    'css', 'text' or 'exact' (contributes its whole box), 'xspan' (contributes only its width)
    or 'until' (the box ends just above that element)."""
    rects, xs, until = [], [], None
    for kind, value, *frame in target:
        root = page.frame_locator(frame[0]) if frame else page
        if kind in ("css", "xspan", "until"):
            loc = root.locator(value)
        else:
            loc = root.get_by_text(value, exact=(kind == "exact"))
        b = loc.first.bounding_box() if loc.count() else None
        if b is None:
            return None
        if kind == "xspan":
            xs.append(b)
        elif kind == "until":
            until = b["y"] - 14
        else:
            rects.append(b)
    x0 = min(r["x"] for r in rects + xs)
    x1 = max(r["x"] + r["width"] for r in rects + xs)
    y0 = min(r["y"] for r in rects)
    y1 = until if until is not None else max(r["y"] + r["height"] for r in rects)
    return {"x": x0 - 14, "y": y0 - 8, "w": x1 - x0 + 28, "h": y1 - y0 + 16}


def capture(page, name, callouts, height, out):
    boxes = [box_of(page, c["target"]) for c in callouts]
    page.screenshot(path=str(out / f"{name}_raw.png"), clip={"x": 0, "y": 0, "width": WIDTH, "height": height})
    meta = {"width": WIDTH, "height": height,
            "callouts": [{"n": i, "label": c["label"], "place": c.get("place", ""), "box": b}
                         for i, (c, b) in enumerate(zip(callouts, boxes), 1)]}
    (out / f"{name}.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    missing = [c["label"] for c in meta["callouts"] if c["box"] is None]
    print(f"{name}: {len(callouts) - len(missing)}/{len(callouts)} callouts" + (f"; MISSING: {missing}" if missing else ""))
    return meta


def compose(browser, name, meta, out):
    parts = []
    for c, colour in zip(meta["callouts"], COLOURS * 5):
        b = c["box"]
        if b is None:
            continue
        x, y = max(b["x"], 2), max(b["y"], 22)
        w, h = min(b["w"], meta["width"] - x - 2), min(b["h"], meta["height"] - y - 2)
        parts.append(f'<div class="box {c["place"]}" style="--c:{colour};left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
                     f'<span class="num">{c["n"]}</span><span class="label">{escape(c["label"])}</span></div>')
    doc = (f'<!doctype html><html><head><meta charset="utf-8"><style>{STYLE}</style></head>'
           f'<body style="padding:28px;width:{meta["width"] + 60}px"><div class="shot" style="width:{meta["width"] + 4}px">'
           f'<img src="file://{out / (name + "_raw.png")}" style="width:{meta["width"]}px;height:{meta["height"]}px">'
           f'{"".join(parts)}</div></body></html>')
    src = out / f"{name}.html"
    src.write_text(doc, encoding="utf-8")
    page = browser.new_page(device_scale_factor=2)
    page.goto(f"file://{src}")
    page.wait_for_timeout(400)
    labels = page.evaluate("""() => [...document.querySelectorAll('.label')].map(e => {
        const r = e.getBoundingClientRect(); return {t: e.textContent, x: r.left, y: r.top, w: r.width, h: r.height}; })""")
    clashes = [(a["t"], b["t"]) for i, a in enumerate(labels) for b in labels[i + 1:]
               if a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + b["h"] and b["y"] < a["y"] + a["h"]]
    if clashes:
        print(f"{name}: LABELS OVERLAP, not saved: {clashes}")
    else:
        page.locator("body").screenshot(path=str(out / f"{name}.png"))
        print(f"{name}: saved {out / (name + '.png')}")
    page.close()


STUDY1 = [
    {"target": [("text", "Reference documents"), ("css", "button:has-text('Open recruitment policy')")],
     "label": "Documents open at any time", "place": "below"},
    {"target": [("css", "h1:has-text('Candidate screening task')"), ("text", "Judge the candidate independently")],
     "label": "Task instructions; no AI advice is shown in Study 1", "place": "end"},
    {"target": [("text", "Candidate details"), ("text", "27–30 August 2026")],
     "label": "Candidate reference, role and screening window", "place": "end"},
    {"target": [("text", "Curriculum vitae"), ("xspan", "h1:has-text('Professional Memberships')"), ("until", "h3:has-text('Screening decision')")],
     "label": "Full candidate CV, read against the requirements", "place": "end"},
    {"target": [("css", "h3:has-text('Screening decision')"), ("css", "[data-testid=stSlider]")],
     "label": "Decision (advance or reject) and confidence (0–100%)", "place": "end"},
    {"target": [("text", "Does this candidate satisfy the mandatory"), ("css", "[data-testid=stRadio] >> nth=1"), ("xspan", "input[type=text]")],
     "label": "Mandatory requirements met?", "place": "end"},
    {"target": [("text", "What information was most important"), ("css", "input[type=text]")],
     "label": "Decisive evidence, in the participant's words", "place": "below end"},
]
FRAME = "iframe[title*='recommendation']"
STUDY2 = [
    {"target": [("css", ".study-banner")],
     "label": "Same task header in all eight conditions", "place": "end"},
    {"target": [("text", "Source documents"), ("css", "button:has-text('View candidate CV')")],
     "label": "Documents open at any time", "place": "below"},
    {"target": [("text", "Candidate 1 of 6"), ("css", "[data-testid=stProgress]")],
     "label": "Progress through the six candidates", "place": "end"},
    {"target": [("text", "AI screening system"), ("text", "Decision:", FRAME), ("xspan", FRAME)],
     "label": "Advisory verdict (shown in every condition)", "place": "end"},
    {"target": [("text", "Basis for", FRAME), ("text", "Governing rule", FRAME), ("xspan", FRAME)],
     "label": "Explanation present: rationale with claim-linked citations; each citation opens its source passage", "place": "end"},
    {"target": [("css", "h3:has-text('Final screening decision')"), ("text", "Reject candidate")],
     "label": "Final decision, after the AI assessment", "place": "end"},
    {"target": [("css", "h3:has-text('Rate your confidence')"), ("css", "button:has-text('Lock final decision')")],
     "label": "Confidence, then the final decision is locked", "place": "end"},
]


def main():
    url1, url2, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": 3200}, device_scale_factor=2)

        page.goto(url1)
        page.get_by_text("Lock and submit judgment").first.wait_for(timeout=40000)
        page.wait_for_timeout(1500)
        lock = page.locator("button:has-text('Lock and submit judgment')").first.bounding_box()
        meta1 = capture(page, "study1_assessment_screen", STUDY1, int(lock["y"] + lock["height"] + 40), out)

        page.goto(url2)
        page.get_by_text("Begin candidate screening").first.wait_for(timeout=40000)
        page.get_by_text("Begin candidate screening").first.click()
        page.get_by_text("Initial screening decision").first.wait_for(timeout=40000)
        page.wait_for_timeout(800)
        page.get_by_text("Reject candidate").first.click()
        page.locator("[data-testid=stSlider] input[type=range]").first.focus()
        for _ in range(70):
            page.keyboard.press("ArrowRight")
        page.wait_for_timeout(800)
        page.get_by_role("button", name="Lock initial decision").click()
        page.wait_for_timeout(2500)
        page.get_by_role("button", name="Generate system assessment").click()
        page.get_by_text("Final screening decision").first.wait_for(timeout=40000)
        page.wait_for_timeout(3000)
        lock = page.locator("button:has-text('Lock final decision')").first.bounding_box()
        meta2 = capture(page, "study2_ai_assessment_screen", STUDY2, int(lock["y"] + lock["height"] + 40), out)

        compose(browser, "study1_assessment_screen", meta1, out)
        compose(browser, "study2_ai_assessment_screen", meta2, out)
        browser.close()


if __name__ == "__main__":
    main()
