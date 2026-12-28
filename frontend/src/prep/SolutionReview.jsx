import TracePractice from './TracePractice'
import { useEffect, useState, useRef, lazy, Suspense } from 'react'
import {
  Check,
  CheckCircle2,
  ArrowRight,
  X,
  ChevronLeft,
  ChevronRight,
  Pause,
  Play,
  Copy,
  Clock3,
  Layers,
  ChartNoAxesCombined,
} from 'lucide-react'
import TraceGraph from './TraceGraph'
const Editor = lazy(() => import('./SourceEditor'))
function Overlay({ children, close, kind, label }) {
  const ref = useRef()
  useEffect(() => {
    const el = ref.current
    el.showModal()
    return () => el.close()
  }, [])
  return (
    <dialog
      ref={ref}
      aria-label={label}
      className={'rc proDialog ' + kind}
      onCancel={(e) => {
        e.preventDefault()
        close()
      }}
      onClick={(e) => {
        if (e.target === ref.current) close()
      }}
    >
      <div className="proInner">{children}</div>
    </dialog>
  )
}
export function Success({ task, result, close, review, next, challenge }) {
  return (
    <Overlay close={close} kind="submitSuccess" label="Successfully submitted">
      <button aria-label="Dismiss result" className="dismiss" onClick={close}>
        <X size={18} />
      </button>
      <div className="successMark">
        <Check size={30} strokeWidth={2.6} />
      </div>
      <h2>Successfully submitted</h2>
      <p>{task.title}</p>
      <div className="testSummary">
        <CheckCircle2 size={17} />
        {result.passed} of {result.count} {task.personal ? 'practice' : 'test'}{' '}
        cases passed
      </div>
      {task.personal ? (
        <small>
          Checked against the displayed examples in CodeRecall. No submission
          was sent to another platform.
        </small>
      ) : (
        <small>
          {result.analysis?.title} · {result.cost} reference
        </small>
      )}
      <div className="winButtons">
        {!task.personal && (
          <button className="primary" onClick={review}>
            Review solution <ArrowRight size={16} />
          </button>
        )}
        <button className="outline" onClick={challenge}>
          Test design challenge
        </button>
        {next && (
          <button className="outline" onClick={next}>
            Next unsolved problem
          </button>
        )}
        <button className="link" onClick={close}>
          Keep coding
        </button>
      </div>
    </Overlay>
  )
}
function Trend({ steps, idx, jump }) {
  const nums = steps.map((s) => Number(s.state)),
    low = Math.min(...nums),
    hi = Math.max(...nums)
  if (!nums.every(Number.isFinite) || steps.length === 1) return null
  const coords = nums.map((x, i) => [
    14 + (360 * i) / (nums.length - 1),
    81 - (65 * (x - low)) / (hi - low || 1),
  ])
  return (
    <div className="stateTrend">
      <div className="between">
        <small>Reference values by step</small>
        <b>{steps[idx].state}</b>
      </div>
      <svg
        viewBox="0 0 390 94"
        role="img"
        aria-label={'State sequence ' + nums.join(', ')}
      >
        {[16, 48, 81].map((y) => (
          <path
            key={y}
            d={'M14 ' + y + ' H374'}
            stroke="#e2e3f0"
            strokeDasharray="4 3"
          />
        ))}
        <polyline
          points={coords.join(' ')}
          fill="none"
          stroke="#cbcde1"
          strokeWidth="2.5"
        />
        <polyline
          points={coords.slice(0, idx + 1).join(' ')}
          fill="none"
          stroke="#5141d3"
          strokeWidth="2.5"
        />
        {coords.map(([x, y], i) => (
          <g key={i} onClick={() => jump(i)} style={{ cursor: 'pointer' }}>
            <circle cx={x} cy={y} r="12" fill="transparent" />
            <circle
              cx={x}
              cy={y}
              r={i === idx ? 6 : 3.5}
              stroke="white"
              strokeWidth="1.5"
              fill={i === idx ? '#018371' : i < idx ? '#5141d3' : '#a0a3bd'}
            />
          </g>
        ))}
      </svg>
    </div>
  )
}
function detail(task, s, idx, steps) {
  let clean = s.reason
    .replace(/\.?\s*Predict the current value\.?/gi, '')
    .replace(/\?$/, '')
  const items = s.at.map((i) => s.values[i])
  if (task.algorithm === 'Adjacent pairs' && items.length === 2) {
    const sum = items[0] + items[1]
    return (
      items.join(' + ') +
      ' = ' +
      sum +
      '. ' +
      (idx === 0
        ? 'Initialize the best sum from the first pair.'
        : sum > Number(steps[idx - 1].state)
          ? 'This pair beats the previous best of ' + steps[idx - 1].state + '.'
          : 'Keep the earlier best of ' + steps[idx - 1].state + '.')
    )
  }
  if (task.algorithm === 'Set membership' && items.length === 1)
    return (
      'Look up ' +
      items[0] +
      '. ' +
      (s.values.slice(0, s.at[0]).includes(items[0])
        ? 'It already appeared at index ' +
          s.values.indexOf(items[0]) +
          '. Return this repeated ID.'
        : 'It has not appeared yet. Add it to the set.')
    )
  return (
    clean +
    (clean.endsWith('.') ? '' : '.') +
    ' ' +
    (idx === steps.length - 1
      ? 'The recorded output is '
      : 'The recorded value is ') +
    s.state +
    '.'
  )
}
export function SolutionReview({ task, result: r, code, close, challenge }) {
  const [practice, train] = useState(false)
  const [idx, select] = useState(0),
    [play, run] = useState(false),
    [rate, speed] = useState(1),
    [source, reveal] = useState(false),
    [copied, copy] = useState('')
  const anchor = useRef(),
    steps = r.steps,
    s = steps[idx],
    a = r.analysis
  const last = steps.length - 1
  const jump = (i) => {
    run(false)
    select(i)
  }
  useEffect(() => {
    if (!play) return
    if (idx === last) {
      run(false)
      return
    }
    const id = setTimeout(
      () => select((i) => Math.min(i + 1, last)),
      1650 / rate,
    )
    return () => clearTimeout(id)
  }, [idx, play, rate, last])
  useEffect(() => {
    if (source)
      anchor.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [source])
  return (
    <Overlay close={close} label="Solution analysis" kind="solutionWindow">
      <div className="reviewHeader between">
        <div>
          <div className="eyebrow">Solution analysis · {task.topic}</div>
          <h2>{task.title}</h2>
        </div>
        <button aria-label="Close analysis" className="outline" onClick={close}>
          <X size={17} />
        </button>
      </div>
      {practice ? (
        <TracePractice
          task={task}
          steps={steps}
          method={r.method}
          explain={(i) => detail(task, steps[i], i, steps)}
          exit={() => train(false)}
        />
      ) : (
        <div className="reviewBody">
          <button
            className="outline"
            onClick={(e) => {
              e.currentTarget.closest('dialog').scrollTop = 0
              run(false)
              train(true)
            }}
          >
            Play trace reconstruction <ArrowRight size={15} />
          </button>
          {r.failed && (
            <div className="warn">
              Case {r.failed} failed. Expected {r.expected_output}, received{' '}
              {r.actual || 'no output'}. The diagram below uses the sample.
            </div>
          )}
          <div className="reviewIntro between">
            <div>
              <h3>{task.algorithm}</h3>
              <p>{r.method}</p>
            </div>
            <div className="costLabel">
              <small>Reference complexity</small>
              <b>{r.cost}</b>
            </div>
          </div>
          <div className="scene">
            <section className="visual">
              <div className="between">
                <div className="diagramTag">
                  <ChartNoAxesCombined size={18} />
                  Sample walkthrough
                </div>
                <small>
                  Step {idx + 1} of {steps.length}
                </small>
              </div>
              <div className="diagramCanvas">
                <TraceGraph
                  frame={s}
                  topic={task.topic}
                  algorithm={task.algorithm}
                />
              </div>
              <div className="player">
                <button
                  className="outline"
                  disabled={idx === 0}
                  aria-label="Previous step"
                  onClick={() => jump(idx - 1)}
                >
                  <ChevronLeft size={16} />
                </button>
                <button
                  className="primary"
                  aria-label={play ? 'Pause walkthrough' : 'Play walkthrough'}
                  onClick={() => {
                    if (idx === last) select(0)
                    run(!play)
                  }}
                  disabled={last === 0}
                >
                  {play ? <Pause size={15} /> : <Play size={15} />}
                </button>
                <button
                  className="outline"
                  disabled={idx === last}
                  aria-label="Next step"
                  onClick={() => jump(idx + 1)}
                >
                  <ChevronRight size={16} />
                </button>
                <input
                  type="range"
                  aria-label="Walkthrough step"
                  min={0}
                  max={last}
                  value={idx}
                  onChange={(e) => jump(+e.target.value)}
                />
                <select
                  aria-label="Playback speed"
                  value={rate}
                  onChange={(e) => speed(+e.target.value)}
                >
                  {[0.5, 1, 1.5, 2].map((x) => (
                    <option key={x} value={x}>
                      {x}×
                    </option>
                  ))}
                </select>
              </div>
            </section>
            <section className="readingStep">
              <div className="between">
                <span className="eyebrow">Current value</span>
                <small>
                  Output <b>{task.expected}</b>
                </small>
              </div>
              <div className="stateNumber" aria-live="polite">
                {s.state}
              </div>
              <p>{detail(task, s, idx, steps)}</p>
              {task.algorithm === 'Set membership' && (
                <small>
                  Seen before this lookup ·{' '}
                  {'{' +
                    [...new Set(s.values.slice(0, s.at[0]))].join(', ') +
                    '}'}
                </small>
              )}
              <Trend steps={steps} idx={idx} jump={jump} />
            </section>
          </div>
          <details className="stateTable">
            <summary>All recorded steps · {steps.length}</summary>
            {steps.map((row, i) => (
              <button key={i} onClick={() => jump(i)} aria-pressed={i === idx}>
                <b>{String(i + 1).padStart(2, '0')}</b>
                <span>{detail(task, row, i, steps)}</span>
                <b>{row.state}</b>
              </button>
            ))}
          </details>
          {r.frames?.length > 0 && (
            <details className="stateTable">
              <summary>Your sample trace · {r.frames.length} values</summary>
              <p>{r.frames.join(' → ')}</p>
            </details>
          )}
          <section className="efficiency">
            <div className="between">
              <h3>{a.title}</h3>
              <span className="tag">
                {a.match ? 'Source match' : 'Static review'}
              </span>
            </div>
            <p>{a.evidence}</p>
            <div className="tuning">
              <div>
                <b>
                  <Clock3 size={16} />
                  Time
                </b>
                <p>{a.speed}</p>
              </div>
              <div>
                <b>
                  <Layers size={16} />
                  Memory
                </b>
                <p>{a.memory}</p>
              </div>
            </div>
            <small>
              Passing the supplied cases confirms those examples. Complexity
              depends on the work inside your loops and library calls.
            </small>
          </section>
          <div ref={anchor} className="between codeAnchor">
            <h3>{r.reference_language} solution</h3>
            <button
              className="primary"
              onClick={() => {
                run(false)
                reveal(!source)
              }}
            >
              {source
                ? 'Hide solution'
                : 'Show ' + r.reference_language + ' solution'}
            </button>
          </div>
          {source && (
            <section className="referenceSource">
              <div className="between">
                <small>Your draft stays in the editor.</small>
                <button
                  className="link"
                  onClick={async () => {
                    try {
                      await navigator.clipboard.writeText(r.reference)
                      copy('Solution copied.')
                    } catch {
                      copy('Select the code to copy.')
                    }
                  }}
                >
                  <Copy size={15} />
                  {copied || 'Copy code'}
                </button>
              </div>
              <Suspense fallback={<p>Loading code…</p>}>
                <Editor
                  example
                  value={r.reference}
                  language={r.reference_language}
                />
              </Suspense>
            </section>
          )}
          <div className="challengeOffer">
            <div>
              <h3>Can your tests catch a faulty implementation?</h3>
              <p>
                Build a minimal regression suite using this problem’s inputs.
              </p>
            </div>
            <button className="primary" onClick={challenge}>
              Test design challenge
            </button>
          </div>
        </div>
      )}
    </Overlay>
  )
}
