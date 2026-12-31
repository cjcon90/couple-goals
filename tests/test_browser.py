import shutil
import threading
import time
import unicodedata

import pytest
from werkzeug.serving import make_server

from app import config
from tests.test_routes import answer, finish, send, state

CHROMIUM = shutil.which("chromium")
pytestmark = [
    pytest.mark.browser,
    pytest.mark.skipif(CHROMIUM is None, reason="needs Chromium"),
]


@pytest.fixture
def site(app, monkeypatch):
    server = make_server("127.0.0.1", 0, app, threaded=True)
    monkeypatch.setattr(config, "SITE_URL", f"http://127.0.0.1:{server.port}")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield config.SITE_URL
    server.shutdown()


@pytest.fixture
def phones(site):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM, args=["--no-sandbox"])
        pages = []
        for width, height in ((390, 844), (360, 640)):
            context = browser.new_context(
                viewport={"width": width, "height": height},
                has_touch=True,
                is_mobile=True,
                device_scale_factor=2,
                base_url=site,
            )
            page = context.new_page()
            page.set_default_timeout(5000)
            page.clock.install()
            page.on("pageerror", lambda e: pytest.fail(f"JavaScript error: {e}"))
            pages.append(page)
        yield pages
        browser.close()


def look(page, name):
    wide = page.evaluate("document.documentElement.scrollWidth") - page.viewport_size["width"]
    assert wide <= 0, f"{name} is {wide}px too wide"


def see(page, heading):
    """Wait for a screen to arrive, by its heading."""
    page.locator("h1, h2").first.filter(has_text=heading).wait_for()


last_tap = 0


def tap(page, target):
    """At a person's pace, because the app ignores the second half of a double tap."""
    global last_tap
    page.wait_for_timeout(max(1, 450 - (time.monotonic() - last_tap) * 1000))
    button = page.get_by_text(target, exact=True).first if isinstance(target, str) else target
    button.tap()
    last_tap = time.monotonic()


def double_tap(page, text):
    global last_tap
    button = page.get_by_text(text, exact=True).first
    button.tap(trial=True)  # waits until the page has stopped moving
    box = button.bounding_box()
    page.mouse.dblclick(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    last_tap = time.monotonic()


def sign_up(page, name):
    page.goto("/")
    look(page, "welcome")
    tap(page, "Get started")
    see(page, "Get started")
    look(page, "sign up")
    page.locator("[name=name]").fill(name)
    page.locator("[name=email]").fill("alex@example.com")
    page.locator("[name=password]").fill("alex-password")
    double_tap(page, "Sign up")
    see(page, "Send this")


def sign_in(page, name, password):
    page.goto("/login")
    page.locator("[name=email]").fill(f"{name}@example.com")
    page.locator("[name=password]").fill(password)
    page.get_by_role("button", name="Sign in").tap()


def slide(page, picture, start, end):
    """Drag a finger up or down the picture, from one number of points to another."""
    page.locator(picture).tap(trial=True)  # waits until the page has stopped moving
    box = page.locator(picture).bounding_box()
    x, bottom = box["x"] + box["width"] * 0.7, box["y"] + box["height"] - 6
    touch = page.context.new_cdp_session(page)
    for i in range(11):
        points = start + (end - start) * i / 10
        at = [{"x": x, "y": bottom - box["height"] * points / 5}]
        kind = "touchMove" if i else "touchStart"
        touch.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": at})
    touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def want(page, points, picture=".want"):
    slide(page, picture, 0, points)
    page.locator(f"{picture}[data-points='{points}']").wait_for()


def want_for_them(page, goal, points, total):
    see(page, goal)
    want(page, points, ".halves")
    page.locator(".sum", has_text=f"{total}/10").wait_for()


def add(page, text, points, often=None, month=None):
    page.locator(".entry").fill(text)
    if often:
        tap(page, "How often")
        page.get_by_label("How many times").select_option(str(often[0]))
        page.get_by_label("Week, month or year").select_option(often[1])
    if month:
        tap(page, "By a month")
        page.get_by_label("Month", exact=True).select_option(label=month)
    want(page, points)
    look(page, "answer form")
    tap(page, "Add it")
    page.locator(".answers h3", has_text=text).wait_for()


def hold(page, text):
    box = page.get_by_role("button", name=text).bounding_box()
    at = [{"x": box["x"] + 80, "y": box["y"] + box["height"] / 2}]
    touch = page.context.new_cdp_session(page)
    touch.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": at})
    page.locator(".promise.bg-both").first.wait_for()
    touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def skip(page, *titles):
    for title in titles:
        page.locator(".top", has_text=title).wait_for()
        tap(page, "Nothing for this one")
        page.locator(".top", has_text=title).wait_for(state="detached")


def drag(page, distance, let_go=True):
    """Drag the circle with a finger. The distance is in pixels."""
    box = page.locator(".circle.mine").bounding_box()
    x, y = max(box["x"], 0) + 60, box["y"] + box["height"] / 2
    touch = page.context.new_cdp_session(page)

    def send(kind, at=None):
        points = [] if at is None else [{"x": at, "y": y}]
        touch.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})

    send("touchStart", x)
    for i in range(1, 11):
        send("touchMove", x + distance * i / 10)
    if let_go:
        send("touchEnd")


