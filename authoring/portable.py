"""Build standalone solutions from a small typed subset of Python.
Only processes the bundled, reviewed algorithms. Never runs student code.
Run after node authoring/compile.mjs. No third party modules required.
"""

from pathlib import Path
import ast, re, textwrap, json, gzip

root = Path(__file__).resolve().parent
dest = root.parent / "backend/app/prep"
bank = json.loads((dest / "exercises.json").read_text(encoding="utf8"))
langs = "Python C++ Java C TypeScript Go Rust C# Kotlin Ruby PHP Swift Scala".split()


def choose(*args):
    assert len(args) == len(langs)
    return args[langs.index(L)]


# All helpers use integer arithmetic. The map returns zero for an absent key.
support_c = r"""
typedef struct { long long key, value; int used; } Slot;
typedef struct { Slot *slots; size_t mask; } Table;

static Table table(size_t n) {
    size_t cap = 8;
    while (cap < 2 * n + 2) cap *= 2;
    Table t = {calloc(cap, sizeof(Slot)), cap - 1};
    return t;
}

static long long *entry(Table t, long long k) {
    unsigned long long h = (unsigned long long)k * 11400714819323198485ULL;
    size_t i = (h ^ (h >> 32)) & t.mask;
    while (t.slots[i].used && t.slots[i].key != k)
        i = (i + 1) & t.mask;
    t.slots[i].used = 1;
    t.slots[i].key = k;
    return &t.slots[i].value;
}
"""
templates = {
    "Python": """import sys
from collections import defaultdict

def solve(a, n):
BODY

data = list(map(int, sys.stdin.buffer.read().split()))
print(solve(data[1:], data[0]))""",
    "C++": """#include <bits/stdc++.h>
using namespace std;
using ll = long long;

ll solve(vector<ll>& a, ll n) {
BODY
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    ll n;
    cin >> n;
    vector<ll> a(n);
    for (ll &x : a) cin >> x;
    cout << solve(a, n) << '\\n';
}""",
    "Java": """import java.io.*;
import java.util.*;

public class Main {
    static long solve(long[] a, long n) {
BODY
    }

    public static void main(String[] args) throws IOException {
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = Long.parseLong(tokens.nextToken());
        System.out.println(solve(a, n));
    }
}""",
    "C": """#include <stdio.h>
#include <stdlib.h>
typedef long long ll;
HELP
ll solve(ll *a, ll n) {
BODY
}

int main(void) {
    ll n;
    if (scanf("%lld", &n) != 1) return 1;
    ll *a = calloc(n, sizeof(ll));
    for (ll i = 0; i < n; i++) scanf("%lld", &a[i]);
    printf("%lld\\n", solve(a, n));
    free(a);
    return 0;
}""",
    "TypeScript": """declare function require(name: string): any;
function solve(a: number[], n: number): number {
BODY
}

const data: number[] = require("fs").readFileSync(0, "utf8").trim().split(/\\s+/).map(Number);
console.log(solve(data.slice(1), data[0]));""",
    "Go": """package main
import (
    "bufio"
    "fmt"
    "os"
SORT
)
HELP
func solve(a []int, n int) int {
BODY
}

func main() {
    in := bufio.NewReader(os.Stdin)
    var n int
    fmt.Fscan(in, &n)
    a := make([]int, n)
    for i := range a { fmt.Fscan(in, &a[i]) }
    fmt.Println(solve(a, n))
}""",
    "Rust": """use std::io::{self, Read};
use std::cmp::{min, max};

fn solve(mut a: Vec<i64>, n: i64) -> i64 {
BODY
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<i64>().unwrap());
    let n = it.next().unwrap();
    println!("{}", solve(it.collect(), n));
}""",
    "C#": """using System;
using System.Collections.Generic;

class MainClass {
    static long Solve(long[] a, long n) {
BODY
    }

    static void Main() {
        int n = int.Parse(Console.ReadLine());
        long[] a = Array.ConvertAll(Console.ReadLine().Split(new char[0], StringSplitOptions.RemoveEmptyEntries), long.Parse);
        Console.WriteLine(Solve(a, n));
    }
}""",
    "Kotlin": """import kotlin.math.*

fun solve(a: LongArray, n: Long): Long {
BODY
}

fun main() {
    val n = readLine()!!.trim().toLong()
    val a = readLine()!!.trim().split(Regex("\\\\s+")).map { it.toLong() }.toLongArray()
    println(solve(a, n))
}""",
    "Ruby": """def solve(a, n)
BODY
end

data = STDIN.read.split.map(&:to_i)
puts solve(data.drop(1), data.first)""",
    "PHP": """<?php
function solve($a, $n) {
BODY
}
$data = array_map('intval', preg_split('/\\s+/', trim(stream_get_contents(STDIN))));
echo solve(array_slice($data, 1), $data[0]), PHP_EOL;""",
    "Swift": """func solve(_ a: inout [Int], _ n: Int) -> Int {
BODY
}

let n = Int(readLine()!)!
var data = readLine()!.split(separator: " ").map { Int($0)! }
print(solve(&data, n))""",
    "Scala": """object Main {
    def solve(a: Array[Long], n: Long): Long = {
BODY
    }

    def main(args: Array[String]): Unit = {
        val n = scala.io.StdIn.readInt()
        val a = scala.io.StdIn.readLine().trim.split("\\\\s+").map(_.toLong)
        println(solve(a, n.toLong))
    }
}""",
}


