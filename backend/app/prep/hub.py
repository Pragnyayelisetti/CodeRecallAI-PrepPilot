import re, random, json
from .adaptive import plan_for, search_records
from .store import PracticeCase
from .analysis import review_attempt
from .public_practice import prepare, PublicTask
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.db import get_db
from app.auth.dependencies import get_current_user
from app.auth.accounts import sync_workspace
from app.models.submission import SubmissionRecord
from app.models.source_code import SubmissionSourceCode
from app.models.profile import PlatformProfile
from .store import PracticeProblem, prefs, Activity, Event, uid
from .catalog import EXERCISES, BANK, ROLES, TASKS, LANGUAGES, LESSONS, DESIGNS
from .inbox import today, configured, TZ
from .tutor import provider, explain
from .runner import available, execute, review, batch
from . import onlinecompiler as oc
from .solutions import solution_for
from .practice_sets import resolve, new_set

router = APIRouter(prefix="/api/prep")
TAGS = {
    "Arrays": "arrays?|prefix sum|subarray|kadane",
    "Strings": "strings?|palindrome|anagram|substring|character",
    "Hashing": "hash(?:ing| table| map| set)?|map|sets?|two sum|duplicate|frequency|dictionary",
    "Dynamic Programming": "dp|dynamic programming|knapsack|climbing stairs|coin change|house robber|longest common subsequence",
    "Graphs": "graphs?|dfs|bfs|dijkstra|shortest path|islands|topological sort|traversal",
    "Binary Search": "binary search|lower bound|search insert|search in rotated|first and last position",
    "Stacks": "stacks?|parentheses|brackets|next greater|monotonic stack",
    "Queues": "queues?|deque|scheduling|fifo|round robin",
    "Sorting": "sorts?|sorting|merge intervals|sorted",
    "Linked Lists": "linked lists?",
    "Trees": "trees?|bst",
    "Greedy": "greedy",
    "Bit Manipulation": "bit manipulation|bitwise|bitmask",
    "Two Pointers": "two pointers?",
    "Sliding Window": "sliding window",
    "Number Theory": "number theory|sieve|totient|gcd|lcm|primes?",
    "Backtracking": "backtracking|permutations|n queens|graph coloring|hamiltonian",
    "Heaps and Ranges": "heap|priority queue|range quer(?:y|ies)|segment tree|sparse table|fenwick",
    "SQL": "sql|database|join|queries|employees|customers",
    "Statistics": "statistics|probabilit(?:y|ies)|median|mean",
}


def mastery(db, user):
    counts = defaultdict(lambda: [0, 0])
    rows = (
        db.query(
            SubmissionRecord.tags,
            SubmissionRecord.problem_title,
            SubmissionRecord.verdict,
        )
        .filter_by(user_id=user.id)
        .filter(SubmissionRecord.code_source != "example_practice")
        .all()
    )
    tagged = 0
    for tags, title, verdict in rows:
        if verdict in ("OTHER", "TESTING"):
            continue
        basis = " ".join(tags or []) or title
        topics = (
            [tags[0]]
            if tags and len(tags) == 1 and tags[0] in TAGS
            else [
                topic
                for topic, exp in TAGS.items()
                if re.search(r"\b(?:" + exp + r")\b", basis.replace("-", " "), re.I)
            ]
        )
        if topics:
            tagged += 1
        for topic in topics:
            counts[topic][0] += int(verdict in ("ACCEPTED", "OK", "AC"))
            counts[topic][1] += 1
    values = [
        dict(topic=t, accepted=a, total=n, rate=round(100 * a / n))
        for t, (a, n) in counts.items()
    ]
    return sorted(values, key=lambda x: (x["rate"], -x["total"])), tagged, len(rows)


def target(db, user, p):
    active = (
        db.query(Event)
        .filter(
            Event.user_id == user.id,
            Event.status == "active",
            Event.day >= str(today()),
        )
        .order_by(Event.day)
        .all()
    )
    return (
        None
        if p.selected == "personal"
        else next(
            (e for e in active if e.id == p.selected), active[0] if active else None
        )
    )


def focus(db, user, p, event):
    role = event.role if event else p.role
    values, tagged, total = mastery(db, user)
    track = ROLES[role]
    weak = [v["topic"] for v in values if v["rate"] < 70]
    weak.sort(key=lambda t: t not in track)
    topics = list(
        dict.fromkeys(((event.topics or []) if event else []) + weak[:4] + track)
    )
    return role, topics, weak, values, tagged, total


