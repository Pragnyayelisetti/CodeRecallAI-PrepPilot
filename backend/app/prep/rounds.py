"""Topic-aware written and spoken question banks. Answers remain server-side."""

import random
from .catalog import LESSONS, BANK, EXERCISES

# Each concept is a concrete decision with a distinct rationale.
KNOWLEDGE = {
    "SQL": [
        (
            "Keep unmatched left rows",
            "LEFT JOIN",
            "An unmatched right row contributes NULLs.",
        ),
        ("Filter grouped results", "HAVING", "Groups exist after aggregation."),
        (
            "Count unique buyers",
            "COUNT(DISTINCT buyer)",
            "Separate orders may share a buyer.",
        ),
        (
            "Combine rows and retain duplicates",
            "UNION ALL",
            "UNION removes duplicates.",
        ),
        ("Prevent orphan references", "Foreign key", "The parent key must exist."),
        ("Undo an uncommitted transaction", "ROLLBACK", "Discard its writes."),
        (
            "Assign distinct positions in an ordering",
            "ROW_NUMBER",
            "It numbers each row.",
        ),
        ("Test for a missing value", "IS NULL", "Equality with NULL is unknown."),
        ("Keep only matching pairs", "INNER JOIN", "Both keys must match."),
        (
            "Enforce distinct signup emails",
            "Unique constraint",
            "The database rejects duplicate keys.",
        ),
        (
            "Inspect a chosen query plan",
            "EXPLAIN",
            "Review scans and joins before tuning.",
        ),
        (
            "Choose the first available non-null fallback",
            "COALESCE",
            "Values are inspected from left to right.",
        ),
    ],
    "Statistics": [
        (
            "Measure the center despite extreme salaries",
            "Median",
            "A rank resists large outliers.",
        ),
        ("Measure the most common category", "Mode", "Count each category."),
        (
            "Average squared distance from the population mean",
            "Variance",
            "Squaring prevents cancellation.",
        ),
        (
            "Describe spread in the original units using variance",
            "Standard deviation",
            "Take the square root.",
        ),
        (
            "Estimate linear association on a scale from −1 to 1",
            "Pearson correlation",
            "Standardize the covariance.",
        ),
        ("Average absolute forecast error", "MAE", "Average the absolute residuals."),
        (
            "Find the share of predicted positives that are correct",
            "Precision",
            "Divide true positives by all positive predictions.",
        ),
        (
            "Find the share of actual positives detected",
            "Recall",
            "Divide true positives by actual positives.",
        ),
        (
            "Identify the middle half of a dataset by its width",
            "Interquartile range",
            "Subtract the first quartile from the third.",
        ),
        (
            "Summarize a continuous distribution with bins",
            "Histogram",
            "Bin counts reveal shape.",
        ),
        (
            "Describe two continuous variables as paired points",
            "Scatter plot",
            "Each pair contributes a point.",
        ),
        (
            "Estimate a parameter with an interval that has a coverage target",
            "Confidence interval",
            "Coverage applies to repeated sampling.",
        ),
    ],
    "APIs": [
        (
            "Read a resource without modifying it",
            "GET",
            "Read-only requests should be safe.",
        ),
        (
            "Submit a creation request to a collection",
            "POST",
            "The server can choose the new identifier.",
        ),
        (
            "Replace a resource at a known URI",
            "PUT",
            "The representation replaces current state.",
        ),
        ("Express a partial resource edit", "PATCH", "Transmit just the update."),
        (
            "Signal successful creation",
            "201",
            "Provide a resource location when available.",
        ),
        (
            "Acknowledge queued work before processing finishes",
            "202",
            "The job can finish asynchronously.",
        ),
        ("Indicate success with no response body", "204", "No representation follows."),
        ("Signal missing authentication", "401", "The caller must authenticate."),
        (
            "Signal an authenticated caller lacks permission",
            "403",
            "Access is forbidden.",
        ),
        ("Indicate a missing resource", "404", "No resource was found."),
        ("Report a state conflict", "409", "Retry after resolving competing state."),
        (
            "Respond when a request rate is exceeded",
            "429",
            "Clients should wait before retrying.",
        ),
    ],
    "UI State": [
        (
            "Hold changing data for one component",
            "Local state",
            "Changes can trigger renders.",
        ),
        (
            "Identify list entries after reordering",
            "Stable key",
            "Identity follows the entry.",
        ),
        ("Cancel a stale fetch", "AbortController", "Abort the request on cleanup."),
        ("Wait until typing pauses", "Debounce", "Restart a timer on each key."),
        (
            "Limit calls to one per interval during scrolling",
            "Throttle",
            "Bound the update frequency.",
        ),
        (
            "Remove repeated calculation on unchanged inputs",
            "Memoization",
            "Cache a computed result.",
        ),
        ("Store a DOM node across renders", "Ref", "Mutating a ref need not render."),
        (
            "Share a value through distant descendants without prop drilling",
            "Context",
            "A provider supplies the value.",
        ),
        (
            "Compute the next counter from queued prior state",
            "Functional update",
            "Use the latest queued value.",
        ),
        (
            "Represent a validated transition using state and action",
            "Reducer",
            "Return a new state for each action.",
        ),
        (
            "Display a fallback after a child render throws",
            "Error boundary",
            "It isolates rendering failures.",
        ),
        (
            "Render only rows in the viewport",
            "Virtualization",
            "Limit DOM nodes for long lists.",
        ),
    ],
    "LLD": [
        (
            "Swap pricing algorithms at runtime",
            "Strategy",
            "Encapsulate interchangeable behavior.",
        ),
        (
            "Notify multiple listeners of a change",
            "Observer",
            "A publisher distributes events.",
        ),
        (
            "Adapt a vendor API to an existing interface",
            "Adapter",
            "Translate incompatible contracts.",
        ),
        (
            "Attach behavior by wrapping an object with the same interface",
            "Decorator",
            "Compose optional features.",
        ),
        (
            "Represent undoable operations as objects",
            "Command",
            "Keep execute and undo together.",
        ),
        (
            "Change behavior when an order moves through stages",
            "State",
            "Each state controls legal transitions.",
        ),
        (
            "Build a complex object through incremental configuration",
            "Builder",
            "Separate construction from use.",
        ),
        (
            "Expose one simple interface over several services",
            "Facade",
            "Hide orchestration behind a boundary.",
        ),
        (
            "Treat a leaf and group through one interface",
            "Composite",
            "The group delegates to its children.",
        ),
        (
            "Provide sequential traversal without exposing storage",
            "Iterator",
            "Traversal is separated from the container.",
        ),
        (
            "Control access to another object through a stand-in",
            "Proxy",
            "Intercept requests before delegation.",
        ),
        (
            "Supply dependencies from outside a class",
            "Dependency injection",
            "The client need not construct its dependencies.",
        ),
    ],
    "System Design": [
        (
            "Route requests across healthy servers",
            "Load balancing",
            "Check health before forwarding.",
        ),
        (
            "Reduce origin reads using saved responses",
            "Cache",
            "Reuse a result until it expires.",
        ),
        (
            "Divide one dataset into disjoint key ranges",
            "Sharding",
            "Route keys to their owners.",
        ),
        (
            "Maintain copies for availability",
            "Replication",
            "A second copy can survive node loss.",
        ),
        (
            "Absorb bursts before background processing",
            "Queue",
            "Workers drain a backlog.",
        ),
        (
            "Stop retrying an unhealthy service for a cooldown",
            "Circuit breaker",
            "Fail fast until a recovery probe.",
        ),
        (
            "Prevent repeated effects of retried writes",
            "Idempotency key",
            "Associate a request ID with the first outcome.",
        ),
        (
            "Serve static content from nearby edge locations",
            "CDN",
            "Edge servers reduce geographic latency.",
        ),
        (
            "Limit requests per caller with a refillable allowance",
            "Token bucket",
            "Each request consumes tokens.",
        ),
        (
            "Isolate permanently failed messages",
            "Dead-letter queue",
            "Review failures outside normal delivery.",
        ),
        (
            "Publish database changes reliably through a transactional event table",
            "Outbox",
            "Commit the event and write together.",
        ),
        (
            "Distribute keys with few moves during node changes",
            "Consistent hashing",
            "Only parts of the key space move.",
        ),
    ],
}


