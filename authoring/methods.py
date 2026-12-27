"""Language-neutral integer algorithms for portable.py. Input is a and n.
vec(m) allocates m zeros. table(m) maps up to m integer keys to integer values with default zero.
"""

# "Arrays"
def solve_0(a, n):
    best = a[0] + a[1]
    for i in range(2, n):
        best = max(best, a[i] + a[i - 1])
    return best


# "Arrays|Longest profitable stretch"
def solve_1(a, n):
    best = a[0]
    ending = a[0]
    for i in range(1, n):
        ending = max(a[i], ending + a[i])
        best = max(best, ending)
    return best


# "Arrays|Balanced ledger"
def solve_2(a, n):
    freq = table(n + 1)
    freq[0] = 1
    total = 0
    ans = 0
    for i in range(n):
        total += a[i]
        ans += freq[total]
        freq[total] += 1
    return ans


# "Hashing"
def solve_3(a, n):
    seen = table(n)
    for i in range(n):
        if seen[a[i]] != 0:
            return a[i]
        seen[a[i]] = 1
    return -1


# "Hashing|Four-point pairs"
def solve_4(a, n):
    freq = table(n)
    pairs = 0
    for i in range(n):
        pairs += freq[4 - a[i]]
        freq[a[i]] += 1
    return pairs


# "Hashing|Consecutive badges"
def solve_5(a, n):
    seen = table(n)
    best = 0
    for i in range(n):
        seen[a[i]] = 1
    for i in range(n):
        x = a[i]
        if seen[x] == 1 and seen[x - 1] == 0:
            y = x
            while seen[y] != 0:
                y += 1
            best = max(best, y - x)
            seen[x] = 2
    return best


# "Binary Search"
def solve_6(a, n):
    lo = 0
    hi = n
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < 0:
            lo = mid + 1
        else:
            hi = mid
    return lo


# "Binary Search|Zero block"
def solve_7(a, n):
    count = 0
    for t in range(2):
        lo = 0
        hi = n
        while lo < hi:
            mid = (lo + hi) // 2
            if a[mid] < t:
                lo = mid + 1
            else:
                hi = mid
        count = lo - count
    return count


# "Binary Search|Two delivery vans"
def solve_8(a, n):
    total = 0
    for i in range(n):
        total += a[i]
    best = total
    left = 0
    for i in range(n - 1):
        left += a[i]
        best = min(best, max(left, total - left))
    return best


# "Dynamic Programming"
def solve_9(a, n):
    prev = 0
    best = 0
    for i in range(n):
        take = prev + a[i]
        prev = best
        best = max(best, take)
    return best


# "Dynamic Programming|Cheapest ascent"
def solve_10(a, n):
    prev = a[0]
    cost = a[0]
    for i in range(1, n):
        pay = min(prev, cost) + a[i]
        prev = cost
        cost = pay
    return cost


# "Dynamic Programming|Increasing milestones"
def solve_11(a, n):
    tails = vec(n)
    size = 0
    for i in range(n):
        lo = 0
        hi = size
        while lo < hi:
            m = (lo + hi) // 2
            if tails[m] < a[i]:
                lo = m + 1
            else:
                hi = m
        tails[lo] = a[i]
        size = max(size, lo + 1)
    return size


# "Graphs"
def solve_12(a, n):
    seen = vec(n)
    node = 0
    ans = 0
    while seen[node] == 0:
        seen[node] = 1
        node = a[node]
        ans += 1
    return ans


# "Graphs|Missing inboxes"
def solve_13(a, n):
    seen = vec(n)
    ans = n
    for i in range(n):
        if seen[a[i]] == 0:
            ans -= 1
            seen[a[i]] = 1
    return ans


# "Graphs|Permanent routes"
def solve_14(a, n):
    indeg = vec(n)
    q = vec(n)
    head = 0
    tail = 0
    for i in range(n):
        indeg[a[i]] += 1
    for i in range(n):
        if indeg[i] == 0:
            q[tail] = i
            tail += 1
    while head < tail:
        v = a[q[head]]
        head += 1
        indeg[v] -= 1
        if indeg[v] == 0:
            q[tail] = v
            tail += 1
    return n - tail


# "Stacks"
def solve_15(a, n):
    stack = vec(n)
    size = 0
    for i in range(n):
        if a[i] > 0:
            stack[size] = a[i]
            size += 1
        else:
            size = max(0, size - 1)
    if size == 0:
        return -1
    return stack[size - 1]


# "Stacks|Warmer days"
def solve_16(a, n):
    high = a[n - 1]
    ans = 0
    for i in range(n - 2, -1, -1):
        if a[i] < high:
            ans += 1
        high = max(high, a[i])
    return ans


# "Stacks|Skyline panels"
def solve_17(a, n):
    stack = vec(n + 2)
    stack[0] = -1
    top = 0
    best = 0
    for i in range(n + 1):
        height = 0
        if i < n:
            height = a[i]
        while top > 0 and a[stack[top]] > height:
            bar = stack[top]
            top -= 1
            best = max(best, a[bar] * (i - stack[top] - 1))
        top += 1
        stack[top] = i
    return best


# "Queues"
def solve_18(a, n):
    pending = 0
    best = 0
    for i in range(n):
        pending = max(0, pending + a[i])
        best = max(best, pending)
    return best


# "Queues|Ticket office"
def solve_19(a, n):
    q = vec(n)
    head = 0
    tail = 0
    for i in range(n):
        if a[i] > 0:
            q[tail] = a[i]
            tail += 1
        else:
            head = min(tail, head + 1)
    if head == tail:
        return -1
    return q[head]


# "Queues|Bounded swings"
def solve_20(a, n):
    low = vec(n)
    high = vec(n)
    p = 0
    q = 0
    u = 0
    v = 0
    left = 0
    best = 0
    for i in range(n):
        while p > u and a[low[p - 1]] >= a[i]:
            p -= 1
        while q > v and a[high[q - 1]] <= a[i]:
            q -= 1
        low[p] = i
        p += 1
        high[q] = i
        q += 1
        while a[high[v]] - a[low[u]] > 2:
            if low[u] == left:
                u += 1
            if high[v] == left:
                v += 1
            left += 1
        best = max(best, i - left + 1)
    return best


# "Sorting|Rank changes"
def solve_21(a, n):
    b = vec(n)
    ans = 0
    for i in range(n):
        b[i] = a[i]
    sort(b)
    for i in range(n):
        if b[i] != a[i]:
            ans += 1
    return ans


# "Sorting"
def solve_22(a, n):
    sort(a)
    gap = a[1] - a[0]
    for i in range(2, n):
        gap = min(gap, a[i] - a[i - 1])
    return gap


# "Sorting|Overtakes"
def solve_23(a, n):
    b = vec(n)
    width = 1
    ans = 0
    while width < n:
        start = 0
        while start < n:
            mid = min(n, start + width)
            stop = min(n, mid + width)
            i = start
            j = mid
            for k in range(start, stop):
                if j == stop or (i < mid and a[i] <= a[j]):
                    b[k] = a[i]
                    i += 1
                else:
                    b[k] = a[j]
                    j += 1
                    ans += mid - i
            start = stop
        for i in range(n):
            a[i] = b[i]
        width *= 2
    return ans


# "Strings"
def solve_24(a, n):
    run = 1
    best = 1
    for i in range(1, n):
        if a[i] == a[i - 1]:
            run += 1
        else:
            run = 1
        best = max(best, run)
    return best


# "Strings|Mirror inventory"
def solve_25(a, n):
    odd = table(n)
    count = 0
    for i in range(n):
        odd[a[i]] = 1 - odd[a[i]]
        count += 2 * odd[a[i]] - 1
    return n - count + min(1, count)


# "Strings|Echo prefix"
def solve_26(a, n):
    prefix = vec(n)
    for i in range(1, n):
        k = prefix[i - 1]
        while k > 0 and a[i] != a[k]:
            k = prefix[k - 1]
        if a[i] == a[k]:
            k += 1
        prefix[i] = k
    return prefix[n - 1]


# "Sliding Window|Tiny sensor"
def solve_27(a, n):
    ans = 0
    for i in range(1, n):
        if a[i] + a[i - 1] >= 6:
            ans += 1
    return ans


# "Sliding Window|Quiet channel"
def solve_28(a, n):
    last = table(n)
    left = 0
    best = 0
    for i in range(n):
        left = max(left, last[a[i]])
        last[a[i]] = i + 1
        best = max(best, i - left + 1)
    return best


# "Sliding Window|Two frequencies"
def solve_29(a, n):
    ans = 0
    for limit in range(1, 3):
        freq = table(n)
        left = 0
        kinds = 0
        count = 0
        for i in range(n):
            if freq[a[i]] == 0:
                kinds += 1
            freq[a[i]] += 1
            while kinds > limit:
                freq[a[left]] -= 1
                if freq[a[left]] == 0:
                    kinds -= 1
                left += 1
            count += i - left + 1
        ans = count - ans
    return ans


