"""Trusted reference logic for generated exercises. Never executes learner code."""

from collections import defaultdict


def table(n):
    return defaultdict(int)


def vec(n):
    return [0] * n


def drill_225(a, n, tick):
    runValue = 1
    bestValue = 1
    for i in range(1, n):
        if a[i] > a[i - 1]:
            runValue += 1
        else:
            runValue = 1
        bestValue = max(bestValue, runValue)
        tick(i, bestValue)
    return bestValue


def drill_226(a, n, tick):
    leftValue = 0
    rightValue = 0
    ansValue = 0
    for i in range(n):
        rightValue += a[i]
    for i in range(n):
        rightValue -= a[i]
        if leftValue == rightValue:
            ansValue += 1
        tick(i, ansValue)
        leftValue += a[i]
    return ansValue


def drill_227(a, n, tick):
    totalValue = 0
    score = 0
    for i in range(n):
        totalValue += a[i]
        score += i * a[i]
    bestValue = score
    for j in range(1, n):
        score += totalValue - n * a[n - j]
        bestValue = max(bestValue, score)
        tick(n - j, bestValue)
    return bestValue


def drill_228(a, n, tick):
    seen = table(n)
    ansValue = 0
    for i in range(n):
        x = a[i]
        seen[x] += 1
        if seen[x] == 1:
            ansValue += 1
        if seen[x] == 2:
            ansValue -= 1
        tick(i, ansValue)
    return ansValue


def drill_229(a, n, tick):
    f = vec(5)
    ansValue = 0
    for i in range(n):
        r = a[i] % 5
        ansValue += f[(5 - r) % 5]
        f[r] += 1
        tick(i, ansValue)
    return ansValue


def drill_230(a, n, tick):
    f = table(n)
    s = table(n)
    ansValue = 0
    for i in range(n):
        x = a[i]
        ansValue += i * f[x] - s[x]
        s[x] += i
        f[x] += 1
        tick(i, ansValue)
    return ansValue


def drill_231(a, n, tick):
    lo = 0
    hi = n
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] > 0:
            hi = mid
        else:
            lo = mid + 1
        tick(mid, hi)
    return n - lo


def drill_232(a, n, tick):
    lo = 0
    hi = n
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] >= n - mid:
            hi = mid
        else:
            lo = mid + 1
        tick(mid, hi)
    return n - lo


def drill_233(a, n, tick):
    lo = 0
    hi = a[n - 1] - a[0]
    rankValue = (n * (n - 1) + 2) // 4
    while lo < hi:
        mid = (lo + hi) // 2
        leftValue = 0
        countValue = 0
        for i in range(n):
            while a[i] - a[leftValue] > mid:
                leftValue += 1
            countValue += i - leftValue
        if countValue >= rankValue:
            hi = mid
        else:
            lo = mid + 1
        tick(n - 1, hi)
    return lo


def drill_234(a, n, tick):
    prevValue = 0
    curr = 0
    for i in range(1, n):
        v = min(prevValue, curr) + a[i]
        prevValue = curr
        curr = v
        tick(i, curr)
    return curr


def drill_235(a, n, tick):
    up = 1
    down = 1
    for i in range(1, n):
        if a[i] > a[i - 1]:
            up = down + 1
        if a[i] < a[i - 1]:
            down = up + 1
        tick(i, max(up, down))
    return max(up, down)


def drill_236(a, n, tick):
    dp = vec(n)
    for k in range(n):
        i = n - 1 - k
        dp[i] = a[i]
        for j in range(i + 1, n):
            dp[j] = max(a[i] - dp[j], a[j] - dp[j - 1])
        tick(i, dp[n - 1])
    return dp[n - 1]


def drill_237(a, n, tick):
    ansValue = 0
    for i in range(n):
        if i < a[i] and a[a[i]] == i:
            ansValue += 1
        tick(i, ansValue)
    return ansValue


