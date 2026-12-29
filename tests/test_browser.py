import shutil
import threading

import pytest
from werkzeug.serving import make_server

from app import config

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


def tap(page, text):
    page.get_by_text(text, exact=True).first.tap()


def sign_up(page, name):
    page.goto("/")
    look(page, "sign up")
    page.locator("[name=name]").fill(name)
    page.locator("[name=password]").fill("alex-password")
    tap(page, "Sign up")
    see(page, "Send this")


def add(page, text, points, often=None, month=None):
    page.locator(".entry").fill(text)
    if often:
        tap(page, "How often")
        page.get_by_label("How many times").select_option(str(often[0]))
        page.get_by_label("Week, month or year").select_option(often[1])
    if month:
        tap(page, "By a month")
        page.get_by_label("Month", exact=True).select_option(label=month)
    page.locator(".points.large button").nth(points - 1).tap()
    look(page, "answer form")
    tap(page, "Add it")
    page.locator(".answers b", has_text=text).wait_for()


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
    return page.locator(".points.even .on").count()


LONG = "Finally finish the attic, including the box marked miscellaneous that nobody will open"


def test_two_people_from_sign_up_to_the_plan(phones):
    one, two = phones
    sign_up(one, "Alexandria-Wilhelmina Longname")
    look(one, "invite")
    code = one.locator(".code").inner_text()

    two.goto("/")
    look(two, "sign in")
    tap(two, "Got an invite code? Join here")
    see(two, "Got an invite code?")
    look(two, "invite code")
    two.locator("[name=code]").fill(code.lower())
    tap(two, "Next")
    see(two, "wants to plan")
    look(two, "join")
    two.locator("[name=name]").fill("Sam")
    two.locator("[name=password]").fill("sams-password")
    tap(two, "I'm in")
    see(two, "20")
    look(two, "start")
    tap(two, "Start")

    one.goto("/")
    tap(one, "Start")
    see(one, "your health")
    look(one, "empty question")
    add(one, "Run a 10k", 4, month="June")
    look(one, "answers")
    tap(one, "Add another")
    add(one, LONG, 2, often=(2, "week"))
    tap(one, "Next")
    skip(one, "Hobbies", "Learning", "Culture")
    add(one, "Japan, for the food", 5)
    tap(one, "Next")
    see(one, "sort out")
    add(one, "Get a dog", 5)
    tap(one, "Next")
    see(one, "more often")
    add(one, "Weekend away", 3, often=(6, "year"))
    tap(one, "Next")
    skip(one, "Personal")
    see(one, "make your year easier")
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
    skip(two, "Home and money", "Us", "Personal", "Each other")
    see(two, "20")
    look(two, "start, swap")

    tap(two, "Carry on")
    see(two, "your health")
    for row, points in enumerate((4, 5)):
        two.locator(".bg-them .row").nth(row).locator(".points button").nth(points - 1).tap()
    two.locator(".comment").nth(1).fill("I've seen that box.")
    two.locator(".bg-them .pips b", has_text="7").wait_for()
    look(two, "swap")
    tap(two, "Next")
    two.locator(".now", has_text="Say what you're in for").wait_for()
    look(two, "start, I'm in")
    tap(two, "Carry on")

    see(two, "Japan, for the food")
    look(two, "imin, untouched")
    assert two.get_by_role("button", name="I'm in", exact=True).is_disabled()
    two.locator("summary").tap()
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
    two.locator(".points.even button").nth(3).tap()
    tap(two, "I'm in, +4")
    two.locator(".total", has_text="7").wait_for()
    look(two, "result")
    tap(two, "Done")

    tap(two, "Carry on")
    see(two, "Which of")
    look(two, "promises")
    two.locator(".option b", has_text="Run a 10k").tap()
    two.locator(".promise textarea").fill("hold the towel and shout")
    look(two, "promises, one picked")
    tap(two, "Make 1 promise")
    see(two, "You're done.")
    look(two, "waiting for promises")

    # The first phone was left on the waiting screen, and moves on by itself.
    one.locator(".now", has_text="Swap answers").wait_for(timeout=15000)
    tap(one, "Carry on")
    one.locator(".bg-them .points button").nth(4).tap()
    one.locator(".bg-them .pips b", has_text="10").wait_for()
    look(one, "swap, seen by one")
    tap(one, "Next")
    one.locator(".now", has_text="Make some promises").wait_for()
    tap(one, "Carry on")
    tap(one, "Make no promises")
    one.locator(".now", has_text="Settle it").wait_for()
    tap(one, "Carry on")
    see(one, "Last few things")
    look(one, "settle")
    tap(one, "Ask again in June")
    tap(one, "That's the plan")
    see(one, "The plan")
    look(one, "plan")
    two.goto("/")
    see(two, "The plan")
    look(two, "plan, seen by two")
    assert two.locator(".band.bg-both h3").all_inner_texts() == ["Go to Japan", "Weekend away"]
    tap(two, "Go to Japan")
    see(two, "Change this goal")
    look(two, "goal")
    two.go_back()
    see(two, "The plan")
    tap(two, "Add a goal")
    see(two, "What else")
    look(two, "add")
    two.goto("/plan/print")
    look(two, "print")


def test_a_failed_save_says_so_and_keeps_what_was_typed(phones):
    page = phones[0]
    sign_up(page, "Alex")
    page.goto("/answer/health")
    page.context.set_offline(True)
    page.locator(".entry").fill("Run a 10k")
    page.locator(".points.large button").nth(2).tap()
    tap(page, "Add it")
    page.get_by_role("alert").filter(has_text="didn't save").wait_for()
    assert page.locator(".entry").input_value() == "Run a 10k"
    page.context.set_offline(False)
    tap(page, "Add it")
    page.locator(".answers b", has_text="Run a 10k").wait_for()


def test_old_addresses_land_somewhere_useful(phones):
    page = phones[0]
    sign_up(page, "Alex")
    for path in ("/answer/nope", "/swap/health", "/imin/99", "/goal/99", "/plan", "/settle"):
        page.goto(path)
        see(page, "20")
