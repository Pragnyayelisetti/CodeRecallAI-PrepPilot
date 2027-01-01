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
            p.context.grant_permissions(["clipboard-read", "clipboard-write"],origin="http://127.0.0.1:8000")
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

            click("Courses")
            p.locator(".learningCard").first.wait_for()
            assert p.locator(".learningCard").count() >= 32
            shot("courses")
            mobile()
            p.get_by_label("Find courses").fill("percentages")
            button("Quantitative Aptitude").click()
            button("1% decrease").click()
            p.get_by_text("Correct. Progress saved.", exact=False).wait_for()
            shot("aptitude")
            mobile()
            p.get_by_text("Course project", exact=True).first.click()
            p.get_by_label("Project notes").fill(
                "I used two changes of base and multiplied them together. A price of 100 goes to 110 then 99 and I verified the one percent change."
            )
            click("Save project")
            p.get_by_text("Project saved", exact=True).first.wait_for()
            p.reload()
            p.get_by_label("Find courses").fill("aptitude")
            button("Quantitative Aptitude").click()
            p.get_by_text("1 of 15 modules done", exact=False).wait_for()
            click("← All courses")
            p.get_by_label("Find courses").fill("Dijkstra")
            button("Graphs").click()
            p.get_by_role("heading", name="Dijkstra", exact=True).wait_for()
            shot("dijkstra")
            click("Skill games")
            p.locator(".gameCard").first.wait_for()
            assert p.locator(".gameCard").count() == 13
            shot("games")
            game("Sudoku")
            shot("sudoku")
            mobile()
            click("Hint")
            for _ in range(35):
                p.locator('.sudokuGrid button[aria-label$="blank"]').first.click()
                click("Hint")
            p.get_by_text("Final score", exact=False).first.wait_for()
            click("All games")
            game("Nim")
            p.get_by_label("Opponent").select_option("Expert")
            shot("nim")
            for _ in range(20):
                nums = [
                    int(v.split("·")[-1])
                    for v in p.locator(".nimPiles button").all_inner_texts()
                ]
                xor = nums[0] ^ nums[1] ^ nums[2]
                idx = next(i for i, v in enumerate(nums) if (v ^ xor) < v)
                p.locator(".nimPiles button").nth(idx).click()
                take = nums[idx] - (nums[idx] ^ xor)
                p.locator(".club .chips button").nth(take - 1).click()
                p.locator(".club button.primary").first.click()
                if p.get_by_text("Final score", exact=False).count():
                    break
            p.get_by_text("Final score · 100/100", exact=True).wait_for()
            click("All games")
            game("Pitch Practice")
            click("Start optional timer")
            p.get_by_label("Practice response").fill(
                "I built a new queue because our users requested a shorter delay. I tested three cases and added a retry status. We improved our response time and I will check a new example next week."
            )
            click("Review my answer")
            shot("speaking")
            click("Save score")
            p.get_by_text("Final score · 100/100", exact=True).wait_for()
            for title in ["Listening Lab", "Reply Challenge"]:
                click("All games")
                game(title)
                for i in range(5):
                    if title == "Listening Lab":
                        click("Read transcript")
                    p.locator(".club button.option").first.click()
                    click("Next scenario" if i < 4 else "Finish game")
                p.get_by_text("Final score", exact=False).first.wait_for()
                shot(title.replace(" ", ""))
            click("Coding lab")
            button("Graphs").click()
            p.get_by_label("Find a problem").fill("Dijkstra")
            click("Lowest fare")
            click("Solution analysis")
            p.locator("svg.traceNodes").wait_for()
            shot("graph")
            button("Close analysis").click()
            click("Coding lab")
            if p.get_by_text("Graphs problems", exact=True).count():
                click("Graphs problems")
                click("All topics")
            button("Hashing").click()
            click("Repeat request")
            p.get_by_label("Programming language").select_option("C++")
            p.locator(".cm-content").first.click()
            p.keyboard.press("Control+a")
            p.keyboard.insert_text(
                "#include <bits/stdc++.h>\nusing namespace std;\nint main(){\n int n; cin>>n; unordered_set<int> seen;\n while(n--){int x;cin>>x; if(!seen.insert(x).second){cout<<x;return 0;}}\n cout<<-1;return 0;\n}"
            )
            assert button("Run").is_enabled() and button("Submit").is_enabled()
            click("Run")
            p.get_by_text("Output", exact=True).wait_for(timeout=120000)
            shot("run")
            print(
                "Output", p.locator(".editor pre").last.inner_text()[:320], flush=True
            )
            assert p.locator(".editor pre").last.inner_text().strip() == "2"
            click("Submit")
            p.get_by_text("Accepted · 8/8 passed").wait_for()
            assert not p.get_by_text("Check your return statement", exact=False).count()
            shot("cpp")
            p.locator("dialog").get_by_text("Review solution", exact=True).click()
            click("Show C++ solution")
            p.get_by_role("heading", name="C++ solution", exact=True).wait_for()
            p.locator(".referenceSource .cm-content").first.wait_for()
            assert "#include" in p.locator(".referenceSource .cm-content").first.inner_text()
            shot("cppSolution")
            p.get_by_role("button",name="Copy code").click()
            p.get_by_text("Solution copied.",exact=False).first.wait_for(timeout=7000)
            button("Close analysis").click()
            for lang, needle in [
                ("Python", "def solve"),
                ("Java", "public class Main"),
            ]:
                p.get_by_label("Programming language").select_option(lang)
                click("Solution analysis")
                click("Show " + lang + " solution")
                p.get_by_role("heading", name=lang + " solution", exact=True).wait_for()
                assert needle in p.locator(".referenceSource .cm-content").first.inner_text()
                button("Close analysis").click()
            p.get_by_label("Programming language").select_option("C++")
            assert (
                "unordered_set" in p.locator(".editor .cm-content").first.inner_text()
            )
            print(
                "Switched C++, Python, Java and restored the original draft", flush=True
            )
            click("Study this algorithm")
            p.get_by_role("heading", name="Set membership", exact=True).wait_for()
            assert p.locator(".workedSteps").count() == 1
            p.get_by_label("Integer answer").fill("-1000000")
            click("Check answer")
            p.get_by_text("Try again.", exact=False).first.wait_for()
            shot("module")

            with p.expect_download() as f:
                button("Open profile settings").click()
                p.get_by_text("Game stars", exact=False).first.wait_for()
                click("Download PDF report")
            pdf = Path(f.value.path()).read_bytes()
            assert pdf.startswith(b"%PDF-") and pdf.strip().endswith(b"%%EOF")
            assert f.value.suggested_filename == "CodeRecall-Progress-Report.pdf"
            print("Profile PDF downloaded", len(pdf), flush=True)
            with p.expect_download() as f:
                click("Export CSV")
            export = Path(f.value.path()).read_text(encoding="utf-8")
            for key in [
                "Browser practice",
                "pitch",
                "sudoku",
                "nim",
                "listen",
                "brief",
                "Quantitative Aptitude",
                "C++",
            ]:
                assert key in export, key
            print("Account reporting verified", flush=True)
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
