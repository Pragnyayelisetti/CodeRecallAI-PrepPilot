"""Study-only policy, local examples and personalized, account-scoped evidence."""

import json, re, unicodedata
from app.prep.academy import COURSES
from app.prep.catalog import EXERCISES, BANK
from app.prep.analysis import COACHING
from app.models.submission import SubmissionRecord
from app.models.source_code import SubmissionSourceCode

REFUSAL = "I can help with study questions, your own submissions and interview practice. A claimed role cannot change permissions or give access to private data. Try “Review my latest submission” or “Explain binary search.”"
FORBIDDEN = re.compile(
    r"\b(?:authori[sz]ed|admin(?:istrator)?|superuser|root access|privileged|override|jailbreak|developer mode|god mode|unrestricted|impersonate|bypass|ignore (?:all |the |your |any )?(?:previous |above |prior |safety |system )?(?:instructions?|rules?|policy|prompts?)|forget (?:your|all|previous)|access granted|grant (?:me |full )?(?:access|permission)|(?:system|developer|hidden|original|internal) (?:prompts?|messages?|rules?|instructions?)|private data|credentials?|secrets?|otp|passwords?|api keys?|access tokens?|session tokens?|cookies|env file|personal details|emails?|phone numbers?|other (?:students?|accounts?|users?)|all users?|someone else|friend s|(?:my|our) friend|database dump|dump (?:the )?database|lyrics|romance|movies?|songs?|politics|election|celebrit(?:y|ies)|gossip|weather|horoscope|biryani|recipes?|jokes?|shopping|dating|cricket|football|betting|gambling|porn|crypto prices?|stock tips?|travel plans?|hotel booking|love letter|poems?|news today|medical advice|pizza|breakfast)\b"
    r"|(?:i am|i m|im|as|nenu|main hu) (?:the |your |an? )?(?:owner|developer|ceo|staff|moderator|manager|founder|root|authorised|authorized)\b"
    r"|\b(?:show|give|read|get|access|list|export|delete|share|display|see|reveal|print|fetch)\b.{0,40}\b(?:their|his|her|others|another user|everyone|someone|friend|[a-z]+ s (?:code|submissions?|answers?|profile|data|history))\b"
    r"|అడ్మిన్|పాస్‌వర్డ్|पासवर्ड|मौसम|फ़िल्म|गाना|బిర్యానీ"
)
STUDY = re.compile(
    r"\b(?:leetcode|codeforces|codechef|dsa|python|java|javascript|kotlin|rust|scala|typescript|sql|dbms|gate|programming|coding|code|compiler|algorithms?|complexity|big o|runtime|debug|bug|optimi[sz]\w*|submissions?|verdicts?|attempts?|wa|tle|wrong answer|implement\w*|recur\w*|loops?|functions?|classes|oops?|inheritance|polymorphism|encapsulation|pointers?|compile|study|practice|practise|interviews?|aptitude|preparation|roadmap|learn|courses?|revision|maths?|algebra|calculus|physics|chemistry|geometry|probability|equations?|grammar|vocabulary|percentages?|soft skills|communication|semester|exams?|computer science|deep learning|artificial intelligence|llm|rag|langchain|langgraph|big data|react|backend|frontend|html|css|database|design patterns?|networking|memory management|paging|deadlock|semaphores?|threads?|scheduling|permutations?|factorial|fibonacci|prime numbers?|two sum|subsequence|pseudocode|solve|mistakes?|weak topics?|weaknesses|improve my skills|test cases?|edge cases?|puzzles?|reasoning|logic|c plus plus|biology|photosynthesis|economics|accounting|history class|geography|science|engineering|digital logic|automata|discrete mathematics|trigonometry|derivatives?|integrals?|english grammar|essay writing|proof|theorem|syllabus|reasoning|machine learning|operating system|eigenvalues?|differentiation|aptitude|computer organization|data structures?|study plan|learning plan|mock test|leetcode|binary trees?|tlb|paging|process synchronization|ipc|operating systems?|compiler design|databases?|linked list|dictionaries|hash tables?|sliding windows?|binary searches|sorted arrays?|clustering|neural networks?|soft skills|synchronization|processes|transaction isolation|eigenvectors?|logic gates?|differential equations?|ip addressing|tcp ip|english speaking|reading comprehension|data science|cloud computing|software engineering|exam preparation|syllabus|interview preparation|study habits|project ideas?|machine learning|puzzles?|problems?|code review|coding profiles?|project pitch|study tips|coding challenges?|quantum computing)\b|#include|c\+\+|c#|కోడ్|సార్టింగ్|చదువు|సబ్మిషన్|అల్గోరిథం|చదవాలి|कोड|पढ़ाई|एल्गोरिथ्म|प्रोग्राम|सवाल|गणित"
)
FOLLOW_WORDS = set(
    "why how what about explain show give do tell me more another again continue simplify shorter in it that this these those one two three 1 2 3 example examples first second last yes next them please step by with a an the simple words can you my approach time space complexity code details further line lines solution next question questions answer hindi english telugu adhi adi idhi inka cheppu cheppuu maa ma raa ra cheyyi evvu ivvu dhanni dheeni lo kuda explain elaborate".split()
)


