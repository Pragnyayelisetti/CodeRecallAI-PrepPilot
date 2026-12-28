"""Personal recommendations from the learner's own history. No user-scored examples affect difficulty."""

import re, hashlib
from collections import defaultdict
from app.models.submission import SubmissionRecord
from .catalog import BANK, EXERCISES

LEVELS = ["Easy", "Medium", "Hard"]
OK = {"OK", "AC", "ACCEPTED"}


def weight(diff):
    s = str(diff or "").lower()
    if s.isdecimal():
        return 2 if int(s) >= 1700 else 1 if int(s) >= 1200 else 0
    return {"easy": 0, "medium": 1, "hard": 2}.get(s, 1)


def estimate(rows):
    if not rows:
        return 0
    successes = {key for key, passed, _ in rows if passed}
    strong = {key for key, passed, value in rows if passed and value >= 1}
    rate = (sum(1 for _, passed, _ in rows if passed) + 1) / (len(rows) + 2)
    if len(strong) >= 6 and rate >= 0.72:
        return 2
    if len(successes) >= 3 and rate >= 0.54:
        return 1
    return 0


def plan_for(db, uid, tags, topics, weak, solved, history):
    query = (
        db.query(
            SubmissionRecord.platform,
            SubmissionRecord.problem_id,
            SubmissionRecord.tags,
            SubmissionRecord.problem_title,
            SubmissionRecord.verdict,
            SubmissionRecord.difficulty,
            SubmissionRecord.code_source,
        )
        .filter_by(user_id=uid)
        .order_by(SubmissionRecord.submitted_at.desc(), SubmissionRecord.id.desc())
    )
    recent = []
    per = defaultdict(list)
    tried = set()
    failures = set()
    for platform, key, labels, title, verdict, diff, source in query:
        if verdict in ("OTHER", "TESTING") or source == "example_practice":
            continue
        if platform == "coderecall":
            tried.add(key)
            if verdict not in OK:
                failures.add(key)
        obs = ((platform, key), verdict in OK, weight(diff))
        if len(recent) < 80:
            recent.append(obs)
        text = (" ".join(labels or []) or title).replace("-", " ")
        for t, pat in tags.items():
            if t not in BANK or len(per[t]) >= 20:
                continue
            if re.search(r"\b(?:" + pat + r")\b", text, re.I) and not (
                t == "Binary Search" and re.search(r"binary search tree", text, re.I)
            ):
                per[t].append(obs)
    level = estimate(recent)
    prior = list(dict.fromkeys(t for t in [*weak, *topics, *BANK] if t in BANK))
    by_topic = {}
    selected = []
    ordering = {}
    for t in prior:
        obs = per[t]
        index = estimate(obs) if len(obs) >= 3 else (0 if t in weak else level)
        if len(obs) >= 3 and not any(x[1] for x in obs[:3]):
            index = max(0, index - 1)
        target = LEVELS[index]

        def rank(k):
            diff = LEVELS.index(EXERCISES[k]["level"])
            tie = hashlib.sha256((uid + "|" + k).encode()).hexdigest() if recent else ""
            return (
                k in solved,
                abs(index - diff),
                k not in failures,
                k in tried,
                diff,
                tie,
            )

        pool = sorted(BANK[t], key=rank)
        ordering[t] = pool
        k = pool[0]
        n = len(obs)
        ac = sum(v[1] for v in obs)
        why = (
            f"{ac} of your last {n} attempts passed here."
            if n
            else "Based on your current role and overall experience."
        )
        if k in failures and k not in solved:
            why = "Retry an unsolved attempt. " + why
        by_topic[t] = dict(level=target, count=n, passed=ac, reason=why)
        if k not in solved and len(selected) < 4:
            selected.append(k)
    scores = defaultdict(list)
    for a in sorted(history, key=lambda a: a.day, reverse=True):
        if a.kind == "game" and len(scores[a.item]) < 3:
            scores[a.item].append(a.score)
    levels = {}
    for k, values in scores.items():
        avg = sum(values) / len(values)
        levels[k] = (
            min(2, level + 1 if len(values) < 2 else 2)
            if avg >= 80
            else max(0, level - 1)
            if avg < 50
            else level
        )
    return dict(
        level=LEVELS[level],
        index=level,
        evidence=len(recent),
        perTopic=by_topic,
        selected=selected,
        order=ordering,
        gameLevels=levels,
    )


def topic_match(q):
    """Map natural language to a concept, keeping ordered search distinct from BSTs."""
    from app.rag.study import find_topic, normal

    q = normal(q)
    if re.search(r"\b(bst|binary search trees?)\b", q):
        return "Trees"
    return find_topic(q)


