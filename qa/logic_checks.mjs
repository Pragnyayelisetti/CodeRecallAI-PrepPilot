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

// Independent 0/1 knapsack recurrence checks the subset solver.
import {workload,patches,incidents} from '../frontend/src/prep/scenarios.mjs'
assert(patches.length>=3 && incidents.length>=3)
for(const [, ,lines,num,fixes] of patches){
  assert(num>=1 && num<=lines.length)
  assert.equal(new Set(fixes).size,3)
}
for(const incident of incidents){
  for(const decision of incident.slice(5)){
    assert.equal(decision.length,5)
    assert.equal(new Set(decision.slice(1,4)).size,3)
  }
}
for(let i=0;i<100;i++){
 const {items,limit,score,best}=workload(i%3)
 const optimum=Array(limit+1).fill(0)
 for(const {cost,hits,ms} of items){
   for(let j=limit;j>=cost;j--)optimum[j]=Math.max(optimum[j],optimum[j-cost]+hits*ms)
 }
 assert.equal(best.saved,optimum[limit])
 assert(best.cost<=limit)
 assert.deepEqual(score(best.ids),{cost:best.cost,saved:best.saved})
}
console.log('Simulation decks and 100 random cache plans passed.')

import { buildAudit } from '../frontend/src/prep/audit.mjs'
import { readFileSync } from 'node:fs'
const extras = JSON.parse(readFileSync(new URL('../backend/app/prep/edge_cases.json',import.meta.url)))
let challenges=0
for(const group of Object.values(extras)){
 const cases=group.map(([a,y])=>({stdin:a.length+'\n'+a.join(' '),expected:String(y)}))
 for(const tier of [0,1,2]){
    const deck=buildAudit(cases,tier,{stdin:cases[0].stdin,got:'bad'})
    assert(deck.faults.some(f=>f.title==='Regression'))
    const covers=indices=>deck.faults.every(f=>f.breaks.some(i=>indices.includes(i)))
    assert(covers(deck.plan))
    for(let mask=0;mask<(1<<deck.cases.length);mask++){
        const selected=deck.cases.map((_,i)=>i).filter(i=>mask&(1<<i))
        if(selected.length<deck.min)assert(!covers(selected))
    }
    challenges++
 }
}
console.log(challenges,'test design challenges checked across three levels.')