def var(k):
    return ("$" if L == "PHP" else "") + k


def idx(i):
    if re.fullmatch(r"[0-9]+L*", i):
        return i.rstrip("L")
    return {
        "Java": f"(int)({i})",
        "Rust": f"({i}) as usize",
        "Kotlin": f"({i}).toInt()",
        "Scala": f"({i}).toInt",
    }.get(L, i)


def read(k, i, put=False):
    v = var(k)
    if k not in maps:
        return f"{v}({idx(i)})" if L == "Scala" else f"{v}[{idx(i)}]"
    raw = f"{v}[{i}]"
    return (
        choose(
            raw,
            raw,
            f"{v}.getOrDefault({i}, 0L)",
            f"(*entry({v}, {i}))",
            f"({v}.get({i}) || 0)",
            raw,
            f"(*{v}.get(&({i})).unwrap_or(&0))",
            f"({v}.ContainsKey({i}) ? {raw} : 0L)",
            f"({raw} ?: 0L)",
            raw,
            f"({raw} ?? 0)",
            f"({raw} ?? 0)",
            f"{v}.getOrElse({i}, 0L)",
        )
        if not put
        else f"(*entry({v}, {i}))"
        if L == "C"
        else raw
    )


def binary(x, op, y):
    s = {
        ast.Add: "+",
        ast.Sub: "-",
        ast.Mult: "*",
        ast.FloorDiv: "/",
        ast.Mod: "%",
        ast.BitXor: "^",
        ast.BitOr: "|",
        ast.BitAnd: "&",
        ast.LShift: "<<",
        ast.RShift: ">>",
        ast.Lt: "<",
        ast.Gt: ">",
        ast.LtE: "<=",
        ast.GtE: ">=",
        ast.Eq: "==",
        ast.NotEq: "!=",
    }[type(op)]
    if s == "/" and L == "PHP":
        return f"intdiv({x}, {y})"
    if s == "/" and L == "TypeScript":
        return f"Math.floor({x} / {y})"
    if s == "/" and L == "Python":
        s = "//"
    if s in ["<<", ">>"]:
        if L in ("Java", "Scala", "C#"):
            y = idx(y) if L != "C#" else "(int)(" + y + ")"
        if L == "Kotlin":
            y = idx(y)
        if L == "Go":
            y = f"uint({y})"
    if L == "Kotlin":
        s = {"^": "xor", "&": "and", "|": "or", "<<": "shl", ">>": "shr"}.get(s, s)
    return f"({x} {s} {y})"


