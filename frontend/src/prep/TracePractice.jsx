import { useState } from 'react'
import TraceGraph from './TraceGraph'
import { usePrep, post, message } from './shared'
import { ArrowRight, RotateCcw } from 'lucide-react'

function choices(steps, i, k) {
  const target = BigInt(steps[i].state)
  const values = new Set([String(target)])
  const others = [
    steps[i - 1]?.state,
    steps[i + 1]?.state,
    ...steps[i].values.slice(0, 3),
    target + 1n,
    target - 1n,
    target + 2n,
  ]
  for (const val of others) {
    if (val != null && /^-?\d+$/.test(String(val))) values.add(String(val))
    if (values.size >= k) break
  }
  const arr = [...values]
  for (let j = arr.length - 1; j > 0; j--) {
    let to = Math.floor(Math.random() * (j + 1))
    ;[arr[j], arr[to]] = [arr[to], arr[j]]
  }
  return arr
}
export default function TracePractice({ task, steps, method, exit, explain }) {
  const { data, notify, refresh } = usePrep()
  const [level] = useState(() =>
    ['Easy', 'Medium', 'Hard'].indexOf(
      data.adaptive.perTopic[task.topic]?.level || data.adaptive.level,
    ),
  )
  const [deck, deal] = useState(() =>
    steps.map((_, i) => choices(steps, i, level === 0 ? 3 : 4)),
  )
  const [answers, record] = useState([]),
    [i, select] = useState(0),
    [typed, type] = useState(''),
    [saved, set] = useState('')
  const f = steps[i],
    done = answers.length === steps.length,
    locked = answers.length > i
  const score = answers.filter((v, k) => v === String(steps[k].state)).length
  async function guess(value) {
    if (locked || !value.trim()) return
    record([...answers, value])
    if (i === steps.length - 1) {
      const points = Math.round(
        (100 * (score + Number(value === String(f.state)))) / steps.length,
      )
      set('Saving…')
      try {
        await post('audit', { topic: task.id, score: points, mode: 'trace' })
        set('Score saved')
        await refresh()
      } catch (e) {
        set('Score not saved')
        notify(message(e))
      }
    }
  }
  return (
    <div className="reviewBody tracePractice">
      <div className="between">
        <h3>Trace reconstruction</h3>
        <button className="link" onClick={exit}>
          Back to solution
        </button>
      </div>
      <p>{task.description}</p>
      <p>{method}</p>
      <div className="traceTrack" aria-label="Progress">
        {steps.map((s, j) => (
          <span
            key={j}
            className={
              j < answers.length
                ? answers[j] === String(s.state)
                  ? 'hit'
                  : 'miss'
                : i === j
                  ? 'live'
                  : ''
            }
          >
            {j < answers.length ? s.state : j === i ? '?' : '·'}
          </span>
        ))}
      </div>
      <div className="visual">
        <div className="between">
          <strong>
            Step {i + 1} / {steps.length}
          </strong>
          <small>
            {score} correct · {['Guided', 'Independent', 'Advanced'][level]}
          </small>
        </div>
        <div className="diagramCanvas">
          <TraceGraph frame={f} topic={task.topic} algorithm={task.algorithm} />
        </div>
        <h3>What value does the reference record at this step?</h3>
        {i > 0 && <p>Previous value · {steps[i - 1].state}</p>}
        {!locked &&
          (level === 2 ? (
            <form
              onSubmit={(e) => {
                e.preventDefault()
                if (/^-?\d+$/.test(typed.trim()))
                  guess(String(BigInt(typed.trim())))
              }}
              className="revButtons"
            >
              <input
                aria-label="Your predicted value"
                maxLength={28}
                value={typed}
                onChange={(e) => type(e.target.value)}
                placeholder="Enter an integer"
                required
                pattern="-?[0-9]+"
              />
              <button className="primary">Check prediction</button>
            </form>
          ) : (
            <div className="revButtons">
              {deck[i].map((x) => (
                <button className="outline" key={x} onClick={() => guess(x)}>
                  {x}
                </button>
              ))}
            </div>
          ))}
        {locked && (
          <div role="status" className="callout">
            <b>
              {answers[i] === String(f.state)
                ? 'Correct · ' + f.state
                : 'You chose ' +
                  answers[i] +
                  '. The recorded value is ' +
                  f.state +
                  '.'}
            </b>
            <p>{explain(i)}</p>
          </div>
        )}
        {locked && !done && (
          <button
            className="primary"
            onClick={() => {
              select(i + 1)
              type('')
            }}
          >
            Next prediction <ArrowRight size={14} />
          </button>
        )}
        {done && (
          <>
            <h3>
              {score} / {steps.length} correct · {saved}
            </h3>
            <button
              className="outline"
              disabled={saved === 'Saving…'}
              onClick={() => {
                select(0)
                record([])
                type('')
                deal(
                  steps.map((_, j) => choices(steps, j, level === 0 ? 3 : 4)),
                )
              }}
            >
              <RotateCcw size={14} />
              Try again
            </button>
          </>
        )}
      </div>
    </div>
  )
}