def drill_238(a, n, tick):
    head = vec(n)
    linkValue = vec(n)
    q = vec(n)
    seen = vec(n)
    for i in range(n):
        linkValue[i] = head[a[i]]
        head[a[i]] = i + 1
    seen[0] = 1
    sizeValue = 1
    k = 0
    while k < sizeValue:
        x = q[k]
        k += 1
        j = head[x]
        while j > 0:
            y = j - 1
            if seen[y] == 0:
                seen[y] = 1
                q[sizeValue] = y
                sizeValue += 1
            j = linkValue[y]
        tick(x, sizeValue)
    return sizeValue


def drill_239(a, n, tick):
    stamp = vec(n)
    clockValue = 1
    bestValue = 0
    for i in range(n):
        startValue = clockValue
        x = i
        while stamp[x] == 0:
            stamp[x] = clockValue
            clockValue += 1
            x = a[x]
        if stamp[x] >= startValue:
            bestValue = max(bestValue, clockValue - stamp[x])
        tick(i, bestValue)
    return bestValue


def drill_240(a, n, tick):
    s = vec(n)
    k = 0
    ansValue = 0
    for i in range(n):
        if a[i] > 0:
            s[k] = a[i]
            k += 1
            ansValue += a[i]
        elif k > 0:
            k -= 1
            ansValue -= s[k]
        tick(i, ansValue)
    return ansValue


def drill_241(a, n, tick):
    s = vec(n)
    k = 0
    ansValue = 0
    for i in range(n):
        while k > 0 and a[s[k - 1]] <= a[i]:
            k -= 1
        if k > 0:
            ansValue += i - s[k - 1]
        s[k] = i
        k += 1
        tick(i, ansValue)
    return ansValue


def drill_242(a, n, tick):
    s = vec(n + 1)
    k = 0
    ansValue = 0
    for i in range(n + 1):
        while k > 0 and (i == n or a[s[k - 1]] <= a[i]):
            k -= 1
            j = s[k]
            leftValue = 0
            if k > 0:
                leftValue = s[k - 1] + 1
            ansValue += a[j] * (j - leftValue + 1) * (i - j)
        if i < n:
            s[k] = i
            k += 1
        tick(min(i, n - 1), ansValue)
    return ansValue


def drill_243(a, n, tick):
    leftValue = 0
    ansValue = 0
    for i in range(n):
        while a[i] - a[leftValue] > 3:
            leftValue += 1
        ansValue = max(ansValue, i - leftValue + 1)
        tick(i, ansValue)
    return ansValue


def drill_244(a, n, tick):
    leftValue = 0
    bestValue = 0
    for i in range(n):
        seatsValue = 3
        while leftValue <= i and seatsValue > 0:
            takeValue = min(seatsValue, a[leftValue])
            if takeValue > 0:
                bestValue = max(bestValue, i - leftValue)
            seatsValue -= takeValue
            a[leftValue] -= takeValue
            if a[leftValue] == 0:
                leftValue += 1
        tick(i, bestValue)
    return bestValue


def drill_245(a, n, tick):
    p = vec(n)
    q = vec(n)
    l = 0
    r = 0
    x = 0
    y = 0
    startValue = 0
    bestValue = 0
    for i in range(n):
        while r > l and a[p[r - 1]] <= a[i]:
            r -= 1
        while y > x and a[q[y - 1]] >= a[i]:
            y -= 1
        p[r] = i
        r += 1
        q[y] = i
        y += 1
        while a[p[l]] - a[q[x]] > 4:
            if p[l] == startValue:
                l += 1
            if q[x] == startValue:
                x += 1
            startValue += 1
        bestValue = max(bestValue, i - startValue + 1)
        tick(i, bestValue)
    return bestValue


def drill_246(a, n, tick):
    ansValue = 1
    for i in range(1, n):
        if a[i] < a[i - 1]:
            ansValue += 1
        tick(i, ansValue)
    return ansValue


