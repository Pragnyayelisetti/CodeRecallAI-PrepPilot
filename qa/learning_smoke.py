"""Optional Playwright test for the prebuilt client. Requires port 8000 and matplotlib for a local camera fixture."""

from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date, timedelta
import os, re, subprocess, time, uuid, base64
from matplotlib.cbook import get_sample_data
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
backend = root / "backend"
python = backend / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not python.exists():
    raise SystemExit("Run start.py once before using this test.")
with TemporaryDirectory() as tmp:
    log_path = Path(tmp) / "local.log"
    env = {
        **os.environ,
        "OTP_MODE": "console",
        "MONGODB_URI": os.getenv("MONGO_TEST_URI", "mongodb://127.0.0.1:27017"),
        "MONGODB_DB": "coderecall_qa_" + uuid.uuid4().hex,
        "DATABASE_URL": "sqlite:///" + (Path(tmp) / "test.db").as_posix(),
        "GOOGLE_CLIENT_ID": "",
        "ONLINECOMPILER_API_KEY": "", "CODERECALL_COMPILER": "", "JUDGE0_URL": "",
        "RUNNER_IMAGE": "",
        "ENABLE_CODE_COACH": "false",
    }
    with log_path.open("w") as output:
        api = subprocess.Popen(
            [
                str(python),
                "-m",
                "uvicorn",
                "app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                "8000",
            ],
            cwd=backend,
            env=env,
            stdout=output,
            stderr=output,
        )
    try:
        for _ in range(60):
            if api.poll() is not None:
                raise RuntimeError(
                    "Could not start test server. Close other instances first."
                )
            if "Uvicorn running on" in log_path.read_text():
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("Test server did not start")
        with sync_playwright() as pw:
            b = pw.chromium.launch(
                executable_path=os.getenv("BROWSER_BINARY"),
                headless=True,
                args=[
                    "--use-fake-ui-for-media-stream",
                    "--use-fake-device-for-media-stream",
                ],
            )
            p = b.new_page(viewport={"width": 1380, "height": 890})
            p.context.grant_permissions(
                ["clipboard-read", "clipboard-write"], origin="http://127.0.0.1:8000"
            )
            p.set_default_timeout(30000)
            errors = []
            p.on(
                "pageerror",
                lambda err: (
                    print("pageError", str(err)[:300], flush=True),
                    errors.append(str(err)),
                ),
            )
            p.on(
                "console",
                lambda msg: (
                    print("console", msg.text[:200], flush=True)
                    if msg.type == "error"
                    else None
                ),
            )

            def shot(s):
                p.wait_for_timeout(550 if os.environ.get("SAVE_TEST_SCREENS") else 90)

                if os.environ.get("SAVE_TEST_SCREENS"):
                    p.screenshot(
                        path=str(
                            Path(os.environ["SAVE_TEST_SCREENS"])
                            / ("practice-" + s + ".png")
                        ),
                        full_page=True,
                    )
                print("Checked", s, flush=True)

            def click(txt):
                p.get_by_text(txt, exact=True).first.click()

            p.goto("http://127.0.0.1:8000/")
            email = "coder" + str(int(time.time())) + "@example.com"
            p.get_by_text("Welcome back").wait_for()
            shot("login")
            click("Sign up")
            p.locator("input[type=email]").fill(email)

            def enter_otp(button):
                click("Send verification code")
                p.locator("input.otp").wait_for()
                code = re.findall(
                    r"OTP for " + re.escape(email) + r" = (\d+)", log_path.read_text()
                )[-1]
                p.locator("input.otp").fill(code)
                click(button)

            enter_otp("Verify and continue")
            p.get_by_label("Full name").fill("Ananya Test")
            p.get_by_label("Career stage").select_option("Student")
            p.get_by_label("College or company").fill("Demo University")
            password = "Vi4!pine"
            p.get_by_label("New password", exact=True).fill("Vi4apine")
            p.get_by_label("Confirm password", exact=True).fill("Vi4apine")
            click("Continue to goals")
            p.get_by_text("Your password needs", exact=False).wait_for()
            p.get_by_label("New password", exact=True).fill(password)
            p.get_by_label("Confirm password", exact=True).fill(password)
            shot("details")
            click("Continue to goals")
            p.get_by_label("Target job role").select_option("Backend Engineer")
            for i, label in enumerate(("LeetCode", "CodeChef", "Codeforces")):
                p.get_by_label(label, exact=True).fill("test_handle_" + str(i))
            click("Review permissions")
            assert p.get_by_label("GitHub", exact=True).evaluate(
                "el=>!el.validity.valid"
            )
            p.get_by_label("GitHub", exact=True).fill("https://github.com/example/test")
            click("Review permissions")
            p.get_by_text("Enter your GitHub profile link", exact=False).wait_for()
            p.get_by_label("GitHub", exact=True).fill("https://github.com/demo-coder")
            shot("goals")
            p.set_viewport_size({"width": 390, "height": 844})
            shot("phone")
            assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
            p.set_viewport_size({"width": 1380, "height": 890})
            click("Review permissions")
            assert not p.get_by_text("Create account", exact=True).is_enabled()
            p.get_by_label("I accept the terms").check()
            assert not p.get_by_label("Allow Gmail invitation checks").is_checked()
            shot("terms")
            click("Create account")
            p.get_by_text("Add opportunity").wait_for()
            p.get_by_text("Hi, Ananya!").wait_for()
            assert p.locator("header").inner_text().find("Backend Engineer") >= 0
            assert "cr_session" not in p.evaluate("document.cookie")
            assert p.evaluate("sessionStorage.getItem('cp_rag_token')") is None

            def button(text):
                return p.get_by_role("button", name=text, exact=True)

            def game(title):
                p.locator(".gameCard").filter(has_text=title).click()

            def mobile():
                p.set_viewport_size({"width": 390, "height": 844})
                p.wait_for_timeout(210)
                assert p.evaluate(
                    "document.documentElement.scrollWidth <= innerWidth+1"
                ), p.evaluate("document.documentElement.scrollWidth")
                p.set_viewport_size({"width": 1380, "height": 890})

            p.set_default_timeout(6000)
            click("Ask my coach")
            question = p.get_by_label("Ask your coach")
            question.wait_for()
            shot("coachStart")
            button("Hide sidebar").click()
            p.wait_for_timeout(380)
            assert p.locator(".body").bounding_box()["x"] == 0
            p.reload()
            button("Show sidebar").wait_for()
            assert p.locator(".body").bounding_box()["x"] == 0
            calls = []

            def reply(route):
                calls.append(route.request.post_data_json)
                msg = (
                    "### Greedy choices\n\nYour earliest-finish rule keeps the remaining time available for later meetings.\n\n- **Sort by finish time.** Earlier starts may block several short intervals.\n- ***Watch the boundary.*** Meetings can touch at their endpoints.\n\n### Walk through the example\n\nConsider **[1, 6), [2, 3), [3, 5), [5, 7)**. Your first choice is the meeting ending at 3. The next two fit back to back.\n\n```cpp\nif (start >= lastEnd) {\n    ++count;\n    lastEnd = finish;\n}\n```\n\n"
                    + "Check the final interval. " * 80
                )
                if len(calls) > 1:
                    msg = """### Choose the meeting that finishes first

For a **maximum count** of meetings, pick the one that leaves the most time for the next choice.

Take [1, 6), [2, 3), [3, 5) and [5, 7). Choosing the earliest start gives you only one meeting. Choosing by finish time lets you take **three**.

```cpp
// After sorting by finish time
if (start >= lastEnd) {
    ++count;
    lastEnd = finish;
}
```

**Try this next** · If the long meeting pays more than the other three combined, would you still make the same choice?"""
                route.fulfill(
                    json={
                        "answer": msg,
                        "sources": [
                            {
                                "platform": "Lab",
                                "problem_title": "Meetings",
                                "submission_id": "42",
                                "language": "C++",
                            }
                        ],
                    }
                )

            p.route("**/api/rag/query", reply)
            question.fill("How can I improve my greedy solutions?")
            question.press("Shift+Enter")
            assert "\n" in question.input_value()
            question.press("Enter")
            p.locator(".mentorText h3").first.wait_for()
            assert "***" not in p.locator(".mentorText").last.inner_text()
            shot("coachWide")
            button("Copy code").click()
            assert "lastEnd" in p.evaluate("navigator.clipboard.readText()")
            button("Jump to latest").click()
            p.wait_for_timeout(700)
            question.fill("Explain that again")
            question.press("Enter")
            p.locator(".coachReply").nth(1).wait_for()
            assert calls[1]["previous"] == "How can I improve my greedy solutions?"
            button("Show sidebar").click()
            p.wait_for_timeout(360)
            shot("coachReply")
            p.set_viewport_size({"width": 390, "height": 790})
            p.wait_for_timeout(340)
            assert p.evaluate(
                "document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+1"
            )
            assert question.bounding_box()["y"] < 750
            shot("coachPhone")
            button("Menu").click()
            p.locator(".rail.open").wait_for()
            p.keyboard.press("Escape")
            p.locator(".rail.open").wait_for(state="detached")
            button("New chat").click()
            button("Recent").click()
            p.locator(".historyList button").first.click()
            p.locator(".coachReply").nth(1).wait_for()
            button("Menu").click()
            click("Find my code")
            p.locator(".rail.open").wait_for(state="detached")
            p.set_viewport_size({"width": 1380, "height": 890})
            click("Courses")
            button("Arrays").click()
            p.get_by_text("What is an array?", exact=True).first.wait_for()
            shot("arrays")
            button("Replace").click()
            button("Index 2, value 9").wait_for()
            button("Insert before").click()
            button("Delete").click()
            button("Rotate right").click()
            mobile()
            p.locator("button.option").filter(has_text=re.compile("^3$")).click()
            p.get_by_text("Correct. Progress saved.", exact=False).wait_for()
            p.locator(".shelf button").filter(
                has_text="Prefix sums and range queries"
            ).click()
            p.locator(".lessonCode pre").wait_for()
            shot("prefixRead")
            click("Coding lab")
            button("Browse all 279").click()
            p.get_by_label("Find a problem").fill("carousel")
            click("Carousel score")
            click("All problems")
            click("All topics")
            button("Arrays").click()
            button("Unsolved only").click()
            p.get_by_label("Practice difficulty").select_option("Easy")
            shot("newDrill")
            click("Generate set")
            p.get_by_text("Uphill commute", exact=True).first.wait_for()
            p.get_by_label("Programming language").select_option("JavaScript")
            p.locator(".cm-content").first.click()
            p.keyboard.press("Control+a")
            p.keyboard.insert_text(
                "const n=+readline(),a=readline().trim().split(' ').map(Number)\nlet r=1,b=1\nfor(let i=1;i<n;i++){r=a[i]>a[i-1]?r+1:1;b=Math.max(r,b)}\nprint(b)"
            )
            click("Submit")
            p.get_by_text("Accepted · 6/6 passed").wait_for(timeout=18000)
            button("Keep coding").click()
            shot("drillSolved")
            prev = p.get_by_text("Practice set #", exact=False).first.inner_text()
            click("New inputs")
            p.wait_for_timeout(500)
            assert (
                prev != p.get_by_text("Practice set #", exact=False).first.inner_text()
            )
            click("Arrays problems")
            click("Recent sets in this tab")
            assert p.locator(".practiceBar details button").count() == 2
            click("All topics")
            button("My problems").click()
            click("Add a problem")
            p.get_by_label("Problem title").fill("Double the score")
            p.get_by_label("Problem statement").fill(
                "Read an integer. Print its double."
            )
            p.get_by_label("Case 1 input").fill("8")
            p.get_by_label("Case 1 output").fill("16")
            click("Add test case")
            p.get_by_label("Case 2 input").fill("-4")
            p.get_by_label("Case 2 output").fill("-8")
            shot("author")
            click("Save and solve")
            p.locator(".cm-content").first.click()
            p.keyboard.press("Control+a")
            p.keyboard.insert_text("print(2*Number(readline()))")
            click("Submit")
            p.get_by_text("Personal checks passed · 2/2 passed").wait_for(timeout=12000)
            button("Keep coding").click()
            button("My problems").click()
            button("Double the score").wait_for()
            p.once("dialog", lambda dialog: dialog.accept())
            button("Delete Double the score").click()
            button("Double the score").wait_for(state="detached")

            click("Courses")
            button("Arrays").click()
            p.get_by_text("Length, capacity and growth", exact=True).first.wait_for()
            print("Learning update checks passed", flush=True)
            b.close()
            assert not errors, errors
    except Exception:
        if "p" in locals():
            print("Browser check failed. Check the failed Playwright step.")
            try:
                print(p.locator("body").inner_text()[-680:], flush=True)
            except Exception:
                pass
        raise
    finally:
        api.terminate()
        api.wait(timeout=15)
        # Remove only this run's isolated test database.
        subprocess.run(
            [
                str(python),
                "-c",
                "import os,pymongo; m=pymongo.MongoClient(os.environ['MONGODB_URI'],serverSelectionTimeoutMS=3000); m.drop_database(os.environ['MONGODB_DB'])",
            ],
            env=env,
            check=True,
        )