def given(page):
    return page.locator(".points .on").count()


LONG = "Finally finish the attic, including the box marked miscellaneous that nobody will open"


def test_two_people_from_sign_up_to_the_plan(phones):
    one, two = phones
    sign_up(one, "Alexandria-Wilhelmina Longname")
    look(one, "invite")
    code = one.locator(".code").inner_text()

    two.goto("/")
    look(two, "welcome, seen by two")
    tap(two, "I have an invite code")
    see(two, "Got an invite code?")
    look(two, "invite code")
    two.locator("[name=code]").fill(code.lower())
    tap(two, "Next")
    see(two, "wants to plan")
    look(two, "join")
    two.locator("[name=name]").fill("Sam")
    two.locator("[name=email]").fill("sam@example.com")
    two.locator("[name=password]").fill("sams-password")
    double_tap(two, "I'm in")
    see(two, "20")
    look(two, "start")
    tap(two, "Start")

    one.goto("/")
    tap(one, "Start")
    see(one, "your health")
    look(one, "empty question")
    add(one, "Run a 10k", 4, month="June")
    look(one, "answers")
    tap(one, "All questions")
    tap(one, "Hobbies")
    one.locator(".track .here:nth-child(2)").wait_for()
    health = one.locator(".track i").first.get_attribute("style")
    assert health == "--level: 100%;", "a goal counts without pressing Next"
    tap(one, "All questions")
    tap(one, "Health")
    tap(one, "Add another")
    add(one, LONG, 2, often=(2, "week"))
    tap(one, "Next")
    skip(one, "Hobbies", "Learning", "Culture")
    assert one.locator(".track i").count() == 9
    add(one, "Japan, for the food", 5)
    tap(one, "Next")
    see(one, "at home")
    add(one, "Get a dog", 5)
    tap(one, "Next")
    see(one, "see more of")
    add(one, "Weekend away", 3, often=(6, "year"))
    tap(one, "Next")
    skip(one, "Personal")
    see(one, "What could Sam do")
    one.locator(".entry").fill("Cook on Tuesdays. I'm wrecked on Tuesdays.")
    tap(one, "Add it")
    tap(one, "Finish")
    see(one, "You're done. Sam isn't.")
    look(one, "waiting")

    add(two, "Swim", 5, often=(1, "week"))
    tap(two, "Next")
    skip(two, "Hobbies", "Learning", "Culture")
    add(two, "Go to Japan", 4, month="October")
    tap(two, "Next")
    skip(two, "Home", "Social", "Personal", "Each other")
    see(two, "20")
    look(two, "start, swap")

    tap(two, "Carry on")
    want_for_them(two, "Run a 10k", 4, total=8)
    levels = [x.get_attribute("style") for x in two.locator(".track i").all()]
    assert levels == ["--level: 50%;"], "two goals for one question share a picture"
    look(two, "swap")
    tap(two, "Next")
    want_for_them(two, "Finally finish the attic", 5, total=7)
    two.locator(".comment").fill("I've seen that box.")
    look(two, "swap, long name")
    tap(two, "Next")
    see(two, "What Alexandria-Wilhelmina Longname gave yours")
    look(two, "what one gave two")
    tap(two, "Next")
    two.locator(".now", has_text="Say what you're in for").wait_for()
    look(two, "start, I'm in")
    tap(two, "Carry on")

    see(two, "Japan, for the food")
    look(two, "imin, untouched")
    assert two.get_by_role("button", name="I'm in", exact=True).is_disabled()
    tap(two, two.locator("summary"))
    tap(two, "Go to Japan")
    two.locator(".total", has_text="9").wait_for()
    look(two, "result, same as mine")
    tap(two, "Next idea")
    see(two, "Get a dog")
    tap(two, "Maybe")

    see(two, "Weekend away")
    width = two.viewport_size["width"]
    for level in (1, 2, 3, 4, 5):
        two.reload()
        see(two, "Weekend away")
        drag(two, width * (10.6 + 6.1 * (level - 1)) / 100)
        two.locator(".count", has_text=f"+{level}").wait_for()
        assert given(two) == level
        look(two, f"imin, {level}")
    drag(two, -width / 2)
    two.locator(".circle.mine", has_text="You?").wait_for()
    assert given(two) == 0
    drag(two, width * 0.25, let_go=False)
    look(two, "imin, mid-drag")
    two.reload()
    tap(two, two.locator(".points button").nth(3))
    tap(two, "I'm in, +4")
    two.locator(".total", has_text="7").wait_for()
    look(two, "result")
    tap(two, "Done")

    tap(two, "Carry on")
    see(two, "Which of")
    two.locator(".quote", has_text="What could I do").wait_for()
    look(two, "promises")
    tap(two, two.locator(".option b", has_text="Run a 10k"))
    two.locator(".promise textarea").fill("hold the towel and shout")
    look(two, "promises, one picked")
    two.get_by_role("button", name="Hold to make 1 promise").tap()
    two.wait_for_timeout(1000)
    assert two.locator(".promise.bg-both").count() == 0, "a quick tap isn't a promise"
    hold(two, "Hold to make 1 promise")
    see(two, "You're done.")
    look(two, "waiting for promises")

    # The first phone was left on the waiting screen, and moves on by itself.
    one.clock.run_for(10_000)  # it looks for news every 10 seconds
    one.locator(".now", has_text="Swap answers").wait_for()
    tap(one, "Carry on")
    want_for_them(one, "Swim", 5, total=10)
    tap(one, "Next")
    one.locator(".said", has_text="I've seen that box.").wait_for()
    look(one, "what two gave one")
    tap(one, "Next")
    one.locator(".now", has_text="Make some promises").wait_for()
    tap(one, "Carry on")
    tap(one, "Make no promises")
    one.locator(".now", has_text="Settle it").wait_for()
    tap(one, "Carry on")
    see(one, "I'll hold the towel and shout")
    look(one, "settle, a promise")
    tap(one, "No thanks")
    tap(one, "Back")
    double_tap(one, "Yes please")
    see(one, "Get a dog")
    look(one, "settle, a maybe")
    double_tap(one, "Ask again in June")
    see(one, "That's everything")
    tap(one, "See the plan so far")
    see(one, "Go over it together")
    look(one, "going over it")
    tap(one, "That's the plan")
    see(one, "That's 20")
    one.locator(".counted > div", has_text="Hobbies").wait_for()
    look(one, "the end")
    tap(one, "See the plan")
    see(one, "The plan")
    look(one, "plan")

    # The second phone was left on the waiting screen, and gets the ending too.
    two.clock.run_for(10_000)
    see(two, "That's 20")
    two.goto("/")
    see(two, "The plan")
    look(two, "plan, seen by two")
    two.locator(".promise", has_text="I'll hold the towel and shout").wait_for()
    tap(two, two.get_by_role("radio", name="Together"))
    two.locator(".goal-line", has_text="Swim").wait_for(state="detached")
    assert two.locator(".goal-line h3").all_inner_texts() == ["Go to Japan", "Weekend away"]
    tap(two, "Go to Japan")
    see(two, "Change this goal")
    look(two, "goal")
    two.go_back()
    see(two, "The plan")
    tap(two, "Add a goal")
    see(two, "What's it about?")
    look(two, "add, pick a picture")
    tap(two, "Hobbies")
    see(two, "What else")
    look(two, "add")
    two.goto("/plan/print")
    two.locator(".goal-line", has_text="Go to Japan").wait_for()
    look(two, "print")