# "Two Pointers|Mirror repairs"
def solve_30(a, n):
    ans = 0
    for i in range(n // 2):
        if a[i] != a[n - 1 - i]:
            ans += 1
    return ans


# "Two Pointers|Coolant reservoir"
def solve_31(a, n):
    l = 0
    r = n - 1
    best = 0
    while l < r:
        best = max(best, (r - l) * min(a[l], a[r]))
        if a[l] < a[r]:
            l += 1
        else:
            r -= 1
    return best


# "Two Pointers|Rooftop rain"
def solve_32(a, n):
    l = 0
    r = n - 1
    low = 0
    high = 0
    water = 0
    while l <= r:
        if a[l] <= a[r]:
            low = max(low, a[l])
            water += low - a[l]
            l += 1
        else:
            high = max(high, a[r])
            water += high - a[r]
            r -= 1
    return water


# "Trees|Last level"
def solve_33(a, n):
    size = 1
    while size * 2 <= n:
        size *= 2
    return n - size + 1


# "Trees|Heaviest root path"
def solve_34(a, n):
    for i in range(n // 2 - 1, -1, -1):
        j = 2 * i + 1
        best = a[j]
        if j + 1 < n:
            best = max(best, a[j + 1])
        a[i] += best
    return a[0]


# "Trees|Any path"
def solve_35(a, n):
    dp = vec(2 * n + 1)
    best = a[0]
    for i in range(n - 1, -1, -1):
        x = max(0, dp[2 * i + 1])
        y = max(0, dp[2 * i + 2])
        best = max(best, a[i] + x + y)
        dp[i] = a[i] + max(x, y)
    return best


# "Linked Lists|Tail finder"
def solve_36(a, n):
    i = 0
    while a[i] != -1:
        i = a[i]
    return i


# "Linked Lists|Loop length"
def solve_37(a, n):
    slow = a[0]
    fast = a[a[0]]
    while slow != fast:
        slow = a[slow]
        fast = a[a[fast]]
    size = 1
    slow = a[slow]
    while slow != fast:
        size += 1
        slow = a[slow]
    return size


# "Linked Lists|Loop entry"
def solve_38(a, n):
    slow = a[0]
    fast = a[a[0]]
    while slow != fast:
        slow = a[slow]
        fast = a[a[fast]]
    slow = 0
    while slow != fast:
        slow = a[slow]
        fast = a[fast]
    return slow


# "Greedy|Climb rewards"
def solve_39(a, n):
    ans = 0
    for i in range(1, n):
        ans += max(0, a[i] - a[i - 1])
    return ans


# "Greedy|Launch pads"
def solve_40(a, n):
    reach = 0
    for i in range(n):
        if i > reach:
            return 0
        reach = max(reach, i + a[i])
    return 1


# "Greedy|Fewest relays"
def solve_41(a, n):
    reach = 0
    boundary = 0
    jumps = 0
    for i in range(n - 1):
        reach = max(reach, i + a[i])
        if i == boundary:
            if reach == i:
                return -1
            jumps += 1
            boundary = reach
    return jumps


# "Bit Manipulation|Odd visitor"
def solve_42(a, n):
    ans = 0
    for i in range(n):
        ans ^= a[i]
    return ans


# "Bit Manipulation|Pair cost"
def solve_43(a, n):
    ans = 0
    for b in range(20):
        ones = 0
        for i in range(n):
            ones += a[i] >> b & 1
        ans += ones * (n - ones)
    return ans


# "Bit Manipulation|Triple noise"
def solve_44(a, n):
    once = 0
    twice = 0
    for i in range(n):
        once = (once ^ a[i]) & ~twice
        twice = (twice ^ a[i]) & ~once
    return once


# "Arrays|Best trade"
def solve_45(a, n):
    low = a[0]
    best = 0
    for i in range(n):
        best = max(best, a[i] - low)
        low = min(low, a[i])
    return best


# "Arrays|Fair split"
def solve_46(a, n):
    total = 0
    left = 0
    ans = 0
    for i in range(n):
        total += a[i]
    for i in range(n - 1):
        left += a[i]
        if 2 * left == total:
            ans += 1
    return ans


# "Arrays|Poll winner"
def solve_47(a, n):
    candidate = 0
    votes = 0
    for i in range(n):
        if votes == 0:
            candidate = a[i]
        if candidate == a[i]:
            votes += 1
        else:
            votes -= 1
    votes = 0
    for i in range(n):
        if a[i] == candidate:
            votes += 1
    if 2 * votes > n:
        return candidate
    return -1


# "Arrays|Chain multiplier"
def solve_48(a, n):
    low = 1
    high = 1
    best = a[0]
    for i in range(n):
        x = a[i]
        p = x * low
        q = x * high
        low = min(x, min(p, q))
        high = max(x, max(p, q))
        best = max(best, high)
    return best


# "Arrays|First missing positive"
def solve_49(a, n):
    for i in range(n):
        while a[i] > 0 and a[i] <= n and (a[a[i] - 1] != a[i]):
            j = a[i] - 1
            a[i] = a[j]
            a[j] = j + 1
    for i in range(n):
        if a[i] != i + 1:
            return i + 1
    return n + 1


# "Arrays|Concurrent shifts"
def solve_50(a, n):
    changes = vec(25)
    busy = 0
    peak = 0
    for i in range(0, n, 2):
        changes[a[i]] += 1
        changes[a[i + 1]] -= 1
    for i in range(25):
        busy += changes[i]
        peak = max(peak, busy)
    return peak


# "Arrays|Night service"
def solve_51(a, n):
    low = 0
    high = 0
    worst = a[0]
    best = a[0]
    total = 0
    for i in range(n):
        total += a[i]
        low = min(0, low) + a[i]
        high = max(0, high) + a[i]
        best = max(best, high)
        worst = min(worst, low)
    if best < 0:
        return best
    return max(best, total - worst)


# "Arrays|Earlier smaller values"
def solve_52(a, n):
    tree = vec(1002)
    ans = 0
    for i in range(n):
        j = a[i]
        while j > 0:
            ans += tree[j]
            j -= j & -j
        j = a[i] + 1
        while j < 1002:
            tree[j] += 1
            j += j & -j
    return ans


# "Hashing|Solo badges"
def solve_53(a, n):
    freq = table(n)
    ans = 0
    for i in range(n):
        freq[a[i]] += 1
    for i in range(n):
        if freq[a[i]] == 1:
            ans += 1
    return ans


# "Hashing|Nearest repeat"
def solve_54(a, n):
    last = table(n)
    best = n
    for i in range(n):
        if last[a[i]] > 0:
            best = min(best, i + 1 - last[a[i]])
        last[a[i]] = i + 1
    if best == n:
        return -1
    return best


# "Hashing|Cancelled packets"
def solve_55(a, n):
    freq = table(n + 1)
    freq[0] = 1
    mask = 0
    ans = 0
    for i in range(n):
        mask ^= a[i]
        ans += freq[mask]
        freq[mask] += 1
    return ans


# "Hashing|Groups of five"
def solve_56(a, n):
    first = vec(5)
    first[0] = 1
    rem = 0
    best = 0
    for i in range(n):
        rem = ((rem + a[i]) % 5 + 5) % 5
        if first[rem] == 0:
            first[rem] = i + 2
        best = max(best, i + 2 - first[rem])
    return best


# "Hashing|Equal ballots"
def solve_57(a, n):
    first = vec(2 * n + 1)
    first[n] = 1
    gap = n
    best = 0
    for i in range(n):
        gap += 2 * a[i] - 1
        if first[gap] == 0:
            first[gap] = i + 2
        best = max(best, i + 2 - first[gap])
    return best


# "Hashing|Two hot pages"
def solve_58(a, n):
    recent = 0
    old = 0
    size = 0
    miss = 0
    for i in range(n):
        if size == 0 or a[i] != recent:
            if size < 2 or a[i] != old:
                miss += 1
                size = min(2, size + 1)
            old = recent
            recent = a[i]
    return miss


# "Hashing|Four signed transfers"
def solve_59(a, n):
    pairs = table(n * n)
    ans = 0
    for k in range(2, n - 1):
        for i in range(k - 1):
            pairs[a[i] + a[k - 1]] += 1
        for j in range(k + 1, n):
            ans += pairs[-a[k] - a[j]]
    return ans


# "Binary Search|Zero locator"
def solve_60(a, n):
    lo = 0
    hi = n
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] == 0:
            return 1
        if a[mid] < 0:
            lo = mid + 1
        else:
            hi = mid
    return 0


# "Binary Search|Positive count"
def solve_61(a, n):
    lo = 0
    hi = n
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= 0:
            lo = mid + 1
        else:
            hi = mid
    return n - lo


# "Binary Search|Third gap"
def solve_62(a, n):
    lo = 0
    hi = n
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] - mid - 1 < 3:
            lo = mid + 1
        else:
            hi = mid
    return lo + 3


# "Binary Search|Pivot index"
def solve_63(a, n):
    lo = 0
    hi = n - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] > a[hi]:
            lo = mid + 1
        else:
            hi = mid
    return lo


# "Binary Search|Signal summit"
def solve_64(a, n):
    lo = 0
    hi = n - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < a[mid + 1]:
            lo = mid + 1
        else:
            hi = mid
    return a[lo]


# "Binary Search|Processing rate"
def solve_65(a, n):
    lo = 1
    hi = 1
    for i in range(n):
        hi = max(hi, a[i])
    while lo < hi:
        rate = (lo + hi) // 2
        hours = 0
        for i in range(n):
            hours += (a[i] + rate - 1) // rate
        if hours <= n + 2:
            hi = rate
        else:
            lo = rate + 1
    return lo


# "Binary Search|Three routers"
def solve_66(a, n):
    sort(a)
    lo = 0
    hi = a[n - 1] - a[0]
    while lo < hi:
        gap = (lo + hi + 1) // 2
        last = a[0]
        count = 1
        for i in range(1, n):
            if a[i] - last >= gap:
                count += 1
                last = a[i]
        if count >= 3:
            lo = gap
        else:
            hi = gap - 1
    return lo


# "Dynamic Programming|Coin counter"
def solve_67(a, n):
    dp = vec(13)
    for x in range(1, 13):
        dp[x] = 13
        for i in range(n):
            if a[i] <= x:
                dp[x] = min(dp[x], dp[x - a[i]] + 1)
    if dp[12] > 12:
        return -1
    return dp[12]


# "Dynamic Programming|Carry limit"
def solve_68(a, n):
    dp = vec(11)
    for i in range(n):
        for j in range(10, a[i] - 1, -1):
            dp[j] = max(dp[j], dp[j - a[i]] + a[i])
    return dp[10]


# "Dynamic Programming|Fair teams"
def solve_69(a, n):
    total = 0
    for i in range(n):
        total += a[i]
    if total % 2 != 0:
        return 0
    half = total // 2
    can = vec(half + 1)
    can[0] = 1
    for i in range(n):
        for j in range(half, a[i] - 1, -1):
            can[j] = max(can[j], can[j - a[i]])
    return can[half]


# "Dynamic Programming|Palindrome repair"
def solve_70(a, n):
    dp = vec(n)
    for i in range(n - 2, -1, -1):
        prev = 0
        for j in range(i + 1, n):
            old = dp[j]
            if a[i] == a[j]:
                dp[j] = prev
            else:
                dp[j] = 1 + min(dp[j], dp[j - 1])
            prev = old
    return dp[n - 1]


# "Dynamic Programming|Render pipeline"
def solve_71(a, n):
    dp = vec(n * n)
    for width in range(2, n):
        for i in range(n - width):
            j = i + width
            for k in range(i + 1, j):
                cost = dp[i * n + k] + dp[k * n + j] + a[i] * a[k] * a[j]
                if k == i + 1 or cost < dp[i * n + j]:
                    dp[i * n + j] = cost
    return dp[n - 1]


# "Dynamic Programming|Stock cooldown"
def solve_72(a, n):
    hold = -a[0]
    cash = 0
    free = 0
    for i in range(1, n):
        sale = hold + a[i]
        hold = max(hold, free - a[i])
        free = cash
        cash = max(cash, sale)
    return cash


# "Dynamic Programming|Bundle prices"
def solve_73(a, n):
    dp = vec(n + 1)
    for size in range(1, n + 1):
        for cut in range(1, size + 1):
            dp[size] = max(dp[size], a[cut - 1] + dp[size - cut])
    return dp[n]


# "Dynamic Programming|Square pairings"
def solve_74(a, n):
    limit = 1 << n
    ways = vec(n * limit)
    edge = vec(n * n)
    for i in range(n):
        ways[(1 << i) * n + i] = 1
        for j in range(n):
            x = a[i] + a[j]
            lo = 0
            hi = x
            while lo < hi:
                m = (lo + hi + 1) // 2
                if m <= x // m:
                    lo = m
                else:
                    hi = m - 1
            if lo * lo == x:
                edge[i * n + j] = 1
    for mask in range(1, limit):
        for i in range(n):
            if ways[mask * n + i] > 0:
                for j in range(n):
                    if edge[i * n + j] > 0 and mask & 1 << j == 0:
                        ways[(mask + (1 << j)) * n + j] += ways[mask * n + i]
    ans = 0
    for i in range(n):
        ans += ways[(limit - 1) * n + i]
    return ans


# "Stacks|Paired tokens"
def solve_75(a, n):
    s = vec(n)
    top = 0
    for i in range(n):
        if a[i] > 0:
            s[top] = a[i]
            top += 1
        else:
            if top == 0 or s[top - 1] != -a[i]:
                return 0
            top -= 1
    if top == 0:
        return 1
    return 0


# "Stacks|Audit minimum"
def solve_76(a, n):
    s = vec(n + 1)
    top = 0
    ans = 0
    for i in range(n):
        if a[i] == 0:
            top = max(0, top - 1)
        else:
            top += 1
            s[top] = a[i]
            if top > 1:
                s[top] = min(s[top], s[top - 1])
        ans += s[top]
    return ans


# "Stacks|Record streak"
def solve_77(a, n):
    s = vec(n + 1)
    s[0] = -1
    top = 0
    ans = 0
    for i in range(n):
        while top > 0 and a[s[top]] <= a[i]:
            top -= 1
        ans += i - s[top]
        top += 1
        s[top] = i
    return ans


# "Stacks|Signal cleanup"
def solve_78(a, n):
    s = vec(n)
    top = 0
    for i in range(n):
        if top > 0 and s[top - 1] == a[i]:
            top -= 1
        else:
            s[top] = a[i]
            top += 1
    return top


# "Stacks|Mountain lookout"
def solve_79(a, n):
    high = a[0]
    ans = 0
    for i in range(n):
        high = max(high, a[i])
    for i in range(n):
        if a[i] < high:
            ans += 1
    return ans


