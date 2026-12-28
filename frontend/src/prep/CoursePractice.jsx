import { useState } from 'react'
import { usePrep, post, message } from './shared'
import { RefreshCw, ArrowRight, X } from 'lucide-react'

export default function CoursePractice({ topic, list, move }) {
  const { data, go, notify } = usePrep()
  const [level, select] = useState(
    data.adaptive.perTopic[topic]?.level || data.adaptive.level,
  )
  const [deck, deal] = useState([]),
    [index, show] = useState(0),
    [value, write] = useState(''),
    [report, mark] = useState(null),
    [score, add] = useState(0),
    [busy, wait] = useState(false)
  const item = deck[index]
  function seek(i) {
    show(i)
    write('')
    mark(null)
  }
  async function start() {
    wait(true)
    try {
      const result = await post('revision', {
        topic,
        level,
        avoid: deck.map((x) => x.key),
      })
      deal(result)
      add(0)
      seek(0)
    } catch (e) {
      notify(message(e))
    } finally {
      wait(false)
    }
  }
  async function check(e) {
    e.preventDefault()
    if (!item || busy || report || !value.trim()) return
    wait(true)
    try {
      const r = await post('revision-check', {
        key: item.key,
        index: item.index,
        value,
      })
      mark(r)
      if (r.passed) add((n) => n + 1)
    } catch (e) {
      notify(message(e))
    } finally {
      wait(false)
    }
  }
  return (
    <section className="panel revision">
      <div className="between">
        <div>
          <h3>Personal practice</h3>
          <small>
            {deck.length
              ? score + ' correct · ' + deck.length + ' questions'
              : 'Review unfinished lessons first. This practice leaves your course progress unchanged.'}
          </small>
        </div>
        <div className="revButtons">
          {!deck.length && (
            <select
              aria-label="Practice level"
              value={level}
              onChange={(e) => select(e.target.value)}
            >
              {['Easy', 'Medium', 'Hard'].map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          )}
          <button className="outline" disabled={busy} onClick={start}>
            <RefreshCw size={15} />
            {deck.length ? 'New set' : 'Start practice set'}
          </button>
          {!!deck.length && (
            <button
              className="link"
              aria-label="Close practice"
              disabled={busy}
              onClick={() => deal([])}
            >
              <X size={17} />
            </button>
          )}
        </div>
      </div>
      {item ? (
        <form onSubmit={check}>
          <span className="eyebrow">
            {level} · {index + 1} / {deck.length} · {item.title}
          </span>
          <h3>{item.question}</h3>
          {item.values ? (
            <>
              <pre>[{item.values.join(', ')}]</pre>
              <input
                aria-label="Predicted output"
                placeholder="Predict the output"
                value={value}
                onChange={(e) => write(e.target.value)}
                disabled={!!report || busy}
              />
            </>
          ) : (
            item.options.map((option) => (
              <label key={option}>
                <input
                  type="radio"
                  name="revision"
                  disabled={!!report || busy}
                  checked={option === value}
                  onChange={() => write(option)}
                />
                {option}
              </label>
            ))
          )}
          {report ? (
            <div className="callout" role="status">
              <b>{report.passed ? 'Correct' : 'Expected ' + report.correct}</b>
              <p>{report.explanation}</p>
            </div>
          ) : (
            <button className="primary" disabled={!value.trim() || busy}>
              Check answer
            </button>
          )}
          {report && (
            <div className="revButtons">
              <button
                type="button"
                className="primary"
                onClick={() => seek(index + 1)}
              >
                {index + 1 === deck.length ? 'See score' : 'Next exercise'}
                <ArrowRight size={14} />
              </button>
              <button
                type="button"
                className="link"
                onClick={() => {
                  deal([])
                  move(list.findIndex((x) => x.key === item.key))
                }}
              >
                Read this lesson
              </button>
              {item.task && (
                <button
                  type="button"
                  className="link"
                  onClick={() => go('code', item.task)}
                >
                  Solve in lab
                </button>
              )}
            </div>
          )}
        </form>
      ) : (
        !!deck.length && (
          <p role="status">
            Set complete · {score} / {deck.length} correct. A new set favours
            different modules.
          </p>
        )
      )}
    </section>
  )
}