def test_the_picture_shows_the_points_that_were_saved(alex, sam, phones):
    page = phones[0]
    answer(sam, "Swim", points=5)
    finish(sam)
    finish(alex)
    sign_in(page, "alex", "alex-password")
    tap(page, "Carry on")
    want_for_them(page, "Swim", 3, total=8)

    slow = []
    page.route("**/api/rate/*", slow.append, times=1)
    want(page, 5, ".halves")
    want(page, 3, ".halves")
    slow[0].continue_()
    with page.expect_response("**/api/comment/*"):  # sent after the points
        page.locator(".comment").fill("Go on")
        page.locator(".comment").blur()
    page.reload()
    page.locator(".halves[data-points='3']").wait_for()

    slide(page, ".halves", 3, 0)
    page.locator(".sum", has_text="6/10").wait_for()

    def tap_at_four():
        box = page.locator(".halves").bounding_box()
        page.touchscreen.tap(box["x"] + box["width"] * 0.7, box["y"] + box["height"] * 0.3)

    page.context.set_offline(True)
    tap_at_four()
    page.get_by_role("alert").filter(has_text="didn't save").wait_for()
    page.locator(".halves[data-points='1']").wait_for()
    page.context.set_offline(False)
    tap_at_four()
    page.locator(".sum", has_text="9/10").wait_for()
    page.locator(".halves[data-points='4']").wait_for()


