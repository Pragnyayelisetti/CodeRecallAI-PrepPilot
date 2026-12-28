// Each fault is a deterministic output change on a concrete subset of the task's tests.
export function buildAudit(raw, tier, failure, random = Math.random) {
  const list = raw.map((c) => ({
    stdin: c.stdin,
    expected: String(c.expected).trim(),
  }))
  const input = failure?.stdin ?? failure?.failed_input
  const first = list.findIndex((c) => c.stdin.trim() === input?.trim())
  if (first > 0) list.unshift(...list.splice(first, 1))
  const cases = list.slice(0, [5, 7, 9][tier] || 6)
  if (cases.length < 2) return null
  const values = cases.map((c) => c.stdin.trim().split(/\s+/))
  const lengths = values.map((a) => a.length)
  const least = Math.min(...lengths),
    most = Math.max(...lengths)
  const faults = []
  function add(title, detail, rule) {
    const breaks = cases.flatMap((c, i) => (rule(c, i) ? [i] : []))
    if (
      breaks.length &&
      breaks.length < cases.length &&
      !faults.some((f) => f.breaks.join() === breaks.join())
    )
      faults.push({ title, detail, breaks })
  }
  const got = String(failure?.got ?? failure?.actual ?? '').trim()
  if (first >= 0 && got !== cases[0].expected)
    add(
      'Regression',
      'Your earlier attempt returned ' +
        (got.slice(0, 32) || 'no output') +
        ' instead of ' +
        cases[0].expected.slice(0, 40) +
        '. Reproduce that exact input.',
      (_, i) => i === 0,
    )
  add(
    'Smallest input',
    'Crashes on a minimum-length input (' +
      least +
      ' whitespace-separated tokens).',
    (_, i) => lengths[i] === least,
  )
  add(
    'Repeated values',
    'Changes the output when an input line contains the same token twice.',
    (c) =>
      c.stdin.split('\n').some((line) => {
        const a = line.trim().split(/\s+/)
        return new Set(a).size < a.length
      }),
  )
  add(
    'Output sign',
    'Returns the absolute value of each numeric answer.',
    (c) => Number(c.expected) < 0,
  )
  add(
    'Stale result',
    'Always returns ' +
      cases[0].expected.slice(0, 80) +
      ' regardless of the input.',
    (c) => c.expected !== cases[0].expected,
  )
  add(
    'Buffer limit',
    'Drops a token and fails whenever there are ' + most + ' tokens.',
    (_, i) => lengths[i] === most,
  )
  add(
    'Zero guard',
    'Exits without printing if an input contains a zero token.',
    (_, i) => values[i].includes('0'),
  )
  add(
    'Parity branch',
    'Produces a malformed answer for an odd number of tokens.',
    (_, i) => lengths[i] % 2 === 1,
  )
  const field = cases.map((c) => c.stdin.trim().length)
  add(
    'Short buffer',
    'Produces no output if the trimmed input has more than ' +
      Math.min(...field) +
      ' characters.',
    (_, i) => field[i] > Math.min(...field),
  )
  for (const i of Array.from(cases.keys()))
    add(
      'Boundary record ' + (i + 1),
      'Drops the result for the exact input “' +
        cases[i].stdin.trim().slice(0, 64) +
        '”.',
      (_, j) => i === j,
    )
  faults.length = Math.min(faults.length, [3, 4, 6][tier] || 4)
  for (let i = cases.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1))
    ;[cases[i], cases[j]] = [cases[j], cases[i]]
    for (const f of faults)
      f.breaks = f.breaks.map((k) => (k === i ? j : k === j ? i : k))
  }
  let plan = cases.map((_, i) => i)
  for (let mask = 1; mask < 1 << cases.length; mask++) {
    let ids = cases.map((_, i) => i).filter((i) => mask & (1 << i))
    if (
      ids.length < plan.length &&
      faults.every((f) => ids.some((i) => f.breaks.includes(i)))
    )
      plan = ids
  }
  return { cases, faults, min: plan.length, plan }
}
