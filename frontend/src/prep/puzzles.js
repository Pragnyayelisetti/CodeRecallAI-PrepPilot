// The same functions generate levels for the UI and the puzzle invariant tests.
const rand = (n) => Math.floor(Math.random() * n)
export function neighbours(i, w) {
  return [
    i - w,
    i + w,
    ...(i % w ? [i - 1] : []),
    ...(i % w < w - 1 ? [i + 1] : []),
  ].filter((v) => v >= 0 && v < w * w)
}
export function shortest(w, rocks) {
  const n = w * w,
    dist = Array(n).fill(-1),
    queue = [0]
  dist[0] = 0
  for (let i = 0; i < queue.length; i++) {
    const v = queue[i]
    for (const k of neighbours(v, w)) {
      if (dist[k] < 0 && !rocks.includes(k)) {
        dist[k] = dist[v] + 1
        queue.push(k)
      }
    }
  }
  return dist[n - 1]
}
export function puzzle(k, round = 1, stage = 0) {
  if (k === 'route') {
    const w = round < 3 ? 5 : round < 5 ? 6 : 7
    for (let trial = 0; trial < 80; trial++) {
      const rocks = Array.from({ length: w * w - 2 }, (_, i) => i + 1).filter(
        () => rand(100) < 23 + round * 2,
      )
      const best = shortest(w, rocks)
      if (best > 0 && rocks.length >= round + 3)
        return { w, rocks, best, path: [0] }
    }
    return {
      w,
      rocks: [w + 1, 2 * w + 2, 2 * w + 1],
      best: w * 2 - 2,
      path: [0],
    }
  }
  if (k === 'window') {
    const size = round < 3 ? 3 : 4,
      list = Array.from(
        { length: 6 + round },
        () => rand(16) - (round > 2 ? 6 : 1),
      )
    const sums = list
      .slice(size - 1)
      .map((_, i) => list.slice(i, i + size).reduce((a, b) => a + b, 0))
    return { list, size, sums, answer: Math.max(...sums) }
  }
  if (k === 'heap') {
    // Start with a legal min-heap. Raise the root, then ask the player to repair it.
    const n = round < 3 ? 7 : 15,
      list = [rand(6) + 1]
    for (let i = 1; i < n; i++) list.push(list[(i - 1) >> 1] + rand(12) + 1)
    list[0] = Math.max(...list) + rand(10) + 1
    return { list, pos: 0, mistakes: 0 }
  }
  if (k === 'search') {
    const n = [15, 31, 63][stage],
      list = [rand(20) + 1]
    for (let i = 1; i < n; i++) list.push(list[i - 1] + rand(6) + 1)
    return { list, lo: 0, hi: n - 1, key: rand(n), moves: 0, seen: [] }
  }
  const stack = [],
    ops = []
  for (let i = 0; i < 5 + round; i++) {
    if (stack.length > 1 && rand(100) < 48) {
      stack.pop()
      ops.push('pop')
    } else {
      const x = rand(9) + 1
      stack.push(x)
      ops.push('push ' + x)
    }
  }
  return { ops, answer: stack.at(-1) }
}