def expr(t):
    if isinstance(t, ast.Constant):
        return str(t.value) + choose(
            "", "LL", "L", "LL", "", "", "", "L", "L", "", "", "", "L"
        )
    if isinstance(t, ast.Name):
        return var(t.id)
    if isinstance(t, ast.BinOp):
        return binary(expr(t.left), t.op, expr(t.right))
    if isinstance(t, ast.Compare):
        assert len(t.ops) == 1
        return binary(expr(t.left), t.ops[0], expr(t.comparators[0]))
    if isinstance(t, ast.BoolOp):
        sep = (
            (" and " if isinstance(t.op, ast.And) else " or ")
            if L == "Python"
            else (" && " if isinstance(t.op, ast.And) else " || ")
        )
        return "(" + sep.join(expr(x) for x in t.values) + ")"
    if isinstance(t, ast.Subscript):
        return read(t.value.id, expr(t.slice))
    if isinstance(t, ast.UnaryOp):
        x = expr(t.operand)
        if isinstance(t.op, ast.USub):
            return f"(-{x})"
        if isinstance(t.op, ast.Invert):
            return (
                f"({x}).inv()"
                if L == "Kotlin"
                else f"(!{x})"
                if L == "Rust"
                else f"(^{x})"
                if L == "Go"
                else f"(~{x})"
            )
    if isinstance(t, ast.Call):
        f = t.func.id
        assert f in ("min", "max")
        args = ", ".join(expr(x) for x in t.args)
        if L == "Ruby":
            return "[" + args + "]." + f
        return (
            choose(
                f,
                f,
                "Math." + f,
                f,
                "Math." + f,
                f,
                f,
                "Math." + f.title(),
                f,
                f,
                f,
                f,
                "math." + f,
            )
            + "("
            + args
            + ")"
        )
    raise ValueError(ast.dump(t))


def collection(k, kind, size):
    v = var(k)
    z = idx(size)
    if kind == "vec":
        return choose(
            f"{v} = [0] * {size}",
            f"vector<ll> {v}({size})",
            f"long[] {v} = new long[{z}]",
            f"ll *{v} = calloc({size}, sizeof(ll))",
            f"const {v} = Array<number>({size}).fill(0)",
            f"{v} := make([]int, {size})",
            f"let mut {v} = vec![0i64; {z}]",
            f"long[] {v} = new long[{size}]",
            f"val {v} = LongArray({z})",
            f"{v} = Array.new({size}, 0)",
            f"{v} = array_fill(0, {size}, 0)",
            f"var {v} = [Int](repeating: 0, count: {size})",
            f"val {v} = new Array[Long]({z})",
        )
    assert kind == "table"
    return choose(
        f"{v} = defaultdict(int)",
        f"unordered_map<ll, ll> {v}",
        f"Map<Long, Long> {v} = new HashMap<>()",
        f"Table {v} = table({size})",
        f"const {v} = new Map<number, number>()",
        f"{v} := make(map[int]int)",
        f"let mut {v} = std::collections::HashMap::<i64, i64>::new()",
        f"var {v} = new Dictionary<long, long>()",
        f"val {v} = HashMap<Long, Long>()",
        f"{v} = Hash.new(0)",
        f"{v} = []",
        f"var {v} = [Int: Int]()",
        f"val {v} = scala.collection.mutable.Map.empty[Long, Long]",
    )


def assign(t, rhs):
    if isinstance(t, ast.Name):
        return var(t.id) + " = " + rhs
    k = t.value.id
    v = var(k)
    i = expr(t.slice)
    if k in maps:
        m = {
            "Java": "put",
            "TypeScript": "set",
            "Rust": "insert",
            "Scala": "update",
        }.get(L)
        if m:
            return f"{v}.{m}({i}, {rhs})"
    return read(k, i, True) + " = " + rhs


