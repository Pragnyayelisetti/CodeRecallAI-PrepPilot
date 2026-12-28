"""Build practice fixtures from the shipped catalogue and check two independent implementations."""

from pathlib import Path
from collections import defaultdict
import json, sys, quickjs, io, contextlib, random

root = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(root))
from app.prep.catalog import EXERCISES
from app.prep.solutions import solution_for
from app.prep.drill_bank import DRILLS
from app.prep.practice_sets import draw

out = {}
general = [
    [2, 0, 2, 3, 0, 1],
    [8, 1, 8, 8],
    [4, 4, 1, 1, 4, 4],
    [5, 0, 5, 0, 5],
    [1, 2, 1, 2, 1, 2, 1, 2],
]
signed = [
    [-2, -2],
    [-4, 1, 3, -2, 5, -5],
    [1, -1, 1, -1],
    [0, -3, 0, 6, -3, -3],
    [-1, -1, -1, 8],
]
positive = [
    [5, 2, 2, 5],
    [3, 1, 1, 4, 2],
    [9, 1, 9],
    [1, 1, 1, 1, 1, 1],
    [2, 4, 3, 2, 1, 5],
]
ordered = [[-9, -7, -7, -1], [0, 0, 0, 0], [-1, 0, 0, 0, 9], [-1, 1], [2, 3, 7, 8]]
links = [[1, 2, 3, 0], [0, 0, 0, 0], [2, 1, 3, 4, 1], [1, 3, 1, 3], [2, 1, 0, 2]]
chain = [
    [2, -1, 1],
    [2, 3, 1, -1],
    [1, 2, 3, 4, -1],
    [4, -1, 1, 2, 3],
    [1, 3, 4, 2, -1],
]
edges = [
    [4, 0, 1, 1, 2, 2, 3],
    [5, 0, 2, 2, 4, 1, 3],
    [4, 0, 3, 0, 2, 2, 3, 3, 1],
    [4, 0, 1, 1, 2, 2, 0, 2, 3],
    [5, 1, 3, 2, 3, 3, 4],
]
weighted = [
    [4, 0, 1, 8, 1, 2, 3, 2, 3, 2, 0, 3, 7],
    [3, 0, 1, 9, 1, 2, 2, 0, 2, 4],
    [4, 0, 2, 4, 2, 1, 3, 1, 3, 6],
    [4, 0, 1, 2, 1, 2, 1, 0, 2, 3, 2, 3, 1],
    [3, 0, 1, 3, 0, 2, 5, 1, 2, 1],
]
special = {
    0: signed,
    1: signed,
    2: general,
    4: ordered,
    5: ordered,
    7: signed,
    8: links,
    9: links,
    11: signed,
    13: signed,
    17: chain,
    20: [[1, 2, 3, 2, 1], [8, 9, 8], [8, 5, 5, 4, 4], [4, 4, 0, 1, 1], [0, 1, 1]],
    21: [[2, 2, 2, 3], [3, 4, 3, 3], [2, 0, 0, 0], [1, 4, 1, 1], [3, 3, 0, 3]],
    22: positive,
    23: signed,
    24: [
        [1, 5, 2, 3],
        [2, 4, 4, 6, 2, 6],
        [1, 2, 3, 4, 5, 6],
        [0, 4, 0, 4, 0, 4],
        [0, 7, 1, 2, 2, 6],
    ],
    25: [
        [0, 1, 0, 1],
        [1, 0, 0, 1, 0, 0, 1],
        [0, 0, 0, 1, 1],
        [1, 1, 0, 0, 1, 1],
        [0, 0, 0, 0],
    ],
    26: [[1, 3, 6, 7], [2, 4, 6, 8], [1, 2, 6], [4, 5, 6, 9], [1, 5, 7]],
    27: [[7, 8, 1, 3, 4], [5, 9, 11, 1], [9, 1, 2, 3], [2, 1], [4, 5, 1, 3]],
    28: [[1, 2, 5, 4, 3], [7, 6, 1], [3, 4, 6, 9], [2, 5, 1], [1, 3, 6, 7, 2]],
    29: [[2, 6, 12], [0, 3, 7, 12, 15], [5, 9, 3, 8], [1, 3, 5, 7, 9], [7, 0, 1, 8, 3]],
    30: [[1, 2, -1, -2], [1, -1, 2, -2], [1, 1, -1, -1], [-2, 1, -1], [2, 1, -1]],
    33: [
        [1, 2, 2, 1],
        [1, 1, 1, 2, 2, 2],
        [3, 4, 1, 3, 4, 1],
        [2, 1, 1, 3, 1, 3],
        [2, 1, 2, 2],
    ],
    34: chain,
    35: edges,
    36: weighted,
    37: weighted,
    38: [[1, 5, 2, 4], [2, 2, 2, 2], [-3, 0, 4, -8, 3, 7], [0, 0, 1, 2], [2, 3, 4, 5]],
    39: [
        [2, 3, -1],
        [2, 3, 4, -1, -2],
        [7, 3, -3],
        [1, 1, -1, 3, -1],
        [1, 2, 3, -2, -1],
    ],
    40: [[0, 2, 1, 1, 2, 0], [0, 0, 0], [1, 2, 1, 0], [2, 2, 1, 0, 1], [1, 0, 1, 0, 2]],
    41: [
        [1, 10, 1, 20],
        [1, 50, 2, 5, 1, 55],
        [2, 5, 2, 4, 2, 9],
        [1, 10, 2, 1],
        [1, 2, 1, 1, 3, 8],
    ],
    42: positive,
    43: positive,
    44: [[1, 2, 2, 1], [1, 1, 3, 4, 2], [4, 1, 4], [1, 1, 1, 1, 1], [2, 4, 3, 2, 1, 3]],
    45: [
        [0, 0, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 4, 0],
        [0, 0, 0, 0, 0, 0],
        [1, 0, 0],
        [0, 2, 0, 0, 0, 0],
        [0, 0, 0, 2, 0],
    ],
    46: edges,
    47: positive,
    48: [
        [3, 4, 3, 4, 0, 2, 1, 1],
        [1, 4, 0, 0, 0, 0],
        [2, 2, 2, 0, 1, 0, 0],
        [4, 1, 2, 2, 3, 0, 3, 2, 3],
        [3, 2, 4, 2, 0, 0],
    ],
    49: weighted,
    50: edges,
    51: [
        [2, 0, 0, 1, 1],
        [3, 0, 1, 1, 0],
        [3, 0, 0, 1, 0, 2, 1],
        [3, 0, 2, 1, 0, 2, 1],
        [2, 0, 1, 1, 1],
    ],
    52: [
        [2, 0, 4, 7, 0],
        [3, 0, 8, 1, 2, 0, 3, 8, 4, 0],
        [2, 0, 7, 7, 0],
        [3, 0, 1, 1, 1, 0, 1, 1, 1, 0],
        [2, 0, 8, 5, 0],
    ],
    53: [[2, 6], [3, 9], [1, 11], [2, 21], [3, 25]],
}