def pool(topic, base):
    result = []

    def add(prompt, answer, wrong, why):
        rest = list(dict.fromkeys(str(v) for v in wrong if str(v) != str(answer)))
        options = [str(answer)] + random.sample(rest, min(3, len(rest)))
        random.shuffle(options)
        result.append(
            dict(
                topic=topic,
                prompt=prompt,
                correct=str(answer),
                options=options,
                why=why,
            )
        )

    if topic in base:
        q, a, b, c, why = base[topic]
        add(q, a, [b, c], why)
    lesson = LESSONS[topic]
    add(lesson[3], lesson[4], lesson[5:], lesson[1])
    if topic in KNOWLEDGE:
        for task, tool, why in KNOWLEDGE[topic]:
            add(
                f"{task}. Which choice best fits?",
                tool,
                [v[1] for v in KNOWLEDGE[topic]],
                why,
            )
    else:
        for key in BANK[topic]:
            e = EXERCISES[key]
            for a, ans in e["cases"]:
                add(
                    f"{e['title']} · {e['desc']} Input values {a}. What should the program print?",
                    ans,
                    [ans - 1, ans + 1, ans + 2, len(a), 0],
                    e["method"],
                )
            other = [EXERCISES[k]["method"] for k in BANK[topic]]
            add(
                f"{e['title']} · {e['desc']} Which strategy solves this task?",
                e["method"],
                other,
                e["cost"],
            )
    random.shuffle(result)
    return result


