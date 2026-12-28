"""Account-scoped, reproducible progress analysis. No LLM, uploads or saved PDFs."""

from collections import Counter
from datetime import datetime, timedelta, timezone
from io import BytesIO
from statistics import mean
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.utils import simpleSplit
from .catalog import BANK, EXERCISES, ROLES
from .inbox import TZ

INK = "#161A39"
MUTED = "#535E77"
BLUE = "#5444C5"
GREEN = "#087767"
AMBER = "#A65314"
LIGHT = "#F1F3FB"
LINE = "#DFE4F2"
WHITE = "#FFFFFF"
W, H = A4
names = {
    "coderecall": "Coding lab",
    "codeforces": "Codeforces",
    "leetcode": "LeetCode",
    "codechef": "CodeChef",
    "atcoder": "AtCoder",
}
games = {
    "search": "Binary Hunt",
    "stack": "Stack Sprint",
    "heap": "Heap Rescue",
    "route": "Route Relay",
    "window": "Power Window",
    "debug": "Debug Bench",
    "incident": "Incident Room",
    "cache": "Cache Planner",
    "sudoku": "Sudoku",
    "nim": "Nim",
    "pitch": "Pitch Practice",
    "listen": "Listening Lab",
    "brief": "Reply Challenge",
}
OK = {"ACCEPTED", "AC", "OK"}


def quantity(n, unit):
    return f"{n} {unit}" + ("" if n == 1 else "s")


def clean(text):
    return " ".join(str(text).split()).encode("cp1252", "replace").decode("cp1252")


def date_key(v):
    try:
        d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
        if not d.tzinfo:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(TZ).date()
    except (ValueError, TypeError, OverflowError):
        return None


def ratio(a, n):
    return f"{round(100 * a / n)}%" if n else "—"