def test_the_same_goal_twice_becomes_one(alex, sam, phones):
    one, two = phones
    answer(alex, "Run a 10k", by_month=6)
    answer(sam, "Run a race")
    for client in (sam, alex):
        finish(client)
    for client in (sam, alex):
        [goal] = state(client)["theirs"]
        send(client, f"/rate/{goal['id']}", points=4)
        send(client, "/promises", promises={goal["id"]: "come along"})
    sign_in(two, "sam", "sams-password")
    two.locator(".now", has_text="Settle it").wait_for()

    sign_in(one, "alex", "alex-password")
    tap(one, "Carry on")
    tap(one, "Yes please")
    tap(one, "No thanks")
    tap(one, "See the plan so far")
    see(one, "Go over it together")
    tap(one, one.locator(".goal-line", has_text="Run a race"))
    see(one, "Change this goal")
    look(one, "goal, going over it")
    tap(one, "Same as another one")
    see(one, "Which one is the same")
    look(one, "which one is the same")
    tap(one, "Run a 10k")
    see(one, "Make them one goal")
    look(one, "make them one goal")
    tap(one, "Run a 10k")
    assert one.get_by_label("Month", exact=True).input_value() == "6"
    one.locator(".entry").fill("Run a 10k together")
    tap(one, "Make it one goal")
    see(one, "Go over it together")
    assert one.locator(".goal-line h3").all_inner_texts() == ["Run a 10k together"]

    # The second phone was left where it was, and keeps up by itself.
    two.clock.run_for(10_000)
    see(two, "Go over it together")
    two.locator(".goal-line", has_text="Run a 10k together").wait_for()
    tap(one, "That's the plan")
    see(one, "That's 20")
    two.clock.run_for(10_000)
    see(two, "That's 20")


