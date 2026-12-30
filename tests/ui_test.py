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

def library(page):
    return json.loads(page.evaluate("localStorage.getItem('story-and-art')") or '{"shelves":[]}')

def shelf(page):
    lib = library(page)
    return next((s for s in lib["shelves"] if s["id"] == lib["current"]), {})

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
    page.select_option("#nType", "written")
    page.click("#nGo")
    check("favorites take the chosen type", all(t["type"] == "written" for t in shelf(page)["titles"]))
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
    page.select_option("#type", "film"); page.fill("#format", "TV series")
    check("versions are compared", "Harbor" not in page.inner_text("#cmp") and "★★★★★" in page.inner_text("#cmp"), page.inner_text("#cmp"))
    page.click("#save")
    both = [t for t in shelf(page)["titles"] if t["title"].lower() == "harbor of paper boats"]
    check("same title allowed in another type", sorted(t["type"] for t in both) == ["film", "written"], both)
    page.click("#chart button:has-text('HARBOR')"); page.click("#another")
    check("another version starts as the missing type", page.input_value("#type") == "game" and page.input_value("#title").lower() == "harbor of paper boats" and page.input_value("#review") == "")
    page.fill("#title", "Harbor Quest"); page.fill("#world", "Paper Boats"); page.click("#save")
    page.click("#chart button:has-text('HARBOR')"); page.fill("#world", "paper boats")
    check("a shared story world links different titles", "Harbor Quest" in page.inner_text("#cmp"))
    page.click("#v-alone"); page.click("#v-game")
    check("'no other versions' clears when one is ticked", not page.is_checked("#v-alone"))
    page.click("#save")
    page.select_option("#ver", "game")
    check("filter by other versions", page.locator("#chart button").count() == 1, page.locator("#chart button").all_inner_texts())
    page.click("#all"); page.uncheck("#k-film")
    check("filter by type", page.locator("#chart button").count() == 3)
    page.click("#all")
    for n in ("HARBOR of paper boats", "Harbor Quest"):
        page.click(f'#chart button[data-id="{title(page, n)["id"]}"]')
        page.click("#del"); page.click("#del")
    check("remove needs two presses", len(shelf(page)["titles"]) == 2)

    # music and sound
    page.click("#chart button:has-text('Harbor')")
    check("no sound stars for a book", page.is_hidden("#soundF"))
    page.fill("#format", "Audiobook"); check("sound stars for an audiobook", page.is_visible("#soundF")); page.click("#cancel")
    page.click("#add"); page.fill("#title", "Kettle Song"); page.select_option("#type", "film"); page.fill("#format", "Musical")
    check("a musical has sound stars and counts minutes", page.is_visible("#soundF") and page.input_value("#unit") == "minute")
    page.click("#s-sound4"); page.click("#save")
    k = title(page, "Kettle Song")
    check("sound stars are saved", k["ratingSound"] == 4 and k["status"] == "done" and k["ratingArt"] == 0, k)
    check("and shown on the chart", "Sound ★4" in page.inner_text("#chart"))
    page.click("#vList"); page.click('#heads [data-s="sound"]')
    check("the list sorts by sound", page.inner_text("#list tbody tr:first-child button") == "Kettle Song" and page.evaluate("heads.children.length===document.querySelector('#list tbody tr').children.length") and fits())
    page.click("#vChart"); page.click("#add"); page.fill("#title", "Kettle Song"); page.select_option("#type", "game")
    check("versions compare sound", "Sound" in page.inner_text("#cmp") and "★4" in page.inner_text("#cmp") and page.evaluate("cmp.scrollWidth<=cmp.clientWidth"), page.inner_text("#cmp"))
    page.click("#cancel"); page.click("#oAi"); check("AI is told about sound stars", '"soundStars":4' in page.input_value("#prompt")); page.click("#dAi [data-close]")
    page.click("#chart button:has-text('Kettle')"); page.select_option("#type", "written"); page.fill("#format", "Novel"); page.click("#save")
    check("sound stars go when there's nothing to hear", title(page, "Kettle Song")["ratingSound"] == 0)
    page.click("#chart button:has-text('Kettle')"); page.click("#del"); page.click("#del")

    # bookmarks
    page.click("#chart button:has-text('Harbor')")
    check("books count pages", page.input_value("#unit") == "page")
    page.fill("#format", "Manga"); check("manga counts chapters", page.input_value("#unit") == "chapter")
    page.select_option("#type", "film"); page.fill("#format", "Film"); check("films count minutes", page.input_value("#unit") == "minute" and page.is_hidden("#part"))
    page.fill("#format", "TV series"); check("shows count episodes", page.input_value("#unit") == "episode" and page.is_visible("#part"))
    page.select_option("#type", "written"); page.fill("#format", "Manga")
    page.select_option("#status", "next"); page.fill("#place", "23")
    check("a bookmark means it's started", page.input_value("#status") == "now")
    page.click("#save")
    check("the chart shows what's next", "next: ch. 24" in page.inner_text("#chart"))
    page.click("#vMarks")
    check("bookmarks list only titles in progress", page.locator("#marks li").count() == 1 and "Next: 24" in page.inner_text("#marks"), page.inner_text("#marks"))
    page.dblclick("#marks [data-plus]")
    h = title(page, "Harbor of Paper Boats")
    check("one tap moves the bookmark on", h["place"] == 25 and "Finished chapter 26" in page.inner_text("#marks"), h)
    check("nothing else changes", h["ratingStory"] == 5 and h["review"] == "PRIVATE-REVIEW")
    page.click("#undo"); check("a tap can be undone", title(page, "Harbor of Paper Boats")["place"] == 24)
    page.fill("#marks [data-f=place]", "10.5"); page.press("#marks [data-f=place]", "Enter")
    check("a number can be typed", title(page, "Harbor of Paper Boats")["place"] == 10.5 and "Next: 11" in page.inner_text("#marks"))
    page.fill("#marks [data-f=place]", "-4"); page.press("#marks [data-f=place]", "Enter")
    check("a bad number clears it", title(page, "Harbor of Paper Boats")["place"] == 0 and "No bookmark yet" in page.inner_text("#marks"))
    check("bookmarks fit", fits())
    page.click("#marks .mt"); page.select_option("#unit", "page"); page.fill("#place", "120"); page.click("#save")
    page.reload(); page.click("#vMarks")
    check("a chosen unit is remembered", "On page 120" in page.inner_text("#marks") and page.locator("#marks [data-plus]").count() == 0, page.inner_text("#marks"))
    page.click("#marks .mt"); page.select_option("#unit", "chapter"); page.fill("#part", "2"); page.fill("#place", "9"); page.click("#save")
    check("volumes are shown", "Read to volume 2, chapter 9" in page.inner_text("#marks"), page.inner_text("#marks"))
    page.fill("#marks [data-f=part]", "3"); page.press("#marks [data-f=part]", "Enter")
    h = title(page, "Harbor of Paper Boats")
    check("a new volume starts over", h["part"] == 3 and h["place"] == 0, h)
    page.fill("#marks [data-f=place]", "7"); page.press("#marks [data-f=place]", "Enter")
    page.click("#vChart"); page.click("#chart button:has-text('Harbor')"); page.select_option("#status", "done"); page.click("#save")
    check("finished titles leave the bookmarks", "ch. 8" not in page.inner_text("#chart"))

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
        {"title": "Harbor of Paper Boats", "type": "written", "weight": "heavy", "storyStars": 1, "ratingStory": 1, "review": "hacked", "status": "next", "circles": ["Tugs at the heart", "Not a circle"]},
        {"title": "The Quiet Kiln", "type": "game", "format": "Puzzle game", "alsoAs": ["written", "nonsense"], "storyWorld": "Kiln", "group": "Slow days", "weight": "light", "summary": "<b>x</b> pots", "ratingArt": 5, "ratingSound": 5, "review": "fake", "reason": "Like Harbor"},
        {"title": "Unwanted Title", "type": "film"}]}
    page.fill("#aIn", "Here you go!\n```json\n" + json.dumps(answer) + "\n```\nEnjoy"); page.click("#aCheck")
    check("each change is listed", page.locator("#aList input").count() == 3)
    check("AI text can't add markup", page.locator("#aList small b").count() == 0)
    before = shelf(page)
    check("nothing changes before approval", len(before["titles"]) == 2)
    page.uncheck("#aList input >> nth=2"); page.click("#aApply")
    h, k = title(page, "Harbor of Paper Boats"), title(page, "The Quiet Kiln")
    check("AI can't touch stars, reviews or status", h["ratingStory"] == 5 and h["review"] == "PRIVATE-REVIEW" and h["status"] == "done", h)
    check("AI details applied", h["weight"] == 3 and h["traits"] == ["moving"], h)
    check("new title added without stars or review", k and k["ratingArt"] == 0 and k["ratingSound"] == 0 and k["review"] == "" and k["status"] == "next", k)
    check("AI type, format and versions kept", k["type"] == "game" and k["format"] == "Puzzle game" and k["versions"] == ["written"] and k["world"] == "Kiln", k)
    check("unticked title left out", title(page, "Unwanted Title") is None)
    page.click("#undo")
    check("undo restores the shelf", shelf(page)["titles"] == before["titles"] and shelf(page)["groups"] == before["groups"])

    page.click("#oBk")
    with page.expect_download() as d:
        page.click("#bSave")
    f = pathlib.Path(tempfile.mkdtemp()) / "backup.json"; d.value.save_as(f)
    saved = json.loads(f.read_text(encoding="utf-8"))
    check("backup holds everything", len(saved["shelves"]) == 1 and len(saved["shelves"][0]["titles"]) == 2 and saved["app"] == "story-and-art" and saved["version"] == 4)

    check("the page says where shelves are saved", page.is_visible("#kept") and "only in this browser" in page.inner_text("#kept") and "erases them" in page.inner_text("#kept"))
    check("the page shows the last backup", "Last backup of this shelf: 20" in page.inner_text("#keptLast"), page.inner_text("#keptLast"))
    page.click("#oData"); check("saved-data window opens and fits", page.is_visible("#dData") and page.evaluate("dData.scrollWidth<=dData.clientWidth && dData.scrollTop===0"))
    page.click("#dBackup"); check("it leads to backups", page.is_visible("#dBk") and not page.is_visible("#dData")); page.click("#dBk [data-close]")
    # sharing
    mine = shelf(page); before = library(page)
    check("there is a review to protect", any(t["review"] for t in mine["titles"]))
    def share():
        with page.expect_download() as d:
            page.click("#hSave")
        out = f.with_name("shared.json"); d.value.save_as(out)
        return out, json.loads(out.read_text(encoding="utf-8"))
    page.click("#oShare")
    check("share window opens at the top and fits", page.evaluate("dShare.scrollWidth<=dShare.clientWidth && dShare.scrollTop===0"))
    out, got = share()
    check("saving is confirmed", "Saved" in page.inner_text("#hSaved"))
    page.click("#hCopy"); page.wait_for_selector("#hDone:not(:empty)")
    check("the note tells friends how to open it", "https://" in page.input_value("#hNote") and "Open a shared file" in page.input_value("#hNote"))
    check("shared file leaves out reviews and dates", not any(t["review"] or t["finished"] for s in got["shelves"] for t in s["titles"]) and mine["titles"][0]["about"] == got["shelves"][0]["titles"][0]["about"])
    check("shared file keeps stars", [t["ratingStory"] for t in got["shelves"][0]["titles"]] == [t["ratingStory"] for t in mine["titles"]])
    check("bookmarks are never shared", any(t["place"] for t in mine["titles"]) and not any(t["place"] or t["part"] for s in got["shelves"] for t in s["titles"]))
    page.check("#hRev"); page.fill("#hFrom", "Robin"); _, got = share()
    check("reviews are included when asked", [t["review"] for t in got["shelves"][0]["titles"]] == [t["review"] for t in mine["titles"]])
    check("the sender's name is added", got["shelves"][0]["name"] == mine["name"] + " (from Robin)")
    page.check("[name=hAs][value=fresh]"); out, got = share()
    check("a fresh list has no stars, reviews or progress", page.is_disabled("#hRev") and all(t["status"] == "next" and not (t["review"] or t["finished"] or t["ratingStory"] or t["ratingArt"] or t["ratingSound"]) for t in got["shelves"][0]["titles"]))
    check("sharing changes nothing here", library(page) == before)
    page.uncheck("#hList input"); page.click("#hSave"); check("sharing no shelves is refused", "at least one" in page.inner_text("#hErr"))
    page.set_input_files("#file", __file__); page.wait_for_timeout(150)
    check("a wrong file is refused in the share window", page.inner_text("#hOErr") != "" and library(page) == before)
    page.set_input_files("#file", str(out)); page.wait_for_timeout(200)
    check("opening a shared file adds it beside mine", library(page)["shelves"][0] == mine and shelf(page)["name"].endswith("(from Robin)") and not page.is_visible("#dShare"))
    page.click("#undo"); check("that can be undone", len(library(page)["shelves"]) == 1)
    friend = page.context.browser.new_context(); fp = friend.new_page(); fp.goto(APP)
    fp.set_input_files("#file", str(out)); fp.wait_for_timeout(200)
    check("a friend can open it on a first visit", len(library(fp)["shelves"]) == 1 and shelf(fp)["name"].endswith("(from Robin)") and not fp.is_visible("#dNew"))
    friend.close()
    page.click("#rename"); page.fill("#renName", "Boat stories"); page.press("#renName", "Enter")
    check("rename is saved", shelf(page)["name"] == "Boat stories" and page.inner_text("#name") == "Boat stories" and page.title() == "Boat stories")
    page.click("#rename"); page.fill("#renName", "  "); page.press("#renName", "Enter")
    check("a blank name is refused", shelf(page)["name"] == "Boat stories"); page.click("#renNo")
    page.click("#newShelf"); page.fill("#nName", "Space operas"); page.fill("#nAbout", "Big stories in space"); page.click("#nGo")
    check("a second shelf starts empty", len(library(page)["shelves"]) == 2 and shelf(page)["name"] == "Space operas" and not shelf(page)["titles"])
    page.click("#oAi"); check("AI is told what the shelf is for", "Big stories in space" in page.input_value("#prompt") and "Harbor" not in page.input_value("#prompt")); page.click("#dAi [data-close]")
    page.click("#oBk"); page.set_input_files("#file", str(f)); page.wait_for_timeout(200)
    check("restoring adds a shelf and keeps the others", len(library(page)["shelves"]) == 3 and shelf(page)["name"] == "Test shelf")
    page.click("#undo"); check("a restore can be undone", len(library(page)["shelves"]) == 2)
    page.click("#oBk")
    with page.expect_download() as d:
        page.click("#bAll")
    everything = f.with_name("all.json"); d.value.save_as(everything)
    check("all shelves can be saved at once", len(json.loads(everything.read_text(encoding="utf-8"))["shelves"]) == 2)
    page.click("#oSet"); page.click("#sWipe"); page.click("#sWipe")
    check("removing one shelf keeps the other", [s["name"] for s in library(page)["shelves"]] == ["Boat stories"])
    page.click("#newShelf"); page.click("#nNo"); check("a new shelf can be cancelled", len(library(page)["shelves"]) == 1)
    page.reload(); check("shelves survive a reload", page.inner_text("#name") == "Boat stories")

    page.click("#oSet")
    check("customize window fits", dfits("#dSet"))
    page.fill('#sC input >> nth=0', "Snorted tea"); page.click('[data-ed="d+"]'); page.click("#sSave")
    check("an unfinished diagram is explained", "three different circles" in page.inner_text("#sErr"))
    page.click('#sD [data-ed="d-"] >> nth=3'); page.click("#sSave")
    check("circle renamed", shelf(page)["circles"][0]["name"] == "Snorted tea" and shelf(page)["circles"][0]["id"] == "funny")
    page.click("#vVenn"); check("Venn shows the new name", "Snorted tea" in page.text_content("#venn section"))
    check("Venn tab links to each diagram", page.locator("#vnav a").count() == 3 and "Snorted tea" in page.inner_text("#vnav"))
    page.click("#vHow")
    check("the matching guide opens at the top and fits", page.evaluate("dHow.scrollWidth<=dHow.clientWidth && dHow.scrollTop===0"))
    page.click("#wEdit"); check("it leads to the diagram settings", page.is_visible("#dSet") and not page.is_visible("#dHow"))
    page.click("#dSet [data-close]")
    page.click("#vnav a >> nth=2"); page.wait_for_timeout(200)
    check("a link goes to its diagram", page.evaluate("(r=>r.top<innerHeight/2&&r.bottom>0)(document.querySelectorAll('#venn section')[2].getBoundingClientRect())"))
    page.click("#venn .up >> nth=2"); page.wait_for_timeout(200)
    check("and back to the list", page.evaluate("(r=>r.top>=-1&&r.top<innerHeight)(vnav.getBoundingClientRect())"))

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
            page.evaluate("document.querySelector('#venn').hidden||innerWidth>500?scrollTo(0,0):document.querySelector('#venn section').scrollIntoView()")
            page.screenshot(path=str(ROOT / "docs/images" / f"{v[1:].lower()}{'-phone' if width == 390 else ''}.png"))
    page.evaluate("document.querySelector('#own').click()")
    check("leaving the sample starts empty", page.is_visible("#dNew") and not shelf(page).get("titles"))
    check("no page errors", not problems, problems)
    check("no outside requests", not requests, requests)
    ctx.close()

