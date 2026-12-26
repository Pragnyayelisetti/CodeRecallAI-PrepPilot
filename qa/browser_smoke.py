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
        "JUDGE0_URL": "",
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
            p.set_default_timeout(30000)
            errors = []
            p.on("pageerror", lambda err: errors.append(str(err)))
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
            stored = p.context.storage_state()
            assert any(
                c["name"] == "cr_session"
                and c["httpOnly"]
                and c["expires"] - time.time() > 29 * 86400
                for c in stored["cookies"]
            )
            p.context.close()
            b.close()
            b = pw.chromium.launch(
                executable_path=os.getenv("BROWSER_BINARY"),
                headless=True,
                args=[
                    "--use-fake-ui-for-media-stream",
                    "--use-fake-device-for-media-stream",
                ],
            )
            p = b.new_page(
                storage_state=stored, viewport={"width": 1380, "height": 890}
            )
            p.set_default_timeout(30000)
            p.on("pageerror", lambda err: errors.append(str(err)))
            p.goto("http://127.0.0.1:8000/")
            p.get_by_text("Hi, Ananya!").wait_for()
            shot("remembered")
            click("Coding profiles")
            p.get_by_text("test_handle_0", exact=False).first.wait_for()
            assert (
                p.locator(".gitLink").get_attribute("href")
                == "https://github.com/demo-coder"
            )
            shot("profiles")
            assert p.get_by_text("Profile saved · Repository optional").is_visible()
            for nav, view in [
                ("Statistics", "history"),
                ("Public profiles", "friends"),
                ("Semantic search", "search"),
                ("Submissions", "submissions"),
                ("My goals", "goals-workspace"),
            ]:
                p.locator(".rail nav button,.rail footer button").filter(
                    has_text=nav
                ).first.click()
                shot(view)
            click("Knowledge chat")
            assert "Phase 4 Retrieval Mode" not in p.locator("body").inner_text()
            # Synthetic response for the renderer. No model credentials needed.
            msg = "### My Approach\n\n- **Range check**\n- ***Try this***\n\n```js\nconst area = w * h;\n```"
            p.route(
                "**/api/rag/query",
                lambda route: route.fulfill(json={"answer": msg, "sources": []}),
            )
            p.get_by_placeholder("Ask about a submission or topic…").fill(
                "Review the range check"
            )
            p.get_by_role("button", name="Send question").click()
            p.locator(".mentorText h3").wait_for()
            assert "***" not in p.locator(".mentorText").last.inner_text()
            assert "w * h" in p.locator(".mentorText pre").inner_text()
            p.unroute("**/api/rag/query")
            shot("chat")
            click("Mock rounds")
            p.get_by_label("Round topic").select_option("SQL")
            assert p.get_by_label("Round topic").input_value() == "SQL"
            click("Knowledge chat")
            click("Opportunities")
            assert p.get_by_text("Connect Gmail", exact=True).is_disabled()
            assert not p.get_by_label("Allow Gmail invitation checks").is_checked()
            p.get_by_role("button", name="Sign out").click()
            p.locator("input[type=email]").fill(email)
            p.get_by_label("Password", exact=True).fill(password)
            enter_otp("Verify and log in")
            p.get_by_text("Add opportunity").wait_for()
            shot("home")
            p.set_viewport_size({"width": 390, "height": 844})
            shot("mobile")
            p.set_viewport_size({"width": 1380, "height": 890})
            click("Add opportunity")
            p.locator("textarea").fill(
                f"Acme Backend Engineer interview\nInterview on {date.today() + timedelta(days=8)}. Allowed languages JavaScript and C++."
            )
            click("Extract details")
            p.locator("input[type=date]").wait_for()
            p.wait_for_function(
                "document.querySelector('input[type=date]').value.length>0"
            )
            shot("invite")
            click("Confirm and build roadmap")
            p.get_by_text("Edit plan").wait_for()
            shot("roadmap")
            click("Coding lab")
            shot("topics")
            p.get_by_role("button", name="Hashing", exact=True).click()
            p.get_by_role("button", name="Medium", exact=True).click()
            assert p.get_by_text("Four-point pairs", exact=True).is_visible()
            p.get_by_role("button", name="Easy", exact=True).click()
            shot("questions")
            p.get_by_text("Repeat request", exact=True).click()
            p.locator(".cm-content").first.click()
            p.keyboard.press("Control+a")
            p.keyboard.insert_text(
                'const n=Number(readline()); const seen=new Set(); let res=-1;for(const x of readline().split(" ")){trace(x);if(seen.has(x)){res=x;break}seen.add(x)}print(res)'
            )
            click("Submit")
            p.get_by_text("Accepted · 4/4 passed").wait_for(timeout=20000)
            click("Play the reference solution")
            shot("lab")
            p.get_by_text("Your program · Trace replay").wait_for()
            for v in ["5", "2", "8", "2"]:
                p.get_by_label("Value at trace", exact=False).fill(v)
                click("Predict")
            for v in ["-1", "-1", "-1", "2"]:
                p.get_by_placeholder("Your prediction").fill(v)
                click("Check move")
            p.get_by_text("You finished the reference run.", exact=False).wait_for()
            click("Show JavaScript solution")
            p.get_by_text("JavaScript solution", exact=True).wait_for()
            shot("trace")

            click("Skill games")
            shot("arcade")
            p.locator(".gameCard").filter(has_text="Heap Rescue").click()
            shot("heap")
            for _ in range(20):
                if p.get_by_text("Final score · 100/100", exact=True).is_visible():
                    break
                nodes = p.locator(".candidate")
                values = nodes.all_inner_texts()
                nodes.nth(min(range(len(values)), key=lambda i: int(values[i]))).click()
            p.get_by_text("Final score · 100/100").wait_for()
            click("All games")
            p.locator(".gameCard").filter(has_text="Power Window").click()
            for i in range(1, 6):
                tiles = p.locator(".windowStrip button")
                tiles.first.wait_for()
                values = list(map(int, tiles.all_inner_texts()))
                size = 3 if i < 3 else 4
                index = max(
                    range(len(values) - size + 1),
                    key=lambda j: sum(values[j : j + size]),
                )
                tiles.nth(index).click()
            p.get_by_text("Final score · 100/100").wait_for()
            click("All games")
            p.locator(".gameCard").filter(has_text="Route Relay").click()
            shot("route")
            assert p.locator(".routeGrid button:enabled").count() > 0
            p.locator(".routeGrid button:enabled").first.click()
            click("Undo")
            click("All games")
            p.locator(".gameCard").filter(has_text="Power Window").get_by_text("Best · 100/100", exact=False).wait_for()
            p.reload()
            p.get_by_text("Heap Rescue", exact=True).last.wait_for()
            assert (
                p.locator(".gameCard")
                .filter(has_text="Heap Rescue")
                .get_by_text("Best · 100/100", exact=False)
                .is_visible()
            )
            p.locator(".gameCard").filter(has_text="Binary Hunt").click()
            shot("games")
            for j in range(5):
                for _ in range(4):
                    valid = p.locator(".board .tiles button:enabled")
                    n = valid.count()
                    valid.nth(n // 2).click()
                    if p.locator(".board h2").inner_text().startswith("Final") or (
                        j < 4
                        and ("Round " + str(j + 2)) in p.locator(".board").inner_text()
                    ):
                        break
            p.get_by_text("Final score · 100/100").wait_for()

            click("Mock rounds")
            p.locator(".consentLine input").check()
            p.evaluate(
                'window.original=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);navigator.mediaDevices.getUserMedia=()=>Promise.reject(new Error("denied"));void 0'
            )
            click("Enable camera and mic")
            p.get_by_text(
                "Camera, microphone and fullscreen are required.", exact=False
            ).wait_for()
            assert not p.evaluate("Boolean(document.fullscreenElement)")
            # Use a live canvas stream and the real bundled model. No detector overrides.
            image = get_sample_data("grace_hopper.jpg", asfileobj=False)
            url = (
                "data:image/jpeg;base64,"
                + base64.b64encode(Path(image).read_bytes()).decode()
            )
            p.evaluate(
                """async url=>{
                const img=new Image(); img.src=url; await img.decode()
                const c=document.createElement('canvas'); c.width=640; c.height=480
                const g=c.getContext('2d')
                window.people=0
                function frame(){
                  g.fillStyle='#547'; g.fillRect(0,0,640,480)
                  if(window.people===1) g.drawImage(img,60,30,400,400,80,0,480,480)
                  if(window.people===3) g.drawImage(window.otherPic,0,190,640,640,80,0,480,480)
                  if(window.people===4){
                    // Keep the participant visible so this isolates the phone check.
                    g.drawImage(window.phonePic,0,0,640,480)
                    g.drawImage(img,60,30,400,400,8,60,356,356)
                  }
                  if(window.people===2) for(let x of [0,320]) g.drawImage(img,100,0,310,310,x,80,320,320)
                }
                frame(); setInterval(frame,65)
                navigator.mediaDevices.getUserMedia=async()=>{
                  const s=c.captureStream(15)
                  const ac=new AudioContext(),osc=ac.createOscillator(),g=ac.createGain(),dst=ac.createMediaStreamDestination()
                  window.fixtureContext=ac;window.fixtureDest=dst
                  g.gain.value=.0001
                  osc.connect(g).connect(dst);osc.start();await ac.resume()
                  s.addTrack(dst.stream.getAudioTracks()[0]);return s
                }
            }""",
                url,
            )
            p.set_default_timeout(48000)
            click("Enable camera and mic")
            p.locator(".faceStatus").filter(has_text="Face not visible").wait_for()
            start = p.get_by_text("Capture reference photo", exact=True)
            assert start.is_disabled()
            shot("empty")
            p.evaluate("window.people=2")
            p.locator(".faceStatus").filter(has_text="Multiple faces").wait_for()
            assert start.is_disabled()
            p.evaluate("window.people=1")
            p.locator(".faceStatus.verified").wait_for()
            shot("ready")
            start.click()
            p.get_by_text("Reference captured", exact=True).wait_for()
            shot("enroll")
            click("Enter fullscreen and start")
            p.get_by_text("Violations · 0/3").wait_for()
            shot("mock")
            for i in range(3):
                if i < 2:
                    p.evaluate("window.people=" + str(2 * i))
                    p.get_by_text("Violations · " + str(i + 1) + "/3").wait_for()
                    shot("paused" + str(i))
                    assert p.get_by_text("Resume in fullscreen").is_disabled()
                    assert p.locator("button.option").count() == 0
                    p.evaluate("window.people=1")
                    click("Resume in fullscreen")
                    p.locator("button.option").first.wait_for()
                else:
                    p.evaluate("document.exitFullscreen()")
            p.get_by_text("Round ended after 3 violations").wait_for()
            click("New round")
            click("Technical interview")
            p.locator(".consentLine input").check()
            click("Enable camera and mic")
            click("Capture reference photo")
            click("Enter fullscreen and start")
            p.locator("textarea").wait_for()
            p.evaluate("document.dispatchEvent(new Event('paste',{cancelable:true}))")
            p.get_by_text("Violations · 1/3").wait_for()
            click("Resume in fullscreen")
            p.locator("textarea").wait_for()
            p.evaluate(
                "document.querySelector('video').srcObject.getVideoTracks()[0].stop()"
            )
            p.get_by_text("Violations · 2/3").wait_for()
            click("Restore devices")
            click("Resume in fullscreen")
            for i in range(10):
                p.locator("textarea").fill(
                    "I chose a key because it is idempotent. I improved the time by 40 percent when I tested our retry logic on an example in the database."
                )
                click("Lock answer and continue" if i < 9 else "Finish round")
                p.wait_for_timeout(350)
            p.get_by_text("Round complete").wait_for()
            shot("complete")
            # Optional fixtures let local QA exercise the three additional signals.
            if all(
                os.getenv(k)
                for k in ("QA_VOICE_WAV", "QA_PHONE_JPG", "QA_SECOND_FACE_JPG")
            ):

                def encoded(key):
                    return base64.b64encode(Path(os.environ[key]).read_bytes()).decode()

                click("New round")
                click("Knowledge test")
                p.locator(".consentLine input").check()
                p.evaluate(
                    """async ([phone,other,voice])=>{
                   const load=async url=>{const img=new Image();img.src='data:image/jpeg;base64,'+url;await img.decode();return img}
                   window.phonePic=await load(phone);window.otherPic=await load(other)
                   window.voiceBytes=Uint8Array.from(atob(voice),c=>c.charCodeAt(0)).buffer
                }""",
                    [
                        encoded("QA_PHONE_JPG"),
                        encoded("QA_SECOND_FACE_JPG"),
                        encoded("QA_VOICE_WAV"),
                    ],
                )
                click("Enable camera and mic")
                click("Capture reference photo")
                click("Enter fullscreen and start")
                p.locator("button.option").first.wait_for()
                p.evaluate("window.people=3")
                p.get_by_text("1. Face mismatch", exact=True).wait_for()
                p.evaluate("window.people=1")
                click("Resume in fullscreen")
                p.locator("button.option").first.wait_for()
                p.evaluate("window.people=4")
                p.get_by_text("2. Phone visible", exact=True).wait_for()
                p.evaluate("window.people=1")
                click("Resume in fullscreen")
                p.locator("button.option").first.wait_for()
                p.evaluate("""async ()=>{const b=await window.fixtureContext.decodeAudioData(window.voiceBytes)
                  const src=window.fixtureContext.createBufferSource()
                  src.buffer=b;src.connect(window.fixtureDest);src.start()}""")
                p.get_by_text("Round ended after 3 violations").wait_for()
                shot("additional-signals")
            click("Courses")
            p.get_by_label("Find courses").fill("SQL")
            p.locator(".courseList button").first.click()
            shot("courses")
            click("Design studio")
            p.locator("textarea").fill(
                "Library checkout will use a transaction and a lock per copy, member, loan, return, fee policy."
            )
            click("Save and review")
            p.get_by_text("One possible design").wait_for()
            shot("design")
            p.get_by_role("button", name="Open profile settings").click()
            with p.expect_download() as f:
                click("Export CSV")
            export = Path(f.value.path()).read_text(encoding="utf-8")
            assert all(
                k in export
                for k in [
                    "submissions",
                    "Repeat request",
                    "violations",
                    "rounds",
                    "activity",
                    "heap",
                    "window",
                ]
            )
            if os.getenv("QA_VOICE_WAV"):
                assert all(
                    k in export
                    for k in ["Face mismatch", "Phone visible", "Unexpected speech"]
                )
            shot("account")
            p.set_viewport_size({"width": 390, "height": 844})
            assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
            p.set_viewport_size({"width": 1380, "height": 890})
            p.on("dialog", lambda dialog: dialog.accept())
            click("Change password")
            p.get_by_label("Current password").fill(password)
            new_password = "Silver!842"
            p.get_by_label("New password", exact=True).fill(new_password)
            p.get_by_label("Confirm new password").fill(new_password)
            click("Save new password")
            p.locator("input[type=email]").fill(email)
            p.get_by_label("Password", exact=True).fill(new_password)
            enter_otp("Verify and log in")
            p.get_by_role("button", name="Open profile settings").click()
            click("Delete account")
            p.get_by_label("Current password").fill(new_password)
            p.get_by_label("Type DELETE to confirm").fill("DELETE")
            click("Permanently delete account")
            p.get_by_text("Welcome back").wait_for()
            print(
                "Verified password change and removal of the disposable test account",
                flush=True,
            )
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
