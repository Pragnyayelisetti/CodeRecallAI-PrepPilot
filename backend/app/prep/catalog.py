"""Original bite-size lessons, practice tasks, and assessment prompts."""

LANGUAGES = {
    "JavaScript": 63,
    "Python": 71,
    "C++": 54,
    "Java": 62,
    "C": 50,
    "TypeScript": 74,
    "Go": 60,
    "Rust": 73,
    "C#": 51,
    "Kotlin": 78,
    "Ruby": 72,
    "PHP": 68,
    "Swift": 83,
    "Scala": 81,
}
ROLES = {
    "Software Engineer": [
        "Arrays",
        "Hashing",
        "Binary Search",
        "Dynamic Programming",
        "Graphs",
        "Stacks",
        "Sorting",
        "Strings",
    ],
    "Backend Engineer": [
        "Hashing",
        "Queues",
        "Graphs",
        "Binary Search",
        "SQL",
        "APIs",
        "Stacks",
        "Arrays",
    ],
    "Frontend Engineer": [
        "Stacks",
        "Strings",
        "Arrays",
        "Hashing",
        "UI State",
        "APIs",
        "Sorting",
        "Queues",
    ],
    "Full Stack Engineer": [
        "APIs",
        "Arrays",
        "UI State",
        "SQL",
        "Hashing",
        "Graphs",
        "Queues",
        "Strings",
    ],
    "Data Analyst": [
        "SQL",
        "Sorting",
        "Arrays",
        "Hashing",
        "Statistics",
        "Binary Search",
        "Strings",
    ],
    "ML Engineer": [
        "Statistics",
        "Arrays",
        "Sorting",
        "Dynamic Programming",
        "Hashing",
        "Binary Search",
        "Graphs",
    ],
    "Mobile Engineer": [
        "UI State",
        "Queues",
        "Stacks",
        "Strings",
        "APIs",
        "Hashing",
        "Arrays",
    ],
    "DevOps Engineer": [
        "Graphs",
        "Queues",
        "Hashing",
        "APIs",
        "Binary Search",
        "Stacks",
        "Arrays",
    ],
    "QA Engineer": [
        "Binary Search",
        "Stacks",
        "APIs",
        "Arrays",
        "Strings",
        "SQL",
        "Hashing",
    ],
}
# topic -> lesson title, explanation, worked example, check, correct answer then distractors
LESSONS = {
    "Arrays": (
        "Keep a running total",
        "When adjacent ranges overlap, reuse the sum. Slide a fixed window by subtracting its outgoing element and adding the incoming one. This turns a full rescan per window into constant work per shift.",
        "For [4, 2, 8, 1] and width 2, start at 6. Replace 4 with 8 to get 10. Replace 2 with 1 to get 9. The best window sums to 10.",
        "For [5, 1, 4, 3], what is the largest sum of two neighbours?",
        "7",
        "9",
        "6",
    ),
    "Hashing": (
        "Remember what you have seen",
        "A set stores a key once. Test membership before insertion to spot a repeat. Use a map when each key needs a count or an index. Expected lookup is constant time, with extra space for distinct keys.",
        "For [8, 3, 8, 3], the set grows to {8, 3}. The next 8 is already present, so the first repeat is 8.",
        "Which operation must happen first when detecting a duplicate?",
        "Check membership",
        "Insert the key",
        "Clear the set",
    ),
    "Binary Search": (
        "Shrink a sorted interval",
        "Keep [lo, hi) as the candidate interval. If a[mid] is below the target, discard everything through mid. Otherwise keep mid as a possible boundary. When lo meets hi, check that index.",
        "To find the first 5 in [1, 5, 5, 7], mid 2 gives hi = 2. Mid 1 gives hi = 1. Mid 0 gives lo = 1. The answer is 1.",
        "How many elements remain after one balanced comparison on 1024 items, at most?",
        "512",
        "1023",
        "10",
    ),
    "Dynamic Programming": (
        "Choose a state before a recurrence",
        "For the largest non-adjacent sum, let best(i) represent the best total through index i. Skip this item or take it and add best(i−2). Keep only two previous states. Allow an empty selection worth zero.",
        "Values [4, 5, 4] produce states 4, 5, 8. Picking the single largest value loses to picking both ends.",
        "What is best for [2, 9, 1, 5]?",
        "14",
        "17",
        "9",
    ),
    "Graphs": (
        "Visit each reachable node once",
        "For an unweighted graph, breadth-first search visits nodes in increasing distance. Mark a node as visited when you enqueue it. Store its parent if you need to recover the path.",
        "For A → B, A → C and B → C, the queue starts with A. Discover B and C at distance one. B cannot improve the route to C.",
        "Which container preserves BFS layer order?",
        "FIFO queue",
        "LIFO stack",
        "Unordered set",
    ),
    "Stacks": (
        "Match nested operations",
        "Push each opening symbol. A closing symbol must match the latest unmatched opener. Reject a closer if the stack is empty. At the end require an empty stack.",
        "In (()), two pushes precede two pops. In )(, the first pop fails even though total counts match.",
        "Which string fails on its first character?",
        ")()(",
        "(())",
        "(()",
    ),
    "Queues": (
        "Model a waiting line",
        "A FIFO queue serves the oldest arrival first. Store arrival times to compute wait. When only backlog matters, keep a counter and clamp it at zero after service.",
        "If three jobs arrive, one leaves, and four more arrive, six are waiting. Service capacity cannot be saved for future arrivals.",
        "Starting empty, serve 3 then receive 2. How many wait?",
        "2",
        "0",
        "−1",
    ),
    "Sorting": (
        "Order data for the next operation",
        "Sorting makes adjacent comparisons useful. The closest pair in sorted order is always adjacent. For a small bounded key range, counting occurrences can replace comparison sorting.",
        "Sorted [2, 7, 9, 20] has gaps 5, 2, 11. The smallest gap is 2.",
        "After sorting, how many adjacent gaps are there for n items with n ≥ 1?",
        "n − 1",
        "n²",
        "n + 1",
    ),
    "Strings": (
        "Track consecutive runs",
        "Scan left to right. Extend the run when the next symbol matches. Otherwise restart the length at one. Keep a separate maximum so a shorter final run cannot overwrite the record.",
        "In aaabbc the lengths are 3, 2 and 1. The last run is 1, but the longest is 3.",
        "What is the longest run in abbaaaabb?",
        "4",
        "5",
        "2",
    ),
    "SQL": (
        "Aggregate without double counting",
        "A one-to-many join repeats the parent row once per child. Decide the grain of your result first. Aggregate child rows by the parent key before summing parent amounts. WHERE filters rows and HAVING filters groups.",
        "One order worth 200 joined to three items gives three rows. Summing the order total now gives 600. Group items by order before joining.",
        "Which clause filters groups by COUNT(*) > 2?",
        "HAVING",
        "WHERE",
        "ORDER BY",
    ),
    "APIs": (
        "Make a retry safe",
        "When a write times out the caller cannot tell whether it succeeded. Give each operation an idempotency key, store a request fingerprint and result atomically, and replay that result on retries of the same request.",
        "Two POSTs with the same payment key should return the first receipt. A different payload reusing that key should be rejected.",
        "Which value should stay the same across retries of one request?",
        "Idempotency key",
        "Attempt count",
        "Send timestamp",
    ),
    "UI State": (
        "Keep stale responses off screen",
        "Separate input, loading, success and error states. Give requests a sequence number or cancel previous work. Apply a response only if it belongs to the current query.",
        "Search for ca, then cat. If cat arrives first, the slower ca response must be ignored.",
        "What should happen to a completed request for an old query?",
        "Ignore it",
        "Replace the newest data",
        "Clear all input",
    ),
    "Statistics": (
        "Choose a useful summary",
        "The mean uses every value and reacts to outliers. The median uses the central rank after sorting. For even sample sizes average the two central values. Always state the unit.",
        "For latencies [2, 3, 4, 5, 96] ms, the median is 4 ms and the mean is 22 ms. A high percentile exposes the slow tail.",
        "Which is the median of [8, 2, 4, 6]?",
        "5",
        "4",
        "6",
    ),
    "LLD": (
        "Separate policy from state",
        "Start with a use case, list the objects that own mutable state, then write the contracts between them. Put interchangeable behaviour behind an interface. Specify invalid transitions and who rejects them.",
        "For a car park, a Spot owns availability. A Ticket owns check-in time. A FeePolicy computes cost. The lot reserves a spot atomically and returns a ticket.",
        "Where should interchangeable pricing logic live?",
        "FeePolicy",
        "A global mutable fee",
        "A display label",
    ),
    "System Design": (
        "Trace the read and write paths",
        "Define traffic, consistency and latency goals. Estimate reads per second, then sketch an API, durable storage and a cache. Explain cache misses, invalidation, hot keys and recovery.",
        "A short-link redirect reads cache by slug. On miss, read the database, fill the cache with a TTL, then redirect. Creating a slug requires a unique constraint.",
        "Which component should preserve a link after cache eviction?",
        "Durable database",
        "Another browser tab",
        "An in-memory counter",
    ),
}
# Every task consumes n, then one line with n integers. Keep private tests on the server.
TASKS = {
    "Arrays": (
        "Peak traffic",
        "Return the maximum sum of exactly two neighbouring minutes. n ≥ 2.",
        "Add each adjacent pair once. Keep the largest sum, starting with the first pair.",
        "O(n) time · O(1) space",
        [([3, 1, 7, 4, 2], 11), ([-9, -4, -2], -6), ([0, 0], 0), ([5, 5, 1, 9], 10)],
    ),
    "Hashing": (
        "Repeat request",
        "Return the first ID encountered for the second time, or −1 if all IDs are unique. IDs are positive.",
        "Store visited IDs in a set. Test before adding each ID, then stop on the first hit.",
        "Expected O(n) time · O(n) space",
        [([5, 2, 8, 2, 5], 2), ([7], -1), ([9, 9, 8], 9), ([1, 2, 3, 4], -1)],
    ),
    "Binary Search": (
        "First available slot",
        "The sorted list holds signed slot offsets. Return the zero-based index of the first non-negative offset, or n if none exists.",
        "Start lo = 0, hi = n. A negative midpoint moves lo to mid + 1. Otherwise set hi to mid. Return lo.",
        "O(log n) search · O(1) extra space",
        [([-8, -3, 0, 0, 7], 2), ([-5, -1], 2), ([1, 2, 3], 0), ([-2, 3], 1)],
    ),
    "Dynamic Programming": (
        "Night shifts",
        "Select non-neighbouring shifts to earn the largest total. You may skip all shifts. Print that total.",
        "Keep older and best, initially zero. At each shift update them together to best and max(best, older + pay).",
        "O(n) time · O(1) space",
        [([4, 5, 4, 1, 6], 14), ([-1, -5], 0), ([7], 7), ([2, 8, 9, 3], 11)],
    ),
    "Graphs": (
        "Service chain",
        "Each service points to one other service by zero-based index, possibly itself. Starting at 0, how many distinct services do you reach before a repeat?",
        "Follow the outgoing edge while the current index is new. Add the index to a visited set before moving. Return its size.",
        "O(n) time · O(n) space",
        [([2, 0, 3, 4, 2], 4), ([0], 1), ([1, 0, 2], 2), ([1, 2, 3, 0], 4)],
    ),
    "Stacks": (
        "Undo history",
        "A positive value pushes an edit. A zero undoes the latest edit if one exists. Print the top edit, or −1 if empty.",
        "Maintain a stack. Append positive values. For a zero, pop only when nonempty. Read the last value.",
        "O(n) time · O(n) space",
        [([7, 2, 0, 5, 0], 7), ([0, 0], -1), ([2, 2, 0, 0], -1), ([0, 4, 7], 7)],
    ),
    "Queues": (
        "Worker backlog",
        "Positive numbers add jobs. Negative numbers serve up to that many jobs. Starting empty, return the largest backlog ever observed.",
        "Update pending = max(0, pending + change) and record the largest pending value so far.",
        "O(n) time · O(1) space",
        [([3, -5, 4, 2, -3], 6), ([-3, -2], 0), ([2, -1, 5], 6), ([4, 3, -8], 7)],
    ),
    "Sorting": (
        "Closest readings",
        "Find the minimum absolute difference between values at two distinct positions. n ≥ 2.",
        "Sort numerically. Scan adjacent differences. Any pair skipping an item cannot have a smaller gap.",
        "O(n log n) comparison sort · O(n) scan",
        [([8, 3, 16, 6, 1], 2), ([1, 1], 0), ([-8, -3, 1], 4), ([5, 30], 25)],
    ),
    "Strings": (
        "Longest signal",
        "Each number is a symbol ID. Return the length of the longest consecutive run of equal symbols.",
        "Start a new run at each change. Track the longest length after every symbol, including the last.",
        "O(n) time · O(1) space",
        [([2, 2, 1, 1, 1, 4], 3), ([4], 1), ([4, 3, 2, 1], 1), ([8, 8, 8, 8], 4)],
    ),
}
DESIGNS = {
    "LLD": [
        (
            "Design a library checkout",
            "Model copies, members and loans. Prevent two members borrowing the same copy. Show a return and an overdue fee.",
            ["copy", "member", "loan", "return", "fee", "lock|atomic|transaction"],
            "Use one Copy per physical book. Borrow creates a Loan for a Member inside a transaction that checks availability. Return closes the loan once. A separate fee policy computes the charge.",
        ),
        (
            "Design a lift controller",
            "Model calls, car movement, door safety and scheduling. Explain a new dispatch policy.",
            [
                "request|call",
                "door",
                "state",
                "queue",
                "policy|strategy",
                "sensor|safety",
            ],
            "Separate a Car state machine from a DispatchPolicy. Queue calls by direction. A door sensor blocks motion until closed. Test a new call during a direction change.",
        ),
    ],
    "System Design": [
        (
            "Design a notification service",
            "Deliver a million reminders per day. Handle retries, duplicates and user preferences.",
            [
                "api",
                "queue",
                "worker",
                "retry|backoff",
                "idempoten|dedup",
                "preference",
            ],
            "An API stores preferences and enqueues deliveries. Workers check opt-outs, deduplicate by event and channel, retry with backoff and move terminal failures to a dead-letter queue.",
        ),
        (
            "Design a campus leaderboard",
            "Support frequent score updates and fast top-100 reads. Explain tie breaks and recovery.",
            [
                "write|update",
                "cache",
                "database|storage",
                "tie",
                "rank|sort",
                "rebuild|recover",
            ],
            "Persist score events with unique IDs. Update a sorted set for ranks, break ties by earliest completion and cache top 100. Rebuild from durable events after a failure.",
        ),
    ],
}