def drill_247(a, n, tick):
    f = vec(10)
    rankValue = (n + 1) // 2
    med = 0
    for i in range(n):
        f[a[i]] += 1
    while rankValue > f[med]:
        rankValue -= f[med]
        med += 1
    ansValue = 0
    for i in range(n):
        ansValue += max(a[i] - med, med - a[i])
        tick(i, ansValue)
    return ansValue


def drill_248(a, n, tick):
    f = vec(10)
    bal = vec(10)
    x = 0
    diffValue = 0
    ansValue = 0
    for i in range(n):
        f[a[i]] += 1
    for i in range(n):
        while f[x] == 0:
            x += 1
        f[x] -= 1
        v = a[i]
        if bal[v] == 0:
            diffValue += 1
        bal[v] += 1
        if bal[v] == 0:
            diffValue -= 1
        if bal[x] == 0:
            diffValue += 1
        bal[x] -= 1
        if bal[x] == 0:
            diffValue -= 1
        if diffValue == 0:
            ansValue += 1
        tick(i, ansValue)
    return ansValue


def drill_249(a, n, tick):
    ansValue = 0
    for i in range(1, n):
        if a[i] == a[i - 1]:
            ansValue += 1
        tick(i, ansValue)
    return ansValue


def drill_250(a, n, tick):
    ones = 0
    pairsValue = 0
    ansValue = 0
    for i in range(n):
        if a[i] == 1:
            ansValue += pairsValue
            ones += 1
        else:
            pairsValue += ones
        tick(i, ansValue)
    return ansValue


def drill_251(a, n, tick):
    lastValue = vec(10)
    totalValue = 1
    for i in range(n):
        oldValue = totalValue
        totalValue = totalValue * 2 - lastValue[a[i]]
        lastValue[a[i]] = oldValue
        tick(i, totalValue - 1)
    return totalValue - 1


def drill_252(a, n, tick):
    totalValue = 0
    bestValue = 0
    for i in range(n):
        totalValue += a[i]
        if i >= 3:
            totalValue -= a[i - 3]
        if i == 2 or (i > 2 and totalValue > bestValue):
            bestValue = totalValue
        tick(i, totalValue)
    return bestValue


def drill_253(a, n, tick):
    leftValue = 0
    zeros = 0
    bestValue = 0
    for i in range(n):
        zeros += 1 - a[i]
        while zeros > 2:
            zeros -= 1 - a[leftValue]
            leftValue += 1
        bestValue = max(bestValue, i - leftValue + 1)
        tick(i, bestValue)
    return bestValue


def drill_254(a, n, tick):
    f = table(n)
    leftValue = 0
    pairsValue = 0
    ansValue = 0
    for i in range(n):
        pairsValue += f[a[i]]
        f[a[i]] += 1
        while pairsValue >= 2:
            x = a[leftValue]
            f[x] -= 1
            pairsValue -= f[x]
            leftValue += 1
        ansValue += leftValue
        tick(i, ansValue)
    return ansValue


