import assert from 'node:assert/strict'
import {
  conflict,
  solutions,
  sudoku,
  nimMove,
  nimStart,
} from '../frontend/src/prep/logic.mjs'
for (const difficulty of ['Easy', 'Medium', 'Hard']) {
  for (let k = 0; k < 25; k++) {
    const { grid, solution } = sudoku(difficulty)
    assert.equal(solutions(grid), 1)
    assert(
      solution.every(
        (v, i) =>
          v >= 1 &&
          v <= 9 &&
          !conflict(solution, i) &&
          (!grid[i] || grid[i] === v),
      ),
    )
  }
}
for (let a = 0; a < 10; a++)
  for (let b = 0; b < 10; b++)
    for (let c = 0; c < 10; c++) {
      const piles = [a, b, c],
        x = a ^ b ^ c,
        move = nimMove(piles)
      if (a + b + c === 0) {
        assert.equal(move, null)
        continue
      }
      const [i, n] = move
      assert(n > 0 && piles[i] >= n)
      piles[i] -= n
      if (x) assert.equal(piles[0] ^ piles[1] ^ piles[2], 0)
    }
for (let i = 0; i < 100; i++) {
  const [a, b, c] = nimStart()
  assert(a ^ b ^ c)
}
console.log('75 unique Sudoku boards and 1,000 Nim positions verified.')