def run():
    groups = {}
    rng = random.Random(617)
    drills = {k: t for k, t, *_ in DRILLS}
    raw = json.loads((root / "app/prep/exercises.json").read_text())
    for k, s in EXERCISES.items():
        inputs = [c[0] for c in raw[k]["cases"]]
        idx = groups.setdefault(str(inputs), len(groups))
        candidates = special.get(idx, general)
        if k in drills:
            candidates = [draw(rng, drills[k], rng.randint(4, 9)) for _ in range(18)]
        elif idx > 54:
            raise ValueError(k)
        if idx == 32:
            candidates = special[33]
        if idx == 23:
            candidates = signed
        extras = []
        for a in candidates:
            if a in inputs:
                continue
            text = str(len(a)) + "\n" + " ".join(map(str, a)) + "\n"
            c = quickjs.Context()
            c.set_time_limit(0.6)
            c.set("src", text)
            c.eval(
                'let lines=src.split("\\n"),output="";function readline(){return lines.shift()} function print(x){output+=x}'
            )
            c.eval(s["code"])
            want = int(c.eval("output"))
            original = sys.stdin
            try:
                sys.stdin = io.TextIOWrapper(io.BytesIO(text.encode()))
                with contextlib.redirect_stdout(io.StringIO()) as cap:
                    exec(solution_for(k, "Python"), {"__name__": "__main__"})
            except Exception:
                print(k, a, idx, s["desc"])
                raise
            finally:
                sys.stdin = original
            assert int(cap.getvalue()) == want, (k, a, want, cap.getvalue())
            extras.append([a, want])
            inputs.append(a)
            if len(extras) == 4:
                break
        assert len(extras) == 4, (idx, k, len(extras))
        out[k] = extras
    (root / "app/prep/edge_cases.json").write_text(
        json.dumps(out, separators=(",", ":"))
    )
    print(len(out), "challenges verified")


if __name__ == "__main__":
    run()