SIGNALS = {
    "Binary Search": r"\b(bisect(?:_left|_right)?|binary_?search(?!tree)|lower_bound|upper_bound)\b|\b(?:mid|middle)\s*(?::=|=).{0,80}(?:>>\s*1|/{1,2}\s*2)",
    "Dynamic Programming": r"\b(?:dp|memo|tabulation|lru_cache)\b",
    "Graphs": r"\b(?:adj|dijkstra|bfs|dfs|indegree)\b",
    "Hashing": r"\b(?:hashmap|unordered_map|unordered_set|dict|hashset|set|map)\b",
    "Sorting": r"\b(?:sort|sorted|qsort)\s*\(",
    "Sliding Window": r"\b(?:window|windowSum|window_sum)\b",
    "Stacks": r"\b(?:stack|pop_back)\b",
    "Trees": r"\b(?:TreeNode|leftChild|inorder|preorder|postorder)\b",
}


def search_records(db, user_id, query, limit=40):
    from app.rag.study import normal, terms, has, safe_text
    from app.models.source_code import SubmissionSourceCode

    q = normal(query)
    concept = topic_match(q)
    stop = set(
        "how did i do my implement implemented the in find get a an and with explain on from solutions solution code using me show for approach what of submissions submission latest previous accepted wrong answer answers recent failed attempts earlier all last search please can you solve used use solved function examples".split()
    )
    words = set(q.split()) - stop
    if (
        not words
        and not concept
        and not re.search(
            r"\b(latest|recent|last|failed|accepted|wrong|all|submissions?)\b", q
        )
    ):
        return []
    db_rows = (
        db.query(SubmissionRecord)
        .filter_by(user_id=user_id)
        .order_by(SubmissionRecord.submitted_at.desc())
    )
    code_map = {
        s.submission_id: s.source_code
        for s in db.query(SubmissionSourceCode).filter_by(user_id=user_id)
        if s.source_code.strip()
    }
    hits = []
    for i, r in enumerate(db_rows):
        title = normal(r.problem_title)
        tags = normal(" ".join(r.tags or []))
        code = code_map.get(r.id) or (r.code if r.has_source_code else "")
        if not code:
            continue
        if ("failed" in q or "wrong answer" in q) and r.verdict in OK:
            continue
        if "accepted" in q and r.verdict not in OK:
            continue
        is_tree = bool(re.search(r"\b(?:bst|binary search tree)\b", title + " " + tags))
        pattern = SIGNALS.get(concept)
        signal = re.search(pattern, code, re.I) if pattern else None
        tag = any(has(tags, p) for p in terms.get(concept, []))
        named = any(has(title, p) for p in terms.get(concept, []))
        if concept == "Binary Search" and is_tree and not (signal and tag):
            continue
        if re.search(r"\b(bst|binary search trees?)\b", q) and not is_tree:
            continue
        exact = (
            has(q, title)
            and len(title) > 3
            or normal(r.submission_id) == q
            or q == normal(r.problem_id)
        )
        overlap = len(
            words & set((title + " " + tags + " " + normal(r.language)).split())
        )
        src_words = set(normal(code[:24000]).split())
        matches = words & src_words
        score = (
            100 * exact
            + 24 * tag
            + 20 * named
            + 28 * bool(signal)
            + 10 * overlap
            + min(len(matches), 5) * 4
        )
        if concept and not (tag or named or signal or exact):
            continue
        if (
            not concept
            and words
            and not exact
            and overlap + len(matches) < max(1, len(words) // 2)
        ):
            continue
        reason = (
            "Matched the problem title or ID"
            if exact
            else "Found an implementation pattern"
            if signal
            else "Matched your topic tags"
            if tag
            else "Matched the problem title"
            if named or overlap
            else "Matched your source code"
            if matches
            else "From your submission history"
        )
        selected = (
            code.count("\n", 0, signal.start())
            if signal
            else next(
                (
                    j
                    for j, line in enumerate(code.splitlines())
                    if words & set(normal(line).split())
                ),
                0,
            )
        )
        hits.append((score, -i, r, code, selected, reason))
    hits.sort(key=lambda x: x[:2], reverse=True)
    out = []
    for _, _, r, code, line, reason in hits[:limit]:
        first = max(0, line - 2)
        out.append(
            dict(
                id=r.id,
                submission=r.submission_id,
                title=r.problem_title,
                language=r.language,
                platform=r.platform,
                date=r.submitted_at[:10],
                verdict=r.verdict,
                reason=reason,
                start=first + 1,
                line=line + 1,
                snippet="\n".join(
                    l[:230] for l in code.splitlines()[first : first + 7]
                ),
                tags=(r.tags or [])[:5],
                task=r.problem_id
                if r.platform == "coderecall" and r.problem_id in EXERCISES
                else None,
            )
        )
    return out
