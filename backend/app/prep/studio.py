"""Domain briefs with separate modelling and operational constraints."""

DOMAINS = [
    (
        "Rail reservations",
        "berth",
        "reserve a seat for a segment",
        "available → held → paid → cancelled",
        "two trips overlap on only one leg",
        "Use a segment bitmap per seat and a versioned hold. Two disjoint routes may share a seat.",
        "seat|segment|berth",
    ),
    (
        "Hospital appointments",
        "slot",
        "book the next available visit",
        "open → pending → confirmed → completed",
        "a doctor blocks time while a patient is confirming",
        "Lock the schedule revision, reserve the slot and notify displaced patients through an outbox.",
        "visit|doctor|slot",
    ),
    (
        "Course enrolment",
        "section",
        "join a class with a waitlist",
        "requested → waiting → enrolled → dropped",
        "two students take the last seat while someone drops",
        "Use a capacity counter and a stable waitlist position. Promote a single waiting student after commit.",
        "student|capacity|waitlist",
    ),
    (
        "Campus printing",
        "job",
        "reserve a printer and upload a file",
        "queued → printing → collected → purged",
        "the printer restarts after releasing a page",
        "Spool by job and page number. Confirm the last acknowledged page and expire documents after collection.",
        "page|print|job",
    ),
    (
        "Scholarship review",
        "application",
        "route an application through two reviews",
        "draft → submitted → reviewed → awarded",
        "one reviewer has a conflict of interest",
        "Version each application and separate reviewer assignments from scores. Keep an immutable decision history.",
        "review|award|score",
    ),
    (
        "Electric vehicle charging",
        "connector",
        "reserve a charger and meter energy",
        "free → held → charging → settled",
        "meter events arrive out of sequence",
        "Keep a sequence per connector and derive charges from monotonic meter readings. Reconcile incomplete sessions.",
        "meter|energy|connector",
    ),
    (
        "Warehouse fulfilment",
        "order line",
        "allocate items across warehouses",
        "unallocated → reserved → packed → shipped",
        "a damaged batch is recalled after packing",
        "Store a stock ledger per SKU and site. Track lot identifiers through every movement for recall.",
        "sku|stock|batch|lot",
    ),
    (
        "Interview scheduling",
        "panel",
        "find an overlap across calendars",
        "proposed → held → accepted → closed",
        "an interviewer changes time zones",
        "Store UTC instants and display each calendar in its local time. Reject stale availability versions.",
        "calendar|zone|panel",
    ),
    (
        "Food pickup",
        "ticket",
        "assign a pickup time to a kitchen order",
        "accepted → preparing → ready → collected",
        "a kitchen stops taking orders for ten minutes",
        "Reserve a time bucket based on prep capacity. Publish revised pickup estimates for delayed tickets.",
        "kitchen|pickup|ticket",
    ),
    (
        "Exam grading",
        "attempt",
        "grade a submission against a fixed rubric",
        "received → queued → graded → appealed",
        "the rubric changes after a student appeals",
        "Bind attempts to immutable rubric versions and store every regrade as a separate result.",
        "grade|rubric|attempt",
    ),
    (
        "Video captions",
        "segment",
        "publish subtitles while a stream is live",
        "received → transcribed → corrected → published",
        "a correction arrives after playback",
        "Identify each segment by stream and start time. Retain revisions and refresh only the changed interval.",
        "caption|stream|segment",
    ),
    (
        "Expense claims",
        "claim",
        "submit receipts for reimbursement",
        "draft → approved → scheduled → reimbursed",
        "a receipt is attached to two claims",
        "Identify receipts by vendor and invoice. Reconcile payouts using the claim identifier and store a decision ledger.",
        "receipt|claim|invoice",
    ),
    (
        "Shared bicycles",
        "bike",
        "unlock a bike and close a ride",
        "docked → reserved → riding → returned",
        "the dock loses its network after the bike is returned",
        "Keep offline dock receipts with sequence numbers and reconcile the fare using the recorded return time.",
        "dock|bike|ride",
    ),
    (
        "Notification delivery",
        "message",
        "deliver study reminders across channels",
        "queued → dispatched → acknowledged → archived",
        "a learner opts out while a send is queued",
        "Check preferences immediately before sending. Use a stable delivery key and keep provider receipts.",
        "preference|delivery|message",
    ),
    (
        "Document collaboration",
        "edit",
        "merge changes from two offline clients",
        "local → synced → merged → visible",
        "one editor deletes a paragraph another is editing",
        "Use stable paragraph IDs and track the base revision. Surface an explicit conflict when changes cannot merge.",
        "merge|revision|edit",
    ),
    (
        "Loyalty points",
        "entry",
        "credit purchases and redeem rewards",
        "pending → available → redeemed → reversed",
        "a purchase is refunded after redemption",
        "Use an append-only ledger with compensating entries. Reserve points atomically when a reward is claimed.",
        "point|entry|ledger",
    ),
    (
        "Parcel lockers",
        "compartment",
        "assign a locker and issue a pickup code",
        "empty → assigned → filled → collected",
        "a parcel is too large for its reserved locker",
        "Model size classes and reassign atomically. Invalidate the old pickup code and confirm door closure.",
        "parcel|locker|size",
    ),
    (
        "Event check-in",
        "pass",
        "validate tickets across entrance gates",
        "issued → activated → admitted → expired",
        "two offline gates scan the same pass",
        "Partition admission rights by gate during outages. Keep scan receipts and reconcile duplicates on reconnect.",
        "gate|pass|scan",
    ),
    (
        "Travel approvals",
        "trip",
        "approve a trip within a team budget",
        "draft → requested → approved → settled",
        "currency rates move between approval and settlement",
        "Snapshot the approval rate and store settlement differences separately. Reserve budget before booking.",
        "rate|budget|currency",
    ),
    (
        "Sensor monitoring",
        "reading",
        "alert on sustained temperature spikes",
        "captured → ingested → evaluated → acknowledged",
        "a sensor sends a burst of late data",
        "Aggregate by event time with a lateness window. Give alerts a stable incident ID and suppress repeats.",
        "sensor|alert|reading",
    ),
]