def block(nodes, d):
    for t in nodes:
        if isinstance(t, ast.For):
            assert t.iter.func.id == "range"
            args = t.iter.args
            start, end, step = ([ast.Constant(0)] + args if len(args) == 1 else args)[
                :2
            ] + [args[2] if len(args) > 2 else ast.Constant(1)]
            op = ast.Gt() if ast.literal_eval(step) < 0 else ast.Lt()
            if L == "Python":
                emit(d, f"for {t.target.id} in {ast.unparse(t.iter)}:")
                block(t.body, d + 1)
                continue
            if L in ("C", "C++", "Java", "C#", "TypeScript", "PHP", "Go"):
                name = var(t.target.id)
                cond = "<" if ast.literal_eval(step) > 0 else ">"
                move = (
                    name + "++"
                    if ast.literal_eval(step) == 1
                    else name + "--"
                    if ast.literal_eval(step) == -1
                    else name + " += " + str(ast.literal_eval(step))
                )
                init = " = " + expr(start)
                loop = f"{name}{init}; {name} {cond} {expr(end)}; {move}"
                emit(d, ("for " + loop if L == "Go" else "for (" + loop + ")") + " {")
                block(t.body, d + 1)
                emit(d, "}")
                continue
            block(
                [
                    ast.Assign([t.target], start),
                    ast.While(
                        ast.Compare(t.target, [op], [end]),
                        t.body + [ast.AugAssign(t.target, ast.Add(), step)],
                        [],
                    ),
                ],
                d,
            )
            continue
        if isinstance(t, (ast.While, ast.If)):
            name = "if" if isinstance(t, ast.If) else "while"
            if name == "while" and L == "Go":
                name = "for"
            cond = expr(t.test)
            if L in ["Rust", "Go", "Swift"] and cond.startswith("("):
                cond = cond[1:-1]
            emit(
                d,
                name
                + " "
                + cond
                + choose(
                    ":",
                    " {",
                    " {",
                    " {",
                    " {",
                    " {",
                    " {",
                    " {",
                    " {",
                    "",
                    " {",
                    " {",
                    " {",
                ),
            )
            block(t.body, d + 1)
            if t.orelse:
                emit(d, {"Python": "else:", "Ruby": "else"}.get(L, "} else {"))
                block(t.orelse, d + 1)
            if L != "Python":
                emit(d, "end" if L == "Ruby" else "}")
            continue
        if isinstance(t, ast.Return):
            s = "return " + expr(t.value)
        elif isinstance(t, ast.Break):
            s = "break"
        elif isinstance(t, ast.AugAssign):
            s = assign(t.target, binary(expr(t.target), t.op, expr(t.value)))
        elif isinstance(t, ast.Assign):
            x = t.targets[0]
            if isinstance(t.value, ast.Call) and t.value.func.id in ["table", "vec"]:
                s = collection(x.id, t.value.func.id, expr(t.value.args[0]))
            else:
                s = assign(x, expr(t.value))
        elif isinstance(t, ast.Expr):
            if t.value.func.id == "tick":
                continue
            assert t.value.func.id == "sort"
            v = expr(t.value.args[0])
            s = choose(
                f"{v}.sort()",
                f"sort({v}.begin(), {v}.end())",
                f"Arrays.sort({v})",
                f"qsort({v}, n, sizeof(ll), compare)",
                f"{v}.sort((x, y) => x - y)",
                f"sort.Ints({v})",
                f"{v}.sort_unstable()",
                f"Array.Sort({v})",
                f"{v}.sort()",
                f"{v}.sort!",
                f"sort({v}, SORT_NUMERIC)",
                f"{v}.sort()",
                f"scala.util.Sorting.quickSort({v})",
            )
        else:
            raise ValueError(ast.dump(t))
        emit(d, s + term)


def emit(d, s):
    lines.append("    " * d + s)