# Full coding bank. Stable keys keep earlier saved solutions and drafts usable.
import json
from pathlib import Path

EXERCISES = json.loads(
    Path(__file__).with_name("exercises.json").read_text(encoding="utf-8")
)
edge_cases = json.loads(
    Path(__file__).with_name("edge_cases.json").read_text(encoding="utf-8")
)
for ident, additions in edge_cases.items():
    EXERCISES[ident]["cases"].extend(additions)
LEVELS = ["Easy", "Medium", "Hard"]
BANK = {}
for key, record in EXERCISES.items():
    task = tuple(record[k] for k in ("title", "desc", "method", "cost", "cases"))
    group = record["topic"]
    BANK.setdefault(group, []).append(key)
    TASKS.setdefault(group, task)
for ids in BANK.values():
    ids.sort(key=lambda k: LEVELS.index(EXERCISES[k]["level"]))

LESSONS.update(
    {
        "Sliding Window": (
            "Keep a valid interval",
            "Move a right boundary to add data, then shrink from the left until a rule holds again. If each element enters and leaves once, the scan is linear even with a nested while loop.",
            "For [1,2,1,3] with at most two kinds, adding 3 forces the removal of 1 and 2. The longest valid slice has length 3.",
            "How many times can the left pointer advance in a length-n scan?",
            "At most n",
            "At most once",
            "Exactly n squared",
        ),
        "Two Pointers": (
            "Eliminate a boundary",
            "Move two indices toward one another only when you can prove which boundary cannot improve the answer. A sorted array turns a comparison into an elimination rule.",
            "For target 9 in [1,3,5,8], the outside pair already matches. For target 11 the sum is too small, so advance the smaller side.",
            "In a sorted array the outer sum is too large. Which pointer moves?",
            "Right moves left",
            "Left moves right",
            "Both move outward",
        ),
        "Trees": (
            "Compose child results",
            "A tree has a unique path between any two nodes. A recursive call needs a clear contract. Postorder computes child results before combining them at the parent.",
            "If left and right heights are 2 and 4, the parent height in nodes is 1 + max(2,4) = 5.",
            "Which order visits both children before their parent?",
            "Postorder",
            "Preorder",
            "Level order",
        ),
        "Linked Lists": (
            "Rewire one link safely",
            "Every node holds data and a link. In a reversal, save the next link before replacing it with the previous node. Keep the reversed prefix separate from the unread suffix.",
            "In A → B → C, first save B, then clear A.next. Move previous to A and current to B. The next move sets B.next to A.",
            "What do you save before overwriting current.next?",
            "The next node",
            "The tail value only",
            "A sorted copy",
        ),
        "Greedy": (
            "Justify a local choice",
            "A greedy solution commits to one choice before solving the rest. Prove it using an exchange argument or a boundary that always dominates the other choices.",
            "Choose the meeting ending first. Replacing an optimal schedule’s first meeting with this one leaves at least as much room for later meetings.",
            "Which meeting leaves the most time for the remaining non-overlapping meetings?",
            "Earliest finish",
            "Longest duration",
            "Latest start",
        ),
        "Bit Manipulation": (
            "Inspect one bit at a time",
            "A mask with bit k set is 1 shifted left by k. AND inspects bits, OR sets them and XOR toggles them. Track signedness and integer width in your language.",
            "13 in binary is 1101. AND with 0100 gives 0100, so bit 2 is set when counting from zero.",
            "What does x XOR x return?",
            "0",
            "x",
            "1",
        ),
    }
)
ROLES["Software Engineer"] += [
    "Trees",
    "Two Pointers",
    "Linked Lists",
    "Sliding Window",
    "Greedy",
    "Bit Manipulation",
]
ROLES["Backend Engineer"] += ["Trees", "Sliding Window"]
ROLES["Frontend Engineer"] += ["Trees"]
ROLES["ML Engineer"] += ["Trees", "Sliding Window"]
ROLES["Mobile Engineer"] += ["Bit Manipulation"]
ROLES["QA Engineer"] += ["Two Pointers"]

