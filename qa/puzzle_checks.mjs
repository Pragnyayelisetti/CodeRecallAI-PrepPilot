import assert from 'node:assert/strict'
import { puzzle, neighbours } from '../frontend/src/prep/puzzles.js'
for (let i = 0; i < 200; i++)
  for (let round = 1; round <= 5; round++) {
    const { w, rocks, best } = puzzle('route', round)
    const d = Array(w * w).fill(Infinity)
    d[0] = 0
    for (let j = 0; j < d.length; j++)
      for (let v = 0; v < d.length; v++)
        if (!rocks.includes(v)) {
          for (let u of neighbours(v, w)) d[v] = Math.min(d[v], d[u] + 1)
        }
    assert(Number.isFinite(best) && d.at(-1) === best)
    const { list } = puzzle('heap', round)
    for (let j = 0; j * 2 + 1 < list.length;) {
      const next = list[j * 2 + 1] < list[j * 2 + 2] ? j * 2 + 1 : j * 2 + 2
      ;[list[j], list[next]] = [list[next], list[j]]
      j = next
    }
    list.forEach((val, j) => {
      if (j) assert(val >= list[(j - 1) >> 1])
    })
    const p = puzzle('window', round)
    assert.equal(p.sums.length, p.list.length - p.size + 1)
    let value = p.list.slice(0, p.size).reduce((a, b) => a + b)
    for (let i = p.size; i < p.list.length; i++) {
      value += p.list[i] - p.list[i - p.size]
      assert.equal(value, p.sums[i - p.size + 1])
    }
    assert.equal(Math.max(...p.sums), p.answer)
  }
console.log('3,000 game levels verified')