def render(language, src, algorithm):
    global L, lines, term, maps
    L = language
    lines = []
    term = (
        ";"
        if L in ("C", "C++", "Java", "C#", "Rust", "PHP", "TypeScript", "Scala")
        else ""
    )
    tree = ast.parse(src)
    maps = set()
    arrays = set()
    scalars = {}
    for t in ast.walk(tree):
        if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store):
            scalars[t.id] = 0
        if isinstance(t, ast.Assign) and isinstance(t.value, ast.Call):
            f = t.value.func.id
            if f in ["table", "vec"]:
                (maps if f == "table" else arrays).add(t.targets[0].id)
    assert not arrays.intersection(maps)
    d = 2 if L in ["Java", "C#", "Scala"] else 1
    emit(d, ("# " if L in ["Python", "Ruby"] else "// ") + algorithm)
    # Declare simple top-level locals at their first assignment.
    initial = {}
    for statement in tree.body:
        if isinstance(statement, ast.Assign) and isinstance(
            statement.targets[0], ast.Name
        ):
            k = statement.targets[0].id
            if k not in arrays | maps and not any(
                isinstance(x, ast.Name) and x.id == k and isinstance(x.ctx, ast.Load)
                for x in ast.walk(statement.value)
            ):
                initial[k] = statement
        else:
            break
    declarations = {}
    for k in scalars:
        if k in arrays or k in maps or L in ("Python", "Ruby", "PHP"):
            continue
        a = choose(
            "",
            f"ll {k} = 0",
            f"long {k} = 0",
            f"ll {k} = 0",
            f"let {k} = 0",
            f"var {k} int",
            f"let mut {k}: i64 = 0",
            f"long {k} = 0",
            f"var {k} = 0L",
            "",
            "",
            f"var {k} = 0",
            f"var {k} = 0L",
        )
        if k in initial and L != "Go":
            declarations[k] = a.rsplit(" = ", 1)[0] + " = "
        else:
            emit(d, a + term)
    for t in tree.body:
        if (
            isinstance(t, ast.Assign)
            and isinstance(t.targets[0], ast.Name)
            and initial.get(t.targets[0].id) is t
            and t.targets[0].id in declarations
        ):
            emit(d, declarations[t.targets[0].id] + expr(t.value) + term)
        else:
            block([t], d)
    # Prefer the language's own set type for the first membership lesson.
    if algorithm == "Set membership":
        specific = {
            "Python": """    seen = set()
    for value in a:
        if value in seen:
            return value
        seen.add(value)
    return -1""",
            "C++": """    unordered_set<ll> seen;
    for (ll value : a) {
        if (!seen.insert(value).second) return value;
    }
    return -1;""",
            "Java": """        Set<Long> seen = new HashSet<>();
        for (long value : a) {
            if (!seen.add(value)) return value;
        }
        return -1;""",
            "Kotlin": """    val seen = HashSet<Long>()
    for (value in a) {
        if (!seen.add(value)) return value
    }
    return -1L""",
            "Swift": """    var seen = Set<Int>()
    for value in a {
        if !seen.insert(value).inserted { return value }
    }
    return -1""",
            "Rust": """    let mut seen = std::collections::HashSet::new();
    for value in a {
        if !seen.insert(value) { return value; }
    }
    return -1;""",
            "C#": """        var seen = new HashSet<long>();
        foreach (long value in a) {
            if (!seen.Add(value)) return value;
        }
        return -1;""",
            "TypeScript": """    const seen = new Set<number>();
    for (const value of a) {
        if (seen.has(value)) return value;
        seen.add(value);
    }
    return -1;""",
            "Go": """    seen := make(map[int]bool)
    for _, value := range a {
        if seen[value] { return value }
        seen[value] = true
    }
    return -1""",
        }
        if L in specific:
            lines = [lines[0], specific[L]]
    s = templates[L].replace("BODY", "\n".join(lines))
    if L == "C":
        help = support_c if maps else ""
        if "qsort(" in s:
            help += "\nstatic int compare(const void *a, const void *b) {\n    ll x = *(const ll *)a, y = *(const ll *)b;\n    return (x > y) - (x < y);\n}\n"
        for k, op in (("min", "<"), ("max", ">")):
            if k + "(" in s:
                help += f"static ll {k}(ll x, ll y) {{ return x {op} y ? x : y; }}\n"
        s = s.replace("HELP", help)
    if L == "Go":
        help = ""
        for k, op in (("min", "<"), ("max", ">")):
            if k + "(" in s:
                help += f"func {k}(x, y int) int {{ if x {op} y {{ return x }}; return y }}\n"
        s = s.replace("SORT\n", '    "sort"\n' if "sort.Ints" in s else "").replace(
            "HELP", help
        )
    s = re.sub(r"(?m)^(\s*)(\$?\w+) = \(\2 ([+-]) (\d+L*)\)(;?)$", r"\1\2 \3= \4\5", s)
    if L in ("C", "C++", "Java", "Scala", "C#", "Kotlin"):
        s = re.sub(r"\[(\d+)LL?\]", r"[\1]", s)
    if L == "C":
        s = s.replace("while (cap < 2 * n + 2)", "while (cap < 4 * n + 4)")
    return s + "\n"