def analyse(data, role, today, scheduled):
    subs = data["submissions"]
    dates = [today - timedelta(days=i) for i in range(13, -1, -1)]
    totals = Counter()
    accepted = Counter()
    solved = set()
    failed = Counter()
    langs = Counter()
    difficulty = Counter()
    passes = Counter()
    for s in subs:
        day = date_key(s["date"])
        totals[day] += 1
        good = s["verdict"] in OK
        accepted[day] += int(good)
        langs[s["language"]] += 1
        if s["platform"] == "coderecall":
            title = s["problem"]
            if good:
                solved.add(title)
            else:
                failed[title] += 1
            difficulty[s["difficulty"]] += 1
            passes[s["difficulty"]] += int(good)

    def week(items):
        return sum(accepted[d] for d in items), sum(totals[d] for d in items)

    this = week(dates[-7:])
    prev = week(dates[:7])
    trend = f"Last 7 days   {this[0]}/{this[1]} accepted     •     Previous 7 days   {prev[0]}/{prev[1]}"
    if min(this[1], prev[1]) >= 3:
        delta = 100 * (this[0] / this[1] - prev[0] / prev[1])
        trend += f"     •     {delta:+.1f} percentage points"
    elif this[1] == prev[1] == 0:
        trend = (
            "No dated submissions in the last 14 days. Start with one untimed problem."
        )
    else:
        trend += "     •     More attempts needed for a trend"
    bytopic = sorted(
        data["topics"],
        key=lambda t: (t["total"] < 3, t["rate"], -t["total"], t["topic"]),
    )
    weak = [t for t in bytopic if t["total"] >= 3 and t["rate"] < 70]
    strong = sorted(
        [t for t in bytopic if t["total"] >= 3 and t["rate"] >= 80],
        key=lambda x: (-x["rate"], -x["total"]),
    )
    active = {a["day"] for a in data["activity"]}
    d = today if str(today) in active else today - timedelta(days=1)
    streak = 0
    while str(d) in active:
        streak += 1
        d -= timedelta(days=1)

    def unique(*kinds):
        return {a["item"] for a in data["activity"] if a["kind"] in kinds}

    scores = {}
    for a in data["activity"]:
        if a["kind"] == "game":
            key = a["item"]
            scores[key] = max(scores.get(key, 0), a["score"])
    # Alternate a weak topic with role coverage. Prefer failed, still-unsolved exercises.
    weaklabs = [x["topic"] for x in weak if x["topic"] in BANK]
    order = list(
        dict.fromkeys(
            [x for x in scheduled if x in BANK]
            + weaklabs
            + [x for x in ROLES.get(role, []) if x in BANK]
            + [x["topic"] for x in bytopic if x["topic"] in BANK]
            + list(BANK)
        )
    )
    plan = []
    choices = []
    for i in range(3):
        topic = order[[0, 1, 0][i]]
        group = [
            EXERCISES[k] for k in BANK[topic] if EXERCISES[k]["title"] not in choices
        ]
        group.sort(key=lambda x: (x["title"] in solved, -failed[x["title"]]))
        item = group[0]
        title = item["title"]
        choices.append(title)
        verb = "Review" if title in solved else "Retry" if failed[title] else "Solve"
        plan.append(
            (f"{verb} {title}", f"{topic}  /  {item['algorithm']}  /  {item['level']}")
        )
    mocknotes = []
    for kind in ("test", "interview"):
        rows = [r for r in data["rounds"] if r["kind"] == kind]
        finished = [r for r in rows if r["status"] == "completed"]
        avg = round(mean(x["score"] for x in finished)) if finished else None
        mocknotes.append(
            dict(
                count=len(rows),
                completed=len(finished),
                mean=avg,
                last=finished[0]["score"] if finished else None,
                flags=sum(r["violations"] for r in rows),
                answered=sum(r["answered"] for r in finished),
                questions=sum(r["questions"] for r in finished),
            )
        )
    primary = order[0]
    plan.insert(
        2,
        (
            "Explain your approach",
            f"Pitch Practice  /  Explain {choices[0]} and one edge case in 60 seconds.",
        ),
    )
    plan.insert(
        4,
        (
            "Take a timed knowledge test",
            f"Mock rounds  /  Review missed questions in {primary} and write a counterexample.",
        ),
    )
    plan.append(
        (
            "Practise a technical interview",
            f"{role}  /  State your assumptions, complexity and a test case aloud.",
        )
    )
    plan.append(
        (
            "Retest without hints",
            f"Redo {choices[0]} from memory. Compare your time and failed cases.",
        )
    )
    return dict(
        total=len(subs),
        accepted=sum(accepted.values()),
        solved=sum(x["solved"] for x in data["platforms"]),
        streak=streak,
        active=sum(str(k) in active for k in dates[-7:]),
        dates=dates,
        totals=totals,
        hits=accepted,
        trend=trend,
        topics=bytopic,
        weak=weak,
        strong=strong,
        langs=langs,
        levels=difficulty,
        passes=passes,
        projects=len(unique("project")),
        modules=len(unique("unit", "lesson")),
        design=len(unique("design")),
        games=scores,
        rounds=mocknotes,
        plan=plan,
        primary=primary,
        repeat=sum(n for title, n in failed.items() if title not in solved),
        pending=sum(x not in solved for x in failed),
    )