def activity(db, user, kind, item, score=100, notes=""):
    key = dict(user_id=user.id, day=str(today()), kind=kind, item=item)
    a = db.query(Activity).filter_by(**key).first()
    if not a:
        a = Activity(**key, score=score)
        db.add(a)
    else:
        a.score = max(a.score, score)
    if notes:
        a.notes = notes
    db.flush()


def plan(p, event, topics, weak, solved=(), completed_today=(), recommendations=None):
    now = today()
    start = date.fromisoformat(event.added if event else p.start or str(now))
    end = date.fromisoformat(event.day) if event else start + timedelta(days=p.duration)
    if not event and end <= now:
        start += timedelta(days=((now - start).days // p.duration) * p.duration)
        end = start + timedelta(days=p.duration)
    days = (end - now).days
    result = []
    drills = [t for t in topics if t in TASKS]
    priority = [x for x in weak if x in BANK]
    assigned = defaultdict(int)
    cover = (event.topics or []) if event else []
    for i in range(days):
        offset = (now - start).days + i
        t = topics[offset % len(topics)]
        if cover and offset < len(cover):
            t = cover[offset]
        elif weak and i % 3 != 2:
            t = weak[(2 * (i // 3) + i % 3) % len(weak)]
        group = t if t in BANK else drills[i % len(drills)]
        if priority and i % 3 != 2 and not (offset < len(cover) and t in BANK):
            group = priority[(2 * (i // 3) + i % 3) % len(priority)]
        pool = (recommendations or BANK)[group]
        choices = [k for k in pool if k not in solved] or pool
        code = choices[assigned[group] % len(choices)]
        # The lab completion for today should stay visible after a refresh.
        # Keep future slots available for unsolved exercises.
        completed = next((k for k in completed_today if k in BANK[group]), None)
        if not i and completed:
            code = completed
        else:
            assigned[group] += 1
        tasks = []

        def add(kind, item, label, minutes):
            tasks.append(dict(kind=kind, item=item, label=label, minutes=minutes))

        if event or p.mode == "roadmap":
            add("lesson", t, LESSONS[t][0], 10)
        add(
            "code",
            code,
            EXERCISES[code]["title"],
            {"Easy": 20, "Medium": 30, "Hard": 45}[EXERCISES[code]["level"]],
        )
        if p.interests and (offset % 3 == 1 or (i == 0 and days == 1)):
            k = p.interests[(offset // 3) % len(p.interests)]
            index = (offset // (3 * len(p.interests))) % len(DESIGNS[k])
            add("design", k + "|" + str(index), DESIGNS[k][index][0], 15)
        final = days - i
        if final in (1, 3) or offset % 4 == 0:
            add("test", "test", "Timed knowledge test", 18)
        if final in (1, 2) or offset % 4 == 2:
            add(
                "interview",
                "interview",
                ("Final rehearsal" if event and final == 1 else "Technical interview"),
                25,
            )
        result.append(dict(day=str(now + timedelta(days=i)), topic=t, tasks=tasks))
    return result, str(end - timedelta(days=1))


class Settings(BaseModel):
    role: str
    interests: list[str]
    mode: Literal["roadmap", "practice"]
    duration: int = Field(ge=1, le=90)
    selected: str


@router.post("/preferences")
def save(req: Settings, user=Depends(get_current_user), db=Depends(get_db)):
    if req.role not in ROLES or not set(req.interests) <= DESIGNS.keys():
        raise HTTPException(422, "Unknown goal.")
    if (
        req.selected not in ("auto", "personal")
        and not db.query(Event)
        .filter_by(user_id=user.id, id=req.selected, status="active")
        .first()
    ):
        raise HTTPException(422, "Unknown invitation.")
    p = prefs(db, user)
    if (
        req.role != p.role
        or req.duration != p.duration
        or req.mode != p.mode
        or not p.start
    ):
        p.start = str(today())
    for k, v in req.model_dump().items():
        setattr(p, k, v)
    db.commit()
    sync_workspace(db, user)
    return {"saved": True}


def public_event(e):
    return dict(
        id=e.id,
        title=e.title,
        role=e.role,
        day=e.day,
        languages=e.languages,
        topics=e.topics or [],
        kind=e.kind,
        status=e.status,
        gmail=bool(e.source),
    )


@router.get("/home")
def home(user=Depends(get_current_user), db=Depends(get_db)):
    p = prefs(db, user)
    if not p.start:
        p.start = str(today())
        db.commit()
    event = target(db, user, p)
    role, topics, weak, values, tagged, total = focus(db, user, p, event)
    solved = {
        row[0]
        for row in db.query(SubmissionRecord.problem_id).filter_by(
            user_id=user.id, platform="coderecall", verdict="ACCEPTED"
        )
    }
    history = (
        db.query(Activity)
        .filter_by(user_id=user.id)
        .order_by(Activity.day.desc())
        .all()
    )
    completed_today = [
        a.item for a in history if a.day == str(today()) and a.kind == "code"
    ]
    path = plan_for(db, user.id, TAGS, topics, weak, solved, history)
    path["attempts"] = (
        db.query(SubmissionRecord)
        .filter_by(user_id=user.id, platform="coderecall")
        .count()
    )
    path["solved"] = len(solved)
    schedule, end = plan(p, event, topics, weak, solved, completed_today, path["order"])
    if schedule and completed_today:
        # A successful attempt can move a topic above the weakness threshold.
        # Keep credit for the drill even if the role order has just changed.
        drill = next(t for t in schedule[0]["tasks"] if t["kind"] == "code")
        permitted = (event.topics or []) if event else []
        eligible = [
            k
            for k in completed_today
            if k in EXERCISES and (not permitted or EXERCISES[k]["topic"] in permitted)
        ]
        if drill["item"] not in completed_today and eligible and not permitted:
            k = eligible[0]
            drill.update(
                item=k,
                label=EXERCISES[k]["title"],
                minutes={"Easy": 20, "Medium": 30, "Hard": 45}[EXERCISES[k]["level"]],
            )
    dates = set(x.day for x in history)
    streak = 0
    d = today() if str(today()) in dates else today() - timedelta(days=1)
    while str(d) in dates:
        d -= timedelta(days=1)
        streak += 1
    done = [a.kind + "|" + a.item for a in history if a.day == str(today())]
    done.extend(
        "lesson|" + a.item.split("|", 1)[0]
        for a in history
        if a.day == str(today()) and a.kind == "unit"
    )
    lessons = []
    for t, (title, body, example, q, *options) in LESSONS.items():
        random.Random(user.id + t).shuffle(options)
        lessons.append(
            dict(
                topic=t,
                title=title,
                body=body,
                example=example,
                question=q,
                options=options,
            )
        )
    events = (
        db.query(Event)
        .filter(Event.user_id == user.id, Event.status != "dismissed")
        .order_by(Event.day)
        .all()
    )
    tasks = [
        dict(
            id=t,
            topic=v["topic"],
            level=v["level"],
            solved=t in solved,
            title=v["title"],
            algorithm=v.get("algorithm", v["title"]),
            technique=v["method"],
            description=v["desc"],
            sample=v["cases"][0][0],
            expected=v["cases"][0][1],
        )
        for t, v in EXERCISES.items()
    ]
    designs = [
        dict(
            topic=t,
            id=t + "|" + str(i),
            title=d[0],
            level=["Easy", "Medium", "Hard"][(i - 12) % 3] if i >= 12 else "Medium",
            criteria=[
                "Calculate read throughput" if k[0].isdigit() else k.split("|")[0]
                for k in d[2]
            ],
            prompt=d[1],
            draft=next((a.notes for a in history if a.item == t + "|" + str(i)), ""),
        )
        for t, ds in DESIGNS.items()
        for i, d in enumerate(ds)
    ]
    return dict(
        adaptive=path,
        today=str(today()),
        zone=str(TZ),
        roles=list(ROLES),
        coursesByRole=ROLES,
        languages=list(LANGUAGES),
        available=available(),
        cloudCompiler=oc.configured(),
        localCompiler=[name for name in ("C++", "C") if name not in available()],
        coach=provider(),
        preferences=dict(
            role=p.role,
            mode=p.mode,
            interests=p.interests,
            duration=p.duration,
            selected=p.selected,
        ),
        role=role,
        topics=topics,
        weak=weak,
        mastery=values,
        tagged=tagged,
        total=total,
        profiles=db.query(PlatformProfile).filter_by(user_id=user.id).count(),
        plan=schedule,
        end=end,
        events=[public_event(e) for e in events],
        event=public_event(event) if event else None,
        gmail=dict(
            configured=configured(),
            consent=user.gmail_allowed,
            connected=bool(p.refresh) and user.gmail_allowed,
            saved_link=bool(p.refresh),
            scanned=p.scanned,
        ),
        streak=streak,
        dates=sorted(dates)[-90:],
        done=done,
        completed=list(set(x.item for x in history if x.kind == "lesson")),
        lessons=lessons,
        designs=designs,
        tasks=tasks,
        bests={
            g: max(
                [a.score for a in history if a.kind == "game" and a.item == g] or [0]
            )
            for g in (
                "search",
                "stack",
                "debug",
                "incident",
                "cache",
                "route",
                "heap",
                "window",
                "sudoku",
                "nim",
                "brief",
                "pitch",
                "listen",
            )
        },
        recent=[
            dict(day=a.day, score=a.score, kind=a.kind, item=a.item)
            for a in history[:12]
        ],
    )


class Answer(BaseModel):
    item: str = Field(max_length=80)
    answer: str = Field(min_length=1, max_length=6000)


@router.post("/lesson")
def lesson(req: Answer, user=Depends(get_current_user), db=Depends(get_db)):
    if req.item not in LESSONS:
        raise HTTPException(404, "Lesson not found.")
    passed = req.answer == LESSONS[req.item][4]
    if passed:
        activity(db, user, "lesson", req.item)
        db.commit()
    return {"passed": passed}


@router.post("/design")
def design(req: Answer, user=Depends(get_current_user), db=Depends(get_db)):
    record = next(
        (
            d
            for t, ds in DESIGNS.items()
            for i, d in enumerate(ds)
            if req.item == t + "|" + str(i)
        ),
        None,
    )
    if not record or len(req.answer.strip()) < 40:
        raise HTTPException(422, "Explain your design in at least 40 characters.")
    missing = [
        key.split("|")[0]
        for key in record[2]
        if not re.search(key, re.sub(r"(?<=\d),(?=\d)", "", req.answer), re.I)
    ]
    score = round(100 - 100 * len(missing) / len(record[2]))
    activity(db, user, "design", req.item, score, req.answer.strip())
    db.commit()
    return dict(score=score, missing=missing, reference=record[3])


class Game(BaseModel):
    name: Literal[
        "search",
        "stack",
        "debug",
        "incident",
        "cache",
        "route",
        "heap",
        "window",
        "sudoku",
        "nim",
        "brief",
        "pitch",
        "listen",
    ]
    score: int = Field(ge=0, le=100)


@router.post("/game")
def game(req: Game, user=Depends(get_current_user), db=Depends(get_db)):
    activity(db, user, "game", req.name, req.score)
    db.commit()
    return {"saved": True}


@router.get("/compiler")
def compiler(user=Depends(get_current_user)):
    from .compiler import compiler_archive

    return compiler_archive()


class PracticeInputs(BaseModel):
    language: Literal["C++", "C"]
    topic: str


class PersonalCase(BaseModel):
    stdin: str = Field(max_length=4000)
    expected: str = Field(min_length=1, max_length=2000)


class PersonalExercise(BaseModel):
    title: str = Field(min_length=1, max_length=110)
    description: str = Field(min_length=1, max_length=9000)
    cases: list[PersonalCase] = Field(min_length=1, max_length=8)


def personal_view(row):
    return dict(
        id="own-" + row.id,
        personal=True,
        title=row.title,
        topic="My problems",
        description=row.description,
        cases=row.cases,
        expected=row.cases[0]["expected"],
    )


def personal_row(db, user, key):
    row = (
        db.query(PracticeProblem)
        .filter_by(user_id=user.id, id=key.removeprefix("own-"))
        .first()
    )
    if not row:
        raise HTTPException(404, "Problem not found.")
    return row


@router.get("/my-problems")
def my_problems(offset: int = 0, user=Depends(get_current_user), db=Depends(get_db)):
    rows = (
        db.query(PracticeProblem)
        .filter_by(user_id=user.id)
        .order_by(PracticeProblem.created.desc(), PracticeProblem.id.desc())
        .offset(max(offset, 0))
        .limit(13)
        .all()
    )
    return {"items": [personal_view(row) for row in rows[:12]], "more": len(rows) > 12}


@router.post("/my-problems")
def add_problem(
    req: PersonalExercise, user=Depends(get_current_user), db=Depends(get_db)
):
    if (
        not req.title.strip()
        or not req.description.strip()
        or any(not c.expected.strip() for c in req.cases)
    ):
        raise HTTPException(
            422, "Please enter a title, prompt and non-empty expected outputs."
        )
    row = PracticeProblem(
        user_id=user.id,
        title=req.title.strip(),
        description=req.description.strip(),
        cases=[dict(stdin=c.stdin, expected=c.expected.strip()) for c in req.cases],
    )
    db.add(row)
    db.commit()
    return personal_view(row)


@router.delete("/my-problems/{key}")
def delete_problem(key: str, user=Depends(get_current_user), db=Depends(get_db)):
    db.delete(personal_row(db, user, key))
    db.query(PracticeCase).filter_by(user_id=user.id, problem=key).delete()
    db.commit()
    return {"deleted": True}


@router.post("/from-profile")
def from_profile(req: PublicTask, user=Depends(get_current_user)):
    return prepare(req)


def allow_language(user, db, language):
    event = target(db, user, prefs(db, user))
    if language not in LANGUAGES or language not in (
        (event.languages if event else []) or list(LANGUAGES)
    ):
        raise HTTPException(403, "This language is outside the active invitation.")


def allowed(user, db, language, topic):
    allow_language(user, db, language)
    if topic.startswith("own-"):
        return topic, personal_view(personal_row(db, user, topic))
    try:
        return resolve(topic)
    except KeyError:
        raise HTTPException(404, "Unknown task.")


class FreshRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=70)
    level: Literal["Easy", "Medium", "Hard"]


@router.post("/fresh")
def fresh(req: FreshRequest, user=Depends(get_current_user)):
    try:
        return new_set(req.topic, req.level)
    except KeyError:
        raise HTTPException(404, "Choose a coding topic.")


@router.post("/practice-inputs")
def practice_inputs(
    req: PracticeInputs, user=Depends(get_current_user), db=Depends(get_db)
):
    _, spec = allowed(user, db, req.language, req.topic)
    if req.language in available():
        raise HTTPException(409, "Use the configured grading service.")
    if spec.get("personal"):
        return {"inputs": [c["stdin"] for c in spec["cases"]]}
    values = spec["cases"]
    return {
        "inputs": [str(len(a)) + "\n" + " ".join(map(str, a)) + "\n" for a, _ in values]
    }


def local_result(output):
    if len(output) > 8192:
        raise HTTPException(422, "Output too long.")
    lines = output.splitlines(keepends=True)
    return {
        "stdout": "".join(line for line in lines if not line.startswith("TRACE:")),
        "frames": [
            line[6:].strip()[:120] for line in lines if line.startswith("TRACE:")
        ][:40],
    }


class Run(BaseModel):
    practice_id: str = Field(
        default="friend-examples", pattern=r"^friend-", max_length=430
    )
    practice_title: str = Field(default="Public examples", max_length=110)
    examples: list[PersonalCase] | None = Field(None, min_length=1, max_length=8)
    local_outputs: list[str] | None = Field(None, max_length=48)
    topic: str
    language: str
    code: str = Field(min_length=1, max_length=24000)
    action: Literal["run", "submit", "review", "coach"]
    stdin: str = Field(default="", max_length=4000)


def check_personal(req, cases):
    # Use the same isolated runners and language policy. Never award activity
    # for expected outputs supplied by the learner.
    local = req.language in {"C", "C++"} and req.language not in available()
    if req.action == "run":
        cases = [{"stdin": req.stdin}]
    if local and (not req.local_outputs or len(req.local_outputs) != len(cases)):
        raise HTTPException(422, "Run all examples in your browser and retry.")
    if not local and req.local_outputs is not None:
        raise HTTPException(422, "Use the configured runner.")
    packed = (
        batch(
            req.code,
            [c["stdin"] for c in cases],
            req.language,
            [c["expected"] for c in cases],
        )
        if not local and req.action == "submit"
        else None
    )
    for i, case in enumerate(cases):
        out = (
            local_result(req.local_outputs[i])
            if local
            else packed[i]
            if packed
            else execute(req.code, case["stdin"], req.language)
        )
        if req.action == "run":
            return out
        actual = out.get("error", out.get("stdout", ""))
        if "error" in out or actual.strip() != case["expected"]:
            return dict(
                **out,
                accepted=False,
                passed=i,
                count=len(cases),
                failed=i + 1,
                failed_input=case["stdin"],
                expected_output=case["expected"],
                actual=actual,
            )
    return dict(**out, accepted=True, passed=len(cases), count=len(cases))


class PreviewCase(BaseModel):
    stdin: str = Field(max_length=4000)
    expected: str = Field(default="", max_length=2000)


class PreviewBatch(BaseModel):
    language: str
    code: str = Field(min_length=1, max_length=24000)
    cases: list[PreviewCase] = Field(min_length=1, max_length=32)


@router.post("/run-selected")
def run_selected(req: PreviewBatch, user=Depends(get_current_user), db=Depends(get_db)):
    # Explicitly ungraded. Only /run with action=submit can save a submission.
    allow_language(user, db, req.language)
    if not oc.configured():
        raise HTTPException(409, "Reload the page after configuring the compiler.")
    return batch(
        req.code,
        [c.stdin for c in req.cases],
        req.language,
        [c.expected for c in req.cases],
        stop=False,
    )


@router.post("/run")
def run(req: Run, user=Depends(get_current_user), db=Depends(get_db)):
    if req.topic == "public-examples":
        allow_language(user, db, req.language)
        if req.action not in ("run", "submit") or not req.examples:
            raise HTTPException(422, "Provide practice examples.")
        out = check_personal(
            req,
            [dict(stdin=c.stdin, expected=c.expected.strip()) for c in req.examples],
        )
        return save_examples(req, out, req.practice_id, req.practice_title, user, db)
    base, spec = allowed(user, db, req.language, req.topic)
    if spec.get("personal"):
        if req.action not in ("run", "submit"):
            raise HTTPException(422, "Personal problems use your own test cases.")
        return save_examples(
            req, check_personal(req, spec["cases"]), req.topic, spec["title"], user, db
        )
    task = tuple(spec[k] for k in ("title", "desc", "method", "cost", "cases"))
    name, _, method, cost, cases = task
    if req.language != "JavaScript":
        cost = {
            "Interval DP": "Time O(n²) · space O(n) with one rolling row",
            "Circular next greater": "Time O(n) · space O(1)",
            "Root to leaf sum": "Time O(n) · O(1) extra space using the input",
        }.get(spec["algorithm"], cost)
    result = dict(**review(req.code, spec["topic"], base), method=method, cost=cost)
    if req.action in ("review", "submit"):
        result.update(
            reference=solution_for(base, req.language),
            reference_language=req.language,
            steps=spec["frames"],
        )
    if req.action == "coach":
        return explain(req.code, req.language, task)
    if req.action == "review":
        result["analysis"] = review_attempt(
            req.code, req.language, spec, result["reference"], None
        )
        return result
    local = req.language in {"C", "C++"} and req.language not in available()
    if local:
        expected_count = 1 if req.action == "run" else len(cases)
        if not req.local_outputs or len(req.local_outputs) != expected_count:
            raise HTTPException(422, "Run all examples in your browser and retry.")
        result["practice_only"] = True
    elif req.local_outputs is not None:
        raise HTTPException(422, "Use the configured runner.")
    if req.action == "run":
        output = (
            local_result(req.local_outputs[0])
            if local
            else execute(req.code, req.stdin, req.language)
        )
        return {**result, **output}
    passed = 0
    lines = [str(len(arr)) + "\n" + " ".join(map(str, arr)) + "\n" for arr, _ in cases]
    packed = (
        batch(req.code, lines, req.language, [str(expected) for _, expected in cases])
        if not local
        else None
    )
    for i, (arr, expected) in enumerate(cases):
        stdin = str(len(arr)) + "\n" + " ".join(map(str, arr)) + "\n"
        out = (
            local_result(req.local_outputs[i])
            if local
            else packed[i]
            if packed
            else execute(req.code, stdin, req.language)
        )
        ok = "error" not in out and out.get("stdout", "").strip() == str(expected)
        if i == 0:
            result.update(out)
        if not ok:
            result.update(
                failed=i + 1,
                failed_input=stdin,
                expected_output=str(expected),
                actual=out.get("error", out.get("stdout", "")),
            )
            break
        passed += 1
    success = passed == len(cases)
    result["analysis"] = review_attempt(
        req.code, req.language, spec, result["reference"], success
    )
    evidence = dict(version=1, passed=passed, count=len(cases))
    if not success:
        evidence.update(
            case=stdin[:4000],
            wanted=str(expected),
            got=str(result.get("actual", ""))[:180],
        )

    key = uid()
    db.add(
        SubmissionRecord(
            id=user.id + "_lab_" + key,
            user_id=user.id,
            platform="coderecall",
            problem_id=req.topic,
            problem_title=name + (" · Fresh practice" if base != req.topic else ""),
            problem_url="/#code",
            notes=json.dumps(evidence),
            submission_id=key,
            language=req.language,
            verdict="ACCEPTED" if success else "WRONG_ANSWER",
            tags=[spec["topic"]],
            difficulty=spec["level"],
            submitted_at=datetime.now(timezone.utc).isoformat(),
            code=req.code,
            code_source="local_practice" if local else "user_upload",
        )
    )
    db.flush()
    db.add(
        SubmissionSourceCode(
            user_id=user.id,
            submission_id=user.id + "_lab_" + key,
            language=req.language,
            source_code=req.code,
        )
    )
    if success:
        activity(db, user, "code", req.topic)
    db.commit()
    return dict(
        **result, passed=passed, count=len(cases), accepted=success, submission_id=key
    )


@router.get("/academy")
def academy(user=Depends(get_current_user), db=Depends(get_db)):
    from .academy import catalogue

    rows = (
        db.query(Activity)
        .filter(Activity.user_id == user.id, Activity.kind.in_(["unit", "project"]))
        .order_by(Activity.day)
        .all()
    )
    return {
        "courses": catalogue(),
        "passed": list({a.item for a in rows if a.kind == "unit"}),
        "projects": {a.item: a.notes for a in rows if a.kind == "project"},
    }


class StudyAnswer(BaseModel):
    key: str = Field(max_length=175)
    value: str = Field(min_length=1, max_length=5000)


@router.post("/unit")
def unit(req: StudyAnswer, user=Depends(get_current_user), db=Depends(get_db)):
    from .academy import CHECKS

    if req.key not in CHECKS:
        raise HTTPException(404, "Unknown module.")
    expected, explanation = CHECKS[req.key]
    answer = req.value.strip()
    if re.fullmatch(r"-?[0-9]{1,18}", answer):
        answer = str(int(answer))
    ok = answer == expected
    if ok:
        activity(db, user, "unit", req.key)
        db.commit()
    return {"passed": ok, "explanation": explanation, "correct": expected}


@router.post("/course-project")
def project(req: StudyAnswer, user=Depends(get_current_user), db=Depends(get_db)):
    from .academy import COURSES

    if req.key not in COURSES or len(req.value.strip()) < 60:
        raise HTTPException(
            422, "Include your approach, example and a test in at least 60 characters."
        )
    activity(db, user, "project", req.key, notes=req.value.strip())
    db.commit()
    return {"saved": True}


# Personal test suites and answer history are scoped to the active account.
class PracticeContext(BaseModel):
    topic: str = Field(min_length=1, max_length=430)


class SavedCase(PracticeContext):
    stdin: str = Field(max_length=4000)
    expected: str = Field(default="", max_length=2000)


@router.post("/cases")
def cases_for(req: PracticeContext, user=Depends(get_current_user), db=Depends(get_db)):
    k = req.topic
    examples = []
    if k.startswith("own-"):
        personal_row(db, user, k)
    elif not k.startswith("friend-"):
        try:
            _, spec = resolve(k)
        except KeyError:
            raise HTTPException(404, "Unknown problem")
        examples = [
            dict(stdin=f"{len(a)}\n" + " ".join(map(str, a)) + "\n", expected=str(b))
            for a, b in spec["cases"]
        ]
    history = (
        db.query(SubmissionRecord)
        .filter_by(user_id=user.id, platform="coderecall", problem_id=k)
        .order_by(SubmissionRecord.submitted_at.desc())
    )
    recent = []
    for r in history.limit(25):
        try:
            meta = json.loads(r.notes or "{}")
        except (ValueError, TypeError):
            meta = {}
        recent.append(
            dict(
                id=r.id,
                date=r.submitted_at,
                verdict=r.verdict,
                language=r.language,
                passed=meta.get("passed"),
                count=meta.get("count"),
                stdin=meta.get("case"),
                expected=meta.get("wanted"),
                got=meta.get("got"),
            )
        )
    saved = (
        db.query(PracticeCase)
        .filter_by(user_id=user.id, problem=k)
        .order_by(PracticeCase.created.desc())
        .all()
    )
    return dict(
        examples=examples,
        saved=[dict(id=c.id, stdin=c.stdin, expected=c.expected) for c in saved],
        history=recent,
        total=history.count(),
    )


@router.post("/save-case")
def save_case(req: SavedCase, user=Depends(get_current_user), db=Depends(get_db)):
    k = req.topic
    if k.startswith("own-"):
        personal_row(db, user, k)
    elif not k.startswith("friend-"):
        try:
            resolve(k)
        except KeyError:
            raise HTTPException(404, "Unknown problem")
    rows = db.query(PracticeCase).filter_by(user_id=user.id, problem=k)
    row = rows.filter_by(stdin=req.stdin).first()
    if not row:
        if rows.count() >= 20:
            raise HTTPException(422, "Remove a saved case before adding another.")
        row = PracticeCase(user_id=user.id, problem=k, stdin=req.stdin)
        db.add(row)
    row.expected = req.expected.strip()
    db.commit()
    return dict(saved=True)


@router.delete("/cases/{key}")
def remove_case(key: str, user=Depends(get_current_user), db=Depends(get_db)):
    if not db.query(PracticeCase).filter_by(user_id=user.id, id=key).delete():
        raise HTTPException(404, "Saved case not found")
    db.commit()
    return {"removed": True}


class FindRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)


@router.post("/find")
def find(req: FindRequest, user=Depends(get_current_user), db=Depends(get_db)):
    return {"items": search_records(db, user.id, req.query)}


@router.post("/source")
def source_copy(
    req: PracticeContext, user=Depends(get_current_user), db=Depends(get_db)
):
    row = db.query(SubmissionRecord).filter_by(id=req.topic, user_id=user.id).first()
    if not row:
        raise HTTPException(404, "No saved submission")
    source = (
        db.query(SubmissionSourceCode)
        .filter_by(user_id=user.id, submission_id=row.id)
        .first()
    )
    return {
        "code": source.source_code
        if source
        else row.code
        if row.has_source_code
        else "",
        "language": row.language,
    }


def save_examples(req, out, key, title, user, db):
    if req.action != "submit":
        return out
    sid = uid()
    pk = user.id + "_lab_" + sid
    evidence = dict(version=1, count=out["count"], passed=out["passed"], examples=True)
    if not out["accepted"]:
        evidence.update(
            case=out["failed_input"],
            wanted=out["expected_output"],
            got=str(out["actual"])[:600],
        )
    db.add(
        SubmissionRecord(
            id=pk,
            user_id=user.id,
            platform="coderecall",
            problem_id=key,
            problem_title=title,
            problem_url="/#code",
            submission_id=sid,
            language=req.language,
            verdict="ACCEPTED" if out["accepted"] else "WRONG_ANSWER",
            tags=[],
            difficulty="Practice",
            submitted_at=datetime.now(timezone.utc).isoformat(),
            code=req.code,
            code_source="example_practice",
            notes=json.dumps(evidence),
        )
    )
    db.flush()
    db.add(
        SubmissionSourceCode(
            user_id=user.id,
            submission_id=pk,
            language=req.language,
            source_code=req.code,
        )
    )
    if out["accepted"]:
        activity(db, user, "example", key)
    db.commit()
    return dict(**out, submission_id=sid, examples_only=True)


class Audit(PracticeContext):
    mode: Literal["audit", "trace"] = "audit"
    score: int = Field(ge=0, le=100)


@router.post("/audit")
def audit(req: Audit, user=Depends(get_current_user), db=Depends(get_db)):
    if req.topic.startswith("own-"):
        personal_row(db, user, req.topic)
    elif not req.topic.startswith("friend-"):
        try:
            resolve(req.topic)
        except KeyError:
            raise HTTPException(404, "Problem unavailable")
    activity(db, user, req.mode, req.topic, req.score)
    db.commit()
    return {"saved": True}


class Revision(BaseModel):
    topic: str = Field(min_length=1, max_length=80)
    level: Literal["Easy", "Medium", "Hard"]
    avoid: list[str] = Field(default_factory=list, max_length=12)


@router.post("/revision")
def revision(req: Revision, user=Depends(get_current_user), db=Depends(get_db)):
    """Sample fresh cases and interleave conceptual checks without recording completion."""
    from .academy import COURSES

    if req.topic not in COURSES:
        raise HTTPException(404, "Unknown course.")
    done = {
        x.item for x in db.query(Activity.item).filter_by(user_id=user.id, kind="unit")
    }
    pool = COURSES[req.topic]["units"][:]
    random.shuffle(pool)

    def rank(unit):
        return (
            unit["key"] in req.avoid,
            unit["key"] in done,
            unit.get(
                "level",
                "Hard"
                if unit.get("workshop")
                else "Easy"
                if unit.get("reading")
                else "Medium",
            )
            != req.level,
        )

    items = []
    for u in sorted(pool, key=rank)[: {"Easy": 5, "Medium": 6, "Hard": 8}[req.level]]:
        item = {
            k: u[k] for k in ("key", "title", "question", "options", "task") if k in u
        }
        if u.get("task"):
            t = EXERCISES[u["task"]]
            index = random.randrange(1, len(t["cases"]))
            arr, _ = t["cases"][index]
            item.update(question=t["desc"], values=arr, index=index)
        else:
            item["options"] = random.sample(u["options"], len(u["options"]))
        items.append(item)
    return items


class ReviewAnswer(StudyAnswer):
    index: int | None = Field(None, ge=1, le=64)


@router.post("/revision-check")
def revision_check(req: ReviewAnswer, user=Depends(get_current_user)):
    from .academy import COURSES, CHECKS

    if req.key not in CHECKS:
        raise HTTPException(404, "Unknown question")
    answer, why = CHECKS[req.key]
    if req.index is not None:
        course = COURSES[req.key.split("|", 1)[0]]
        unit = next(u for u in course["units"] if u["key"] == req.key)
        spec = EXERCISES.get(unit.get("task"))
        if not spec or req.index >= len(spec["cases"]):
            raise HTTPException(422, "Choose another case.")
        answer = str(spec["cases"][req.index][1])
        why = spec["method"] + " " + spec["cost"]
    return dict(passed=req.value.strip() == answer, correct=answer, explanation=why)


class ExampleDraft(PersonalExercise):
    language: str


@router.post("/example-draft")
def example_draft(
    req: ExampleDraft, user=Depends(get_current_user), db=Depends(get_db)
):
    allow_language(user, db, req.language)
    if not provider():
        raise HTTPException(503, "Enable the optional code coach first.")
    from .tutor import draft_for

    return draft_for(req)
