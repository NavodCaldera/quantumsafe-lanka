"""Record the four demo clips of the 3-minute video from the running Streamlit app.

Usage: .venv\\Scripts\\python video\\record_clips.py [port]
Writes video/clips/sceneN.webm and video/clips/marks.json (seconds where each clip's action starts).
"""
import json
import shutil
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

PORT = sys.argv[1] if len(sys.argv) > 1 else "8599"
URL = f"http://localhost:{PORT}"
OUT = Path(__file__).parent / "clips"
VIEW = {"width": 1600, "height": 900}

CURSOR_JS = """
window.addEventListener('DOMContentLoaded', () => {
  const c = document.createElement('div');
  c.id = '__cursor';
  Object.assign(c.style, {position: 'fixed', left: '0px', top: '0px', width: '22px', height: '22px',
    marginLeft: '-11px', marginTop: '-11px', borderRadius: '50%', background: 'rgba(31,78,140,0.35)',
    border: '2px solid #1F4E8C', zIndex: 2147483647, pointerEvents: 'none', transition: 'transform .12s'});
  document.body.appendChild(c);
  document.addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
  document.addEventListener('mousedown', () => c.style.transform = 'scale(0.6)', true);
  document.addEventListener('mouseup', () => c.style.transform = 'scale(1)', true);
});
"""


def idle(page, extra=1.0):
    page.wait_for_timeout(400)
    try:
        page.wait_for_selector('[data-testid="stStatusWidget"]', state="detached", timeout=30000)
    except Exception:
        pass
    page.wait_for_timeout(int(extra * 1000))


def glide(page, loc):
    """Move the visible cursor smoothly to the element, then return its centre."""
    loc.scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    b = loc.bounding_box()
    x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    page.mouse.move(x, y, steps=20)
    page.wait_for_timeout(250)
    return x, y


def click(page, loc, extra=1.0):
    glide(page, loc)
    loc.click()
    idle(page, extra)


def scroll_to(page, loc, offset=110, dur=1.2):
    """Smooth-scroll the main area so the element sits near the top."""
    loc.evaluate(f"""(el) => {{
        const m = document.querySelector('[data-testid="stMain"]') || document.scrollingElement;
        const top = el.getBoundingClientRect().top + m.scrollTop - {offset};
        m.scrollTo({{top, behavior: 'smooth'}});
    }}""")
    page.wait_for_timeout(int(dur * 1000))


def run_all(page):
    page.get_by_role("button", name="Run all").click()
    idle(page, 1.5)


def scene5(page, mark):
    idle(page, 1)
    mark()
    page.wait_for_timeout(2500)                                       # first question + conflict set
    click(page, page.get_by_text("are you asking this?").first, 4.0)  # WHY
    click(page, page.get_by_text("are you asking this?").first, 0.5)
    radios = page.get_by_role("radiogroup", name="Your answer")
    opt = radios.get_by_text("RSA-2048")
    opt = opt if opt.count() else radios.locator("label").first
    click(page, opt.first, 0.6)
    click(page, page.get_by_role("button", name="Answer", exact=True), 1.5)
    btn = page.get_by_role("button", name="I don't know")
    if btn.count():
        click(page, btn.first, 3.5)                                   # assumed warning
    sel = page.get_by_test_id("stSidebar").locator('[data-baseweb="select"]').nth(1)
    click(page, sel, 1.0)
    click(page, page.get_by_role("option", name="Most common first"), 4.5)


def scene6(page, mark):
    idle(page, 1)
    run_all(page)
    page.evaluate("document.querySelector('[data-testid=\"stMain\"]').scrollTo(0, 0)")
    mark()
    page.wait_for_timeout(5000)                                        # CRITICAL banner + alternatives
    how = page.get_by_text("HOW? · HNDL").first
    scroll_to(page, how, 200)
    click(page, how, 5.0)
    scroll_to(page, page.get_by_text("Mosca", exact=False).locator("visible=true").nth(1), 120, 4.5)
    bay = page.get_by_text("Second opinion: Bayes").first
    scroll_to(page, bay, 120)
    click(page, bay, 6.5)


def scene7(page, mark):
    idle(page, 1)
    run_all(page)
    rec = page.get_by_text("Recommended actions", exact=False).first
    scroll_to(page, rec, 100, 0.3)
    mark()
    page.wait_for_timeout(2500)
    scroll_to(page, page.get_by_text("Migration strategies", exact=False).first, 100, 3.0)
    pr = page.get_by_text("Propose and revise: verify").first
    scroll_to(page, pr, 90, 4.0)
    form_sel = page.locator('[data-testid="stForm"] [data-baseweb="select"]').first
    click(page, form_sel, 1.2)
    click(page, page.get_by_role("option", name="Stored data and signatures", exact=False), 1.0)
    click(page, page.get_by_role("button", name="Reject and revise"), 1.5)
    scroll_to(page, page.get_by_text("Propose and revise: verify").first, 90, 4.0)
    tr = page.get_by_text("Propose → verify → revise trace").first
    scroll_to(page, tr, 250, 3.5)


def scene8(page, mark):
    idle(page, 1)
    mark()
    page.wait_for_timeout(800)
    click(page, page.get_by_test_id("stSidebar").get_by_text("Knowledge engineer").first, 1.0)
    click(page, page.get_by_role("tab", name="Knowledge base"), 1.0)
    click(page, page.get_by_role("tab", name="Knowledge acquisition"), 3.5)
    click(page, page.get_by_role("tab", name="Feedback log"), 3.0)


SCENES = {5: scene5, 6: scene6, 7: scene7, 8: scene8}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    marks = {}
    only = [int(a) for a in sys.argv[2:]] or list(SCENES)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n in only:
            tmp = OUT / f"tmp{n}"
            shutil.rmtree(tmp, ignore_errors=True)
            ctx = b.new_context(viewport=VIEW, record_video_dir=str(tmp),
                                record_video_size={"width": 1920, "height": 1080})
            ctx.add_init_script(CURSOR_JS)
            page = ctx.new_page()
            t0 = time.monotonic()
            page.goto(URL)
            page.mouse.move(800, 450)
            state = {}
            SCENES[n](page, lambda: state.setdefault("start", time.monotonic() - t0))
            page.wait_for_timeout(800)
            marks[n] = {"start": state.get("start", 0), "end": time.monotonic() - t0}
            vid = page.video.path()
            ctx.close()
            shutil.move(vid, OUT / f"scene{n}.webm")
            shutil.rmtree(tmp, ignore_errors=True)
            print(n, marks[n])
        b.close()
    old = json.loads((OUT / "marks.json").read_text()) if (OUT / "marks.json").exists() else {}
    old.update({str(k): v for k, v in marks.items()})
    (OUT / "marks.json").write_text(json.dumps(old, indent=1))