def test_a_photo_and_signing_out(phones, tmp_path):
    page = phones[0]
    sign_up(page, "Alex")
    page.goto("/settings")
    look(page, "settings")
    assert page.locator(".face").inner_text() == "A"
    photo = tmp_path / "photo.png"
    page.screenshot(path=photo)
    page.locator("[type=file]").set_input_files(photo)
    size = "i => i.decode().then(() => [i.naturalWidth, i.naturalHeight])"
    assert page.locator(".face img").evaluate(size) == [240, 240]
    page.locator("[type=file]").set_input_files(__file__)
    page.get_by_role("alert").filter(has_text="didn't open as a photo").wait_for()
    assert page.locator("[type=file]").input_value() == "", "the same file can be picked again"
    photo.write_bytes(bytes(50 * 1024 * 1024 + 1))
    page.locator("[type=file]").set_input_files(photo)
    page.get_by_role("alert").filter(has_text="too big").wait_for()
    tap(page, "Remove it")
    page.locator(".face img").wait_for(state="detached")
    page.get_by_label("New password").fill("new-password")
    page.get_by_label("Current password").fill("alex-password")
    double_tap(page, "Save")
    page.get_by_role("status").filter(has_text="Saved.").wait_for()
    page.wait_for_timeout(1000)  # a second save would have failed by now
    assert page.get_by_role("alert").count() == 0
    tap(page, "Sign out")
    see(page, "Couple Goals")


def test_a_failed_save_says_so_and_keeps_what_was_typed(phones):
    page = phones[0]
    sign_up(page, "Alex")
    page.goto("/answer/health")
    page.context.set_offline(True)
    page.locator(".entry").fill("Run a 10k")
    want(page, 3)
    tap(page, "Add it")
    page.get_by_role("alert").filter(has_text="didn't save").wait_for()
    assert page.locator(".entry").input_value() == "Run a 10k"
    page.context.set_offline(False)
    tap(page, "Add it")
    page.locator(".answers h3", has_text="Run a 10k").wait_for()


def test_old_addresses_land_somewhere_useful(phones):
    page = phones[0]
    sign_up(page, "Alex")
    for path in (
        "/answer/nope",
        "/swap/health",
        "/swap/yours",
        "/year",
        "/imin/99",
        "/goal/99",
        "/add/health",
        "/plan",
        "/settle",
    ):
        page.goto(path)
        see(page, "20")


def test_the_font_has_every_letter_people_need(alex, phones):
    tones = ("", "\u0300", "\u0301", "\u0309", "\u0303", "\u0323")
    letters = "".join(vowel + tone for vowel in "aăâeêioôơuưy" for tone in tones)
    letters = unicodedata.normalize("NFC", letters) + "đ"
    letters += "ąćęłńóśźżáčďéěíňřšťúůýžľĺŕäçğıöşüîșțēģīķļņūėįųőűæøåðþñàèëïœċġħ"
    answer(alex, letters)
    answer(alex, letters.upper())
    page = phones[0]
    sign_in(page, "alex", "alex-password")
    see(page, "20")
    page.goto("/answer/health")
    page.locator(".answers").wait_for()
    page.evaluate("document.fonts.ready")
    chrome = page.context.new_cdp_session(page)
    chrome.send("DOM.enable")
    chrome.send("CSS.enable")
    root = chrome.send("DOM.getDocument")["root"]["nodeId"]
    written = chrome.send("DOM.querySelectorAll", {"nodeId": root, "selector": ".answers h3"})
    assert len(written["nodeIds"]) == 2
    for node in written["nodeIds"]:
        used = chrome.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]
        assert [x["familyName"] for x in used] == ["Gabarito"]
