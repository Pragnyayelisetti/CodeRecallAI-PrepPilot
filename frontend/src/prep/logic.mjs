// Sudoku uses minimum remaining values search to reject ambiguous puzzles.
const rand = (n) => Math.floor(Math.random() * n)
export function shuffle(a) {
  const b = a.slice()
  for (let i = b.length - 1; i > 0; i--) {
    const j = rand(i + 1)
    ;[b[i], b[j]] = [b[j], b[i]]
  }
  return b
}
export const range = (n) => Array.from({ length: n }, (_, i) => i)
export function related(i, j) {
  const a = Math.floor(i / 9),
    b = Math.floor(j / 9)
  return (
    a === b ||
    i % 9 === j % 9 ||
    (Math.floor(a / 3) === Math.floor(b / 3) &&
      Math.floor((i % 9) / 3) === Math.floor((j % 9) / 3))
  )
}
const cells = range(81)
const peers = cells.map((i) => cells.filter((j) => j !== i && related(i, j)))
export function conflict(grid, i) {
  return !!grid[i] && peers[i].some((j) => grid[j] === grid[i])
}
export function solutions(grid) {
  const a = grid.slice()
  if (a.some((_, i) => conflict(a, i))) return 0
  function count() {
    let choices,
      best = -1
    for (let i of cells)
      if (!a[i]) {
        let mask = 1022
        for (let j of peers[i]) mask &= ~(1 << a[j])
        if (!mask) return 0
        const vals = []
        for (let k = 1; k <= 9; k++) if ((mask >> k) & 1) vals.push(k)
        if (best < 0 || vals.length < choices.length) {
          best = i
          choices = vals
        }
        if (choices.length === 1) break
      }
    if (best < 0) return 1
    let n = 0
    for (const v of choices) {
      a[best] = v
      n += count()
      a[best] = 0
      if (n > 1) return 2
    }
    return n
  }
  return count()
}
export function sudoku(difficulty = 'Easy') {
  const axis = () =>
    shuffle([0, 1, 2]).flatMap((x) => shuffle([0, 1, 2]).map((v) => 3 * x + v))
  const rows = axis(),
    cols = axis(),
    digits = shuffle(range(9).map((i) => i + 1))
  const solution = rows.flatMap((r) =>
    cols.map((c) => digits[(3 * r + Math.floor(r / 3) + c) % 9]),
  )
  const fixed = solution.slice()
  let left = { Easy: 36, Medium: 45, Hard: 51 }[difficulty]
  for (let i of shuffle(cells)) {
    fixed[i] = 0
    if (solutions(fixed) !== 1) fixed[i] = solution[i]
    else if (!--left) break
  }
  return {
    solution,
    fixed,
    grid: fixed.slice(),
    hints: 0,
    mistakes: 0,
    difficulty,
  }
}
export function nimMove(heaps, perfect = true) {
  const x = heaps.reduce((a, b) => a ^ b, 0)
  if (perfect && x)
    for (let i = 0; i < heaps.length; i++) {
      const target = heaps[i] ^ x
      if (target < heaps[i]) return [i, heaps[i] - target]
    }
  const possible = range(heaps.length).filter((i) => heaps[i] > 0)
  if (!possible.length) return null
  const i = possible[rand(possible.length)]
  return [i, 1 + rand(heaps[i])]
}
export function nimStart() {
  const heaps = [2 + rand(3), 4 + rand(3), 6 + rand(4)]
  if (!(heaps[0] ^ heaps[1] ^ heaps[2])) heaps[2]--
  return heaps
}
