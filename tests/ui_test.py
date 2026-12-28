"""Checks the app in a real browser. Needs: pip install playwright && playwright install chromium
Run: python tests/ui_test.py            (add --screenshots to refresh docs/images)
All titles here are made up. Never test with, or commit, a real shelf."""
import json, pathlib, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = (ROOT / "docs" / "app.html").as_uri()
fails = []

def check(name, ok, detail=""):
    print(("ok    " if ok else "FAIL  ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        fails.append(name)

def shelf(page):
    return json.loads(page.evaluate("localStorage.getItem('story-and-art')") or "{}")

def title(page, name):
    return next((t for t in shelf(page).get("titles", []) if t["title"] == name), None)

def run(browser, width):
    print(f"\n-- {width}px")
    ctx = browser.new_context(viewport={"width": width, "height": 860}, accept_downloads=True)
    page = ctx.new_page()
    problems, requests = [], []
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
    page.on("request", lambda r: requests.append(r.url) if not r.url.startswith(("file:", "blob:", "data:")) else None)
    fits = lambda: page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    dfits = lambda d: page.evaluate(f"(d=>d.scrollWidth<=d.clientWidth+1)(document.querySelector('{d}'))")
    page.goto(APP)

    check("welcome shows on first visit", page.is_visible("#dNew"))
    page.fill("#nName", "Test shelf")
    page.fill("#nFav", "Harbor of Paper Boats\n\nharbor of paper boats\n<img src=x onerror=alert(1)>")
    page.click("#nGo")
    check("favorites added once each", len(shelf(page)["titles"]) == 2, shelf(page).get("titles"))
    check("markup in a title is shown as text", page.locator("#chart img").count() == 0 and page.locator("#chart button", has_text="<img").count() == 1)
    page.reload()
    check("shelf survives a reload", page.inner_text("#name") == "Test shelf" and not page.is_visible("#dNew"))

    page.click("#chart button:has-text('Harbor')")
    page.click("#s-story5"); page.click("#s-art3")
    page.fill("#review", "PRIVATE-REVIEW"); page.fill("#group", "Sea stories"); page.fill("#service", "Streamly")
    page.click("#save")
    t = title(page, "Harbor of Paper Boats")
    check("rating, review and new group saved", t["ratingStory"] == 5 and t["ratingArt"] == 3 and any(g["id"] == t["group"] and g["name"] == "Sea stories" for g in shelf(page)["groups"]), t)
    page.click("#add"); page.click("#save")
    check("a title is required", "Enter a title" in page.inner_text("#ferr"))
    page.fill("#title", "HARBOR of paper boats"); page.click("#save")
    check("duplicates are refused", "already" in page.inner_text("#ferr"))
    page.click("#cancel")

    page.fill("#svc", "stream")
    check("type-to-filter by service", page.locator("#chart button").count() == 1)
    page.click("#all")
    check("show everything clears filters", page.locator("#chart button").count() == 2 and page.input_value("#svc") == "")
    page.click("#vList"); page.click('#heads [data-s="story"]')
    check("sorting puts the best story first", page.inner_text("#list tbody tr:first-child button") == "Harbor of Paper Boats")
    page.click("#vChart")

    page.click("#oAi")
    check("reviews are left out unless ticked", "PRIVATE-REVIEW" not in page.input_value("#prompt"))
    page.check("#aRev")
    check("reviews go in when ticked", "PRIVATE-REVIEW" in page.input_value("#prompt"))
    page.click("#aCopy")
    try:
        page.wait_for_function("document.querySelector('#aDone').textContent.includes('Copied')", timeout=3000)
    except Exception:
        pass
    check("copy confirms it worked", "Copied" in page.inner_text("#aDone"), page.inner_text("#aDone"))
    check("AI window fits", dfits("#dAi"))
    page.fill("#aIn", "Sorry, I can't."); page.click("#aCheck")
    check("a bad answer is explained", "right format" in page.inner_text("#aErr"))
    answer = {"changes": [
        {"title": "Harbor of Paper Boats", "weight": "heavy", "storyStars": 1, "ratingStory": 1, "review": "hacked", "status": "next", "circles": ["Tugs at the heart", "Not a circle"]},
        {"title": "The Quiet Kiln", "format": "manga", "mangaLink": "only", "group": "Slow days", "weight": "light", "summary": "<b>x</b> pots", "ratingArt": 5, "review": "fake", "reason": "Like Harbor"},
        {"title": "Unwanted Title", "format": "series"}]}
    page.fill("#aIn", "Here you go!\n```json\n" + json.dumps(answer) + "\n```\nEnjoy"); page.click("#aCheck")
    check("each change is listed", page.locator("#aList input").count() == 3)
    check("AI text can't add markup", page.locator("#aList small b").count() == 0)
    before = shelf(page)
    check("nothing changes before approval", len(before["titles"]) == 2)
    page.uncheck("#aList input >> nth=2"); page.click("#aApply")
    h, k = title(page, "Harbor of Paper Boats"), title(page, "The Quiet Kiln")
    check("AI can't touch stars, reviews or status", h["ratingStory"] == 5 and h["review"] == "PRIVATE-REVIEW" and h["status"] == "done", h)
    check("AI details applied", h["weight"] == 3 and h["traits"] == ["moving"], h)
    check("new title added without stars or review", k and k["ratingArt"] == 0 and k["review"] == "" and k["status"] == "next", k)
    check("unticked title left out", title(page, "Unwanted Title") is None)
    page.click("#undo")
    check("undo restores the shelf", shelf(page)["titles"] == before["titles"] and shelf(page)["groups"] == before["groups"])

    page.click("#oBk")
    with page.expect_download() as d:
        page.click("#bSave")
    f = pathlib.Path(tempfile.mkdtemp()) / "backup.json"; d.value.save_as(f)
    saved = json.loads(f.read_text(encoding="utf-8"))
    check("backup holds everything", len(saved["titles"]) == 2 and saved["app"] == "story-and-art")

    page.click("#oSet")
    check("customize window fits", dfits("#dSet"))
    page.fill('#sC input >> nth=0', "Snorted tea"); page.click('[data-ed="d+"]'); page.click("#sSave")
    check("an unfinished diagram is explained", "three different circles" in page.inner_text("#sErr"))
    page.click('#sD [data-ed="d-"] >> nth=3'); page.click("#sSave")
    check("circle renamed", shelf(page)["circles"][0]["name"] == "Snorted tea" and shelf(page)["circles"][0]["id"] == "funny")
    page.click("#vVenn"); check("Venn shows the new name", "Snorted tea" in page.text_content("#venn"))

    page.click("#oSet"); page.click("#sWipe"); page.click("#sWipe")
    check("erase needs two presses, then starts over", page.is_visible("#dNew") and not shelf(page).get("titles"))
    bad = f.with_name("bad.json"); bad.write_text('{"app":"other"}')
    page.set_input_files("#file", str(bad)); page.wait_for_timeout(150)
    check("a wrong file is refused", "isn't a Story & Art backup" in page.inner_text("#nErr"))
    page.set_input_files("#file", str(f)); page.wait_for_timeout(200)
    check("backup restored", len(shelf(page)["titles"]) == 2 and title(page, "Harbor of Paper Boats")["review"] == "PRIVATE-REVIEW")

    page.evaluate("localStorage.clear()"); page.reload(); page.click("#nSample")
    for v in ("vChart", "vList", "vVenn"):
        page.click("#" + v); page.wait_for_timeout(150)
        check(f"{v[1:]} fits the screen", fits())
        if "--screenshots" in sys.argv and (v, width) in (("vChart", 1100), ("vVenn", 390)):
            page.evaluate("document.querySelector('#venn').hidden||innerWidth>500?scrollTo(0,0):document.querySelector('#venn').scrollIntoView()")
            page.screenshot(path=str(ROOT / "docs/images" / f"{v[1:].lower()}{'-phone' if width == 390 else ''}.png"))
    page.evaluate("document.querySelector('#own').click()")
    check("leaving the sample starts empty", page.is_visible("#dNew") and not shelf(page).get("titles"))
    check("no page errors", not problems, problems)
    check("no outside requests", not requests, requests)
    ctx.close()

def blocked(browser):
    print("\n-- damaged data and blocked storage")
    ctx = browser.new_context(); page = ctx.new_page(); page.goto(APP)
    page.evaluate("localStorage.setItem('story-and-art','{broken')"); page.reload()
    check("damaged data is kept aside", page.evaluate("localStorage.getItem('story-and-art-damaged')") == "{broken" and "couldn't be read" in page.inner_text("#nErr"))
    ctx.close()
    ctx = browser.new_context(); page = ctx.new_page()
    page.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})")
    page.goto(APP); check("blocked storage is explained", "blocking storage" in page.inner_text("#nErr"))
    page.fill("#nFav", "Harbor of Paper Boats"); page.click("#nGo")
    check("still usable without storage", page.locator("#chart button").count() == 1)
    ctx.close()

def site(browser):
    print("\n-- website page")
    for w in (1100, 390):
        page = browser.new_page(viewport={"width": w, "height": 860}); page.goto((ROOT / "docs/index.html").as_uri())
        check(f"home page fits at {w}px", page.evaluate("document.documentElement.scrollWidth<=innerWidth"))
        check("pictures load", page.evaluate("[...document.images].every(i=>i.naturalWidth>0)"))
        page.close()

with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1100, 760, 390):
        run(b, w)
    blocked(b); site(b); b.close()
print("\n" + (f"{len(fails)} failed: {fails}" if fails else "All checks passed."))
sys.exit(bool(fails))