def upgrade(browser):
    print("\n-- data from version 1")
    old = {"app": "story-and-art", "version": 1, "name": "Old shelf", "groups": [{"id": "g", "name": "G"}], "circles": [{"id": "funny", "name": "Fun"}], "diagrams": [], "titles": [
        {"id": "a", "title": "Show", "kind": "", "manga": "source", "status": "done", "ratingStory": 4, "review": "Kept", "group": "g", "traits": ["funny"]},
        {"id": "b", "title": "Movie", "kind": "film", "manga": "none"}, {"id": "c", "title": "Book", "kind": "manga", "manga": "also"},
        {"id": "d", "title": "Only", "kind": "", "manga": "only"}, {"id": "e", "title": "Unsure", "kind": "", "manga": ""}]}
    ctx = browser.new_context(); page = ctx.new_page(); page.goto(APP)
    page.evaluate("d=>localStorage.setItem('story-and-art',JSON.stringify(d))", old); page.reload()
    got = {t["title"]: (t["type"], t["format"], t["versions"], t["alone"], t["first"]) for t in shelf(page)["titles"]}
    check("titles converted", got == {"Show": ("film", "Anime series", ["written"], False, "written"), "Movie": ("film", "Anime film", [], True, ""),
        "Book": ("written", "Manga", ["film"], False, "film"), "Only": ("written", "Manga", [], True, "written"), "Unsure": ("film", "Anime series", [], False, "")}, got)
    s = title(page, "Show")
    check("reviews, stars and groups kept", s["review"] == "Kept" and s["ratingStory"] == 4 and s["group"] == "g" and s["traits"] == ["funny"])
    check("the old data is kept too", json.loads(page.evaluate("localStorage.getItem('story-and-art-v1')")) == old)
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
    check("the page warns that nothing is being saved", "aren't being saved" in page.inner_text("#kept"))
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
    upgrade(b); blocked(b); site(b); b.close()
print("\n" + (f"{len(fails)} failed: {fails}" if fails else "All checks passed."))
sys.exit(bool(fails))