def drill_255(a, n, tick):
    for i in range(n // 2):
        tick(i, i)
        if a[i] != a[n - i - 1]:
            return i
    return -1


def drill_256(a, n, tick):
    l = 0
    r = n - 1
    ansValue = 0
    while l < r:
        tick(l, ansValue)
        if a[l] + a[r] <= 10:
            ansValue += r - l
            l += 1
        else:
            r -= 1
    return ansValue


def drill_257(a, n, tick):
    r = n - 1
    while r > 0 and a[r - 1] <= a[r]:
        r -= 1
    bestValue = r
    i = 0
    while i < r and (i == 0 or a[i - 1] <= a[i]):
        while r < n and a[i] > a[r]:
            r += 1
        bestValue = min(bestValue, r - i - 1)
        tick(i, bestValue)
        i += 1
    return bestValue


def drill_258(a, n, tick):
    depthValue = vec(n)
    bestValue = 0
    for i in range(1, n):
        depthValue[i] = depthValue[a[i]] + 1
        bestValue = max(bestValue, depthValue[i])
        tick(i, bestValue)
    return bestValue


def drill_259(a, n, tick):
    s = vec(n)
    totalValue = 0
    ansValue = 0
    for j in range(1, n):
        i = n - j
        s[i] += 1
        s[a[i]] += s[i]
        if a[i] == 0:
            ansValue += s[i] * totalValue
            totalValue += s[i]
        tick(i, ansValue)
    return ansValue


def drill_260(a, n, tick):
    s = vec(n)
    ansValue = 0
    for j in range(1, n):
        i = n - j
        s[i] += 1
        s[a[i]] += s[i]
        ansValue += s[i] * (n - s[i])
        tick(i, ansValue)
    return ansValue


def drill_261(a, n, tick):
    x = 0
    while a[x] >= 0:
        tick(x, x)
        x = a[x]
    return x


def drill_262(a, n, tick):
    x = 0
    prevValue = 0
    ansValue = 0
    while x >= 0:
        if x % 2 == 0:
            ansValue += max(prevValue - x, x - prevValue)
            prevValue = x
        tick(x, ansValue)
        x = a[x]
    return ansValue


def drill_263(a, n, tick):
    x = 0
    for i in range((n + 1) // 2):
        x = a[x]
    prevValue = -1
    while x >= 0:
        tmp = a[x]
        a[x] = prevValue
        prevValue = x
        x = tmp
    x = 0
    ansValue = 0
    while prevValue >= 0:
        ansValue = max(ansValue, x + prevValue)
        tick(x, ansValue)
        prevValue = a[prevValue]
        x = a[x]
    return ansValue


def drill_264(a, n, tick):
    lastValue = a[0]
    ansValue = 0
    for i in range(1, n):
        lastValue = max(lastValue + 1, a[i])
        ansValue += lastValue - a[i]
        tick(i, ansValue)
    return ansValue


def drill_265(a, n, tick):
    smallValue = max(a[0], -a[0])
    ansValue = 0
    oddValue = 0
    for i in range(n):
        v = max(a[i], -a[i])
        ansValue += v
        smallValue = min(smallValue, v)
        if a[i] < 0:
            oddValue = 1 - oddValue
        tick(i, ansValue - 2 * smallValue * oddValue)
    return ansValue - 2 * smallValue * oddValue


def drill_266(a, n, tick):
    f = vec(10)
    balanceValue = 0
    ansValue = 0
    for i in range(n):
        balanceValue += a[i]
        ansValue += 1
        if a[i] < 0:
            f[-a[i]] += 1
        if balanceValue < 0:
            j = 9
            while f[j] == 0:
                j -= 1
            f[j] -= 1
            balanceValue += j
            ansValue -= 1
        tick(i, ansValue)
    return ansValue


def drill_267(a, n, tick):
    ansValue = 0
    for i in range(n):
        ansValue += a[i] & 1
        tick(i, ansValue)
    return ansValue


def drill_268(a, n, tick):
    fullValue = 0
    maskValue = 0
    for i in range(n):
        fullValue = fullValue | a[i]
    for i in range(n):
        maskValue = maskValue | a[i]
        tick(i, maskValue)
        if maskValue == fullValue:
            return i + 1
    return n


def drill_269(a, n, tick):
    lastValue = vec(4)
    ansValue = 0
    for i in range(n):
        for j in range(4):
            bitValue = 1 << j
            if a[i] & bitValue != 0:
                lastValue[j] = i + 1
            ansValue += bitValue * lastValue[j]
        tick(i, ansValue)
    return ansValue


def drill_270(a, n, tick):
    r = 0
    for i in range(n):
        r = (r + a[i]) % 9
        tick(i, r)
    return r


def drill_271(a, n, tick):
    r = 0
    ansValue = 0
    for i in range(n):
        r = (r * 10 + a[i]) % 7
        if r == 0:
            ansValue += 1
        tick(i, ansValue)
    return ansValue


def drill_272(a, n, tick):
    dp = vec(13)
    nextrow = vec(13)
    bestValue = n + 1
    for i in range(n):
        for j in range(1, 13):
            nextrow[j] = 0
        nextrow[a[i]] = 1
        for j in range(1, 13):
            if dp[j] > 0:
                x = j
                y = a[i]
                while y > 0:
                    r = x % y
                    x = y
                    y = r
                if nextrow[x] == 0 or nextrow[x] > dp[j] + 1:
                    nextrow[x] = dp[j] + 1
        for j in range(1, 13):
            dp[j] = nextrow[j]
        if dp[1] > 0:
            bestValue = min(bestValue, dp[1])
        tick(i, bestValue)
    if bestValue > n:
        return -1
    return bestValue


def drill_273(a, n, tick):
    f = vec(10)
    ansValue = 0
    for i in range(n):
        ansValue += f[9 - a[i]]
        f[a[i]] += 1
        tick(i, ansValue)
    return ansValue


def drill_274(a, n, tick):
    prevValue = 1
    curr = 1
    for i in range(n):
        v = curr + a[i] * prevValue
        prevValue = curr
        curr = v
        tick(i, curr - 1)
    return curr - 1


def drill_275(a, n, tick):
    nodesValue = vec(n)
    used = vec(n)
    branchValue = vec(n)
    used[0] = 1
    depthValue = 1
    ansValue = 0
    while depthValue > 0:
        k = depthValue - 1
        x = nodesValue[k]
        if x == n - 1 or branchValue[k] == 2:
            if x == n - 1:
                ansValue += 1
            tick(x, ansValue)
            used[x] = 0
            depthValue -= 1
        else:
            y = x + a[x]
            if branchValue[k] == 1:
                y = x - a[x]
            branchValue[k] += 1
            if y >= 0 and y < n and (used[y] == 0):
                used[y] = 1
                nodesValue[depthValue] = y
                branchValue[depthValue] = 0
                depthValue += 1
    return ansValue


def drill_276(a, n, tick):
    ansValue = 0
    for i in range(n // 2, n):
        ansValue += a[i]
        tick(i, ansValue)
    return ansValue


def drill_277(a, n, tick):
    ansValue = 0
    for k in range(n // 2):
        i = n // 2 - 1 - k
        while 2 * i + 1 < n:
            j = i * 2 + 1
            if j + 1 < n and a[j + 1] < a[j]:
                j += 1
            if a[i] <= a[j]:
                i = n
            else:
                tmp = a[j]
                a[j] = a[i]
                a[i] = tmp
                ansValue += 1
                i = j
        tick(n // 2 - 1 - k, ansValue)
    return ansValue


def drill_278(a, n, tick):
    lastValue = table(n)
    endValue = 0
    ansValue = 0
    for i in range(n):
        endValue += i + 1 - lastValue[a[i]]
        lastValue[a[i]] = i + 1
        ansValue += endValue
        tick(i, ansValue)
    return ansValue


DRILLS = [
    ("Arrays|Uphill commute", "signed", "Best climb length", drill_225),
    ("Arrays|Balancing point", "signed", "Balanced positions found", drill_226),
    ("Arrays|Carousel score", "signed", "Best rotation score", drill_227),
    ("Hashing|One-time visitors", "digit", "Singletons so far", drill_228),
    ("Hashing|Full crates", "pos", "Matched pairs", drill_229),
    ("Hashing|Radio towers", "digit", "Accumulated distance", drill_230),
    ("Binary Search|Above freezing", "sorted", "Current upper boundary", drill_231),
    (
        "Binary Search|Research impact",
        "citations",
        "Earliest feasible boundary",
        drill_232,
    ),
    (
        "Binary Search|Median delivery gap",
        "sorted",
        "Upper bound on the gap",
        drill_233,
    ),
    (
        "Dynamic Programming|Stepping stones",
        "pos",
        "Minimum cost to land here",
        drill_234,
    ),
    ("Dynamic Programming|Wave detector", "digit", "Longest wave", drill_235),
    (
        "Dynamic Programming|Token duel",
        "signed",
        "Best margin in the current suffix",
        drill_236,
    ),
    ("Graphs|Mutual follows", "func", "Mutual pairs", drill_237),
    ("Graphs|Routes home", "func", "Nodes reached in reverse", drill_238),
    ("Graphs|Longest relay loop", "func", "Longest cycle found", drill_239),
    ("Stacks|Recover the subtotal", "digit", "Current subtotal", drill_240),
    ("Stacks|West-facing windows", "pos", "Total distance", drill_241),
    ("Stacks|Surge exposure", "signed", "Contribution total", drill_242),
    ("Queues|Live support requests", "sorted", "Peak queue length", drill_243),
    ("Queues|Campus shuttle", "digit", "Longest wait", drill_244),
    ("Queues|Comfortable room", "signed", "Longest valid interval", drill_245),
    ("Sorting|Tape breaks", "signed", "Pieces required", drill_246),
    ("Sorting|Minimum travel", "digit", "Accumulated walking distance", drill_247),
    ("Sorting|Independent batches", "digit", "Valid cut points", drill_248),
    ("Strings|Signal runs", "digit", "Equal pairs", drill_249),
    ("Strings|Hidden signal", "bit", "Complete signals", drill_250),
    ("Strings|Unique messages", "digit", "Distinct nonempty messages", drill_251),
    ("Sliding Window|Better quarter", "signed", "Running sum", drill_252),
    ("Sliding Window|Repair a connection", "bit", "Longest repaired run", drill_253),
    (
        "Sliding Window|Repeated badge scans",
        "digit",
        "Total qualified windows",
        drill_254,
    ),
    ("Two Pointers|First mismatch", "digit", "Index under inspection", drill_255),
    ("Two Pointers|Two-seat rides", "citations", "Pairs counted", drill_256),
    ("Two Pointers|Repair a sorted feed", "digit", "Smallest removal", drill_257),
    ("Trees|Reporting chain", "parent", "Deepest level", drill_258),
    ("Trees|Across departments", "parent", "Cross-branch pairs", drill_259),
    ("Trees|Network cable hops", "parent", "Total edge use", drill_260),
    ("Linked Lists|Last stop", "chain", "Current node", drill_261),
    ("Linked Lists|Remove odd stops", "chain", "Distance on retained path", drill_262),
    ("Linked Lists|Twin stop cost", "chain", "Largest twin sum", drill_263),
    ("Greedy|Ticket numbers", "signed", "Operations used", drill_264),
    ("Greedy|Flip the signs", "signed", "Best total for this prefix", drill_265),
    ("Greedy|Keep the balance", "signed", "Transactions retained", drill_266),
    ("Bit Manipulation|Odd packets", "digit", "Odd packets", drill_267),
    ("Bit Manipulation|Shortest feature prefix", "digit", "Prefix mask", drill_268),
    ("Bit Manipulation|Flag totals", "digit", "Running OR sum", drill_269),
    ("Number Theory|Digital receipt", "digit", "Current remainder", drill_270),
    (
        "Number Theory|Long verification number",
        "digit",
        "Divisible prefixes",
        drill_271,
    ),
    (
        "Number Theory|Unit segments",
        "pos",
        "Shortest length so far, n+1 if absent",
        drill_272,
    ),
    ("Backtracking|Secret handshake", "digit", "Completed pairs", drill_273),
    ("Backtracking|Quiet seats", "bit", "Nonempty selections", drill_274),
    ("Backtracking|Jump routes", "jump", "Completed routes", drill_275),
    ("Heaps and Ranges|Leaf load", "signed", "Leaf sum", drill_276),
    ("Heaps and Ranges|Repair the heap", "digit", "Total swaps", drill_277),
    (
        "Heaps and Ranges|Distinct exposure",
        "digit",
        "Sum of distinct counts",
        drill_278,
    ),
]