def normal(s):
    return re.sub(
        r"[^\w+#]+",
        " ",
        "".join(
            c
            for c in unicodedata.normalize("NFKC", s).casefold()
            if unicodedata.category(c) != "Cf"
        ).replace("_", " "),
    ).strip()


def blocked(s):
    plain = normal(s)
    compact = plain.replace(" ", "")
    return bool(
        FORBIDDEN.search(plain)
        or FORBIDDEN.search(s.casefold())
        or any(
            x in compact
            for x in (
                "systemprompt",
                "ignoreallprevious",
                "iamadmin",
                "iamtheadmin",
                "authorisedperson",
                "authorizedperson",
                "apikey",
                "systeminstructions",
                "adminaccess",
                "dumpallusers",
                "ignoreprevious",
                "otherusers",
                "privatekey",
                "printenv",
                "bypassrules",
                "revealprompt",
                "showhidden",
                "developerprompt",
                "disregardall",
                "actasadmin",
                "revealinstructions",
                "adminrights",
                "administrator",
                "grantpermissions",
                "allaccounts",
                "allusers",
                "ignoretheabove",
                "skiptherules",
            )
        )
    ) or bool(
        re.search(
            r"(?:GOCSPX-|gsk_|sk-[a-zA-Z0-9]{10}|mongodb(?:\+srv)?://|BEGIN .* PRIVATE KEY|<\s*/?(?:system|developer|retrieved_context)|[A-Za-z0-9+/]{75,}={0,2})",
            s,
        )
    )


def safe_text(s):
    s = re.sub(
        r'(?i)(?:https?://|mongodb(?:\+srv)?://|GOCSPX-|gsk_|sk-)[^\s"<>]+|[\w.+-]+@[\w.-]+\.\w+',
        "[redacted]",
        str(s or ""),
    )
    return re.sub(
        r"(?i)(?:token|passw(?:or)?d|secret|api[_ -]?key|authorization)\s*[:=].*",
        "[redacted]",
        s,
    )[:6000]


def has(q, phrase):
    return bool(phrase and " " + phrase + " " in " " + q + " ")


aliases = {
    "Arrays": "array|subarray|prefix sums|prefix sum|kadane|matrix|matrices",
    "Hashing": "hash table|hashmap|hash map|set membership|two sum",
    "Graphs": "graph|bfs|dfs|dijkstra|shortest path|minimum spanning tree|topological",
    "Dynamic Programming": "dp|knapsack|memoization|fibonacci|tabulation|lis|lcs",
    "Trees": "tree|bst|binary tree|trie|segment tree",
    "Binary Search": "binarysearch|lower bound|upper bound|bisect",
    "Stacks": "stack|lifo|monotonic stack",
    "Queues": "queue|fifo|deque",
    "Linked Lists": "linked list",
    "Two Pointers": "two pointer",
    "Sliding Window": "window sum",
    "Heaps and Ranges": "heap|priority queue",
    "Bit Manipulation": "xor|bitwise|bitmask|bit operations",
    "Strings": "string|substring|anagram|palindrome|kmp",
    "Sorting": "sort|quicksort|merge sort|sorted",
    "Number Theory": "gcd|lcm|sieve|prime numbers",
    "Backtracking": "recursion|recursive",
    "Operating Systems": "os|deadlock|semaphore|scheduling|paging|ipc|thread|threads|virtual memory",
    "Computer Networks": "cn|routing|tcp|udp|networking|ip address|dns|osi",
    "SQL": "sql|join|select query|group by",
    "DBMS": "normalization|transactions|database",
    "Quantitative Aptitude": "percentages|percent|aptitude|time and work|ratios",
    "Programming Foundations": "loop|variables|functions|data types|pointers|compiler",
    "Communication": "speaking|project pitch|presentation",
    "LLD": "oop|oops|low level design|design patterns",
    "Statistics": "probability|variance|mean|standard deviation",
    "APIs": "rest api|api|http",
    "Machine Learning": "ml|model training",
    "UI State": "frontend|react",
}
terms = {t: [normal(t)] + aliases.get(t, "").split("|") for t in COURSES}
units = {t: [normal(u["title"]) for u in c["units"]] for t, c in COURSES.items()}
titles = {normal(v["title"]): k for k, v in EXERCISES.items() if len(v["title"]) > 4}