def extend(designs):
    for title, noun, goal, states, fault, guide, key in DOMAINS:
        lld = designs["LLD"]
        hld = designs["System Design"]
        lld.append(
            (
                title + " · domain model",
                f"Design classes to {goal}. Map {states}. Who owns each transition? Give method signatures, one invariant and a test of an invalid transition.",
                [
                    key,
                    "class|interface|entity",
                    "state|transition|enum",
                    "invariant|guard|reject|invalid",
                    "test|assert",
                ],
                f"Model {noun} as the aggregate root. Express {states} through guarded methods and test each disallowed edge. "
                + guide,
            )
        )
        lld.append(
            (
                title + " · concurrent changes",
                f"Your clients {goal}. Now {fault}. Specify the racing operations, a safe update contract and an executable test sequence.",
                [
                    key,
                    "transaction|version|mutex|lock|compare",
                    "retry|idempotent|duplicate",
                    "race|parallel|concurrent",
                    "test|assert",
                ],
                f"Pause two callers after they read the same version. Commit the first, then assert that the second sees a conflict or the original outcome. "
                + guide,
            )
        )
        lld.append(
            (
                title + " · extension points",
                f"Different clients need different policies to {goal}. Add configurable rules while keeping {states} consistent. Show a default, a second policy and how you test both.",
                [
                    key,
                    "policy|strategy|interface",
                    "factory|inject|registry|composition",
                    "default|fallback",
                    "test|mock|fake",
                ],
                f"Inject a policy into the application service. Return a decision with reasons. The {noun} still enforces its state transitions. Use contract tests across implementations. "
                + guide,
            )
        )
        for mode, scale, read, load in [
            ("capacity", 80, 4, 100),
            ("regional failover", 1200, 12, 250),
            ("traffic surge", 8000, 30, 1000),
        ]:
            prompt = f"Build a service to {goal}. Plan for {scale} writes/s and {read} reads per write, each write is {load} bytes. Estimate daily raw ingestion and peak reads. "
            if mode == "capacity":
                prompt += "Define API operations, indexing, a consistency choice and one measurable latency target."
            if mode == "regional failover":
                prompt += f"A region goes offline and {fault}. Define the recovery target, degraded API behaviour and reconciliation."
            if mode == "traffic surge":
                prompt += f"For 90 seconds, writes triple while workers remain at the baseline rate and {fault}. Quantify the backlog, shed load and plan recovery."
            checks = (
                [
                    key,
                    "api|post|get|http|rpc",
                    "index|partition|shard|store|table",
                    "latency|p95|p99|slo",
                ]
                if mode == "capacity"
                else [
                    key,
                    "failover|replica|region",
                    "recover|rpo|rto|reconcil",
                    "conflict|duplicate|consisten|loss",
                ]
                if mode == "regional failover"
                else [
                    key,
                    "backlog|queue|buffer",
                    "limit|throttle|backpressure|shed",
                    "drain|worker|scale",
                ]
            )
            checks.append(
                str(scale * read) + "|" + str(scale * read // 1000) + "k"
                if scale * read % 1000 == 0
                else str(scale * read)
            )
            extra = (
                f" The surge adds {scale * 180:,} writes to the queue. Reserve extra capacity to drain it."
                if mode == "traffic surge"
                else " Fence the old writer before promoting a replica and track replication lag."
                if mode == "regional failover"
                else " Measure p95 at the API boundary and verify the index under skewed keys."
            )
            hld.append(
                (
                    title + " · " + mode,
                    prompt,
                    checks,
                    f"Baseline reads are {scale * read:,}/s. Writes produce {scale * load * 86400 / 1e9:.3f} GB/day before replicas and indexes. "
                    + guide
                    + extra,
                )
            )
