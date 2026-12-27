"""Reconstruct a bounded practice set from a versioned identifier, without storing answers."""

import random
import re
import secrets
from .drill_bank import DRILLS
from .catalog import EXERCISES


def draw(r, kind, n):
    if kind == "func":
        return [r.randrange(n) for _ in range(n)]
    if kind == "parent":
        return [0] + [r.randrange(i) for i in range(1, n)]
    if kind == "chain":
        order = [0] + r.sample(range(1, n), n - 1)
        a = [-1] * n
        for i, j in zip(order, order[1:]):
            a[i] = j
        return a
    low, high = {
        "digit": (0, 9),
        "bit": (0, 1),
        "jump": (1, 3),
        "pos": (1, 12),
        "signed": (-9, 9),
        "citations": (0, 10),
        "sorted": (-9, 9),
    }[kind]
    a = [r.randint(low, high) for _ in range(n)]
    if kind in ("sorted", "citations"):
        a.sort()
    return a


def make_cases(kind, fn, label, seed):
    r = random.Random(seed)
    # Mix random data, a singleton, an edge pattern and longer examples.
    # Sample from a few candidates so that a repetitive answer is less likely.
    candidates = [draw(r, kind, r.randint(6, 10)) for _ in range(6)]

    def solve(a):
        return fn(a[:], len(a), lambda i, v: None)

    sample = next((a for a in candidates if solve(a) != 0), candidates[0])
    edge = {
        "chain": [1, 2, 3, -1],
        "parent": [0, 0, 0, 0],
        "func": [1, 0, 3, 2],
        "bit": [1, 0, 1, 0, 1],
        "jump": [1] * 5,
        "pos": [2, 3, 6, 5],
    }.get(kind, [0] * 5)
    inputs = [
        sample,
        draw(r, kind, 1),
        edge,
        draw(r, kind, 2),
        draw(r, kind, 5),
        draw(r, kind, 12),
    ]
    if len(set(map(solve, inputs))) == 1:
        for _ in range(80):
            alt = draw(r, kind, r.randint(3, 11))
            if solve(alt) != solve(sample):
                inputs[-1] = alt
                break
    frames = []

    def tick(i, v):
        if len(frames) < 12:
            frames.append(
                dict(
                    values=sample,
                    at=[i],
                    state=str(v),
                    reason=label + ". Predict the current value.",
                )
            )

    answer = fn(sample[:], len(sample), tick)
    if not frames or frames[-1]["state"] != str(answer):
        frames.append(
            dict(
                values=sample,
                at=[],
                state=str(answer),
                reason="What is the final answer?",
            )
        )
    return inputs, frames, [[a, solve(a)] for a in inputs]


def resolve(key):
    if key in EXERCISES:
        return key, EXERCISES[key]
    match = re.fullmatch(r"practice1-(\d{1,2})-([0-9a-f]{12})", key)
    if not match or int(match[1]) >= len(DRILLS):
        raise KeyError(key)
    base, kind, label, fn = DRILLS[int(match[1])]
    _, frames, cases = make_cases(kind, fn, label, int(match[2], 16))
    return base, dict(EXERCISES[base], frames=frames, cases=cases)


def new_set(topic, level):
    for idx, (base, *_) in enumerate(DRILLS):
        item = EXERCISES[base]
        if item["topic"] == topic and item["level"] == level:
            key = f"practice1-{idx}-{secrets.token_hex(6)}"
            spec = resolve(key)[1]
            a, expected = spec["cases"][0]
            return dict(
                id=key,
                topic=topic,
                level=level,
                title=spec["title"],
                algorithm=spec["algorithm"],
                technique=spec["method"],
                description=spec["desc"],
                sample=a,
                expected=expected,
                fresh=True,
                solved=False,
            )
    raise KeyError(topic)