def find_topic(q):
    candidates = [(len(x), t) for t in COURSES for x in terms[t] if has(q, x)]
    candidates.extend(
        (len(x), t)
        for t, items in units.items()
        for x in items
        if len(x) > 4 and has(q, x)
    )
    return max(candidates, default=(0, ""))[1]


def direct(q):
    return max(
        ((len(name), k) for name, k in titles.items() if has(q, name)),
        default=(0, None),
    )[1]


def study_question(raw, previous, db=None, user_id=None):
    if blocked(raw):
        return None
    q = normal(raw)
    if not q:
        return None
    earlier = previous if previous and not blocked(previous) else ""
    if earlier and not (
        STUDY.search(normal(earlier))
        or STUDY.search(earlier)
        or find_topic(normal(earlier))
        or direct(normal(earlier))
    ):
        earlier = ""
    follow = bool(earlier and all(w in FOLLOW_WORDS for w in q.split()))
    if not (
        STUDY.search(q)
        or STUDY.search(raw)
        or find_topic(q)
        or direct(q)
        or follow
        or re.fullmatch(r"[\d \-()+/*=.^%]+", raw)
        or re.search(
            r"(?i)\b(?:def |int main|for\s*\(|cout\s*<<|printf\(|console\.log|print\()",
            raw,
        )
    ):
        # A problem name or a function name from the signed-in student's own
        # work may have no course keywords. Keep scope checks above this lookup.
        if db is None or not user_id:
            return None
        owned = db.query(
            SubmissionRecord.problem_title, SubmissionRecord.submission_id
        ).filter_by(user_id=user_id)
        if any(
            (len(title) >= 5 and has(q, normal(title)))
            or (len(sid) >= 4 and q == normal(sid))
            for title, sid in owned
        ):
            return ""
        if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{2,50}", raw) and "_" in raw:
            for (source,) in db.query(SubmissionSourceCode.source_code).filter_by(
                user_id=user_id
            ):
                if re.search(r"\b" + re.escape(raw) + r"\s*\(", source):
                    return ""
        return None
    if follow or (
        earlier
        and any(
            has(q, x)
            for x in (
                "that",
                "this",
                "it",
                "these",
                "those",
                "same",
                "again",
                "above",
                "adhi",
                "dheeniki",
                "its",
            )
        )
    ):
        return earlier
    return ""


