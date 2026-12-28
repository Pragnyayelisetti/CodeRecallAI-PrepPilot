"""Evidence-based code review. Only compare trusted references or observed signals."""

import re

COACHING = {
    "Arrays": (
        "Read each required value once and update the running answer as it arrives.",
        "If the answer depends only on the previous value, keep it and the best score instead of a second array.",
    ),
    "Hashing": (
        "Look up a key once per item. A scan inside that pass can make the work quadratic.",
        "Keep only the count, index or membership needed per distinct key. Compact counters work for a small bounded key range.",
    ),
    "Strings": (
        "Use indices to compare spans. Creating a new substring in a loop can copy the same text many times.",
        "Keep offsets instead of materializing every substring. Check the character set before using a fixed-size table.",
    ),
    "Sliding Window": (
        "Update the total or frequency of only the incoming and outgoing values.",
        "Store a running sum for a fixed window on indexed input. A stream may need a ring buffer for outgoing values.",
    ),
    "Two Pointers": (
        "Prove why a discarded position cannot improve the result before advancing an endpoint.",
        "Prefer indices over slices. Mutate the input only when the problem permits it.",
    ),
    "Binary Search": (
        "Check that the search space shrinks at every comparison. Count the cost of the predicate separately.",
        "Keep two indices rather than copying halves. An iterative search also avoids recursion frames.",
    ),
    "Dynamic Programming": (
        "Count reachable states times transitions per state. Cache a state only when it can recur.",
        "If transitions use only the preceding row, try rolling rows. Keep parents separately if a reconstruction is required.",
    ),
    "Graphs": (
        "Visit only relevant edges. Compare a dense matrix with adjacency lists for this graph density.",
        "For a sparse graph keep adjacency lists. Reuse the distance array for visited state when a sentinel is unambiguous.",
    ),
    "Trees": (
        "Try passing child summaries upward once instead of walking a subtree for each ancestor.",
        "Count recursion depth in the space bound. A skewed tree may need an explicit stack.",
    ),
    "Stacks": (
        "Charge each push and pop to its element. A nested pop loop can still be linear.",
        "Keep indices when values can be read from the input. Store values alone when positions are irrelevant.",
    ),
    "Queues": (
        "Check for shifting the full queue on each removal. A head index or deque avoids repeated copying.",
        "Use a circular buffer when you know the maximum capacity. Drop expired records promptly.",
    ),
    "Sorting": (
        "Check whether the task needs full ordering or just a boundary. Use a histogram only with bounded keys.",
        "Check whether stability or preserving input order is required before switching to an in-place method.",
    ),
    "Linked Lists": (
        "Avoid restarting at the head to find a previous node. Carry the previous link during traversal.",
        "If mutation is allowed, rewire links in place. Save the old successor before each change.",
    ),
    "Backtracking": (
        "Prune a branch only when no completion can satisfy the constraint. Test the pruning rule on a small exhaustive case.",
        "Undo edits after returning from a branch. Copy a path only when retaining an answer.",
    ),
    "Number Theory": (
        "Reuse remainders or factor counts across repeated queries when the bounds allow preprocessing.",
        "Precompute only up to the largest input. Keep arithmetic wide enough for intermediate products.",
    ),
    "Greedy": (
        "Verify the choice rule with an exchange argument before optimizing the ordering step.",
        "After ordering, track the current boundary rather than copying all feasible plans.",
    ),
    "Heaps and Ranges": (
        "Use the cheapest structure supporting the actual mix of updates and queries.",
        "Keep only the required candidates. A prefix table is sufficient for static sums.",
    ),
    "Bit Manipulation": (
        "Combine independent flags with masks when the word width is bounded.",
        "Keep only the bit counts needed by the result. Check signed shifts and word width.",
    ),
}


