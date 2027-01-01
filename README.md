# CodeRecall AI

Turn a recruiting invitation or a future role into a daily practice plan. The original React client, FastAPI API, profile collectors and knowledge tools are included. This version adds a preparation workspace, verified signup and password login, invitation review, timed mock rounds, a coding lab and games.

## Run on Windows

1. Install Python 3.12 (64-bit) and [MongoDB Community Server](https://www.mongodb.com/docs/manual/tutorial/install-mongodb-on-windows/) as a local Windows service, or configure MongoDB Atlas. For an existing installation follow START-HERE.md in the outer update directory to keep your current settings and history.
2. Double-click **Start-CodeRecall.cmd**. The launcher creates `backend/.venv`, installs the core dependencies on the first run and opens [the local app](http://127.0.0.1:8000/). Keep the terminal open. No Node installation is needed to use the bundled frontend.
3. Choose **Sign up** for a new account. In local trial mode use a sample address and the six digits from the terminal. Set up your profile, password, coding handles, job preferences and permissions. The first run copies `backend/.env.example` to `backend/.env` only if the file is missing. Use **Log in → Set or reset password** with the same email for a previous OTP-only account.
4. For all 14 languages, stop the server with Ctrl+C and follow [free cloud compiler setup](FREE-COMPILER.md). Run **Setup-Free-Compiler.cmd**, **Check-Compilers.cmd** and **Start-CodeRecall.cmd** in that order. Docker is optional.

From a terminal in the extracted project folder, the equivalent first command is `py -3 start.py` on Windows or `python3 start.py` on Linux/macOS. Add `--no-browser` to suppress opening a tab. See [API documentation](http://127.0.0.1:8000/docs) while the server is running.

**Local mode is for development only.** It prints codes in the terminal and does not verify ownership of a mailbox. Anyone with terminal access can use it. Keep it on loopback with sample accounts. Set up SMTP and restart before using a real account. Never share your .env, data folder or terminal log.

## Accounts and storage

MongoDB is required for accounts and sessions. The defaults are MONGODB_URI=mongodb://127.0.0.1:27017 and MONGODB_DB=coderecall. For Atlas use the driver URI and a database user with access to the configured database. Edit backend/.env, restart and check connectivity with Check-MongoDB.cmd. Leave DATABASE_URL unchanged to preserve your SQL practice database. Back up both databases. Keep the MongoDB server private.

Select a target role and enter the three required public usernames for LeetCode, CodeChef and Codeforces. Add a GitHub profile link such as `https://github.com/your-name`. MongoDB stores the three handles and the normalized `github_url`. Linking a solutions repository remains optional. Existing users keep their previous links and can edit them later. In Coding profiles, sync each saved handle to retrieve submissions. Enrollment saves the handles so you can complete signup while a public platform is unavailable. It does not verify control of third-party accounts.

Login uses a password and an email code. When creating or resetting a password, use 8–128 characters including at least one uppercase A–Z, one lowercase a–z, a digit 0–9 and a punctuation mark or symbol. Spaces do not count as symbols. Avoid common passwords, repeated patterns and your email name. Existing accounts can keep their current passwords. MongoDB stores an Argon2id hash and a separate record for each login session. A remembered HttpOnly cookie lasts up to 30 days. Without Remember me the cookie is session-only, with a 12-hour server limit. Logout revokes the active session. A password reset invalidates older sessions. Email challenges expire after five minutes. The short-lived verified setup cookie expires after 15 minutes. Terms acceptance and the optional Gmail decision are recorded separately.

## Try the complete preparation flow

1. Open **My goals**. Pick one of nine roles and choose **Guided roadmap** for lessons plus drills or **Practice only** for drills and mock rounds. Select LLD or System Design to include those tasks. The default is a 14-day software engineering plan with both design tracks. Personal cycles renew after the selected duration.
2. In **Coding profiles**, connect a Codeforces, LeetCode or CodeChef handle and use its sync button. Public data availability varies. New LeetCode syncs request topic tags for up to 20 recent problems. CodeRecall also uses its own lab submissions. GitHub remains available as a source of solution code.
3. Open **Opportunities**. You can paste a message without connecting Gmail. For example, replace the date in this sample with a future date.

   > Campus hiring round  
   > Your Backend Engineer interview is scheduled for 12 January 2027. Allowed languages are JavaScript and C++.

4. Click **Extract details** and check the title, calendar date, closest role, topics and language list. You can confirm up to seven topics. Empty language selection allows all supported languages. **Confirm and build roadmap** makes that event active. Only approved events change a plan. Select another event, the nearest confirmed event or a personal plan under **My goals**.
5. **My roadmap** covers today through the day before the active event. The final day includes both types of mock. A same-day event shows a review message, with no last-minute scheduled tasks. Change a rescheduled event manually. Plans use Asia/Kolkata calendar dates by default. Change PREP_ZONE to another IANA time zone in the server configuration if needed.
6. Open **Coding lab**, choose a topic, a difficulty and a problem, select a language, then use **Run** with your input or **Submit** against the problem’s test cases. Review the first failure, test a fix, and open the solution analysis. For the sample Backend Engineer plan, the first role problem is **Repeat request** when there are no known weak topics. A working JavaScript solution for that problem is below.

```js
const n = Number(readline())
const ids = readline().split(' ').map(Number)
const seen = new Set()
let answer = -1
for (const id of ids) {
  trace(id)
  if (seen.has(id)) {
    answer = id
    break
  }
  seen.add(id)
}
print(answer)
```

7. In **Courses**, look for a recommendation from the selected invitation, practice history, role or interests. Search 35 courses and 520 modules by keyword. Each course ends with a self-reviewed project. Each includes a worked example, an extra exercise, a knowledge check and external learning resources. **Design studio** has 72 low-level and 72 system design briefs with an editable draft and a keyword checklist.
8. In **Mock rounds**, choose a single subject or a mixed practice round. An active invitation uses its confirmed subjects or up to seven role topics. Choose **My goals → Personal plan** for independent practice. A test has 12 questions and 18 minutes. An interview has 10 prompts and 25 minutes, including an introduction, a role scenario, a follow-up and seven topical questions.
9. Accept the device notice on a desktop browser. Enable your camera and microphone, center your face, then capture the reference photo. Use **Retake** before the round if needed. Enter fullscreen when the check turns green. Type answers or opt into dictation where supported. Browser dictation may send audio to the browser’s speech provider. CodeRecall receives the submitted text.
10. **Skill games** includes Route Relay, Heap Rescue, Power Window, Binary Hunt, Stack Sprint, Debug Bench, Incident Room, Cache Planner, Sudoku, Nim, Pitch Practice, Listening Lab and Reply Challenge. The pitch checklist uses text signals only. Optional dictation may send audio to your browser provider. Browser speech synthesis supports listening rounds with a transcript alternative. A score of 80 earns a star. Best scores, solved exercises, lesson checks, designs and completed mocks contribute to your history.
11. Click your name at the bottom of the sidebar for **Download PDF report**, **Export CSV**, **Change password** or **Delete account**. The CSV includes saved submissions, platform totals, languages, topic accuracy, daily activity, round scores and violation reasons. It excludes source code, emails, photos and audio. Round averages use completed attempts. Password changes sign out all sessions. Permanent deletion requires your current password and the exact word DELETE. It removes the active app account, linked profiles, practice records and local user files. It does not remove external accounts or exports and backups you saved separately. If Google revocation fails, remove the connection in Google Account settings.


## Real email OTP

Edit `backend/.env`, keeping all private settings on the server. Use a sender and credentials authorized by your SMTP provider. The recipient is the address entered at sign-in.

```dotenv
OTP_MODE=smtp
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=your-smtp-user
SMTP_PASSWORD=your-provider-smtp-credential
SMTP_FROM=verified-sender@example.com
```

Port 587 uses STARTTLS. Port 465 uses TLS from connection start. Restart the launcher after edits. Check sender verification and spam folders if delivery fails. The API does not return codes. Codes expire in five minutes, have a 60-second resend interval while pending and allow five incorrect guesses. Complete signup after verification, or use the recovery option if you already have an account. Sign in again after upgrading. A local signing key is created in `backend/data/.session-key` when SECRET_KEY is empty. Use a shared random SECRET_KEY of at least 32 characters for a hosted configuration.

## Optional Gmail connection

Login and inbox consent are separate. A non-Gmail user can always paste an invitation or create one manually.

1. Enable Gmail API for a [Google Cloud project](https://console.cloud.google.com/), configure its OAuth consent screen and add your test account while in testing mode. Request the Gmail read-only scope. Create a Web application OAuth client.
2. Set the authorized redirect URI to exactly `http://127.0.0.1:8000/`, including the trailing slash. Open the app at that same origin. For Vite development change both values to the actual Vite origin, for example `http://localhost:5173/`.
3. Set GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET and GMAIL_REDIRECT_URI in `backend/.env`. Generate GMAIL_ENCRYPTION_KEY once from the project root and paste the output into that variable.

```powershell
backend\.venv\Scripts\python.exe -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

4. Restart, sign in with the Gmail address, allow Gmail invitation checks and open **Opportunities → Connect Gmail**. The app checks that the Gmail account matches the verified address. Keep the encryption key private and stable. Changing it requires reconnecting.
5. Scan on connection, on reopening when due, every 15 minutes while the workspace is visible outside a mock, or with **Check now**. Checks within 45 seconds reuse the last scan. There is no background job when the browser is closed.

The app reads up to 25 matching inbox messages from the previous 60 days. English keyword and date rules suggest an event from each message. Dates with numbers use day/month/year except ISO dates. Mixed dates, time zones, relative wording, cancellations, unsupported roles or languages and attachment-only details may require manual correction. The app does not open links or fetch attachment content. It stores the subject, event fields, a hashed message identifier and an encrypted refresh token. It does not persist message bodies. **Disconnect** removes the local token, attempts remote revocation and removes unconfirmed Gmail candidates. Confirmed events remain editable and removable.

References include [Google’s web server OAuth flow](https://developers.google.com/identity/protocols/oauth2/web-server), [message search](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list), and [profile lookup](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users/getProfile).

## Compiler options and walkthroughs

| Mode | Available languages | Setup |
| --- | --- | --- |
| OnlineCompiler.io | All 14 languages | See [Windows and Render setup](FREE-COMPILER.md). A server API key takes priority over Judge0 and Docker. |
| Built in | JavaScript | QuickJS with readline, print, console.log and trace. No Node packages. |
| Browser practice | C++17 and C11 | Automatic compiler download on first use. No Docker or API key required. |
| Local containers | C++, C, Java, Python, Go, Ruby, Rust, Kotlin, Swift, Scala, C#, TypeScript and PHP | Docker Desktop and the compiler launcher, or build the image below |
| Judge0 | Configurable runner for up to 14 editor languages including C#, Kotlin, TypeScript, Scala, PHP and Swift | Set a trusted JUDGE0_URL. Language availability depends on the service. |

Without an external runner, C and C++ practice uses Clang 8 and a memory filesystem in a Web Worker. The server downloads a pinned copy of @chriskoch/cpp-wasm 1.0.2 (about 19 MB) on first use. The server caches it at backend/data/compiler/clang-1.0.2.tgz and verifies the archive before serving it. The worker is adapted under Apache 2.0, see frontend/public/assets/cpp/LICENSE.txt. The application compares browser-reported output with the stored answers. Those practice grades are self-reported and unsuitable for a supervised exam. The CSV labels them Browser practice. You can also read the C and C++ reference solutions offline. Some nonstandard C++ headers, platform-specific libraries, native threads and filesystem operations are unavailable.

To build from the root on any platform, run `docker build -t coderecall-runner:adaptive -f backend/Dockerfile.runner backend`. Then set `RUNNER_IMAGE=coderecall-runner:adaptive` and restart. Each local submission uses a limited container with networking disabled. Docker is optional for the core app.

A configured Judge0 URL takes priority over Docker for non-JavaScript programs. Use JUDGE0_TOKEN for an X-Auth-Token server or RAPIDAPI_KEY if your provider requires it. JUDGE0_IDS can override the default language IDs with a JSON object. Check the server's [Judge0 API](https://ce.judge0.com/) language list before use. The Judge0 adapter sends source and test input to that operator, so choose a trusted endpoint. Never embed keys in submitted code.

The backend enforces the active event's allowlist on every run and submission. Each of the 279 coding exercises has an original reference strategy and an interactive graphical walkthrough. **Submit** checks the sample and additional cases until the first failure. A pass covers those tests only. Use JavaScript `trace(value)` or print a line starting with `TRACE:` in other languages to replay up to 40 recorded values from the sample run. The lab separates trace lines from scored output. Its offline hints inspect loops and common operations. They cannot prove asymptotic complexity. After submission, use **Review solution** to step through the diagram or go directly to the code. The reference program matches the language used for the attempt. Use **Copy code** to copy the answer. Your original draft stays in the editor. Each of the 14 lab languages has a bundled reference for every problem. The selected runner still determines whether you can execute a program. Reference code and explanatory graphics illustrate the supplied approach. The hints do not prove a submitted solution is optimal.

For a quiz about the exact source lines, optionally set ENABLE_CODE_COACH=true, LLM_PROVIDER, LLM_MODEL and LLM_API_KEY. Choose a chat model available to your configured Groq, OpenAI or Gemini account. Click **Send code and create quiz** in the walkthrough to send source and problem data. Model suggestions can be wrong. The offline analysis remains available without a key.

## PDF report

The profile button downloads a new PDF from the signed-in account's saved history. ReportLab is installed with the core Python packages by start.py. Neither code nor inbox contents are sent to any model for this report. The document includes the profile display name, selected role, a fourteen-day chart, a week-over-week comparison, platform and language figures, recorded topic results, mock scores, milestones, game records and a seven-day study plan. An empty history gives a starting plan. Attachments are generated in memory and marked private and no-store.

The PDF highlights topics with at least three attempts. It uses the rounded acceptance rates in the dashboard. Below 70% means revisit, 70–79% means build fluency, and 80% or above indicates a strength. A small sample cannot establish mastery. Percentages for a week appear as a change in percentage points only when both weeks contain at least three attempts. Weekly totals use the configured preparation time zone. The plan orders scheduled coding topics, well-supported gaps and role topics. Recent mock comparisons use completed rounds. Profiles with only successful public submissions can give an overly positive impression.

## How scoring works

- Topics come from known tags, falling back to title patterns when tags are missing. Acceptance is accepted attempts divided by mapped attempts. Unknown verdicts are excluded. Topics below 70% receive more practice, prioritizing matches to the selected role. Sparse history can be misleading, so the dashboard shows the counts. A profile exposing only successful submissions cannot reveal rejected attempts.
- The starter catalog includes 35 courses with 520 modules, 279 coding exercises across 18 topics and 144 open-ended design briefs. Roles prioritize different topics and scenario questions. Exercises can recur across plans. Design review checks concept keywords and shows a worked approach.
- The server owns deadlines, question order, locked answers and violation counts. Both round types monitor fullscreen, tab or window changes, clipboard actions, camera loss, right-click and common browser shortcuts. A missing, poorly framed or additional face disables answers and triggers a strike after about two seconds. Returning requires a clear single face and fullscreen. The browser sends a status check every four seconds during an active round. The server records an interruption on the next request after a gap over 15 seconds. A single interruption is grouped until resume. The third recorded violation ends the attempt. The timer runs during interruptions. Camera frames stay on the device. The server saves check times, interruption state and violation reasons without receiving video. The browser loads the bundled detector from /assets/face. Lighting and framing can affect detection. A face comparison against the temporary reference can flag a mismatch after three inconsistent readings. A phone requires repeated detections. Sustained speech during a silent test can trigger a violation. During an interview this uses speech activity plus visible mouth movement, so it can miss other voices or flag the student incorrectly. The software cannot tell who spoke or judge whether their words were relevant. A reference photo checks consistency within one round only. A still photo may pass. The check cannot verify a real-world identity or liveness. Photo, facial comparison data and monitoring audio stay in browser memory and are released after the round. No additional API key is needed for the bundled models. See frontend/public/assets/face/NOTICE.txt for sources and licenses. This is a practice aid and can be bypassed by a modified client. Game scores are also client-reported.
- Test scoring uses an answer key. Interview scores reflect keyword coverage and answer length. Review the hints as practice feedback. These scores do not predict hiring outcomes.

## Development and tests

The launcher serves the compiled client from `frontend/dist`. To edit the UI, use a recent Node installation with the original Vite project. Node 24 was used for this build.

```powershell
cd frontend
npm ci
npm run dev
```

Run `npm run build` in that folder to update the bundled UI. Use VITE_API_URL for an alternate backend address. The packaged frontend uses the current origin. For Vite use the same hostname as the backend, port 5173 for Vite and port 8000 for the API. The backend has a separate development workflow as well.

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-core.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --no-access-log
```

The existing Find my code and Ask my coach features are optional. Install the larger `backend/requirements.txt` into the same environment to add ChromaDB and Sentence Transformers. First use may download model weights. Configure the LLM settings for live chat. Existing platform code may store optional API credentials locally. Use public handles for a demo. Keep the data directory private. Before a public deployment use HTTPS, appropriate OAuth verification, real email delivery, protected credentials, isolated runner infrastructure and service-level quotas.

Run the core tests from `backend` after the launcher has installed the virtual environment.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-accounts-test.txt
.\.venv\Scripts\python.exe -m pytest -q tests/test_accounts.py tests/test_email_fix.py tests/test_auth.py tests/test_codeforces.py tests/test_codeforces_sync.py tests/test_schema.py tests/test_multi_platform.py tests/test_source_code.py tests/test_github_integration.py tests/test_practice.py tests/test_academy.py
```

The core suite covers required profiles, password composition, mock start and resume checks, OTP, mocked SMTP and Gmail, scheduling, user isolation, topic analysis, real JavaScript execution, mocked Judge0, design, games and assessment rules. The original embedding and RAG suites require the larger dependencies. The previous project's README is archived in docs for historical reference. This file describes the shipped feature set.

For an optional end-to-end test, first run the launcher once and then stop it. From the root run the following commands. The script runs against a disposable MongoDB database on 127.0.0.1:27017 (override MONGO_TEST_URI for a separate test server), temporary SQLite, a simulated camera and a sample address. Keep the MongoDB server running for this test.

```powershell
.\backend\.venv\Scripts\python.exe -m pip install playwright matplotlib
.\backend\.venv\Scripts\python.exe -m playwright install chromium
.\backend\.venv\Scripts\python.exe qa/browser_smoke.py
```

## Practice update checks

Run `node qa/puzzle_checks.mjs` from the project folder to exercise the puzzle generators. The exercise catalogue is published at `backend/app/prep/exercises.json`. After installing frontend dependencies, run `node authoring/compile.mjs` and then `python authoring/portable.py` to regenerate it from trusted, developer-authored examples. Keep this build step separate from submitted code.

The optional browser test uses a temporary local account, a sample camera image, generated quiet audio and a simulated coach response. It can additionally run signal checks with local QA fixtures. Use an isolated copy and set QA_SECOND_FACE_JPG to a second test image with a single face in its 640×640 crop beginning at (0, 190), QA_PHONE_JPG to a clear phone photo and QA_VOICE_WAV to a sustained speech recording. The fixtures and real credentials are excluded from the distribution.

## Learning update

- Toggle the sidebar with the top-left button. Ctrl+B works outside text fields. Desktop keeps the setting per account. On smaller screens tap Menu to open the drawer and use Escape or tap outside to close it.
- **Ask my coach** uses your configured model and saved submissions. Enter sends and Shift+Enter adds a line. The last two user questions may be passed as context. Recent chats are kept per account in this browser tab, up to eight conversations and 15 exchanges each on reload. Use Recent to delete a conversation. Stop cancels the browser request. An upstream provider may still finish a request it already received.
- **Find my code** searches saved submissions by description. Use Refresh my code after syncing new submissions.
- **Courses** opens each subject with longer lessons. The 44 readings in backend/app/prep/readings.txt include ten on Arrays. Each reading has a worked example, exercise and scored check. Older checkpoints retain their identifiers. Adding new lessons can change completion percentages.
- **Coding lab** has 279 catalogue problems. Browse all filters by topic, title, algorithm, difficulty and solved status. Fresh practice uses 54 of these challenges, one per topic and level, with generated cases. The last 12 sets are accessible in the same browser tab. Generated submissions count as practice and do not mark the fixed problem solved.
- **My problems** saves your own text and 1 to 8 input/output cases to the private preparation database. Check your own tests with the same language runners. Attempts and unique example solves count in history. These checks are excluded from mastery. For a suggested solution in the selected language use the optional code coach. Delete from the list to remove a problem. The private table is created on startup. Account deletion clears it.
- Development notes: maintain identical reference logic in authoring/methods.py and backend/app/prep/drill_bank.py when editing the fresh templates. Preserve DRILLS ordering for existing practice IDs. Rebuild via python authoring/portable.py and run tests/test_learning.py from the backend. The optional qa/learning_smoke.py test uses an isolated local database and a simulated answer.

## Professional update

- **Coding lab** shows **Successfully submitted** after all checks pass. Run and failed submissions leave the editor open. For a catalogue problem, choose **Review solution** to see the reference on its sample. Step, play or scrub through the highlighted positions, nodes and state changes. View the code directly in the selected language. Use **Solution analysis** before submitting if you want to study the method first.
- **Time and space** are reviewed separately. The chart describes the reference. The review looks for source matches and signals such as sorting, repeated searches and temporary copies. It explains when a lower bound applies and what extra storage you might avoid. This is a static review, not a proof of arbitrary code or a performance measurement. The result covers the supplied checks only.
- **Public profiles** now opens recent problems in Coding lab. Try **Two Sum**. Sixteen common tasks have built-in practice versions. For other supported IDs the backend can request publicly available statements and examples using only the problem identifier. Restricted content stays restricted. If unavailable or incomplete, supply the missing statement and examples. You can edit and save a copy in My problems. Adapt your input reader to the displayed format. Only the shown local examples are checked. Alternative valid outputs may require editing the examples. This flow does not submit to an external account, award catalogue credit or import a friend's code.
- **Ask my coach** can review a saved attempt, show an excerpt with line numbers, use the first recorded failure on new catalogue submissions and suggest a lesson and related questions. Try “Why did my Peak traffic submission fail?” or “Compare my last two attempts at binary search.” If only metadata exists, attach the solution in Submissions. A configured provider may receive the question, recent study context, account analytics, excerpts and examples. Keep private information out of code and chat. If the provider is unavailable, the local review uses available history and course material. It cannot answer every subject. The coach is for study. It has no administrative actions and uses the signed-in account for access. Filtering can make mistakes.
- **Skill games** has 13 activities. **Debug Bench** asks for a faulty line and a fix. **Incident Room** uses logs to practise diagnosis and communication. **Cache Planner** checks your memory allocation against the best valid combination. Complete three cases to save the average. A score of 80 earns a star. These scores appear in Profile and in the PDF. The old Algorithm Quest shortcut has been retired.

## Adaptive practice

See [free cloud compiler setup](FREE-COMPILER.md) for the hosted service and Render deployment. With no cloud provider configured, **Start-With-Compilers.cmd** is the optional local Docker launcher. A configured remote compiler receives the submitted source and test data. An active job invitation may restrict available languages.

In **Coding lab**, Today's practice draws on your role, unfinished problems and imported or local attempts. The last 80 eligible attempts give a general level. Each topic uses up to 20 attempts. Repeated passes on one question cannot by themselves advance your level. All catalogue problems remain accessible. Select cases to run together, add an expected value for a custom test, and save a failed input for another day. Submit checks the exercise's own test suite. Run is for experiments.

**Attempts** include wrong answers. **Unique solves** count an accepted problem ID once, including personal and public examples. Local example checks are labelled separately. A practice copy is a distinct problem. Find my code searches your saved sources directly. Ask my coach can retrieve the corresponding stored code and first failing case from your account without waiting for a manual index rebuild. A metadata-only platform import has no source until you attach it. MongoDB stores account information and the existing practice database stores attempts and user cases.

**Review solution → Play trace reconstruction** asks you to predict values on an algorithm diagram. The **Test design challenge** uses the actual problem cases and the last recorded regression where available. Try to detect every simulated fault with the fewest tests. At least two distinct cases with expected outputs are needed. The 13 Skill games tune difficulty using coding level and recent daily best scores. Saved Sudoku boards retain their difficulty until you start a new one.

Courses include applied workshops and repeatable practice sets. Design studio offers 144 briefs with level filters and review criteria. Both use your current level and keep all material available. Design feedback checks keywords and can miss a valid explanation.

Catalogue references are bundled in all 14 languages. In **My problems** and public example practice, set ENABLE_CODE_COACH=true to opt into generating a suggested solution with the configured LLM. The request button sends the problem and up to four examples to the provider. Review drafts yourself before running them. The app does not auto-execute generated code or guarantee optimality.