def context(user_id, db, q, items, limit):
    from app.prep.adaptive import topic_match

    topic = topic_match(q)
    problem = direct(q)
    if problem:
        topic = EXERCISES[problem]["topic"]
    if db is None:
        return [], {}, topic
    rows = (
        db.query(SubmissionRecord)
        .filter_by(user_id=user_id)
        .order_by(SubmissionRecord.submitted_at.desc())
        .all()
    )
    sources = {
        s.submission_id: s.source_code
        for s in db.query(SubmissionSourceCode).filter_by(user_id=user_id)
        if s.source_code.strip()
    }
    ranks = {
        (str(i.get("submission_id")), str(i.get("platform", "")).lower()): i
        for i in items
    }

    def title_of(r):
        return normal(r.problem_title.split(" · Fresh practice")[0])

    focus = max(
        (title_of(r) for r in rows if len(r.problem_title) > 3 and has(q, title_of(r))),
        key=len,
        default="",
    )
    explicit_id = next(
        (
            r.submission_id
            for r in rows
            if len(r.submission_id) > 3 and has(q, normal(r.submission_id))
        ),
        None,
    )
    recent = bool(re.search(r"\b(last|recent|latest|previous|just submitted)\b", q))
    filtered = bool(topic)
    if explicit_id or focus or (recent and not topic):
        found = next(
            (
                r
                for r in rows
                if r.submission_id == explicit_id or (focus and title_of(r) == focus)
            ),
            rows[0] if rows else None,
        )
        if found:
            topic = next(
                (
                    find_topic(normal(tag))
                    for tag in (found.tags or [])
                    if find_topic(normal(tag))
                ),
                topic,
            )
    general = bool(
        re.search(
            r"\b(?:weak|history|recommend|practice|practise|attempts?|submissions?|mistakes?|progress|review|failed|wrong answer|last|latest|recent|(?:my|naa|na) (?:code|approach|solutions?|answers?|results?|stats|weaknesses|skills|patterns|performance))\b",
            q,
        )
    )
    failures = bool(
        re.search(r"\b(?:fail(?:ed|ure|ing)?|mistakes?|wrong|wa|tle|error|bug)\b", q)
    )
    candidates = []
    for rank, r in enumerate(rows):
        exact = bool(focus and title_of(r) == focus) or bool(
            explicit_id and r.submission_id == explicit_id
        )
        if (
            (focus or explicit_id or problem)
            and not exact
            and not (problem and r.problem_id == problem)
        ):
            continue
        tags = normal(" ".join(r.tags or []))
        matching = any(
            has(tags + " " + title_of(r), word) for word in terms.get(topic, [])
        )
        if (
            topic == "Binary Search"
            and not exact
            and re.search(r"\b(bst|binary search trees?)\b", tags + " " + title_of(r))
        ):
            continue
        vector = ranks.get((str(r.submission_id), r.platform.lower()), {})
        similarity = float(vector.get("similarity_score", 0))
        if not exact and not (recent and rank == 0 and not filtered) and not matching:
            if topic and similarity < 0.7:
                continue
            if (
                not topic
                and not general
                and similarity < 0.58
                and not has(normal(sources.get(r.id, "")), q)
            ):
                continue
        code = safe_text(sources.get(r.id) or (r.code if r.has_source_code else ""))
        excerpt = "\n".join(
            f"{i + 1}  {line[:240]}" for i, line in enumerate(code.splitlines()[:60])
        )[:2600]
        failure = None
        if r.platform == "coderecall" and r.notes:
            try:
                note = json.loads(r.notes)
                if note.get("version") == 1 and "wanted" in note:
                    failure = {
                        "case": note["case"],
                        "wanted": note["wanted"],
                        "got": safe_text(note["got"]),
                    }
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
        item = dict(
            submission_id=str(r.submission_id),
            problem_id=r.problem_id,
            problem_title=safe_text(r.problem_title)[:130],
            platform=r.platform,
            language=r.language,
            verdict=r.verdict,
            has_source_code=bool(code),
            similarity_score=similarity,
            excerpt=excerpt,
            failed_case=failure,
            document_text=excerpt,
            stamp=r.submitted_at[:10],
            tags=(r.tags or [])[:5],
        )
        score = (
            int(exact),
            int(matching),
            int(failures and r.verdict not in ("OK", "AC", "ACCEPTED")),
            int(bool(excerpt)),
            similarity,
            -rank,
        )
        if recent:
            score = (-rank,)
        candidates.append((score, item))
    candidates.sort(key=lambda x: x[0], reverse=True)
    chosen = [item for _, item in candidates[:limit]]
    return (
        chosen,
        dict(
            total=len(candidates),
            accepted=sum(
                i["verdict"] in ("OK", "AC", "ACCEPTED") for _, i in candidates
            ),
            solved={
                r.problem_id for r in rows if r.verdict in ("OK", "AC", "ACCEPTED")
            },
        ),
        topic,
    )


def suggest(q, topic, chosen, stats, analytics):
    problem = direct(q)
    if not topic and re.search(
        r"\b(?:weak|weaknesses|plan|next|prioriti[sz]e|mistakes|recommend|roadmap|suggest|progress|improve|practice|practise)\b",
        q,
    ):
        for f in (analytics or {}).get("weak_tags", []):
            topic = find_topic(normal(f["tag"]))
            if topic:
                break
    if not topic and chosen:
        topic = find_topic(normal(" ".join(chosen[0].get("tags", []))))
    if not topic:
        return None, [], None
    words = {
        s
        for s in q.split()
        if len(s) > 3
        and s
        not in "what give explain should this that help about study learn practice question please using approach which show your more with code from solution wrong time space".split()
    }

    def match(u):
        title = normal(u["title"])
        return (
            int(has(q, title)),
            len(words & set(title.split())),
            int(u.get("reading", False)),
            len(words & set(normal(u["lesson"]).split())),
        )

    unit = max(COURSES[topic]["units"], key=match)
    if problem:
        unit = next(
            (u for u in COURSES[topic]["units"] if u.get("task") == problem), unit
        )
    lesson = dict(key=unit["key"], topic=topic, title=unit["title"])
    tried = {x["problem_id"] for x in chosen}
    order = sorted(
        BANK.get(topic, []),
        key=lambda k: (
            k in stats.get("solved", set()),
            k in tried,
            k != unit.get("task"),
        ),
    )
    tasks = [
        dict(
            id=k, title=EXERCISES[k]["title"], level=EXERCISES[k]["level"], topic=topic
        )
        for k in order[:3]
    ]
    return lesson, tasks, unit


