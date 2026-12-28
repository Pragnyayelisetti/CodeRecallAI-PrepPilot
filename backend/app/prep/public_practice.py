"""Turn public problem identifiers into local, editable practice copies.
Only public task text and examples are requested. No profile handles, cookies or code.
"""

from html.parser import HTMLParser
import re
from functools import lru_cache
import httpx
from pydantic import BaseModel, Field
from typing import Literal
from ..collectors.leetcode import LEETCODE_GRAPHQL_URL


class PublicTask(BaseModel):
    platform: Literal["leetcode", "codeforces", "codechef"]
    title: str = Field(min_length=1, max_length=200)
    path: str = Field(default="", max_length=350)


# Original standalone practice contracts, including edge cases for local checks.
VECTOR = "Read n on line 1 and n integers on line 2."


def vec(a):
    return str(len(a)) + "\n" + " ".join(map(str, a))


PACK = {
    "leetcode/two-sum": (
        VECTOR
        + " Read the target on line 3. Exactly one pair of distinct positions adds to the target. Print the two zero-based indices, smaller first, separated by one space.",
        [
            (vec([4, 12, 1, 9]) + "\n13", "1 2"),
            (vec([5, 5]) + "\n10", "0 1"),
            (vec([-4, 2, 8, 11]) + "\n7", "0 3"),
            (vec([1, 9, 2, 6, 5]) + "\n8", "2 3"),
        ],
    ),
    "leetcode/contains-duplicate": (
        VECTOR + " Print true if any value appears twice or more, otherwise false.",
        [
            (vec([2, 1, 2]), "true"),
            (vec([8]), "false"),
            (vec([-2, -1, 0]), "false"),
            (vec([7, 7]), "true"),
        ],
    ),
    "leetcode/maximum-subarray": (
        VECTOR
        + " Find the greatest sum among all non-empty contiguous sections. Print this integer.",
        [
            (vec([-6, 4, -2, 9, -7]), "11"),
            (vec([-2, -6, -3]), "-2"),
            (vec([0]), "0"),
            (vec([2, 3, 5]), "10"),
        ],
    ),
    "leetcode/best-time-to-buy-and-sell-stock": (
        VECTOR
        + " Each value is a daily price. Buy once and sell on a later day. Print the largest profit, or zero if there is no profitable trade.",
        [
            (vec([9, 3, 4, 8, 1]), "5"),
            (vec([9, 7, 5]), "0"),
            (vec([2, 3]), "1"),
            (vec([3]), "0"),
        ],
    ),
    "leetcode/palindrome-number": (
        "Read a signed decimal integer. Print true if its digits are identical in either direction and it is nonnegative. Otherwise print false.",
        [("44744", "true"), ("-33", "false"), ("0", "true"), ("20", "false")],
    ),
    "leetcode/valid-parentheses": (
        "Read a line containing only the symbols ()[]{}. Print true if all delimiters match by kind and close in nested order. Print false otherwise.",
        [
            ("{[()]}", "true"),
            ("[(])", "false"),
            ("[]{}", "true"),
            ("(()", "false"),
            ("}", "false"),
        ],
    ),
    "leetcode/climbing-stairs": (
        "Read n between 1 and 45. Print how many distinct ordered sequences of moves of length 1 or 2 reach exactly step n from 0.",
        [("1", "1"), ("4", "5"), ("8", "34"), ("12", "233")],
    ),
    "leetcode/single-number": (
        VECTOR
        + " Exactly one value occurs once and all other values occur twice. Print the unique value.",
        [(vec([6, 7, 7]), "6"), (vec([-4, 1, 2, 1, 2]), "-4"), (vec([0]), "0")],
    ),
    "leetcode/valid-anagram": (
        "Read two lowercase strings on separate lines. Print true if the two strings have the same frequency for every letter, otherwise false.",
        [("spot\npots", "true"), ("sea\nsee", "false"), ("a\naa", "false")],
    ),
    "leetcode/longest-substring-without-repeating-characters": (
        "Read one line of text. Print the greatest length of a contiguous section containing no repeated character.",
        [("abba", "2"), ("zxabcza", "5"), ("zzzz", "1"), ("", "0")],
    ),
    "leetcode/house-robber": (
        VECTOR
        + " Each entry is a nonnegative reward. Print the maximum sum of chosen rewards if no two chosen positions can be adjacent.",
        [(vec([4, 5, 4]), "8"), (vec([9]), "9"), (vec([2, 8, 9, 3, 6]), "17")],
    ),
    "leetcode/move-zeroes": (
        VECTOR
        + " Move all zeros to the end while preserving the relative order of all other values. Update in place and print the final array on one line with spaces.",
        [(vec([0, 6, 0, 3, 2]), "6 3 2 0 0"), (vec([0]), "0"), (vec([-3, 9]), "-3 9")],
    ),
    "codeforces/4/A": (
        "Read an integer weight w in kilograms. Print YES if two strictly positive even integer portions can total w. Otherwise print NO.",
        [("2", "NO"), ("10", "YES"), ("9", "NO"), ("4", "YES")],
    ),
    "codeforces/71/A": (
        "Read a word count, then one lowercase word per line. For words longer than ten characters, print the first letter, number of middle letters and last letter. Print shorter words unchanged. Use one output line per word.",
        [
            ("2\ncompetitive\ncode", "c9e\ncode"),
            ("1\nabcdefghij", "abcdefghij"),
            ("1\nabcdefghijkl", "a10l"),
        ],
    ),
    "codeforces/231/A": (
        "Read the number of problems, followed by three binary votes per problem. Print how many rows contain at least two ones.",
        [("3\n1 0 1\n0 1 0\n1 1 1", "2"), ("1\n0 0 1", "0")],
    ),
    "codechef/FLOW001": (
        "Read T, then T pairs of integers. Print the sum of each pair on its own line.",
        [("2\n3 9\n10 4", "12\n14"), ("1\n8 2", "10")],
    ),
}


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, t, attrs):
        if t in ("script", "style"):
            self.skip += 1
        if t in ("p", "div", "li", "br", "pre", "h3", "h4", "tr"):
            self.parts.append("\n")
        if t == "sup":
            self.parts.append("^")

    def handle_endtag(self, t):
        if t in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        if t in ("pre", "p", "div", "li"):
            self.parts.append("\n")

    def handle_data(self, s):
        if not self.skip:
            self.parts.append(s)