class Sheet:
    def __init__(self, today, sample):
        self.buf = BytesIO()
        self.c = Canvas(self.buf, pagesize=A4, pageCompression=1)
        self.c.setTitle("CodeRecall | Progress report")
        self.c.setAuthor("CodeRecall")
        self.date = today.strftime("%d %b %Y")
        self.sample = sample
        self.page = 0

    def box(self, x, y, w, h, color=LIGHT, r=8):
        self.c.setFillColor(HexColor(color))
        self.c.roundRect(x, H - y - h, w, h, min(r, w / 2, h / 2), fill=1, stroke=0)

    def text(self, x, y, s, size=10, b=False, col=INK, span=0, right=False):
        font = "Helvetica-Bold" if b else "Helvetica"
        s = clean(s)
        if span and stringWidth(s, font, size) > span:
            while s and stringWidth(s + "...", font, size) > span:
                s = s[:-1]
            s += "..."
        self.c.setFillColor(HexColor(col))
        self.c.setFont(font, size)
        (self.c.drawRightString if right else self.c.drawString)(x, H - y, s)

    def paragraph(self, x, y, s, width=480, size=10, limit=3, col=MUTED):
        lines = simpleSplit(clean(s), "Helvetica", size, width)
        for i, line in enumerate(lines[:limit]):
            if i == limit - 1 and len(lines) > limit:
                line += "..."
            self.text(x, y + 14 * i, line, size, col=col, span=width)

    def bar(self, x, y, w, pct, color=BLUE, h=6):
        self.box(x, y, w, h, LINE)
        if pct:
            self.box(x, y, w * min(100, max(0, pct)) / 100, h, color)

    def start(self, kicker, title):
        if self.page:
            self.c.showPage()
        self.page += 1
        t = self.text
        self.box(37, 29, 26, 26, BLUE, 7)
        t(41, 46, "</>", 12, True, WHITE)
        t(72, 47, "CodeRecall", 16, True)
        t(
            557,
            45,
            ("SAMPLE DATA    /    " if self.sample else "") + self.date,
            9,
            True,
            MUTED,
            right=True,
        )
        self.box(38, 68, 519, 1, LINE)
        t(38, 93, kicker.upper(), 9, True, BLUE)
        t(37, 124, title, 25, True)
        self.box(38, 792, 519, 1, LINE)
        t(
            38,
            811,
            "CodeRecall   /   "
            + ("Illustrative sample" if self.sample else "Personal progress report"),
            8,
            True,
            MUTED,
        )
        t(557, 811, f"{self.page:02d}", 9, True, BLUE, right=True)

    def section(self, y, title, hint=""):
        self.text(38, y, title, 14, True)
        if hint:
            self.text(557, y, hint, 8.5, False, MUTED, right=True)

    def end(self):
        self.c.save()
        return self.buf.getvalue()