for line in """LLD;Parking garage;Assign the nearest compatible space across floors. Handle two simultaneous entries and a lost ticket.;space ticket vehicle fee lock;A Garage owns floors and spaces. A policy ranks compatible spaces. Lock a space while issuing a ticket. Keep payment separate so an expired ticket can be reissued against a vehicle.
LLD;Expense sharing;Split a bill by unequal shares, round to cents and settle part of a debt.;expense share balance cent settlement;Represent money in integer cents. Validate shares against the total. Append expenses and settlements to a ledger and derive balances from it.
LLD;Vending machine;Model coin insertion, change, empty products, cancellation and failed dispensing.;state change refund inventory dispense;A state machine validates the inserted amount. Reserve inventory and change before dispensing. A failed motor rolls back stock and starts one refund.
LLD;Cinema reservations;Hold adjacent seats for five minutes. Handle late payment and simultaneous claims.;seat hold payment expiry transaction;Keep a hold with an expiry and one owner per seat. Confirm every seat in one transaction. A late payment goes to refund processing.
LLD;Undoable drawing editor;Support drawing, undo, redo and a single undo for a grouped edit.;command undo redo stack group;Encapsulate each edit as a reversible command. Maintain undo and redo stacks. Clear redo after a fresh edit and use a composite for a group.
LLD;Food delivery order;Separate preparation, courier assignment and refunds. Handle a cancelled pickup.;order state courier refund event;An Order validates state transitions. A dispatcher selects a courier. Emit an event once on cancellation and track the refund independently.
LLD;In-memory cache;Build a capacity-limited cache with constant-time lookup, eviction and optional expiry.;map list eviction expiry lock;A map points to doubly linked list nodes. Reads move a node to the front. Evict from the tail. Check expiry on read and protect mutations with one lock.
LLD;Meeting room calendar;Book recurring meetings across time zones. Detect overlapping bookings and allow one exception.;room interval timezone recurrence conflict;Store recurrence in the organizer timezone. Expand a bounded horizon to UTC intervals. Test for conflict over half-open intervals and record exceptions by occurrence.
LLD;Subscription billing;Support trials, monthly renewal and upgrading a plan midway through a cycle.;plan invoice payment retry proration;Pricing computes the proration. Issue one invoice per subscription and cycle. Reuse the payment key on retry and record plan changes separately.
LLD;Chess clock;Track time per player with increments and pause support. Prevent double presses.;player turn clock pause increment;Inject a monotonic clock. Only the active player may end a turn. Charge elapsed time once, add the increment and change owner atomically.
System Design;Short link service;Support high read traffic, custom aliases and expiry. Measure click counts separately.;alias cache expiry redirect queue;Reserve aliases with unique writes. Cache valid redirects until expiry and enqueue click events so analytics cannot delay reads.
System Design;Messaging inbox;Handle offline delivery, reconnects and ordering within a conversation.;sequence websocket queue cursor dedup;Partition logs by conversation and assign sequence numbers. Clients reconnect with a cursor. Deduplicate retries before appending and stream new messages over WebSocket.
System Design;Photo sharing;Ingest large images and deliver thumbnails globally. Support private albums.;upload storage thumbnail cdn permission;Use scoped upload URLs to object storage. Workers create thumbnails. Check album permission before signing short-lived CDN links and expire old versions.
System Design;Ride matching;Find nearby drivers, prevent two riders claiming the same driver and handle timeouts.;location index lease driver timeout;Update a geographic index from driver locations. Create a short lease using a conditional update. Confirm one match or release the driver after timeout.
System Design;Inventory flash sale;Sell limited stock during a burst of requests without overselling or double charging.;queue inventory reservation payment idempot;Serialize inventory updates by product. Hold a reservation with expiry. Process payment using idempotency keys and reconcile late confirmations.
System Design;Online judge;Execute untrusted code for a contest and return verdicts fairly across languages.;sandbox queue limit worker verdict;Queue submissions by contest and enforce quotas. Isolated workers run with memory, time and network limits. Persist verdicts once and destroy the sandbox.
System Design;Search suggestions;Serve autocomplete at low latency while updating popular suggestions every minute.;prefix index cache ranking update;Build a versioned prefix index. Cache popular prefixes, aggregate recent counts and publish ranking snapshots with a rollback pointer.
System Design;Event analytics;Report unique daily users from late and duplicated events. Offer reproducible totals.;event dedup window storage late;Keep immutable events in durable storage. Deduplicate by event ID, aggregate within event-time windows and correct late arrivals using a bounded backfill.
System Design;Video playback;Design upload, transcoding and adaptive playback for a global classroom.;segment bitrate storage cdn queue;Queue transcoding after durable upload. Encode aligned segments at several bitrates and publish a manifest only after validation. Serve segments through a CDN.
System Design;Shared notes;Allow concurrent edits, offline work and recovery after a crash.;operation conflict version snapshot sync;Assign operation IDs, persist an ordered log and define a conflict policy. Resume sync from the last acknowledged version and periodically compact into snapshots.""".splitlines():
    section, title, prompt, keys, guide = line.split(";")
    DESIGNS[section].append((title, prompt, keys.split(), guide))