def plain(html):
    parser = Text()
    parser.feed(html)
    return re.sub(r"\n\s*\n+", "\n", "".join(parser.parts)).strip()


def identity(req):
    patterns = {
        "leetcode": r"https://(?:www\.)?leetcode\.com/problems/([a-z0-9-]+)/?",
        "codeforces": r"https://codeforces\.com/problemset/problem/(\d{1,8}/[A-Z]\d?)/?",
        "codechef": r"https://(?:www\.)?codechef\.com/problems/([A-Za-z0-9_]+)/?",
    }
    m = re.fullmatch(patterns[req.platform], req.path)
    return req.platform + "/" + m[1] if m else ""


def read_sample(text):
    cases = []
    for pair in re.finditer(
        r"\bInput\s*:\s*([^\n]+?)\s*Output\s*:\s*([^\n]+)", text, re.I
    ):
        inp, out = pair.groups()
        out = re.split("Explanation:|Output:", out)[0].strip()
        if not out or not inp.strip():
            continue
        cases.append((inp.strip(), out))
    return cases


@lru_cache(maxsize=64)
def fetch_public(key):
    platform, value = key.split("/", 1)
    # Build each request from a validated identifier, never from an arbitrary URL.
    with httpx.Client(follow_redirects=False, timeout=6.0) as c:
        if platform == "leetcode":
            r = c.post(
                LEETCODE_GRAPHQL_URL,
                json={
                    "query": "query practice($slug:String!){ question(titleSlug:$slug){ isPaidOnly content } }",
                    "variables": {"slug": value},
                },
            )
            r.raise_for_status()
            q = r.json()["data"]["question"]
            if not q or q.get("isPaidOnly") is not False or not q.get("content"):
                raise ValueError()
            text = plain(q["content"])
            return (
                "Example mode. Read the entire Input text as one line, including argument names. Print the displayed Output exactly. For a different input format or multiple valid answers, edit a practice copy.\n\n"
                + text,
                read_sample(text),
            )
        if platform == "codeforces":
            r = c.get("https://codeforces.com/problemset/problem/" + value)
            r.raise_for_status()
            if "problem-statement" not in r.text:
                raise ValueError()
            statement = r.text.split("problem-statement", 1)[1].split(">", 1)[1]
            statement = statement.split('class="sample-test"')[0].split(
                'class="sample-tests"'
            )[0]
            samples = re.findall(
                r"<pre[^>]*>(.*?)</pre>",
                r.text.split("problem-statement", 1)[1],
                re.S | re.I,
            )
            return plain(statement), [
                (plain(a), plain(b)) for a, b in zip(samples[::2], samples[1::2])
            ]
        r = c.get("https://www.codechef.com/api/contests/PRACTICE/problems/" + value)
        r.raise_for_status()
        body = r.json()["body"]
        if not body:
            raise ValueError()
        return body, read_sample(body)


def prepare(req):
    key = identity(req)
    description = ""
    pairs = []
    if key in PACK:
        description, pairs = PACK[key]
    elif key:
        try:
            description, pairs = fetch_public(key)
        except (
            httpx.HTTPError,
            ValueError,
            TypeError,
            AttributeError,
            KeyError,
            IndexError,
        ):
            pass
    cases = [
        dict(stdin=a, expected=b.strip())
        for a, b in pairs[:8]
        if b.strip() and len(a) <= 4000 and len(b) <= 2000
    ]
    if len(description) > 9000:
        description = ""
        cases = []
    return dict(
        title=req.title.strip()[:110] or "Practice problem",
        description=description,
        cases=cases,
        mode="curated" if key in PACK else "examples" if cases else "manual",
    )