def build(kind, role, topics, quiz, roles):
    topics = list(dict.fromkeys(topics))
    if kind == "test":
        pools = {t: pool(t, quiz) for t in topics}
        return [pools[topics[i % len(topics)]].pop() for i in range(12)]
    scenario, keys = roles[role]
    rows = [
        dict(
            topic="Introduction",
            prompt=f"You are applying for {role}. Walk through a project you owned, a design decision and a measurable result.",
            keys=[
                "i |my ",
                "because|chose|decid",
                "result|improv|reduc|increas",
                "[0-9]|metric",
            ],
        ),
        dict(topic=role, prompt=scenario, keys=keys),
        dict(
            topic="Follow-up",
            prompt="What could break first and how would you test it?",
            keys=[
                "when|if|given",
                "fail|error|incorrect",
                "test|simulate",
                "expect|assert",
            ],
        ),
    ]
    asks = [
        (
            "Explain your approach with a concrete example and name the invariant or guarantee.",
            [
                "example|input|case",
                "invariant|guarantee|always|maintain",
                "because|ensure",
                "step|first|then",
            ],
        ),
        (
            "Compare two implementations. Which one would you choose and why?",
            [
                "alternative|instead|versus|compare",
                "cost|time|memory|latency",
                "because|choose|prefer",
                "trade|limit|but",
            ],
        ),
        (
            "Walk through the smallest valid case and one adversarial case. State the expected results.",
            [
                "small|empty|single|one",
                "case|input",
                "expect|return|output",
                "duplicate|large|worst|fail|null",
            ],
        ),
        (
            "What happens at 100 times the load? Estimate time, memory and one bottleneck.",
            [
                "scale|100|size",
                "time|latency|o\\(",
                "memory|space",
                "limit|bottleneck|slow",
            ],
        ),
        (
            "Identify one incorrect shortcut. Give a counterexample, then repair it.",
            [
                "wrong|fail|issue|incorrect",
                "example|case|if",
                "fix|instead|replace",
                "result|output|return",
            ],
        ),
        (
            "How would you validate the result? Outline an automated test and a useful metric.",
            ["assert|expect", "test", "input|setup|given", "rate|time|accuracy|metric"],
        ),
        (
            "Explain the solution to a teammate without jargon. What trade-off would change your recommendation?",
            [
                "simple|like|example",
                "cost|trade|limit",
                "if|when",
                "choose|prefer|recommend",
            ],
        ),
    ]
    for i, (ask, keys) in enumerate(asks):
        t = topics[i % len(topics)]
        j = i // len(topics)
        if t in BANK:
            e = EXERCISES[BANK[t][j % 3]]
            brief = e["desc"]
            hint = e["method"] + " " + e["cost"]
        else:
            brief, tool, why = KNOWLEDGE[t][j % len(KNOWLEDGE[t])]
            brief += "."
            hint = tool + ". " + why
        rows.append(
            dict(
                topic=t, prompt=f"{t} · {brief} {ask}", keys=keys, why=hint + " " + ask
            )
        )
    return rows