# "Stacks|Weakest link"
def solve_80(a, n):
    s = vec(n + 1)
    s[0] = -1
    top = 0
    ans = 0
    for i in range(n + 1):
        while top > 0 and (i == n or a[s[top]] >= a[i]):
            j = s[top]
            top -= 1
            ans += a[j] * (i - j) * (j - s[top])
        top += 1
        s[top] = i
    return ans


# "Stacks|Remove two digits"
def solve_81(a, n):
    s = vec(n)
    k = 2
    top = 0
    ans = 0
    for i in range(n):
        while k > 0 and top > 0 and (s[top - 1] > a[i]):
            top -= 1
            k -= 1
        s[top] = a[i]
        top += 1
    for i in range(n - 2):
        ans = 10 * ans + s[i]
    return ans


# "Queues|Coffee counter"
def solve_82(a, n):
    elapsed = 0
    ans = 0
    for i in range(n):
        ans += elapsed
        elapsed += a[i]
    return ans


# "Queues|Finish the first task"
def solve_83(a, n):
    ans = a[0]
    for i in range(1, n):
        ans += min(a[0] - 1, a[i])
    return ans


# "Queues|Parallel counters"
def solve_84(a, n):
    x = 0
    y = 0
    for i in range(n):
        if x <= y:
            x += a[i]
        else:
            y += a[i]
    return max(x, y)


# "Queues|Batch completion"
def solve_85(a, n):
    sort(a)
    ans = 0
    for i in range(n):
        ans += a[i] * (n - i)
    return ans


# "Queues|Merge invoices"
def solve_86(a, n):
    sort(a)
    q = vec(n)
    left = 0
    head = 0
    tail = 0
    ans = 0
    for i in range(n - 1):
        cost = 0
        for k in range(2):
            if left < n and (head == tail or a[left] <= q[head]):
                cost += a[left]
                left += 1
            else:
                cost += q[head]
                head += 1
        ans += cost
        q[tail] = cost
        tail += 1
    return ans


# "Queues|Capacity three"
def solve_87(a, n):
    size = 0
    ans = 0
    for i in range(n):
        if a[i] == 0:
            size = max(0, size - 1)
        elif size == 3:
            ans += 1
        else:
            size += 1
    return ans


# "Queues|First unserved"
def solve_88(a, n):
    inbox = vec(n)
    outbox = vec(n)
    x = 0
    y = 0
    for i in range(n + 1):
        if i < n and a[i] > 0:
            inbox[x] = a[i]
            x += 1
        else:
            if y == 0:
                while x > 0:
                    x -= 1
                    outbox[y] = inbox[x]
                    y += 1
            if i < n:
                y = max(0, y - 1)
    if y == 0:
        return -1
    return outbox[y - 1]


# "Queues|Urgent batch"
def solve_89(a, n):
    prefix = vec(n + 1)
    q = vec(n + 1)
    l = 0
    r = 0
    best = n + 1
    for i in range(n + 1):
        if i > 0:
            prefix[i] = prefix[i - 1] + a[i - 1]
        while l < r and prefix[i] - prefix[q[l]] >= 4:
            best = min(best, i - q[l])
            l += 1
        while l < r and prefix[q[r - 1]] >= prefix[i]:
            r -= 1
        q[r] = i
        r += 1
    if best > n:
        return -1
    return best


# "Sorting|Early stop"
def solve_90(a, n):
    for p in range(n - 1):
        changed = 0
        for j in range(n - 1 - p):
            if a[j] > a[j + 1]:
                tmp = a[j]
                a[j] = a[j + 1]
                a[j + 1] = tmp
                changed = 1
        if changed == 0:
            return p + 1
    return n - 1


# "Sorting|Warehouse swaps"
def solve_91(a, n):
    count = 0
    for i in range(n):
        k = i
        for j in range(i + 1, n):
            if a[j] < a[k]:
                k = j
        if k != i:
            tmp = a[i]
            a[i] = a[k]
            a[k] = tmp
            count += 1
    return count


# "Sorting|Cards in motion"
def solve_92(a, n):
    high = a[0]
    count = 0
    for i in range(1, n):
        if a[i] < high:
            count += 1
        high = max(high, a[i])
    return count