def build_report(data, name, role, today, scheduled=(), sample=False):
    a = analyse(data, role, today, scheduled)
    sheet = Sheet(today, sample)
    t, box, bar, sec, para = (
        sheet.text,
        sheet.box,
        sheet.bar,
        sheet.section,
        sheet.paragraph,
    )
    sheet.start("01   /   Practice overview", "Your progress report")
    safe_name = clean(name)
    if "?" in safe_name or not safe_name:
        safe_name = "Learner"
    t(39, 147, safe_name, 11, True, INK, 245)
    t(557, 147, role, 10, True, BLUE, 236, True)
    box(38, 166, 519, 86, INK, 13)
    for j, (key, value) in enumerate(
        [
            ("SUBMISSIONS", a["total"]),
            ("SOLVED", a["solved"]),
            ("ACCEPTED", ratio(a["accepted"], a["total"])),
            ("STREAK", quantity(a["streak"], "day")),
        ]
    ):
        x = 53 + 127 * j
        if j:
            box(x - 12, 184, 1, 48, "#43476B")
        t(x, 193, key, 8, True, "#C2C9F7")
        t(x, 226, value, 20, True, WHITE, 112)
    sec(282, "Coding activity", "14 days   /   " + str(TZ))
    box(38, 297, 519, 163, "#F7F8FC")
    peak = max([a["totals"][d] for d in a["dates"]] + [1])
    for j, d in enumerate(a["dates"]):
        x = 58 + j * 35.5
        count = a["totals"][d]
        height = 83 * count / peak
        if count:
            box(x, 409 - height, 19, height, "#B5B9DD", 3)
            if a["hits"][d]:
                box(
                    x,
                    409 - 83 * a["hits"][d] / peak,
                    19,
                    83 * a["hits"][d] / peak,
                    BLUE,
                    2,
                )
            t(x + 17, 402 - height, count, 8, True, INK, 32, True)
        else:
            box(x, 407, 19, 2, LINE)
        t(x + 14, 423, d.strftime("%d"), 8, False, MUTED, right=True)
    t(
        53,
        444,
        a["dates"][0].strftime("%d %b") + "  –  " + today.strftime("%d %b"),
        9,
        True,
        INK,
    )
    box(360, 437, 8, 8, BLUE)
    t(374, 444, "Accepted", 9, False, MUTED)
    box(438, 437, 8, 8, "#B5B9DD")
    t(452, 444, "Other attempts", 9, False, MUTED)
    t(40, 480, a["trend"], 9.5, True, BLUE, 512)
    sec(514, "Platform breakdown", "All recorded submissions")
    for x, h in [
        (39, "PLATFORM"),
        (218, "TRIED"),
        (296, "ACCEPTED"),
        (382, "SOLVED"),
        (557, "ACCEPTANCE"),
    ]:
        t(x, 537, h, 8, True, MUTED, right=x != 39)
    platforms = sorted(data["platforms"], key=lambda r: -r["attempts"])
    for i, row in enumerate(platforms[:6]):
        y = 560 + 22 * i
        t(39, y, names.get(row["platform"], row["platform"]), 10, True, INK, 136)
        for x, k in [(218, "attempts"), (296, "accepted"), (382, "solved")]:
            t(x, y, row[k], 10, False, INK, 63, True)
        bar(413, y - 7, 92, row["rate"], GREEN)
        t(557, y, ratio(row["accepted"], row["attempts"]), 10, True, GREEN, right=True)
    box(38, 692, 519, 73, "#F1EFFD")
    t(51, 712, "What the numbers suggest", 10, True, BLUE)
    if not a["total"]:
        note = "Start with one easy problem and write down a failing test before reading its solution. After three attempts on a topic, this report can identify an initial pattern."
    elif a["pending"]:
        note = f"You have {quantity(a['pending'], 'unsolved lab problem')} after {quantity(a['repeat'], 'failed attempt')}. Reproduce the first failing input, change one assumption, then submit again without looking at the solution."
    else:
        note = f"Your most used language is {a['langs'].most_common(1)[0][0]}. Try a new {a['primary']} problem in that language. Predict the time complexity before running it and compare your approach with the walkthrough."
    para(51, 730, note, 493, 9.6, 3)
    t(
        38,
        781,
        "Solved counts distinct problems per platform. A problem solved on two platforms counts twice.",
        8.4,
        False,
        MUTED,
    )
    sheet.start("02   /   Skill analysis", "Where to focus")
    top = a["topics"]

    def topic_table(rows, y):
        for x, label in [
            (39, "TOPIC"),
            (209, "ACCEPTED"),
            (415, "RATE"),
            (442, "SIGNAL"),
        ]:
            t(x, y, label, 8, True, MUTED, right=x in (209, 415))
        for i, r in enumerate(rows):
            yy = y + 24 + 23 * i
            signal, color = (
                ("Early data", MUTED)
                if r["total"] < 3
                else ("Revisit", AMBER)
                if r["rate"] < 70
                else ("Strength", GREEN)
                if r["rate"] >= 80
                else ("Build fluency", BLUE)
            )
            t(39, yy, r["topic"], 10, True, INK, 123)
            t(209, yy, f"{r['accepted']}/{r['total']}", 9.6, False, INK, 66, True)
            bar(230, yy - 7, 135, r["rate"], color)
            t(415, yy, str(r["rate"]) + "%", 10, True, INK, right=True)
            t(442, yy, signal, 9.5, True, color)

    topic_table(top[:8], 154)
    if not top:
        box(38, 170, 519, 102)
        t(54, 196, "No topic history yet", 13, True, BLUE)
        para(
            54,
            219,
            "Connect a coding profile or submit in the Coding lab. Repeated attempts reveal more than a single result. Start with "
            + a["primary"]
            + " and review your topic breakdown after three attempts.",
            480,
        )
    elif len(top) < 6:
        y = 182 + len(top) * 23
        box(38, y, 519, 63, LIGHT)
        t(52, y + 20, "Try next", 10, True, BLUE)
        para(
            52,
            y + 38,
            "Open Coding lab and choose "
            + a["primary"]
            + ". Test a boundary input and a repeated value, then explain why your approach handles both.",
            489,
            9.5,
            2,
        )
    para(
        39,
        362,
        "Minimum 3 attempts per signal. Below 70% suggests revision, 70–79% suggests more practice and 80% or above indicates a strength. A tagged submission may appear under several topics.",
        516,
        9,
        2,
    )
    box(38, 394, 519, 74, "#F5F7FD")
    for j, (arr, heading, empty, col) in enumerate(
        [
            (a["weak"], "First priority", "No established gap yet", AMBER),
            (a["strong"], "Strongest result", "More evidence needed", GREEN),
        ]
    ):
        x = 52 + j * 256
        t(x, 413, heading, 9.5, True, col)
        t(x, 435, arr[0]["topic"] if arr else empty, 12, True, INK, 238)
        t(
            x,
            454,
            f"{arr[0]['accepted']} accepted in {arr[0]['total']} attempts"
            if arr
            else "Keep testing unfamiliar examples.",
            9,
            False,
            MUTED,
        )
    sec(502, "Mock rounds", "Completed rounds determine averages")
    for i, r in enumerate(a["rounds"]):
        x = 38 + i * 265
        box(x, 518, 254, 115, LIGHT, 10)
        t(x + 13, 539, ["Knowledge tests", "Technical interviews"][i], 11, True)
        t(
            x + 13,
            566,
            (str(r["mean"]) + "%") if r["mean"] is not None else "—",
            20,
            True,
            BLUE,
        )
        t(
            x + 83,
            562,
            "mean accuracy" if i == 0 else "mean rubric score",
            9,
            False,
            MUTED,
        )
        latest = str(r["last"]) + "%" if r["last"] is not None else "—"
        t(
            x + 13,
            588,
            f"{r['completed']}/{r['count']} completed    •    Latest {latest}",
            9.2,
            True,
        )
        t(
            x + 13,
            610,
            f"{r['answered']}/{r['questions']} answered    •    {quantity(r['flags'], 'flag')}",
            9.1,
            False,
            MUTED,
        )
    para(
        38,
        651,
        "Interview scores use answer length and rubric keyword coverage. Flags include all started rounds and can be triggered by detection errors. Review them in context.",
        513,
        9,
        2,
    )
    sec(704, "Coding lab by difficulty", "Accepted submissions / attempts")
    for j, level in enumerate(["Easy", "Medium", "Hard"]):
        x = 38 + 176 * j
        box(x, 719, 166, 54, "#F1EFFD")
        t(x + 11, 739, level, 10, True, BLUE)
        t(
            x + 11,
            758,
            f"{a['passes'][level]} / {a['levels'][level]}    •    "
            + ratio(a["passes"][level], a["levels"][level]),
            10,
            True,
        )
    sheet.start("03   /   Personal practice plan", "Your next seven days")
    source = (
        "Scheduled topics"
        if any(k in BANK for k in scheduled)
        else "Topic history"
        if any(x["topic"] in BANK for x in a["weak"])
        else "Role preferences"
    )
    box(38, 143, 519, 62, INK, 10)
    t(52, 163, source.upper(), 8.5, True, "#BDB9FF")
    t(52, 188, a["primary"], 15, True, WHITE, 253)
    t(
        544,
        178,
        f"{quantity(a['active'], 'active learning day')} in the last week",
        10,
        True,
        WHITE,
        245,
        True,
    )
    for i, (title, detail) in enumerate(a["plan"]):
        y = 222 + i * 50
        box(38, y, 42, 38, "#F0EEFC")
        t(48, y + 14, "DAY", 8, True, BLUE)
        t(47, y + 30, f"{i + 1:02}", 13, True, BLUE)
        t(93, y + 13, title, 11, True, INK, 453)
        t(93, y + 30, detail, 9.4, False, MUTED, 460)
        if i < 6:
            box(93, y + 42, 462, 0.6, LINE)
    sec(595, "Learning and games", "Unique milestones")
    for j, (title, value) in enumerate(
        [
            ("Modules", a["modules"]),
            ("Projects saved", a["projects"]),
            ("Design briefs", a["design"]),
            (
                "Stars earned",
                str(sum(a["games"].get(k, 0) >= 80 for k in games)) + " / 13",
            ),
        ]
    ):
        x = 38 + j * 131.5
        box(x, 610, 124, 52, LIGHT)
        t(x + 10, 628, title, 9, True, MUTED)
        t(x + 10, 650, value, 14, True)
    scores = a["games"]
    for i, (k, label) in enumerate(games.items()):
        x = 39 + 176 * (i // 5)
        y = 682 + 18 * (i % 5)
        t(x, y, label, 9.5, False, INK)
        t(
            x + 152,
            y,
            (str(scores[k]) + "%") if k in scores else "—",
            9,
            True,
            GREEN if scores.get(k, 0) >= 80 else MUTED,
            right=True,
        )
    t(
        38,
        777,
        "Game values are personal bests. A star requires 80 or more. A dash means there is no result yet.",
        8.6,
        False,
        MUTED,
    )
    # Include the full topic list and language counts without squeezing earlier pages.
    remaining = top[8:]
    for i in range(0, len(remaining), 23):
        sheet.start("Details   /   All time", "More topics")
        topic_table(remaining[i : i + 23], 164)
    langrows = a["langs"].most_common()
    if langrows or data["rounds"]:
        for i in range(0, max(1, len(langrows)), 15):
            sheet.start("Details   /   All time", "Language breakdown")
            items = langrows[i : i + 15]
            t(
                38,
                152,
                "Ranked by submission count. Each row includes correct and unsuccessful attempts.",
                10,
                False,
                MUTED,
            )
            if not langrows:
                t(
                    39,
                    216,
                    "No coding submissions yet. Your mock results appear below.",
                    10,
                    False,
                    MUTED,
                )
            t(39, 182, "LANGUAGE", 8, True, MUTED)
            t(335, 182, "SHARE OF ATTEMPTS", 8, True, MUTED)
            t(554, 182, "ACCEPTED / TRIED", 8, True, MUTED, right=True)
            counts = Counter(
                x["language"] for x in data["submissions"] if x["verdict"] in OK
            )
            for j, (language, count) in enumerate(items):
                y = 209 + 25 * j
                t(39, y, language, 10, True, INK, 165)
                bar(207, y - 7, 155, 100 * count / a["total"])
                t(420, y, ratio(count, a["total"]), 10, True, BLUE, right=True)
                t(554, y, f"{counts[language]} / {count}", 10, True, INK, right=True)
            if i == 0 and len(items) <= 6:
                box(38, 368, 519, 71, "#EDF7F6")
                t(
                    52,
                    387,
                    "Next mock   /   Change from the previous completed round",
                    10,
                    True,
                    GREEN,
                )
                prompts = []
                for label, kind in zip(("Test", "Interview"), ("test", "interview")):
                    history = [
                        r["score"]
                        for r in data["rounds"]
                        if r["kind"] == kind and r["status"] == "completed"
                    ]
                    delta = (history[0] - history[1]) if len(history) > 1 else None
                    summary = (
                        f"{label} {delta:+} points" if delta is not None else label
                    )
                    if not history:
                        suggestion = "Complete a timed round to establish a baseline."
                    elif label == "Test":
                        suggestion = (
                            "Review each missed concept and solve a fresh example."
                            if history[0] < 80
                            else "Add a harder topic and check for timing mistakes."
                        )
                    else:
                        suggestion = (
                            "Give one decision, its trade-off and a measurable result."
                            if history[0] < 80
                            else "Defend your approach against a difficult follow-up."
                        )
                    prompts.append(summary + "   /   " + suggestion)
                for j, prompt in enumerate(prompts):
                    t(52, 407 + 16 * j, prompt, 9.5, False, INK, 490)
            if i == 0 and len(items) < 10:
                sec(469, "Latest mock results", "Most recent first")
                if not data["rounds"]:
                    para(
                        39,
                        498,
                        "Your mock history will appear here after you start a test or interview. A completed round establishes the first score for comparison.",
                        500,
                    )
                for j, r in enumerate(data["rounds"][:6]):
                    y = 497 + 24 * j
                    dt = date_key(r["date"])
                    t(39, y, dt.strftime("%d %b %Y") if dt else "—", 9.4, False, MUTED)
                    t(
                        141,
                        y,
                        "Interview" if r["kind"] == "interview" else "Test",
                        10,
                        True,
                    )
                    t(255, y, str(r["status"]).capitalize(), 9.5, False, INK, 112)
                    t(
                        430,
                        y,
                        str(r["score"]) + "%" if r["status"] == "completed" else "—",
                        10,
                        True,
                        BLUE,
                        right=True,
                    )
                    t(
                        554,
                        y,
                        quantity(r["violations"], "flag"),
                        9.5,
                        False,
                        MUTED,
                        right=True,
                    )
            box(38, 670, 519, 105, "#F1EFFD")
            t(52, 693, "How to read this report", 11, True, BLUE)
            local = sum(s["grading"] == "Browser practice" for s in data["submissions"])
            para(
                52,
                714,
                f"This includes {quantity(local, 'browser-graded attempt')}. Imported records depend on the latest sync. The streak counts consecutive local learning days ending today or yesterday. Percentages describe your recorded practice and do not predict interview outcomes.",
                484,
                9.5,
                4,
            )
    return sheet.end()