def align_costs():
    # Keep the printed explanation accurate for implementations that use
    # different data structures but maintain the same invariant.
    details = {
        "Min heap": "Merge the two lightest remaining batches. A min heap can expose both minima. Equivalently, merge two sorted queues, one for original batches and one for newly combined batches.",
        "Circular buffer": "Track the waiting count. Reject an arrival when three customers are waiting. Since only the number of rejections is requested, storing the three IDs is optional.",
        "Deque maximum": "Keep the maximum of each three-entry window. An expiring deque generalizes to longer windows. With width three, comparing three values directly also takes constant time per window.",
        "Frequency window": "Only four positions can contribute. Maintain counts as the window slides, or check earlier positions within the same four-item block to count each value once.",
        "Reverse K groups": "A complete group x, y, z contributes z, y, x at successive positions. You can either reverse three links in place or accumulate their weighted sum directly. Keep an incomplete suffix in order.",
        "Memoized search": "Choosing the last coin leaves a smaller target. Store the number of orders per target, either on demand or from zero upwards. Use one way for zero and ignore denominations above ten.",
        "Subset enumeration": "Fix one item outside the chosen subset by symmetry. Build sums in blocks, doubling the masks whenever you include a new weight. Compare twice the chosen sum with the total.",
    }
    for item in bank.values():
        if item["algorithm"] in details:
            item["method"] = details[item["algorithm"]]
        if item["algorithm"] == "Insertion sort":
            item["method"] = (
                "A card moves left exactly when an earlier card is strictly larger. Maintain the maximum so far and count each such card once. This avoids simulating all the shifts."
            )
            item["cost"] = "Time O(n) · space O(1)"
            item["code"] = (
                "const n=Number(readline())\nconst a=readline().trim().split(/\\s+/).map(Number)\n"
                "let high=a[0], count=0\nfor(let i=1; i<n; i++){\n    if(a[i]<high) count++\n    high=Math.max(high,a[i])\n}\nprint(count)\n"
            )


def additional():
    extras = json.loads((root / "supplement.json").read_text(encoding="utf-8"))
    bank.update(extras)
    return extras


def extend(item, fn, typescript):
    label = item.pop("label")

    def tick(index, value):
        if not cases and len(frames) < 12:
            frames.append(
                dict(
                    values=original[:],
                    at=[index],
                    state=str(value),
                    reason=label + ". Predict the current value.",
                )
            )

    frames = []
    cases = []
    from collections import defaultdict

    scope = dict(table=lambda n: defaultdict(int), vec=lambda n: [0] * n, tick=tick)
    # Only the reviewed build-time examples in methods.py are traced here.
    exec(ast.unparse(fn), scope)
    for original in item.pop("inputs"):
        want = scope[fn.name](original[:], len(original))
        cases.append([original, want])
    if not frames or frames[-1]["state"] != str(cases[0][1]):
        frames.append(
            dict(
                values=cases[0][0],
                at=[],
                state=str(cases[0][1]),
                reason="Combine the intermediate results. What is the final answer?",
            )
        )
    item.update(frames=frames, cases=cases)
    code = typescript.split("function solve", 1)[1].split("const data:")[0]
    code = (
        code.replace("Array<number>", "Array")
        .replace("(a: number[], n: number): number", "(a, n)")
        .replace("Map<number, number>", "Map")
    )
    item["code"] = (
        "const n = Number(readline());\nconst a = readline().trim().split(/\\s+/).map(Number);\nfunction solve"
        + code
        + "print(solve(a, n));\n"
    )
    assert len({x[1] for x in cases}) > 1, item["title"]


def build():
    align_costs()
    extras = additional()
    data = {}
    methods = (root / "methods.py").read_text(encoding="utf-8")
    names = [json.loads(k) for k in re.findall(r'^# (".*")$', methods, re.M)]
    functions = [f for f in ast.parse(methods).body if isinstance(f, ast.FunctionDef)]
    for k, fn in zip(names, functions, strict=True):
        item = bank[k]
        src = ast.unparse(fn.body)
        group = {lang: render(lang, src, item["algorithm"]) for lang in langs}
        if k in extras:
            extend(item, fn, group["TypeScript"])
        data[k] = group
        # Only the authored reference is tested. No user inputs enter this script.
        scope = {}
        exec(group["Python"].split("\ndata = list(map")[0], scope)
        for a, want in item["cases"]:
            got = scope["solve"](a[:], len(a))
            assert got == want, (k, a, want, got)
    assert set(data) == set(bank)
    (dest / "exercises.json").write_text(
        json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (dest / "solutions.json.gz").write_bytes(
        gzip.compress(json.dumps(data, ensure_ascii=False).encode(), mtime=0)
    )
    print("Verified", len(data), "portable algorithms against all cases")


if __name__ == "__main__":
    build()