# "Sorting|Lower median"
def solve_93(a, n):
    lo = 0
    hi = n - 1
    k = (n - 1) // 2
    while lo < hi:
        pivot = a[(lo + hi) // 2]
        l = lo
        r = hi
        i = lo
        while i <= r:
            if a[i] < pivot:
                tmp = a[l]
                a[l] = a[i]
                a[i] = tmp
                l += 1
                i += 1
            elif a[i] > pivot:
                tmp = a[r]
                a[r] = a[i]
                a[i] = tmp
                r -= 1
            else:
                i += 1
        if k < l:
            hi = l - 1
        elif k > r:
            lo = r + 1
        else:
            return pivot
    return a[k]


# "Sorting|Dominant digit"
def solve_94(a, n):
    freq = vec(10)
    best = 0
    for i in range(n):
        freq[a[i]] += 1
    for i in range(1, 10):
        if freq[i] > freq[best]:
            best = i
    return best


# "Sorting|Root exchanges"
def solve_95(a, n):
    swaps = 0
    for phase in range(n // 2 + n - 1):
        if phase < n // 2:
            root = n // 2 - 1 - phase
            size = n
        else:
            size = n - 1 - (phase - n // 2)
            tmp = a[0]
            a[0] = a[size]
            a[size] = tmp
            root = 0
        while root * 2 + 1 < size:
            child = root * 2 + 1
            if child + 1 < size and a[child + 1] > a[child]:
                child += 1
            if a[root] < a[child]:
                tmp = a[root]
                a[root] = a[child]
                a[child] = tmp
                root = child
                swaps += 1
            else:
                root = size
    return swaps


# "Sorting|Busy hours"
def solve_96(a, n):
    count = n // 2
    order = vec(count)
    buf = vec(count)
    width = 1
    for k in range(count):
        order[k] = 0 + k * 2
    while width < count:
        start = 0
        while start < count:
            mid = min(count, start + width)
            stop = min(count, mid + width)
            p = start
            q = mid
            for k in range(start, stop):
                if q == stop or (p < mid and a[order[p] + 0] <= a[order[q] + 0]):
                    buf[k] = order[p]
                    p += 1
                else:
                    buf[k] = order[q]
                    q += 1
            start = stop
        for k in range(count):
            order[k] = buf[k]
        width *= 2
    ans = 0
    last = a[order[0]]
    for i in range(n // 2):
        j = order[i]
        ans += max(0, a[j + 1] - max(last, a[j]))
        last = max(last, a[j + 1])
    return ans


# "Sorting|Parcel labels"
def solve_97(a, n):
    b = vec(n)
    place = 1
    for phase in range(2):
        freq = vec(10)
        for i in range(n):
            freq[a[i] // place % 10] += 1
        for i in range(1, 10):
            freq[i] += freq[i - 1]
        for i in range(n - 1, -1, -1):
            digit = a[i] // place % 10
            freq[digit] -= 1
            b[freq[digit]] = a[i]
        for i in range(n):
            a[i] = b[i]
        place *= 10
    return a[n // 2]


# "Sliding Window|Three day rush"
def solve_98(a, n):
    best = 0
    for i in range(2, n):
        best = max(best, a[i] + a[i - 1] + a[i - 2])
    return best


# "Sliding Window|Meet the target"
def solve_99(a, n):
    left = 0
    total = 0
    best = n + 1
    for i in range(n):
        total += a[i]
        while total >= 7:
            best = min(best, i - left + 1)
            total -= a[left]
            left += 1
    if best > n:
        return 0
    return best


# "Sliding Window|Rolling alert"
def solve_100(a, n):
    ans = 0
    for i in range(2, n):
        ans += max(a[i], max(a[i - 1], a[i - 2]))
    return ans


# "Sliding Window|Badge diversity"
def solve_101(a, n):
    best = 0
    for i in range(n):
        count = 0
        for j in range(max(0, i - 3), i + 1):
            seen = 0
            for k in range(j + 1, i + 1):
                if a[j] == a[k]:
                    seen = 1
            count += 1 - seen
        best = max(best, count)
    return best


# "Sliding Window|Find all colours"
def solve_102(a, n):
    freq = table(n)
    missing = 0
    for i in range(n):
        if freq[a[i]] == 0:
            missing += 1
        freq[a[i]] += 1
    for i in range(n):
        freq[a[i]] = 0
    best = n
    left = 0
    for i in range(n):
        if freq[a[i]] == 0:
            missing -= 1
        freq[a[i]] += 1
        while missing == 0:
            best = min(best, i - left + 1)
            freq[a[left]] -= 1
            if freq[a[left]] == 0:
                missing += 1
            left += 1
    return best


# "Sliding Window|Repair signal"
def solve_103(a, n):
    left = 0
    zeros = 0
    best = 0
    for i in range(n):
        zeros += 1 - a[i]
        while zeros > 2:
            zeros -= 1 - a[left]
            left += 1
        best = max(best, i - left + 1)
    return best


# "Sliding Window|Two pulses"
def solve_104(a, n):
    ans = 0
    for limit in range(1, 3):
        left = 0
        ones = 0
        count = 0
        for i in range(n):
            ones += a[i]
            while ones > limit:
                ones -= a[left]
                left += 1
            count += i - left + 1
        ans = count - ans
    return ans


# "Two Pointers|Unique length"
def solve_105(a, n):
    k = 0
    for i in range(n):
        if k == 0 or a[i] != a[k - 1]:
            a[k] = a[i]
            k += 1
    return k


# "Two Pointers|Closest pair"
def solve_106(a, n):
    if n < 2:
        return -1
    l = 0
    r = n - 1
    best = max(a[l] + a[r], -a[l] - a[r])
    while l < r:
        x = a[l] + a[r]
        best = min(best, max(x, -x))
        if x < 0:
            l += 1
        else:
            r -= 1
    return best


# "Two Pointers|Median energy"
def solve_107(a, n):
    l = 0
    r = n - 1
    ans = 0
    for i in range(n - 1, n // 2 - 1, -1):
        if a[l] * a[l] > a[r] * a[r]:
            ans = a[l] * a[l]
            l += 1
        else:
            ans = a[r] * a[r]
            r -= 1
    return ans


# "Two Pointers|Matching levels"
def solve_108(a, n):
    l = 0
    for r in range(n):
        while a[r] - a[l] > 3:
            l += 1
        if a[r] - a[l] == 3:
            return 1
    return 0


# "Two Pointers|Move zeros"
def solve_109(a, n):
    k = 0
    for i in range(n):
        if a[i] != 0:
            a[k] = a[i]
            k += 1
    for i in range(k, n):
        a[i] = 0
    return a[n // 2]


# "Two Pointers|Balanced triples"
def solve_110(a, n):
    sort(a)
    ans = 0
    for i in range(n - 2):
        if i == 0 or a[i] != a[i - 1]:
            l = i + 1
            r = n - 1
            while l < r:
                total = a[i] + a[l] + a[r]
                if total > 0:
                    r -= 1
                else:
                    if total == 0:
                        ans += 1
                    x = a[l]
                    while l < r and a[l] == x:
                        l += 1
    return ans


# "Two Pointers|Rigid frames"
def solve_111(a, n):
    sort(a)
    ans = 0
    for k in range(2, n):
        l = 0
        r = k - 1
        while l < r:
            if a[l] + a[r] > a[k]:
                ans += r - l
                r -= 1
            else:
                l += 1
    return ans


# "Greedy|Shared studio"
def solve_112(a, n):
    count = n // 2
    order = vec(count)
    buf = vec(count)
    width = 1
    for k in range(count):
        order[k] = 0 + k * 2
    while width < count:
        start = 0
        while start < count:
            mid = min(count, start + width)
            stop = min(count, mid + width)
            p = start
            q = mid
            for k in range(start, stop):
                if q == stop or (p < mid and a[order[p] + 1] <= a[order[q] + 1]):
                    buf[k] = order[p]
                    p += 1
                else:
                    buf[k] = order[q]
                    q += 1
            start = stop
        for k in range(count):
            order[k] = buf[k]
        width *= 2
    ans = 0
    last = 0
    for i in range(n // 2):
        j = order[i]
        if ans == 0 or a[j] >= last:
            ans += 1
            last = a[j + 1]
    return ans


# "Greedy|Inspection days"
def solve_113(a, n):
    count = n // 2
    order = vec(count)
    buf = vec(count)
    width = 1
    for k in range(count):
        order[k] = 0 + k * 2
    while width < count:
        start = 0
        while start < count:
            mid = min(count, start + width)
            stop = min(count, mid + width)
            p = start
            q = mid
            for k in range(start, stop):
                if q == stop or (p < mid and a[order[p] + 1] <= a[order[q] + 1]):
                    buf[k] = order[p]
                    p += 1
                else:
                    buf[k] = order[q]
                    q += 1
            start = stop
        for k in range(count):
            order[k] = buf[k]
        width *= 2
    ans = 0
    last = 0
    for i in range(n // 2):
        j = order[i]
        if ans == 0 or a[j] > last:
            ans += 1
            last = a[j + 1] - 1
    return ans


# "Greedy|Weekend tickets"
def solve_114(a, n):
    sort(a)
    budget = 12
    for i in range(n):
        if budget < a[i]:
            return i
        budget -= a[i]
    return n


# "Greedy|Rescue boats"
def solve_115(a, n):
    sort(a)
    l = 0
    r = n - 1
    ans = 0
    while l <= r:
        if a[l] + a[r] <= 10:
            l += 1
        r -= 1
        ans += 1
    return ans


# "Greedy|Smallest unpaid sum"
def solve_116(a, n):
    sort(a)
    limit = 1
    for i in range(n):
        if a[i] > limit:
            return limit
        limit += a[i]
    return limit


# "Greedy|Reward badges"
def solve_117(a, n):
    d = vec(n)
    d[0] = 1
    for i in range(1, n):
        d[i] = 1
        if a[i] > a[i - 1]:
            d[i] = d[i - 1] + 1
    ans = 0
    for i in range(n - 1, -1, -1):
        if i + 1 < n and a[i] > a[i + 1]:
            d[i] = max(d[i], d[i + 1] + 1)
        ans += d[i]
    return ans


# "Greedy|Sealed parcels"
def solve_118(a, n):
    last = table(n)
    ans = 0
    high = 0
    for i in range(n):
        last[a[i]] = i
    for i in range(n):
        high = max(high, last[a[i]])
        if high == i:
            ans += 1
    return ans


# "Strings|Unpaired letter"
def solve_119(a, n):
    freq = table(n)
    for i in range(n):
        freq[a[i]] += 1
    for i in range(n):
        if freq[a[i]] == 1:
            return i
    return -1


# "Strings|Hidden code"
def solve_120(a, n):
    freq = table(n)
    ans = 0
    for i in range(n):
        freq[a[i]] += 1
        if i >= 3:
            freq[a[i - 3]] -= 1
        if freq[1] == 2 and freq[2] == 1:
            ans += 1
    return ans


# "Strings|Mirror count"
def solve_121(a, n):
    ans = 0
    for center in range(2 * n - 1):
        l = center // 2
        r = (center + 1) // 2
        while l >= 0 and r < n and (a[l] == a[r]):
            ans += 1
            l -= 1
            r += 1
    return ans


# "Strings|Prefix matches"
def solve_122(a, n):
    z = vec(n)
    ans = n
    l = 0
    r = 0
    for i in range(1, n):
        if i < r:
            z[i] = min(r - i, z[i - l])
        while i + z[i] < n and a[z[i]] == a[i + z[i]]:
            z[i] += 1
        if i + z[i] > r:
            l = i
            r = i + z[i]
        ans += z[i]
    return ans


# "Strings|Odd mirror"
def solve_123(a, n):
    radius = vec(n)
    best = 1
    l = 0
    r = -1
    for i in range(n):
        k = 1
        if i <= r:
            k = min(radius[l + r - i], r - i + 1)
        while i >= k and i + k < n and (a[i - k] == a[i + k]):
            k += 1
        radius[i] = k
        best = max(best, 2 * k - 1)
        if i + k - 1 > r:
            l = i - k + 1
            r = i + k - 1
    return best


# "Strings|Repeat the header"
def solve_124(a, n):
    if n < 3:
        return 0
    target = a[0] * 100 + a[1] * 10 + a[2]
    window = 0
    ans = 0
    for i in range(n):
        window = window % 100 * 10 + a[i]
        if i >= 2 and window == target:
            ans += 1
    return ans


# "Strings|Different fragments"
def solve_125(a, n):
    symbol = table(n)
    edge = table(n * (n + 1) // 2)
    nodes = 0
    for i in range(n):
        if symbol[a[i]] == 0:
            symbol[a[i]] = i + 1
    for i in range(n):
        node = 0
        for j in range(i, n):
            key = node * (n + 1) + symbol[a[j]]
            if edge[key] == 0:
                nodes += 1
                edge[key] = nodes
            node = edge[key]
    return nodes


# "Strings|Shared history"
def solve_126(a, n):
    m = n // 2
    dp = vec(m + 1)
    for i in range(m):
        prev = 0
        for j in range(1, m + 1):
            saved = dp[j]
            if a[i] == a[m + j - 1]:
                dp[j] = prev + 1
            else:
                dp[j] = max(dp[j], dp[j - 1])
            prev = saved
    return dp[m]


# "Strings|Repair the message"
def solve_127(a, n):
    m = n // 2
    dp = vec(m + 1)
    for j in range(m + 1):
        dp[j] = j
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, m + 1):
            saved = dp[j]
            if a[i - 1] == a[m + j - 1]:
                dp[j] = prev
            else:
                dp[j] = 1 + min(prev, min(dp[j], dp[j - 1]))
            prev = saved
    return dp[m]


# "Bit Manipulation|Lit LEDs"
def solve_128(a, n):
    ans = 0
    for i in range(n):
        x = a[i]
        while x > 0:
            x = x & x - 1
            ans += 1
    return ans


# "Bit Manipulation|Valid block sizes"
def solve_129(a, n):
    ans = 0
    for i in range(n):
        if a[i] > 0 and a[i] & a[i] - 1 == 0:
            ans += 1
    return ans


# "Bit Manipulation|Alignment cost"
def solve_130(a, n):
    ans = 0
    for i in range(n):
        ans += a[i] & -a[i]
    return ans


# "Bit Manipulation|All team codes"
def solve_131(a, n):
    mask = 0
    for i in range(n):
        mask |= a[i]
    return mask << n - 1


# "Bit Manipulation|Encoder checksum"
def solve_132(a, n):
    ans = 0
    for i in range(n):
        ans ^= a[i] ^ a[i] >> 1
    return ans


# "Bit Manipulation|Strongest XOR pair"
def solve_133(a, n):
    child = vec(40 * n + 2)
    size = 0
    best = 0
    for i in range(n):
        node = 0
        score = 0
        if i > 0:
            for b in range(19, -1, -1):
                bit = a[i] >> b & 1
                link = 2 * node + 1 - bit
                if child[link] != 0:
                    score += 1 << b
                    node = child[link]
                else:
                    node = child[2 * node + bit]
            best = max(best, score)
        node = 0
        for b in range(19, -1, -1):
            link = 2 * node + (a[i] >> b & 1)
            if child[link] == 0:
                size += 1
                child[link] = size
            node = child[link]
    return best


# "Bit Manipulation|Maximum subset power"
def solve_134(a, n):
    basis = vec(20)
    ans = 0
    for i in range(n):
        x = a[i]
        for b in range(19, -1, -1):
            if x >> b & 1 != 0:
                if basis[b] == 0:
                    basis[b] = x
                x ^= basis[b]
    for b in range(19, -1, -1):
        ans = max(ans, ans ^ basis[b])
    return ans


# "Linked Lists|Parcel stops"
def solve_135(a, n):
    node = 0
    size = 0
    while node != -1:
        node = a[node]
        size += 1
    return size


# "Linked Lists|Middle stop"
def solve_136(a, n):
    slow = 0
    fast = 0
    while fast != -1 and a[fast] != -1:
        slow = a[slow]
        fast = a[a[fast]]
    return slow


# "Linked Lists|Penultimate stop"
def solve_137(a, n):
    slow = -1
    fast = 0
    while a[fast] != -1:
        fast = a[fast]
        if slow == -1:
            slow = 0
        else:
            slow = a[slow]
    return slow


# "Linked Lists|Backward chain"
def solve_138(a, n):
    prev = -1
    node = 0
    ans = 0
    while node != -1:
        after = a[node]
        a[node] = prev
        if prev != -1:
            ans += node * prev
        prev = node
        node = after
    return ans


# "Linked Lists|Swap neighbours"
def solve_139(a, n):
    node = 0
    ans = 0
    while node != -1:
        if a[node] == -1:
            return ans + node
        ans += a[node]
        node = a[a[node]]
    return ans


# "Linked Lists|Bundles of three"
def solve_140(a, n):
    node = 0
    ans = 0
    pos = 1
    while node != -1 and a[node] != -1 and (a[a[node]] != -1):
        y = a[node]
        z = a[y]
        ans += pos * z + (pos + 1) * y + (pos + 2) * node
        node = a[z]
        pos += 3
    while node != -1:
        ans += pos * node
        pos += 1
        node = a[node]
    return ans


# "Linked Lists|Before repeat"
def solve_141(a, n):
    seen = vec(n)
    node = 0
    ans = 0
    while seen[node] == 0:
        seen[node] = 1
        node = a[node]
        ans += 1
    return ans


# "Linked Lists|Billionth hop"
def solve_142(a, n):
    jump = vec(n)
    node = 0
    steps = 1000000000
    while steps > 0:
        if steps & 1 == 1:
            node = a[node]
        for i in range(n):
            jump[i] = a[a[i]]
        for i in range(n):
            a[i] = jump[i]
        steps = steps >> 1
    return node


# "Trees|Terminal sensors"
def solve_143(a, n):
    ans = 0
    for i in range(n // 2, n):
        ans += a[i]
    return ans


# "Trees|Inspection order"
def solve_144(a, n):
    stack = vec(n)
    top = 1
    ans = 0
    visit = 0
    while top > 0:
        top -= 1
        i = stack[top]
        visit += 1
        ans += visit * a[i]
        if 2 * i + 2 < n:
            stack[top] = 2 * i + 2
            top += 1
        if 2 * i + 1 < n:
            stack[top] = 2 * i + 1
            top += 1
    return ans


# "Trees|Search tree check"
def solve_145(a, n):
    stack = vec(n)
    top = 0
    node = 0
    prev = -1
    while node < n or top > 0:
        while node < n:
            stack[top] = node
            top += 1
            node = 2 * node + 1
        top -= 1
        node = stack[top]
        if prev >= 0 and a[prev] >= a[node]:
            return 0
        prev = node
        node = 2 * node + 2
    return 1


# "Trees|Balanced branches"
def solve_146(a, n):
    total = vec(2 * n + 1)
    ans = 0
    for i in range(n - 1, -1, -1):
        l = total[2 * i + 1]
        r = total[2 * i + 2]
        total[i] = l + r + a[i]
        if l == r:
            ans += 1
    return ans


# "Trees|Right side view"
def solve_147(a, n):
    ans = 0
    size = 1
    while size <= n:
        ans += a[min(2 * size - 1, n) - 1]
        size *= 2
    return ans


# "Trees|Shared supervisor"
def solve_148(a, n):
    x = n // 2
    y = n - 1
    while x != y:
        if x > y:
            x = (x - 1) // 2
        else:
            y = (y - 1) // 2
    return x


# "Trees|Longest cable"
def solve_149(a, n):
    height = vec(2 * n + 1)
    ans = 0
    for i in range(n - 1, -1, -1):
        l = height[2 * i + 1]
        r = height[2 * i + 2]
        height[i] = 1 + max(l, r)
        ans = max(ans, l + r)
    return ans


# "Trees|Safe installations"
def solve_150(a, n):
    take = vec(2 * n + 1)
    skip = vec(2 * n + 1)
    for i in range(n - 1, -1, -1):
        l = 2 * i + 1
        r = l + 1
        take[i] = a[i] + skip[l] + skip[r]
        skip[i] = max(take[l], skip[l]) + max(take[r], skip[r])
    return max(take[0], skip[0])


# "Graphs|Minimum hops"
def solve_151(a, n):
    v = a[0]
    head = vec(v)
    to = vec(n + 1)
    link = vec(n + 1)
    edges = 0
    for i in range(1, n, 2):
        for side in range(1):
            u = a[i + side]
            edges += 1
            to[edges] = a[i + 1 - side]
            link[edges] = head[u]
            head[u] = edges
    q = vec(v)
    dist = vec(v)
    dist[0] = 1
    left = 0
    tail = 1
    while left < tail:
        u = q[left]
        left += 1
        e = head[u]
        while e > 0:
            w = to[e]
            if dist[w] == 0:
                dist[w] = dist[u] + 1
                q[tail] = w
                tail += 1
            e = link[e]
    return dist[v - 1] - 1


# "Graphs|Alert coverage"
def solve_152(a, n):
    v = a[0]
    head = vec(v)
    to = vec(n + 1)
    link = vec(n + 1)
    edges = 0
    for i in range(1, n, 2):
        for side in range(1):
            u = a[i + side]
            edges += 1
            to[edges] = a[i + 1 - side]
            link[edges] = head[u]
            head[u] = edges
    stack = vec(v)
    seen = vec(v)
    seen[0] = 1
    top = 1
    ans = 0
    while top > 0:
        top -= 1
        ans += 1
        e = head[stack[top]]
        while e > 0:
            w = to[e]
            if seen[w] == 0:
                seen[w] = 1
                stack[top] = w
                top += 1
            e = link[e]
    return ans


# "Graphs|Blocked builds"
def solve_153(a, n):
    v = a[0]
    head = vec(v)
    to = vec(n + 1)
    link = vec(n + 1)
    edges = 0
    for i in range(1, n, 2):
        for side in range(1):
            u = a[i + side]
            edges += 1
            to[edges] = a[i + 1 - side]
            link[edges] = head[u]
            head[u] = edges
    q = vec(v)
    deg = vec(v)
    left = 0
    tail = 0
    for i in range(2, n, 2):
        deg[a[i]] += 1
    for i in range(v):
        if deg[i] == 0:
            q[tail] = i
            tail += 1
    while left < tail:
        e = head[q[left]]
        left += 1
        while e > 0:
            w = to[e]
            deg[w] -= 1
            if deg[w] == 0:
                q[tail] = w
                tail += 1
            e = link[e]
    return v - tail


# "Graphs|Network clusters"
def solve_154(a, n):
    v = a[0]
    parent = vec(v)
    size = vec(v)
    parts = v
    for i in range(v):
        parent[i] = i
        size[i] = 1
    for i in range(1, n, 2):
        x = a[i]
        y = a[i + 1]
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        while parent[y] != y:
            parent[y] = parent[parent[y]]
            y = parent[y]
        if x != y:
            if size[x] < size[y]:
                tmp = x
                x = y
                y = tmp
            parent[y] = x
            size[x] += size[y]
            parts -= 1
    return parts


# "Graphs|Separate teams"
def solve_155(a, n):
    v = a[0]
    head = vec(v)
    to = vec(n + 1)
    link = vec(n + 1)
    edges = 0
    for i in range(1, n, 2):
        for side in range(2):
            u = a[i + side]
            edges += 1
            to[edges] = a[i + 1 - side]
            link[edges] = head[u]
            head[u] = edges
    q = vec(v)
    color = vec(v)
    for i in range(v):
        if color[i] == 0:
            color[i] = 1
            q[0] = i
            left = 0
            tail = 1
            while left < tail:
                u = q[left]
                left += 1
                e = head[u]
                while e > 0:
                    w = to[e]
                    if color[w] == color[u]:
                        return 0
                    if color[w] == 0:
                        color[w] = 3 - color[u]
                        q[tail] = w
                        tail += 1
                    e = link[e]
    return 1


# "Graphs|Mutually reachable hubs"
def solve_156(a, n):
    v = a[0]
    order = vec(v)
    stack = vec(v)
    ans = 0
    for phase in range(2):
        head = vec(v)
        link = vec(n)
        seen = vec(v)
        for i in range(1, n, 2):
            u = a[i + phase]
            link[i] = head[u]
            head[u] = i
        count = 0
        for i in range(v):
            root = i
            if phase == 1:
                root = order[v - 1 - i]
            if seen[root] == 0:
                seen[root] = 1
                stack[0] = root
                top = 1
                ans += phase
                while top > 0:
                    u = stack[top - 1]
                    e = head[u]
                    if e == 0:
                        top -= 1
                        if phase == 0:
                            order[count] = u
                            count += 1
                    else:
                        head[u] = link[e]
                        w = a[e + 1 - phase]
                        if seen[w] == 0:
                            seen[w] = 1
                            stack[top] = w
                            top += 1
    return ans


# "Graphs|Lowest fare"
def solve_157(a, n):
    v = a[0]
    head = vec(v)
    to = vec(n + 1)
    link = vec(n + 1)
    edges = 0
    weight = vec(n + 1)
    for i in range(1, n, 3):
        for side in range(1):
            u = a[i + side]
            edges += 1
            to[edges] = a[i + 1 - side]
            link[edges] = head[u]
            head[u] = edges
            weight[edges] = a[i + 2]
    dist = vec(v)
    done = vec(v)
    for i in range(1, v):
        dist[i] = -1
    for k in range(v):
        u = -1
        for i in range(v):
            if done[i] == 0 and dist[i] >= 0 and (u < 0 or dist[i] < dist[u]):
                u = i
        if u < 0:
            return -1
        if u == v - 1:
            return dist[u]
        done[u] = 1
        e = head[u]
        while e > 0:
            w = to[e]
            cost = dist[u] + weight[e]
            if dist[w] < 0 or cost < dist[w]:
                dist[w] = cost
            e = link[e]
    return dist[v - 1]


# "Graphs|Campus wiring"
def solve_158(a, n):
    v = a[0]
    parent = vec(v)
    size = vec(v)
    parts = v
    for i in range(v):
        parent[i] = i
        size[i] = 1
    count = n // 3
    order = vec(count)
    buf = vec(count)
    width = 1
    for k in range(count):
        order[k] = 1 + k * 3
    while width < count:
        start = 0
        while start < count:
            mid = min(count, start + width)
            stop = min(count, mid + width)
            p = start
            q = mid
            for k in range(start, stop):
                if q == stop or (p < mid and a[order[p] + 2] <= a[order[q] + 2]):
                    buf[k] = order[p]
                    p += 1
                else:
                    buf[k] = order[q]
                    q += 1
            start = stop
        for k in range(count):
            order[k] = buf[k]
        width *= 2
    ans = 0
    for i in range((n - 1) // 3):
        j = order[i]
        x = a[j]
        y = a[j + 1]
        old = parts
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        while parent[y] != y:
            parent[y] = parent[parent[y]]
            y = parent[y]
        if x != y:
            if size[x] < size[y]:
                tmp = x
                x = y
                y = tmp
            parent[y] = x
            size[x] += size[y]
            parts -= 1
        if parts < old:
            ans += a[j + 2]
    if parts > 1:
        return -1
    return ans


# "Graphs|Hub distances"
def solve_159(a, n):
    v = a[0]
    dist = vec(v * v)
    ans = 0
    for i in range(v * v):
        dist[i] = -1
    for i in range(v):
        dist[i * v + i] = 0
    for i in range(1, n, 3):
        p = a[i] * v + a[i + 1]
        if dist[p] < 0 or dist[p] > a[i + 2]:
            dist[p] = a[i + 2]
    for k in range(v):
        for i in range(v):
            for j in range(v):
                if dist[i * v + k] >= 0 and dist[k * v + j] >= 0:
                    cost = dist[i * v + k] + dist[k * v + j]
                    p = i * v + j
                    if dist[p] < 0 or cost < dist[p]:
                        dist[p] = cost
    for i in range(v * v):
        ans = max(ans, dist[i])
    return ans


# "Graphs|Discounted routes"
def solve_160(a, n):
    v = a[0]
    dist = vec(v)
    seen = vec(v)
    seen[0] = 1
    for k in range(v - 1):
        for i in range(1, n, 3):
            x = a[i]
            y = a[i + 1]
            cost = dist[x] + a[i + 2]
            if seen[x] != 0 and (seen[y] == 0 or dist[y] > cost):
                dist[y] = cost
                seen[y] = 1
    if seen[v - 1] == 0:
        return -1
    return dist[v - 1]


# "Arrays|Missing factor"
def solve_161(a, n):
    prefix = vec(n)
    prefix[0] = 1
    for i in range(1, n):
        prefix[i] = prefix[i - 1] * a[i - 1]
    suffix = 1
    ans = 0
    for i in range(n - 1, -1, -1):
        ans += prefix[i] * suffix
        suffix *= a[i]
    return ans


# "Hashing|Most popular IDs"
def solve_162(a, n):
    freq = table(n)
    first = 0
    second = 0
    for i in range(n):
        freq[a[i]] += 1
    for i in range(n):
        count = freq[a[i]]
        freq[a[i]] = 0
        if count >= first:
            second = first
            first = count
        else:
            second = max(second, count)
    return first + second


# "Hashing|Matching digit bags"
def solve_163(a, n):
    freq = table(n)
    ans = 0
    for i in range(n):
        x = a[i]
        key = 0
        if x == 0:
            key = 1
        while x > 0:
            key += 1 << 3 * (x % 10)
            x = x // 10
        ans += freq[key]
        freq[key] += 1
    return ans


# "Binary Search|Square tiles"
def solve_164(a, n):
    ans = 0
    for i in range(n):
        l = 0
        r = a[i]
        while l < r:
            m = (l + r + 1) // 2
            if m * m <= a[i]:
                l = m
            else:
                r = m - 1
        ans += l
    return ans


# "Binary Search|Combined monitors"
def solve_165(a, n):
    m = n // 2
    lo = 0
    hi = m
    while lo <= hi:
        i = (lo + hi) // 2
        j = m - i
        if i > 0 and j < m and (a[i - 1] > a[m + j]):
            hi = i - 1
        elif j > 0 and i < m and (a[m + j - 1] > a[i]):
            lo = i + 1
        else:
            if i == 0:
                return a[n - 1] + a[0]
            if j == 0:
                return a[m - 1] + a[m]
            return max(a[i - 1], a[m + j - 1]) + min(a[i], a[m + j])
    return 0


# "Dynamic Programming|Exact change orders"
def solve_166(a, n):
    coins = vec(11)
    ways = vec(11)
    ways[0] = 1
    for i in range(n):
        if a[i] <= 10:
            coins[a[i]] = 1
    for x in range(1, 11):
        for j in range(1, x + 1):
            ways[x] += coins[j] * ways[x - j]
    return ways[10]


# "Stacks|Calculator tape"
def solve_167(a, n):
    stack = vec(n)
    top = 0
    for i in range(n):
        if a[i] >= 0:
            stack[top] = a[i]
            top += 1
        else:
            top -= 1
            if a[i] == -1:
                stack[top - 1] += stack[top]
            if a[i] == -2:
                stack[top - 1] *= stack[top]
            if a[i] == -3:
                stack[top - 1] -= stack[top]
    return stack[0]


# "Stacks|Robots on a rail"
def solve_168(a, n):
    stack = vec(n)
    top = 0
    for i in range(n):
        x = a[i]
        while x < 0 and top > 0 and (stack[top - 1] > 0):
            mass = stack[top - 1]
            if mass <= -x:
                top -= 1
            if mass >= -x:
                x = 0
        if x != 0:
            stack[top] = x
            top += 1
    return top


# "Queues|Live stream"
def solve_169(a, n):
    freq = table(n)
    left = 0
    ans = 0
    for i in range(n):
        freq[a[i]] += 1
        while left <= i and freq[a[left]] > 1:
            left += 1
        if left <= i:
            ans += a[left]
    return ans


# "Sorting|Partition budget"
def solve_170(a, n):
    lo = vec(n + 1)
    hi = vec(n + 1)
    hi[0] = n - 1
    top = 1
    ans = 0
    while top > 0:
        top -= 1
        l = lo[top]
        r = hi[top]
        if l < r:
            ans += r - l
            p = l
            for j in range(l, r):
                if a[j] <= a[r]:
                    tmp = a[p]
                    a[p] = a[j]
                    a[j] = tmp
                    p += 1
            tmp = a[p]
            a[p] = a[r]
            a[r] = tmp
            lo[top] = l
            hi[top] = p - 1
            top += 1
            lo[top] = p + 1
            hi[top] = r
            top += 1
    return ans


# "Sliding Window|Small products"
def solve_171(a, n):
    left = 0
    product = 1
    ans = 0
    for i in range(n):
        product *= a[i]
        while product >= 20:
            product = product // a[left]
            left += 1
        ans += i - left + 1
    return ans


# "Sliding Window|Uniform signal"
def solve_172(a, n):
    freq = vec(11)
    left = 0
    peak = 0
    best = 0
    for i in range(n):
        freq[a[i]] += 1
        peak = max(peak, freq[a[i]])
        if i - left + 1 > peak + 1:
            freq[a[left]] -= 1
            left += 1
        best = max(best, i - left + 1)
    return best


# "Two Pointers|Colour swaps"
def solve_173(a, n):
    l = 0
    i = 0
    r = n - 1
    ans = 0
    while i <= r:
        if a[i] == 0:
            if i != l:
                ans += 1
            a[i] = a[l]
            a[l] = 0
            i += 1
            l += 1
        elif a[i] == 1:
            i += 1
        else:
            if i != r:
                ans += 1
            a[i] = a[r]
            a[r] = 2
            r -= 1
    return ans


# "Two Pointers|Pass phrase"
def solve_174(a, n):
    want = 0
    for i in range(n):
        if a[i] == want:
            want += 1
        if want == 3:
            return 1
    return 0


# "Trees|Live range maximum"
def solve_175(a, n):
    tree = vec(2 * n)
    ans = 0
    for i in range(n):
        tree[n + i] = a[i]
    for j in range(n - 1, 0, -1):
        tree[j] = max(tree[2 * j], tree[2 * j + 1])
    for i in range(n):
        j = i + n
        tree[j] = 0
        while j > 1:
            j = j // 2
            tree[j] = max(tree[2 * j], tree[2 * j + 1])
        l = n + max(0, i - a[i])
        r = n + min(n, i + a[i] + 1)
        best = 0
        while l < r:
            if l % 2 == 1:
                best = max(best, tree[l])
                l += 1
            if r % 2 == 1:
                r -= 1
                best = max(best, tree[r])
            l = l // 2
            r = r // 2
        ans += best
    return ans


# "Linked Lists|Shift the head"
def solve_176(a, n):
    prev = 0
    node = 0
    while a[node] != -1:
        prev = node
        node = a[node]
    return prev


# "Greedy|Circular route"
def solve_177(a, n):
    total = 0
    tank = 0
    start = 0
    for i in range(n):
        total += a[i]
        tank += a[i]
        if tank < 0:
            tank = 0
            start = i + 1
    if total < 0:
        return -1
    return start


# "Greedy|Deadline rewards"
def solve_178(a, n):
    count = n // 2
    order = vec(count)
    buf = vec(count)
    width = 1
    for k in range(count):
        order[k] = 0 + k * 2
    while width < count:
        start = 0
        while start < count:
            mid = min(count, start + width)
            stop = min(count, mid + width)
            p = start
            q = mid
            for k in range(start, stop):
                if q == stop or (p < mid and a[order[p] + 1] <= a[order[q] + 1]):
                    buf[k] = order[p]
                    p += 1
                else:
                    buf[k] = order[q]
                    q += 1
            start = stop
        for k in range(count):
            order[k] = buf[k]
        width *= 2
    used = vec(n // 2 + 1)
    ans = 0
    for i in range(n // 2 - 1, -1, -1):
        j = order[i]
        slot = min(n // 2, a[j])
        while slot > 0 and used[slot] != 0:
            slot -= 1
        if slot > 0:
            used[slot] = 1
            ans += a[j + 1]
    return ans


# "Bit Manipulation|Perfect play"
def solve_179(a, n):
    mask = 0
    for i in range(n):
        mask ^= a[i]
    if mask != 0:
        return 1
    return 0


# "Bit Manipulation|Balanced squads"
def solve_180(a, n):
    limit = 1 << n - 1
    total = 0
    dp = vec(limit)
    for i in range(n):
        total += a[i]
    best = total
    for i in range(n - 1):
        bit = 1 << i
        for j in range(bit):
            dp[bit + j] = dp[j] + a[i]
            gap = total - 2 * dp[bit + j]
            best = min(best, max(gap, -gap))
    return best


# "Graphs|Last cable"
def solve_181(a, n):
    v = a[0]
    head = vec(v)
    to = vec(n + 1)
    link = vec(n + 1)
    edges = 0
    weight = vec(n + 1)
    for i in range(1, n, 3):
        for side in range(2):
            u = a[i + side]
            edges += 1
            to[edges] = a[i + 1 - side]
            link[edges] = head[u]
            head[u] = edges
            weight[edges] = a[i + 2]
    cost = vec(v)
    used = vec(v)
    ans = 0
    for i in range(1, v):
        cost[i] = -1
    for k in range(v):
        u = -1
        for i in range(v):
            if used[i] == 0 and cost[i] >= 0 and (u < 0 or cost[i] < cost[u]):
                u = i
        if u < 0:
            return -1
        used[u] = 1
        ans = max(ans, cost[u])
        e = head[u]
        while e > 0:
            w = to[e]
            if cost[w] < 0 or weight[e] < cost[w]:
                cost[w] = weight[e]
            e = link[e]
    return ans


# "Graphs|Single points of failure"
def solve_182(a, n):
    v = a[0]
    head = vec(v)
    to = vec(n + 1)
    link = vec(n + 1)
    edges = 0
    for i in range(1, n, 2):
        for side in range(2):
            u = a[i + side]
            edges += 1
            to[edges] = a[i + 1 - side]
            link[edges] = head[u]
            head[u] = edges
    stack = vec(v)
    tin = vec(v)
    low = vec(v)
    parent = vec(v)
    clock = 0
    ans = 0
    for i in range(v):
        if tin[i] == 0:
            clock += 1
            stack[0] = i
            top = 1
            low[i] = clock
            tin[i] = clock
            while top > 0:
                u = stack[top - 1]
                e = head[u]
                if e == 0:
                    top -= 1
                    if top > 0:
                        p = stack[top - 1]
                        low[p] = min(low[p], low[u])
                        if low[u] > tin[p]:
                            ans += 1
                else:
                    head[u] = link[e]
                    w = to[e]
                    if parent[u] != (e + 1) // 2:
                        if tin[w] == 0:
                            parent[w] = (e + 1) // 2
                            clock += 1
                            tin[w] = clock
                            low[w] = clock
                            stack[top] = w
                            top += 1
                        else:
                            low[u] = min(low[u], tin[w])
    return ans


# "Number Theory|Tile size"
def solve_183(a, n):
    g = 0
    for i in range(n):
        x = a[i]
        while x != 0:
            r = g % x
            g = x
            x = r
        tick(i, g)
    return g


# "Number Theory|Signal alignment"
def solve_184(a, n):
    period = 1
    for i in range(n):
        g = period
        x = a[i]
        while x != 0:
            r = g % x
            g = x
            x = r
        period = period // g * a[i]
        tick(i, period)
    return period


# "Number Theory|Locker keys"
def solve_185(a, n):
    ans = 0
    for i in range(n):
        d = 1
        while d * d <= a[i]:
            if a[i] % d == 0:
                ans += 1
                if d * d != a[i]:
                    ans += 1
            d += 1
        tick(i, ans)
    return ans


# "Number Theory|Prime badges"
def solve_186(a, n):
    mx = 1
    for i in range(n):
        mx = max(mx, a[i])
    marked = vec(mx + 1)
    marked[1] = 1
    p = 2
    while p * p <= mx:
        if marked[p] == 0:
            z = p * p
            while z <= mx:
                marked[z] = 1
                z += p
        p += 1
    ans = 0
    for i in range(n):
        ans += 1 - marked[a[i]]
        tick(i, ans)
    return ans


# "Number Theory|Factor inventory"
def solve_187(a, n):
    mx = 1
    for i in range(n):
        mx = max(mx, a[i])
    spf = vec(mx + 1)
    for p in range(2, mx + 1):
        if spf[p] == 0:
            z = p
            while z <= mx:
                if spf[z] == 0:
                    spf[z] = p
                z += p
    ans = 0
    for i in range(n):
        x = a[i]
        while x > 1:
            x = x // spf[x]
            ans += 1
        tick(i, ans)
    return ans


# "Number Theory|Factorial zeros"
def solve_188(a, n):
    ans = 0
    for i in range(n):
        x = a[i]
        while x > 0:
            x = x // 5
            ans += x
        tick(i, ans)
    return ans


# "Number Theory|Coprime steps"
def solve_189(a, n):
    ans = 0
    for i in range(n):
        x = a[i]
        count = x
        p = 2
        while p * p <= x:
            if x % p == 0:
                count -= count // p
                while x % p == 0:
                    x = x // p
            p += 1
        if x > 1:
            count -= count // x
        ans += count
        tick(i, ans)
    return ans


# "Number Theory|Doubling colonies"
def solve_190(a, n):
    ans = 0
    for i in range(n):
        x = a[i]
        factor = 2
        value = 1
        while x > 0:
            if x % 2 == 1:
                value = value * factor % 1000003
            factor = factor * factor % 1000003
            x = x // 2
        ans = (ans + value) % 1000003
        tick(i, ans)
    return ans


# "Number Theory|Team selections"
def solve_191(a, n):
    mx = 1
    for i in range(n):
        mx = max(mx, a[i])
    row = vec(mx + 1)
    middle = vec(mx + 1)
    row[0] = 1
    for i in range(1, mx + 1):
        for j in range(i, 0, -1):
            row[j] += row[j - 1]
        middle[i] = row[i // 2]
    ans = 0
    for i in range(n):
        ans += middle[a[i]]
        tick(i, ans)
    return ans


# "Number Theory|Multiples grid"
def solve_192(a, n):
    ans = 0
    for i in range(n):
        l = 1
        while l <= a[i]:
            q = a[i] // l
            r = a[i] // q
            ans += q * (r - l + 1)
            l = r + 1
        tick(i, ans)
    return ans


# "Number Theory|Shared calendars"
def solve_193(a, n):
    ans = 0
    for mask in range(1, 1 << n):
        period = 1
        sign = -1
        for i in range(n):
            if mask & 1 << i != 0 and period <= 100:
                g = period
                x = a[i]
                while x != 0:
                    r = g % x
                    g = x
                    x = r
                period = period // g * a[i]
                sign = -sign
        ans += sign * (100 // period)
        tick(n - 1, ans)
    return ans


# "Number Theory|One removal"
def solve_194(a, n):
    prefix = vec(n + 1)
    for i in range(n):
        g = prefix[i]
        x = a[i]
        while x != 0:
            r = g % x
            g = x
            x = r
        prefix[i + 1] = g
    suffix = 0
    best = 0
    for i in range(n - 1, -1, -1):
        g = prefix[i]
        x = suffix
        while x != 0:
            r = g % x
            g = x
            x = r
        best = max(best, g)
        g = suffix
        x = a[i]
        while x != 0:
            r = g % x
            g = x
            x = r
        suffix = g
        tick(i, best)
    return best


# "Backtracking|Exact snack packs"
def solve_195(a, n):
    depth = 0
    state = vec(n + 1)
    total = 0
    ans = 0
    while depth >= 0:
        if state[depth] == 0 and (depth == n or total >= 5):
            if total == 5:
                ans += 1
                tick(max(0, depth - 1), ans)
            state[depth] = 2
        if state[depth] < 2:
            state[depth] += 1
            if state[depth] == 1:
                total += a[depth]
            depth += 1
            state[depth] = 0
        else:
            depth -= 1
            if depth >= 0 and state[depth] == 1:
                total -= a[depth]
    return ans


# "Backtracking|Pairs under budget"
def solve_196(a, n):
    freq = vec(6)
    ans = 0
    for i in range(n):
        for j in range(1, 6 - a[i]):
            ans += freq[j]
        freq[a[i]] += 1
        tick(i, ans)
    return ans


# "Backtracking|Distinct subsets"
def solve_197(a, n):
    freq = table(n)
    ans = 1
    for i in range(n):
        ans = ans // (freq[a[i]] + 1)
        freq[a[i]] += 1
        ans *= freq[a[i]] + 1
        tick(i, ans)
    return ans


# "Backtracking|Unique lineups"
def solve_198(a, n):
    freq = table(n)
    ans = 1
    for i in range(n):
        freq[a[i]] += 1
        ans = ans * (i + 1) // freq[a[i]]
        tick(i, ans)
    return ans


# "Backtracking|Reusable tokens"
def solve_199(a, n):
    seen = vec(8)
    ways = vec(8)
    ways[0] = 1
    for i in range(n):
        if a[i] <= 7:
            seen[a[i]] = 1
    for x in range(1, 8):
        if seen[x] > 0:
            for j in range(x, 8):
                ways[j] += ways[j - x]
            tick(0, ways[7])
    return ways[7]


# "Backtracking|Signed totals"
def solve_200(a, n):
    suffix = vec(n + 1)
    value = vec(n + 1)
    state = vec(n + 1)
    for i in range(n - 1, -1, -1):
        suffix[i] = suffix[i + 1] + a[i]
    depth = 0
    ans = 0
    while depth >= 0:
        x = value[depth]
        if depth == n or x + suffix[depth] < 2 or x - suffix[depth] > 2 or (state[depth] == 2):
            if depth == n and x == 2:
                ans += 1
                tick(n - 1, ans)
            depth -= 1
        else:
            value[depth + 1] = x + (1 - 2 * state[depth]) * a[depth]
            state[depth] += 1
            depth += 1
            state[depth] = 0
    return ans


# "Backtracking|Mirror cuts"
def solve_201(a, n):
    pal = vec(n * n)
    ways = vec(n + 1)
    ways[0] = 1
    for i in range(n):
        for j in range(i + 1):
            if a[i] == a[j] and (i - j < 2 or pal[(j + 1) * n + i - 1] == 1):
                pal[j * n + i] = 1
                ways[i + 1] += ways[j]
        tick(i, ways[i + 1])
    return ways[n]


# "Backtracking|Bracket choices"
def solve_202(a, n):
    ways = vec(n + 2)
    ways[0] = 1
    for i in range(n):
        prev = 0
        for b in range(n + 1):
            saved = ways[b]
            ways[b] = 0
            if a[i] != 2:
                ways[b] += prev
            if a[i] != 1:
                ways[b] += ways[b + 1]
            prev = saved
        tick(i, ways[0])
    return ways[0]


# "Backtracking|Reserved squares"
def solve_203(a, n):
    col = vec(n)
    down = vec(2 * n)
    up = vec(2 * n)
    choice = vec(n)
    row = 0
    ans = 0
    while row >= 0:
        if row == n:
            ans += 1
            tick(n - 1, ans)
            row -= 1
        else:
            c = choice[row] - 1
            if c >= 0:
                col[c] = 0
                down[row + c] = 0
                up[row + n - c] = 0
            c += 1
            while c < n and (col[c] + down[row + c] + up[row + n - c] > 0 or (a[row] != 0 and a[row] != c + 1)):
                c += 1
            if c == n:
                choice[row] = 0
                row -= 1
            else:
                choice[row] = c + 1
                col[c] = 1
                down[row + c] = 1
                up[row + n - c] = 1
                row += 1
    return ans


# "Backtracking|Pin assignments"
def solve_204(a, n):
    seen = vec(n + 1)
    free = 0
    ways = 1
    for i in range(n):
        if a[i] == 0:
            free += 1
            ways *= free
        else:
            if a[i] > n or seen[a[i]] != 0:
                return 0
            seen[a[i]] = 1
        tick(i, ways)
    return ways


# "Backtracking|Three exam slots"
def solve_205(a, n):
    v = a[0]
    edges = vec(v * v)
    color = vec(v)
    ans = 0
    i = 0
    for j in range(1, n, 2):
        x = a[j]
        y = a[j + 1]
        edges[x * v + y] = 1
        edges[y * v + x] = 1
    while i >= 0:
        if i == v:
            ans += 1
            tick(0, ans)
            i -= 1
        else:
            color[i] += 1
            if color[i] > 3:
                color[i] = 0
                i -= 1
            else:
                valid = 1
                for j in range(i):
                    if edges[i * v + j] != 0 and color[i] == color[j]:
                        valid = 0
                if valid == 1:
                    i += 1
    return ans


# "Backtracking|Every stop once"
def solve_206(a, n):
    v = a[0]
    edge = vec(v * v)
    limit = 1 << v
    dp = vec(limit * v)
    dp[v] = 1
    for j in range(1, n, 2):
        x = a[j]
        y = a[j + 1]
        edge[x * v + y] = 1
        edge[y * v + x] = 1
    for mask in range(1, limit):
        for i in range(v):
            if dp[mask * v + i] > 0:
                for j in range(v):
                    if edge[i * v + j] == 1 and mask & 1 << j == 0:
                        dp[(mask + (1 << j)) * v + j] += dp[mask * v + i]
    ans = 0
    for i in range(v):
        ans += dp[(limit - 1) * v + i]
        tick(0, ans)
    return ans


# "Heaps and Ranges|Priority audit"
def solve_207(a, n):
    ans = 0
    for i in range(1, n):
        if a[(i - 1) // 2] < a[i]:
            ans += 1
        tick(i, ans)
    return ans


# "Heaps and Ranges|Record days"
def solve_208(a, n):
    best = a[0]
    ans = 1
    for i in range(1, n):
        if a[i] > best:
            best = a[i]
            ans += 1
        tick(i, ans)
    return ans


# "Heaps and Ranges|All window totals"
def solve_209(a, n):
    ans = 0
    for i in range(n):
        ans += a[i] * (i + 1) * (n - i)
        tick(i, ans)
    return ans


# "Heaps and Ranges|Rising priorities"
def solve_210(a, n):
    heap = vec(n)
    ans = 0
    for i in range(n):
        j = i
        while j > 0 and heap[(j - 1) // 2] > a[i]:
            heap[j] = heap[(j - 1) // 2]
            j = (j - 1) // 2
            ans += 1
        heap[j] = a[i]
        tick(i, ans)
    return ans


# "Heaps and Ranges|Third place"
def solve_211(a, n):
    best = vec(3)
    ans = 0
    for i in range(n):
        x = a[i]
        for j in range(3):
            if x > best[j]:
                tmp = x
                x = best[j]
                best[j] = tmp
        ans += best[2]
        tick(i, ans)
    return ans


# "Heaps and Ranges|Min priority removals"
def solve_212(a, n):
    ans = 0
    size = n
    for phase in range(n):
        if phase < n // 2:
            root = n // 2 - 1 - phase
        else:
            ans += a[0]
            size -= 1
            a[0] = a[size]
            root = 0
            tick(0, ans)
        while 2 * root + 1 < size:
            child = 2 * root + 1
            if child + 1 < size and a[child + 1] < a[child]:
                child += 1
            if a[root] > a[child]:
                tmp = a[root]
                a[root] = a[child]
                a[child] = tmp
                root = child
            else:
                root = size
    return ans


# "Heaps and Ranges|Reward overlap"
def solve_213(a, n):
    diff = vec(n + 1)
    active = 0
    ans = 0
    for i in range(n):
        diff[i] += 1
        diff[min(n, i + a[i] + 1)] -= 1
        active += diff[i]
        ans += active
        tick(i, ans)
    return ans


# "Heaps and Ranges|Audit windows"
def solve_214(a, n):
    m = a[0]
    prefix = vec(m + 1)
    ans = 0
    for i in range(m):
        prefix[i + 1] = prefix[i] + a[i + 1]
    for i in range(m + 1, n, 2):
        ans += prefix[a[i + 1] + 1] - prefix[a[i]]
        tick(i, ans)
    return ans


# "Heaps and Ranges|Static range minimum"
def solve_215(a, n):
    m = a[0]
    logs = vec(m + 1)
    for i in range(2, m + 1):
        logs[i] = logs[i // 2] + 1
    st = vec(m * (logs[m] + 1))
    for i in range(m):
        st[i] = a[i + 1]
    for k in range(1, logs[m] + 1):
        half = 1 << k - 1
        for j in range(m - 2 * half + 1):
            st[k * m + j] = min(st[(k - 1) * m + j], st[(k - 1) * m + j + half])
    ans = 0
    for i in range(m + 1, n, 2):
        l = a[i]
        r = a[i + 1]
        k = logs[r - l + 1]
        ans += min(st[k * m + l], st[k * m + r + 1 - (1 << k)])
        tick(i, ans)
    return ans


# "Heaps and Ranges|Block peaks"
def solve_216(a, n):
    m = a[0]
    width = 1
    ans = 0
    while width * width < m:
        width += 1
    block = vec(width)
    for i in range(m):
        block[i // width] = max(block[i // width], a[i + 1])
    for i in range(m + 1, n, 2):
        l = a[i]
        r = a[i + 1]
        best = 0
        while l <= r:
            if l % width == 0 and l + width - 1 <= r:
                best = max(best, block[l // width])
                l += width
            else:
                best = max(best, a[l + 1])
                l += 1
        ans += best
        tick(i, ans)
    return ans


# "Heaps and Ranges|Unique customers"
def solve_217(a, n):
    m = a[0]
    head = vec(m + 1)
    link = vec(n)
    tree = vec(m + 1)
    last = table(m)
    ans = 0
    for i in range(m + 1, n, 2):
        r = a[i + 1] + 1
        link[i] = head[r]
        head[r] = i
    for r in range(1, m + 1):
        j = last[a[r]]
        while j > 0 and j <= m:
            tree[j] -= 1
            j += j & -j
        last[a[r]] = r
        j = r
        while j <= m:
            tree[j] += 1
            j += j & -j
        i = head[r]
        while i > 0:
            j = r
            while j > 0:
                ans += tree[j]
                j -= j & -j
            j = a[i]
            while j > 0:
                ans -= tree[j]
                j -= j & -j
            tick(i, ans)
            i = link[i]
    return ans


# "Heaps and Ranges|Parity signatures"
def solve_218(a, n):
    m = a[0]
    prefix = vec(m + 1)
    ans = 0
    for i in range(m):
        prefix[i + 1] = prefix[i] ^ a[i + 1]
    for i in range(m + 1, n, 2):
        ans += prefix[a[i + 1] + 1] ^ prefix[a[i]]
        tick(i, ans)
    return ans


# "Graphs|Network throughput"
def solve_219(a, n):
    v = a[0]
    cap = vec(v * v)
    q = vec(v)
    parent = vec(v)
    ans = 0
    active = 1
    for i in range(1, n, 3):
        cap[a[i] * v + a[i + 1]] += a[i + 2]
    while active == 1:
        for i in range(v):
            parent[i] = -1
        parent[0] = 0
        head = 0
        tail = 1
        while head < tail:
            u = q[head]
            head += 1
            for w in range(v):
                if parent[w] < 0 and cap[u * v + w] > 0:
                    parent[w] = u
                    q[tail] = w
                    tail += 1
        if parent[v - 1] < 0:
            return ans
        w = v - 1
        flow = cap[parent[w] * v + w]
        while w != 0:
            u = parent[w]
            flow = min(flow, cap[u * v + w])
            w = u
        w = v - 1
        while w != 0:
            u = parent[w]
            cap[u * v + w] -= flow
            cap[w * v + u] += flow
            w = u
        ans += flow
        tick(0, ans)
    return ans


# "Graphs|Round trip"
def solve_220(a, n):
    v = a[0]
    head = vec(v)
    to = vec(n + 1)
    link = vec(n + 1)
    edges = 0
    for i in range(1, n, 2):
        for side in range(2):
            u = a[i + side]
            edges += 1
            to[edges] = a[i + 1 - side]
            link[edges] = head[u]
            head[u] = edges
    if n == 1:
        return 1
    seen = vec(v)
    stack = vec(v)
    stack[0] = a[1]
    seen[a[1]] = 1
    top = 1
    count = 0
    while top > 0:
        top -= 1
        u = stack[top]
        e = head[u]
        deg = 0
        while e > 0:
            deg += 1
            w = to[e]
            if seen[w] == 0:
                seen[w] = 1
                stack[top] = w
                top += 1
            e = link[e]
        count += 1
        tick(0, count)
        if deg % 2 == 1:
            return 0
    for i in range(v):
        if head[i] > 0 and seen[i] == 0:
            return 0
    return 1


# "Graphs|Mentor allocation"
def solve_221(a, n):
    m = a[0]
    edge = vec(m * m)
    owner = vec(m)
    partner = vec(m)
    queue = vec(m)
    ans = 0
    for i in range(1, n, 2):
        edge[a[i] * m + a[i + 1]] = 1
    for root in range(m):
        prev = vec(m)
        head = 0
        tail = 1
        queue[0] = root
        last = -1
        while head < tail and last < 0:
            u = queue[head]
            head += 1
            for j in range(m):
                if edge[u * m + j] != 0 and prev[j] == 0 and (last < 0):
                    prev[j] = u + 1
                    if owner[j] == 0:
                        last = j
                    else:
                        queue[tail] = owner[j] - 1
                        tail += 1
        if last >= 0:
            ans += 1
            while last >= 0:
                u = prev[last] - 1
                owner[last] = u + 1
                old = partner[u]
                partner[u] = last + 1
                last = old - 1
        tick(0, ans)
    return ans


# "Dynamic Programming|Delivery tour"
def solve_222(a, n):
    m = a[0]
    limit = 1 << m
    dp = vec(m * limit)
    for i in range(m * limit):
        dp[i] = -1
    dp[m] = 0
    for mask in range(1, limit):
        for i in range(m):
            factor = dp[mask * m + i]
            if factor >= 0:
                for j in range(1, m):
                    if mask & 1 << j == 0:
                        pos = (mask + (1 << j)) * m + j
                        cost = factor + a[1 + i * m + j]
                        if dp[pos] < 0 or cost < dp[pos]:
                            dp[pos] = cost
    best = -1
    for i in range(m):
        x = dp[(limit - 1) * m + i]
        if x >= 0:
            x += a[1 + i * m]
            if best < 0 or x < best:
                best = x
            tick(1 + i * m, best)
    return best


# "Dynamic Programming|Durability lab"
def solve_223(a, n):
    eggs = a[0]
    floors = a[1]
    reach = vec(eggs + 1)
    moves = 0
    while reach[eggs] < floors:
        for i in range(eggs, 0, -1):
            reach[i] += reach[i - 1] + 1
        moves += 1
        tick(1, reach[eggs])
    return moves


# "Dynamic Programming|Mirror subsequence"
def solve_224(a, n):
    dp = vec(n)
    for i in range(n - 1, -1, -1):
        diag = 0
        dp[i] = 1
        for j in range(i + 1, n):
            old = dp[j]
            if a[i] == a[j]:
                dp[j] = diag + 2
            else:
                dp[j] = max(dp[j], dp[j - 1])
            diag = old
        tick(i, dp[n - 1])
    return dp[n - 1]

# "Arrays|Uphill commute"
def solve_225(a, n):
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

# "Arrays|Balancing point"
def solve_226(a, n):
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

# "Arrays|Carousel score"
def solve_227(a, n):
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

# "Hashing|One-time visitors"
def solve_228(a, n):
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

# "Hashing|Full crates"
def solve_229(a, n):
    f = vec(5)
    ansValue = 0
    for i in range(n):
        r = a[i] % 5
        ansValue += f[(5 - r) % 5]
        f[r] += 1
        tick(i, ansValue)
    return ansValue

# "Hashing|Radio towers"
def solve_230(a, n):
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

# "Binary Search|Above freezing"
def solve_231(a, n):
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

# "Binary Search|Research impact"
def solve_232(a, n):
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

# "Binary Search|Median delivery gap"
def solve_233(a, n):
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

# "Dynamic Programming|Stepping stones"
def solve_234(a, n):
    prevValue = 0
    curr = 0
    for i in range(1, n):
        v = min(prevValue, curr) + a[i]
        prevValue = curr
        curr = v
        tick(i, curr)
    return curr

# "Dynamic Programming|Wave detector"
def solve_235(a, n):
    up = 1
    down = 1
    for i in range(1, n):
        if a[i] > a[i - 1]:
            up = down + 1
        if a[i] < a[i - 1]:
            down = up + 1
        tick(i, max(up, down))
    return max(up, down)

# "Dynamic Programming|Token duel"
def solve_236(a, n):
    dp = vec(n)
    for k in range(n):
        i = n - 1 - k
        dp[i] = a[i]
        for j in range(i + 1, n):
            dp[j] = max(a[i] - dp[j], a[j] - dp[j - 1])
        tick(i, dp[n - 1])
    return dp[n - 1]

# "Graphs|Mutual follows"
def solve_237(a, n):
    ansValue = 0
    for i in range(n):
        if i < a[i] and a[a[i]] == i:
            ansValue += 1
        tick(i, ansValue)
    return ansValue

# "Graphs|Routes home"
def solve_238(a, n):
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

# "Graphs|Longest relay loop"
def solve_239(a, n):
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

# "Stacks|Recover the subtotal"
def solve_240(a, n):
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

# "Stacks|West-facing windows"
def solve_241(a, n):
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

# "Stacks|Surge exposure"
def solve_242(a, n):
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

# "Queues|Live support requests"
def solve_243(a, n):
    leftValue = 0
    ansValue = 0
    for i in range(n):
        while a[i] - a[leftValue] > 3:
            leftValue += 1
        ansValue = max(ansValue, i - leftValue + 1)
        tick(i, ansValue)
    return ansValue

# "Queues|Campus shuttle"
def solve_244(a, n):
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

# "Queues|Comfortable room"
def solve_245(a, n):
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

# "Sorting|Tape breaks"
def solve_246(a, n):
    ansValue = 1
    for i in range(1, n):
        if a[i] < a[i - 1]:
            ansValue += 1
        tick(i, ansValue)
    return ansValue

# "Sorting|Minimum travel"
def solve_247(a, n):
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

# "Sorting|Independent batches"
def solve_248(a, n):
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

# "Strings|Signal runs"
def solve_249(a, n):
    ansValue = 0
    for i in range(1, n):
        if a[i] == a[i - 1]:
            ansValue += 1
        tick(i, ansValue)
    return ansValue

# "Strings|Hidden signal"
def solve_250(a, n):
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

# "Strings|Unique messages"
def solve_251(a, n):
    lastValue = vec(10)
    totalValue = 1
    for i in range(n):
        oldValue = totalValue
        totalValue = totalValue * 2 - lastValue[a[i]]
        lastValue[a[i]] = oldValue
        tick(i, totalValue - 1)
    return totalValue - 1

# "Sliding Window|Better quarter"
def solve_252(a, n):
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

# "Sliding Window|Repair a connection"
def solve_253(a, n):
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

# "Sliding Window|Repeated badge scans"
def solve_254(a, n):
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

# "Two Pointers|First mismatch"
def solve_255(a, n):
    for i in range(n // 2):
        tick(i, i)
        if a[i] != a[n - i - 1]:
            return i
    return -1

# "Two Pointers|Two-seat rides"
def solve_256(a, n):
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

# "Two Pointers|Repair a sorted feed"
def solve_257(a, n):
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

# "Trees|Reporting chain"
def solve_258(a, n):
    depthValue = vec(n)
    bestValue = 0
    for i in range(1, n):
        depthValue[i] = depthValue[a[i]] + 1
        bestValue = max(bestValue, depthValue[i])
        tick(i, bestValue)
    return bestValue

# "Trees|Across departments"
def solve_259(a, n):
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

# "Trees|Network cable hops"
def solve_260(a, n):
    s = vec(n)
    ansValue = 0
    for j in range(1, n):
        i = n - j
        s[i] += 1
        s[a[i]] += s[i]
        ansValue += s[i] * (n - s[i])
        tick(i, ansValue)
    return ansValue

# "Linked Lists|Last stop"
def solve_261(a, n):
    x = 0
    while a[x] >= 0:
        tick(x, x)
        x = a[x]
    return x

# "Linked Lists|Remove odd stops"
def solve_262(a, n):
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

# "Linked Lists|Twin stop cost"
def solve_263(a, n):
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

# "Greedy|Ticket numbers"
def solve_264(a, n):
    lastValue = a[0]
    ansValue = 0
    for i in range(1, n):
        lastValue = max(lastValue + 1, a[i])
        ansValue += lastValue - a[i]
        tick(i, ansValue)
    return ansValue

# "Greedy|Flip the signs"
def solve_265(a, n):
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

# "Greedy|Keep the balance"
def solve_266(a, n):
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

# "Bit Manipulation|Odd packets"
def solve_267(a, n):
    ansValue = 0
    for i in range(n):
        ansValue += a[i] & 1
        tick(i, ansValue)
    return ansValue

# "Bit Manipulation|Shortest feature prefix"
def solve_268(a, n):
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

# "Bit Manipulation|Flag totals"
def solve_269(a, n):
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

# "Number Theory|Digital receipt"
def solve_270(a, n):
    r = 0
    for i in range(n):
        r = (r + a[i]) % 9
        tick(i, r)
    return r

# "Number Theory|Long verification number"
def solve_271(a, n):
    r = 0
    ansValue = 0
    for i in range(n):
        r = (r * 10 + a[i]) % 7
        if r == 0:
            ansValue += 1
        tick(i, ansValue)
    return ansValue

# "Number Theory|Unit segments"
def solve_272(a, n):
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

# "Backtracking|Secret handshake"
def solve_273(a, n):
    f = vec(10)
    ansValue = 0
    for i in range(n):
        ansValue += f[9 - a[i]]
        f[a[i]] += 1
        tick(i, ansValue)
    return ansValue

# "Backtracking|Quiet seats"
def solve_274(a, n):
    prevValue = 1
    curr = 1
    for i in range(n):
        v = curr + a[i] * prevValue
        prevValue = curr
        curr = v
        tick(i, curr - 1)
    return curr - 1

# "Backtracking|Jump routes"
def solve_275(a, n):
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

# "Heaps and Ranges|Leaf load"
def solve_276(a, n):
    ansValue = 0
    for i in range(n // 2, n):
        ansValue += a[i]
        tick(i, ansValue)
    return ansValue

# "Heaps and Ranges|Repair the heap"
def solve_277(a, n):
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

# "Heaps and Ranges|Distinct exposure"
def solve_278(a, n):
    lastValue = table(n)
    endValue = 0
    ansValue = 0
    for i in range(n):
        endValue += i + 1 - lastValue[a[i]]
        lastValue[a[i]] = i + 1
        ansValue += endValue
        tick(i, ansValue)
    return ansValue