def review_attempt(code, language, spec, reference, accepted):
    topic = spec["topic"]
    speed, memory = COACHING[topic]
    stripped = re.sub(r"(?m)^[ \t]*(?://|#(?!include)|--).*$", "", code)

    def line(pattern):
        return next(
            (
                i
                for i, s in enumerate(stripped.splitlines(), 1)
                if re.search(pattern, s)
            ),
            None,
        )

    def hit(pattern):
        return bool(re.search(pattern, stripped))

    sort = line(r"\b(?:sort|sorted|qsort|sort_unstable|stable_sort)\s*[(<]")
    alloc = line(
        r"\b(?:vector<|new\s+(?:Array|int|long)|Array\.from|list\(|\w+\s*\[\s*n\s*\]|\.split\()"
    )
    copy = line(r"\.(slice|substr|substring|copy|shift|splice)\s*\(")
    index = line(r"\.(?:includes|indexOf|count|findIndex)\s*\(")
    hashset = line(
        r"\b(?:unordered_set|unordered_map|HashSet|HashMap|set\(|dict\(|new\s+Set|new\s+Map|hashSetOf)"
    )
    loops = len(re.findall(r"\b(?:for|while)\s*[( ]|\.forEach\(", stripped))
    exact = code.strip() == reference.strip()
    time_cost, _, space_cost = spec["cost"].partition("·")
    linear = bool(re.search(r"O\(n(?: expected)?\)", time_cost, re.I))
    fixed_space = bool(re.search(r"O\(1\)", space_cost))
    if linear and exact:
        speed = (
            "This matches the reference time bound. If every element can affect the result, reading the input already takes linear time. "
            + speed
        )
    if fixed_space and exact:
        memory = "The reference already uses constant working space. The extra storage cannot improve in order. Check input buffering if total memory matters."
    title = "Review the bounds"
    evidence = "The chart shows the reference algorithm. An arbitrary program’s complexity cannot be inferred from its output."
    if sort and linear and not exact:
        title = "Check the ordering step"
        evidence = f"Line {sort} uses a sort. A full comparison sort typically adds O(n log n) work. The reference avoids that step."
    elif (
        index
        and loops
        and topic in ("Hashing", "Arrays", "Sliding Window", "Strings")
        and not exact
    ):
        title = "Check for repeated scans"
        evidence = f"Line {index} uses a search. If this scans all n items for every input, it can cost O(n²)."
    elif copy and loops and not exact:
        title = "Check repeated copies"
        evidence = f"Inspect line {copy}. Copying or shifting a growing sequence on every iteration can add O(n²) work."
    elif exact:
        title = "Matches the reference"
        evidence = "Your source matches the selected reference. Its stated cost assumes the problem’s input constraints and excludes input storage unless indicated."
    elif (
        spec["algorithm"] == "Adjacent pairs"
        and loops in (1, 2)
        and hit(r"\[\s*\w+\s*(?:[+-]\s*1)\s*\]")
        and not sort
    ):
        title = "Adjacent scan detected"
        evidence = "Your code reads neighbouring positions. A single scan with constant work per pair is O(n) time and O(1) extra space. Every value can affect the answer."
    elif topic == "Hashing" and hashset and loops and linear:
        title = "Hash lookup detected"
        evidence = f"Line {hashset} uses a lookup structure. One pass with expected O(1) lookup per item gives expected O(n) time. Count the distinct stored keys for space."
    elif alloc:
        evidence = f"Check the storage on line {alloc}. Distinguish the original input from any second collection you allocate. Compare your passes with the steps in the diagram."
    if spec["algorithm"] == "Adjacent pairs":
        speed = "For n values there are n−1 adjacent sums. A linear scan is asymptotically optimal. Initialize with the first pair so all-negative inputs work."
        memory = "Read the first two values, then retain only the previous value and the best sum. This uses O(1) working storage even for streamed input."
    elif spec["algorithm"] == "Set membership":
        speed = "Stop at the first repeated ID. With unrestricted keys a full scan may be required, so expected O(n) is already a strong bound."
        memory = "A set needs O(u) entries for u distinct IDs. For IDs bounded to a small range, use a bitset. Sorting loses encounter order."
    elif fixed_space and not exact:
        memory = "The reference already uses constant auxiliary space. " + memory
    if accepted is False:
        title = "Fix correctness first"
        evidence = (
            "Inspect the first failing case before tuning performance. " + evidence
        )
    return dict(title=title, evidence=evidence, speed=speed, memory=memory, match=exact)