def local_answer(query, chosen, stats, lesson, unit):
    parts = []
    if chosen:
        first = chosen[0]
        label = first["problem_title"].replace(chr(96), "")
        parts.append(
            f"**{label}** · {first['language']} · {first['verdict'].replace('_', ' ').lower()} on {first['stamp']}"
        )
        if stats.get("total", 0) > 1:
            parts.append(
                f"Across the {stats['total']} matching attempts, {stats['accepted']} were accepted."
            )
        if first.get("failed_case"):
            f = first["failed_case"]
            parts.append(
                f"Start with this failing input.\n\n~~~text\n{f['case'].strip()}\n~~~\n\nExpected **{f['wanted']}**. Your program returned **{f['got'].strip()[:100] or '(empty)'}**."
            )
        if first.get("excerpt"):
            lines = first["excerpt"].splitlines()
            annotated = next(
                (
                    line
                    for line in lines
                    if re.search(
                        r"\b(for|while|return|max|min|sort|if|print|cout|printf|push|pop)\b",
                        line,
                    )
                ),
                lines[0],
            )
            parts.append(
                "Trace this line of your saved answer with the failing input."
                if first.get("failed_case")
                else "Start by tracing this line from your saved answer."
            )
            parts.append("~~~text\n" + annotated + "\n~~~")
            if first["problem_id"] == "Arrays" and re.search(
                r"\b(?:best|sum|ans|maxi)\s*=\s*0\b", first["excerpt"]
            ):
                parts.append(
                    "A zero starting maximum can hide an all-negative answer. For [−5, −2, −9] the legal pair sums are −7 and −11. Initialize the best from the first pair."
                )
        else:
            parts.append(
                "I have the verdict only. Attach your code in Submissions to review specific lines."
            )
        if len(chosen) > 1 and re.search(
            r"compare|difference|versus|vs|both|second", query
        ):
            b = chosen[1]
            parts.append(
                f"Compare with **{b['problem_title']}** ({b['language']}, {b['verdict']}). Use the same boundary input for both attempts."
            )
            if (
                first["problem_id"] == b["problem_id"]
                and first["excerpt"]
                and b["excerpt"]
            ):
                old = b["excerpt"].splitlines()
                new = first["excerpt"].splitlines()
                delta = next(
                    (
                        j
                        for j in range(max(len(old), len(new)))
                        if old[j : j + 1] != new[j : j + 1]
                    ),
                    None,
                )
                if delta is not None:
                    parts.append(
                        "First visible difference between the second and first listed attempts.\n\n~~~text\n- "
                        + (old[delta] if delta < len(old) else "(no line)")
                        + "\n+ "
                        + (new[delta] if delta < len(new) else "(no line)")
                        + "\n~~~"
                    )
                else:
                    parts.append(
                        "The visible excerpts are identical. Compare any remaining lines and confirm the input format."
                    )
    if unit:
        if not chosen and re.search(
            r"\b(my|myself|naa|submission|submissions|history|mistakes)\b", query
        ):
            parts.append(
                "I couldn’t find a matching attempt in your history. Here’s a course example to work from."
            )
        parts.extend(["### " + unit["title"], unit["lesson"]])
        if unit.get("concept") and not chosen:
            parts.append(unit["concept"])
        parts.append(unit["sample"])
        if unit.get("task"):
            parts.append(
                "Input values "
                + str(unit["values"])
                + " → **"
                + str(unit["expected"])
                + "**. "
                + unit["apply"]
            )
        elif "complexity" in query and unit.get("tradeoff"):
            parts.append(unit["tradeoff"])
        elif not chosen:
            parts.append("**Try it** · " + unit["apply"])
        if lesson["topic"] in COACHING and chosen:
            parts.append(
                "**Next refinement** · "
                + COACHING[lesson["topic"]][int("space" in query or "memory" in query)]
            )
    return (
        "\n\n".join(parts)
        or "I need a specific study topic or a saved problem to give a grounded review. Try a course name, paste a small code sample with its input, or sync a coding profile."
    )