LESSONS.update(
    {
        "Number Theory": (
            "Work with divisibility",
            "The GCD is the largest size that divides every group exactly. The LCM is the earliest shared multiple. Use a GCD to reduce the product when computing the LCM.",
            "For periods 6 and 8, the GCD is 2. Divide 6 by 2 and multiply by 8 to find a shared period of 24.",
            "When do periods of 4 and 6 first coincide after time zero?",
            "12",
            "2",
            "24",
        ),
        "Backtracking": (
            "Choose, explore and undo",
            "Keep a partial assignment. Reject it only when no extension can succeed. Undo each choice before trying a sibling, so both branches see the same starting state.",
            "To reach 4 with positive weights [3, 2, 1], reject 3+2, undo the 2 and try 3+1. Stopping above the target would be unsafe with negative weights.",
            "Which branch can be discarded for target 5 if every remaining weight is positive?",
            "Current sum 6",
            "Current sum 4",
            "Current sum 0",
        ),
        "Heaps and Ranges": (
            "Choose an index for the query",
            "A heap exposes one extreme quickly. A prefix array answers fixed sum queries after one scan. For changing data, consider a Fenwick tree or a segment tree.",
            "For [8, 3, 5], prefixes are [0, 8, 11, 16]. The sum at positions 1 through 2 is 16 minus 8, or 8.",
            "Which structure answers static range sums in constant time after linear preprocessing?",
            "Prefix array",
            "Min heap",
            "FIFO queue",
        ),
    }
)

from .studio import extend

extend(DESIGNS)
