// Each incident contains an observation log and two decisions. The first option
// is the best supported one. The player shuffles the visible order.
export const incidents = [
  [
    'Duplicate bookings',
    'Booking API',
    'Customers report two reservations after retrying a timeout.',
    [
      ['Successful writes', '2 per request'],
      ['Response time', '8.4 s'],
      ['Server errors', '0.3%'],
    ],
    [
      '09:12:00  POST /book · key R11 · seat 18',
      '09:12:02  booking B54 committed',
      '09:12:04  client deadline exceeded',
      '09:12:07  POST /book · key R11 · seat 18',
      '09:12:09  booking B55 committed',
    ],
    [
      'Which change protects retries?',
      'Atomically bind the request key to one stored result.',
      'Raise the client timeout from four to ten seconds.',
      'Add another application server.',
      'Two different records were committed for key R11. A timeout can happen after a write, so a repeated operation must recover its original result.',
    ],
    [
      'What should support communicate?',
      'We found two bookings for this request. We are checking both before making changes.',
      'The second booking has been cancelled.',
      'Everything is resolved because the server error rate is low.',
      'State only what the log confirms. A repair to future retries does not reconcile existing duplicates.',
    ],
  ],
  [
    'Search after a release',
    'Search API',
    'The team released a new filter. Users report long waits only on the new version.',
    [
      ['p95 before', '180 ms'],
      ['p95 version B', '3.6 s'],
      ['Traffic change', '+1%'],
    ],
    [
      '13:02  version B receives 10% of traffic',
      '13:04  version A · 185 ms · normal',
      '13:05  B query plan · full scan · 2.1M rows',
      '13:07  B CPU · 94% · version A CPU · 34%',
    ],
    [
      'Which action restores service with the smallest change?',
      'Disable the new filter for version B and verify latency.',
      'Scale the web servers while leaving the query unchanged.',
      'Disable search for every user until tomorrow.',
      'The old path is healthy and traffic is stable. A targeted rollback protects users while you inspect the query plan.',
    ],
    [
      'Which check supports a safe rollout?',
      'Compare query plans and p95 under representative filter combinations.',
      'Verify one request on an empty database.',
      'Confirm the homepage loads on the new release.',
      'Use data volume and filter selectivity comparable to the slow workload. Verify tail latency as well as correctness.',
    ],
  ],
  [
    'A growing queue',
    'Notification worker',
    'Students receive practice reminders long after their scheduled start.',
    [
      ['Incoming', '120/min'],
      ['Completed', '85/min'],
      ['Queue depth', '1,740'],
    ],
    [
      '10:00  incoming 120/min · 4 workers',
      '10:04  worker 3 offline · worker 4 offline',
      '10:08  completion steady at 85/min',
      '10:20  retries below 0.5% · provider healthy',
    ],
    [
      'Which intervention addresses the backlog?',
      'Restore the missing workers and verify throughput exceeds arrivals.',
      'Add more producers to the queue.',
      'Immediately retry every waiting job.',
      'The backlog grows by 35 jobs each minute. Restoring spare capacity lets the workers catch up.',
    ],
    [
      'At 180 completions per minute, how long to clear 1,740 queued jobs if arrivals continue at 120?',
      '29 minutes',
      'About 10 minutes',
      '14.5 minutes',
      'Subtract incoming work first. Net drain is 60 per minute and 1,740 divided by 60 is 29.',
    ],
  ],
  [
    'Stale progress',
    'Learner dashboard',
    'A student passed a module. Their activity feed updated but the dashboard still shows yesterday’s progress.',
    [
      ['Write status', 'Committed'],
      ['Read source', 'Cache hit'],
      ['Remaining TTL', '46 min'],
    ],
    [
      '14:00  progress row · 17 complete',
      '14:01  pass saved · 18 complete',
      '14:02  timeline read from DB · 18',
      '14:03  dashboard cache · 17',
      '14:04  invalidation events · 0',
    ],
    [
      'What is the most targeted repair?',
      'Refresh this learner’s cached summary after the successful commit.',
      'Save the pass a second time.',
      'Increase the dashboard cache lifetime.',
      'The database already contains the correct total. Refresh the derived value rather than repeating the write.',
    ],
    [
      'Which test catches a recurrence?',
      'Warm the cache, save a pass, then read both views as the same learner.',
      'Load the dashboard twice with an empty cache.',
      'Verify the pass request returns a success code.',
      'A warm cache and a new write reproduce the exact order that produced stale data.',
    ],
  ],
  [
    'Lost updates',
    'Editor autosave',
    'Two browser tabs are saving one draft. A student says their newer changes disappeared.',
    [
      ['Current version', '14'],
      ['Editors', '2 tabs'],
      ['Write errors', '0'],
    ],
    [
      '16:01  tab A reads version 12',
      '16:02  tab B reads version 12',
      '16:04  A saves version 13',
      '16:05  B saves base 12 as version 14',
      '16:06  latest content matches tab B only',
    ],
    [
      'What should happen when tab B saves?',
      'Reject the stale base version and preserve both drafts for review.',
      'Always take the last write as the complete document.',
      'Automatically retry the stale write until it succeeds.',
      'The client needs a version check on write. A later arrival can contain older content.',
    ],
    [
      'What would be a helpful message to the writer?',
      'Another tab saved a newer version. Compare your draft with it before replacing anything.',
      'Your connection failed. Refresh immediately.',
      'The server saved every edit successfully.',
      'The writer needs a way to retain unsaved work and compare changes. The evidence points to concurrent edits.',
    ],
  ],
]
export const patches = [
  [
    'Adjacent maximum',
    'Return the largest sum of two consecutive entries. The input has at least two numbers.',
    [
      'function peak(a) {',
      '  let best = 0',
      '  for (let i=1; i<a.length; i++)',
      '    best = Math.max(best, a[i-1]+a[i])',
      '  return best',
      '}',
    ],
    2,
    ['let best = a[0] + a[1]', 'let best = a[0]', 'let best = Math.abs(a[0])'],
    ['[-7, -2, -4]', '0', '-6'],
    'Zero is not a valid candidate when every pair is negative. Start with a legal pair.',
  ],
  [
    'Window boundary',
    'Return the number of full, contiguous windows of length k. Assume 1 ≤ k ≤ n.',
    [
      'function windows(n,k) {',
      '  let count = 0',
      '  for (let i=0; i<n-k; i++) {',
      '    count++',
      '  }',
      '  return count',
      '}',
    ],
    3,
    [
      'for (let i=0; i<=n-k; i++) {',
      'for (let i=1; i<n-k; i++) {',
      'for (let i=0; i<=n; i++) {',
    ],
    ['n=4, k=4', '0', '1'],
    'Index n−k is the final valid starting position. When n equals k, there is one complete window.',
  ],
  [
    'Repeat detector',
    'Return the first value seen twice, or −1 if all values are unique.',
    [
      'function repeated(a) {',
      '  const seen = new Set()',
      '  for (const x of a) {',
      '    seen.add(x)',
      '    if (seen.has(x)) return x',
      '  }',
      '  return -1',
      '}',
    ],
    4,
    [
      'Move seen.add(x) after the membership check',
      'Add the current position instead of x',
      'Clear the set before each insertion',
    ],
    ['[5, 2, 2]', '5', '2'],
    'Inserting before checking makes the current item appear to be its own earlier occurrence.',
  ],
  [
    'First match',
    'Return the first zero-based index whose value is at least x, or the array length. Input is sorted.',
    [
      'function lower(a,x) {',
      '  let l=0, r=a.length',
      '  while (l<r) {',
      '    let m = Math.floor((l+r)/2)',
      '    if (a[m] <= x) l=m+1',
      '    else r=m',
      '  }',
      '  return l',
      '}',
    ],
    5,
    ['if (a[m] < x) l=m+1', 'if (a[m] === x) return m', 'if (a[m] < x) l=m'],
    ['[2, 4, 4, 8], x=4', '3', '1'],
    'Equality must keep the midpoint as a possible answer. Returning on any match can miss an earlier duplicate.',
  ],
  [
    'Ledger total',
    'Sum entries in the inclusive interval [l,r].',
    [
      'function sum(a,l,r) {',
      '  let p = [0]',
      '  for (const x of a) {',
      '    p.push(p[p.length-1]+x)',
      '  }',
      '  return p[r]-p[l]',
      '}',
    ],
    6,
    ['return p[r+1]-p[l]', 'return p[r]-p[l+1]', 'return p[r+1]-p[l+1]'],
    ['[4, 8, 3], l=1, r=2', '8', '11'],
    'The prefix numbered r ends before index r. Include the last value by moving the upper boundary forward once.',
  ],
  [
    'Counting visits',
    'Find the number of distinct student IDs in an event stream.',
    [
      'function count(ids) {',
      '  let seen = new Set()',
      '  for (const id of ids) {',
      '    seen.add(id)',
      '  }',
      '  return ids.length',
      '}',
    ],
    6,
    ['return seen.size', 'return seen.length', 'return ids.length - seen.size'],
    ['[3, 1, 3, 3, 2]', '5', '3'],
    'The original sequence includes repetitions. A Set holds unique entries and exposes size.',
  ],
]
export function mix(values) {
  const a = [...values]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}
const services = [
  'Search results',
  'Course outlines',
  'Student profiles',
  'Team feed',
  'Progress charts',
  'Public problems',
]
export function workload(tier = 0) {
  const items = [
    ...services,
    ...['Media metadata', 'Lesson previews'].slice(0, tier),
  ].map((name) => ({
    name,
    cost: 2 + Math.floor(Math.random() * 7),
    hits: 10 + Math.floor(Math.random() * 70),
    ms: 5 + Math.floor(Math.random() * 20),
  }))
  const limit = Math.floor(items.reduce((n, x) => n + x.cost, 0) * 0.43)
  function score(ids) {
    return ids.reduce(
      (s, i) => ({
        cost: s.cost + items[i].cost,
        saved: s.saved + items[i].hits * items[i].ms,
      }),
      { cost: 0, saved: 0 },
    )
  }
  let best = { cost: 0, saved: 0, ids: [] }
  for (let mask = 1; mask < 1 << items.length; mask++) {
    const ids = items.map((_, i) => i).filter((i) => mask & (1 << i))
    const result = score(ids)
    if (result.cost <= limit && result.saved > best.saved)
      best = { ...result, ids }
  }
  return { items, limit, best, score }
}
