import { useState, useRef, useEffect } from 'react'
import {
  ChevronLeft,
  ArrowRight,
  Activity,
  Code2,
  Database,
  RotateCcw,
  Check,
  Star,
} from 'lucide-react'
import { usePrep, post, message, Title } from './shared'
import { mix, patches, incidents, workload } from './scenarios.mjs'

const features = [
  [
    'debug',
    Code2,
    'Debug Bench',
    'Code review',
    'Reproduce a failing test, locate the faulty line and choose a precise fix.',
  ],
  [
    'incident',
    Activity,
    'Incident Room',
    'Systems',
    'Read service logs, diagnose a failure and decide what to tell your team.',
  ],
  [
    'cache',
    Database,
    'Cache Planner',
    'Optimization',
    'Choose what to cache. Save as much response time as possible within a memory limit.',
  ],
]
export const sims = features.map((x) => x[0])
function Graphic({ kind }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 300 94" fill="none">
      {kind === 'debug' ? (
        <g>
          {[142, 88, 164, 126, 98].map((w, i) => (
            <g key={i} transform={'translate(45 ' + (10 + i * 16) + ')'}>
              {i === 2 && (
                <rect
                  x="-23"
                  y="-5"
                  width="254"
                  height="16"
                  rx="4"
                  fill="#ffffff21"
                />
              )}
              <rect
                width="8"
                height="6"
                rx="2"
                fill={i === 2 ? '#ff9c91' : '#a7afff'}
              />
              <rect
                x={22 + (i % 2) * 18}
                width={w / 2}
                height="6"
                rx="3"
                fill={i === 2 ? '#ff9c91' : '#adc2ff'}
              />
              <rect
                x={30 + (i % 2) * 18 + w / 2}
                width={w / 2}
                height="6"
                rx="3"
                fill={i === 2 ? '#ffc6b5' : '#73e3dc'}
              />
            </g>
          ))}
          <path d="m244 45 5-8 5 8Z" fill="#ffb09e" />
        </g>
      ) : kind === 'incident' ? (
        <>
          {[20, 47, 74].map((y) => (
            <path
              key={y}
              d={'M18 ' + y + 'h264'}
              stroke="#ffffff35"
              strokeDasharray="3 4"
            />
          ))}
          <path
            d="M18 70l24-5 16 2 14-8 16 7 14-6 14 5 15-12 13 4 13-36 11 29 12-16 12 21 18 7 18-6 15 6 21-3 18 5"
            stroke="#5ff3ca"
            strokeWidth="3"
            strokeLinejoin="round"
          />
          <circle cx="157" cy="21" r="10" fill="#ffffff34" />
          <circle cx="157" cy="21" r="4.5" fill="#fcce8b" />
        </>
      ) : (
        <>
          {Array.from({ length: 16 }, (_, i) => (
            <g key={i}>
              <rect
                x={22 + i * 16}
                y="15"
                width="10"
                height="64"
                rx="3"
                fill="#ffffff20"
              />
              <rect
                x={22 + i * 16}
                y={79 - [18, 42, 30, 56, 38, 21, 51][i % 7]}
                width="10"
                height={[18, 42, 30, 56, 38, 21, 51][i % 7]}
                rx="3"
                fill={i > 10 ? '#ffcb90' : '#a4bbff'}
              />
            </g>
          ))}
        </>
      )}
    </svg>
  )
}
export function Hub({ cards, start }) {
  const { data, go } = usePrep()
  const [tab, set] = useState('All')
  const groups = ['All', 'Algorithms', 'Logic', 'Communication']
  const medals = [...cards, ...features].filter(
    ([k]) => data.bests[k] >= 80,
  ).length
  function footer(k) {
    return (
      <span className="simFoot">
        <span>
          {data.bests[k] > 0 ||
          data.recent.some((x) => x.kind === 'game' && x.item === k)
            ? 'Best · ' + data.bests[k] + '/100'
            : 'Start challenge'}
        </span>
        <b>
          {
            ['Guided', 'Independent', 'Advanced'][
              data.adaptive.gameLevels[k] ?? data.adaptive.index
            ]
          }
        </b>
      </span>
    )
  }
  return (
    <>
      <Title
        kicker="Applied practice"
        title="Skill games"
        desc="Your coding history sets the starting difficulty. Recent scores adjust each game."
      >
        <span className="tag" title="Score 80 or more to earn a star">
          <Star size={15} /> {medals} / {features.length + cards.length} stars
        </span>
      </Title>
      <div className="simHub">
        {data.adaptive.selected[0] && (
          <button
            className="link"
            onClick={() => go('code', data.adaptive.selected[0])}
          >
            Try a recommended problem and unlock its test design challenge{' '}
            <ArrowRight size={17} />
          </button>
        )}
        <div className="between">
          <h2>Engineering simulations</h2>
          <small>3 cases per session</small>
        </div>
        <div className="simCards">
          {features.map(([k, I, name, area, desc]) => (
            <button
              className={'gameCard simCard ' + k}
              key={k}
              onClick={() => start(k)}
            >
              <Graphic kind={k} />
              <span className="simArea">
                <I size={16} />
                {area}
              </span>
              <strong>{name}</strong>
              <span className="simDesc">{desc}</span>
              {footer(k)}
            </button>
          ))}
        </div>
        <div className="between">
          <h2>Practice library</h2>
          <div className="simTabs">
            {groups.map((t) => (
              <button aria-pressed={t === tab} key={t} onClick={() => set(t)}>
                {t}
              </button>
            ))}
          </div>
        </div>
        <div className="simList">
          {cards.map(([k, I, name, area, desc], i) =>
            tab === 'All' || tab === groups[i < 5 ? 1 : i < 7 ? 2 : 3] ? (
              <button
                className="gameCard simMini"
                key={k}
                onClick={() => start(k)}
              >
                <span className="simArea">
                  <I size={19} />
                  {area}
                </span>
                <strong>{name}</strong>
                <span className="simDesc">{desc}</span>
                {footer(k)}
              </button>
            ) : null,
          )}
        </div>
      </div>
    </>
  )
}
function deck(kind, tier) {
  if (kind === 'cache') return Array.from({ length: 3 }, () => workload(tier))
  const debug = kind === 'debug'
  const bank = debug ? patches : incidents
  const options = (a) =>
    mix([a[0], ...mix(a.slice(1)).slice(0, tier === 0 ? 1 : 2)])
  return mix(tier === 2 ? bank.slice(2) : tier === 0 ? bank.slice(0, 4) : bank)
    .slice(0, 3)
    .map((d) => ({
      d,
      first: options(debug ? d[4] : d[5].slice(1, 4)),
      second: debug ? [] : options(d[6].slice(1, 4)),
    }))
}
function Metrics({ pairs }) {
  return (
    <div className="simMetrics">
      {pairs.map(([name, value]) => (
        <div key={name}>
          <small>{name}</small>
          <strong>{value}</strong>
        </div>
      ))}
    </div>
  )
}
function Choices({ title, options, value, set, answer, locked }) {
  return (
    <div className="simChoices">
      <h3>{title}</h3>
      {options.map((x, i) => (
        <button
          key={x}
          disabled={locked}
          onClick={() => set(x)}
          aria-pressed={x === value}
          className={locked && answer === x ? 'rightPick' : ''}
        >
          <b>
            {locked && answer === x ? (
              <Check size={16} />
            ) : (
              String.fromCharCode(65 + i)
            )}
          </b>
          {x}
        </button>
      ))}
    </div>
  )
}
function Case({ kind, entry, submit, last }) {
  const debug = kind === 'debug',
    cache = kind === 'cache'
  const [line, pick] = useState(null),
    [choice, select] = useState(''),
    [ids, mark] = useState([]),
    [stage, step] = useState(0),
    [points, setPoints] = useState(0),
    [result, show] = useState(null)
  const { d, items, limit, best, first, second } = entry
  const current = cache ? entry.score(ids) : null
  const decision = debug || cache ? null : d[5 + stage]
  const enabled = cache
    ? ids.length > 0 && current.cost <= limit
    : choice && (!debug || line)
  const nextDecision = decision && stage === 0
  const feedback = useRef()
  useEffect(() => {
    if (result) feedback.current?.scrollIntoView({ block: 'nearest' })
  }, [result])
  function review() {
    let earned, reason
    if (cache) {
      earned = (100 * current.saved) / best.saved
      reason =
        'One best allocation is ' +
        best.ids.map((i) => items[i].name).join(', ') +
        ' (' +
        best.cost +
        ' MB). It saves ' +
        best.saved +
        ' ms/min. ' +
        (best.saved === current.saved
          ? 'You reached the maximum.'
          : 'Your gap is ' + (best.saved - current.saved) + ' ms/min.') +
        ' We checked all ' +
        (1 << items.length) +
        ' subsets. Selecting by hits alone can miss a cheaper combination.'
    } else if (debug) {
      earned = 50 * Number(line === d[3]) + 50 * Number(choice === d[4][0])
      reason = 'Line ' + d[3] + '. ' + d[6]
    } else {
      earned = choice === decision[1] ? 50 : 0
      reason = decision[4]
    }
    show({ earned, reason })
  }
  function advance() {
    const total = points + result.earned
    if (nextDecision) {
      step(1)
      show(null)
      setPoints(total)
      select('')
    } else submit(total)
  }
  return (
    <div className="simCase">
      <div className="simWork">
        <div className="simEvidence">
          <h2>{cache ? 'Plan the next minute' : d[0]}</h2>
          <p>
            {cache
              ? 'Each cached dataset avoids a delay on every hit. Maximise the total milliseconds saved per minute. Each dataset can be selected once.'
              : debug
                ? d[1]
                : d[1] + ' · ' + d[2]}
          </p>
          {cache ? (
            <div className="cacheGrid">
              <div>
                <span>Dataset</span>
                <span>MB</span>
                <span>Hits/min</span>
                <span>ms/hit</span>
              </div>
              {items.map((x, i) => (
                <button
                  key={i}
                  aria-pressed={ids.includes(i)}
                  disabled={!!result}
                  onClick={() =>
                    mark(
                      ids.includes(i)
                        ? ids.filter((k) => k !== i)
                        : [...ids, i],
                    )
                  }
                >
                  <span>
                    <b>{ids.includes(i) ? <Check size={14} /> : null}</b>
                    {x.name}
                  </span>
                  <span>{x.cost}</span>
                  <span>{x.hits}</span>
                  <span>{x.ms}</span>
                </button>
              ))}
            </div>
          ) : (
            <>
              <Metrics
                pairs={
                  debug
                    ? ['Input', 'Returned', 'Expected'].map((n, i) => [
                        n,
                        d[5][i],
                      ])
                    : d[3]
                }
              />
              <div className="simConsole">
                <strong>
                  {debug
                    ? 'JavaScript · select the faulty line'
                    : 'Event log · chronological'}
                </strong>
                {debug
                  ? d[2].map((s, i) => (
                      <button
                        key={i}
                        aria-label={'Line ' + (i + 1) + ' ' + s.trim()}
                        aria-pressed={line === i + 1}
                        className={result && i + 1 === d[3] ? 'rightPick' : ''}
                        disabled={!!result}
                        onClick={() => pick(i + 1)}
                      >
                        <b>{i + 1}</b>
                        <code>{s}</code>
                      </button>
                    ))
                  : d[4].map((s) => (
                      <div key={s}>
                        <b>{s.split(' ')[0]}</b>
                        {s.substring(s.indexOf(' '))}
                      </div>
                    ))}
              </div>
            </>
          )}
        </div>
        <div className="simDecision">
          {cache ? (
            <>
              <h3>Memory budget</h3>
              <strong>
                {current.cost} / {limit} MB
              </strong>
              <progress
                max={limit}
                value={current.cost}
                aria-label="Allocated memory"
              />
              {current.cost > limit && (
                <p role="alert">Free {current.cost - limit} MB to continue.</p>
              )}
              <div className="simGain" aria-live="polite">
                {current.saved.toLocaleString()} <small>ms saved / min</small>
              </div>
              <p>Each row saves hits per minute × milliseconds per hit.</p>
              {ids.map((i) => (
                <div className="between" key={i}>
                  <span>{items[i].name}</span>
                  <b>+{items[i].hits * items[i].ms}</b>
                </div>
              ))}
            </>
          ) : (
            <>
              <span className="eyebrow">
                {debug
                  ? line
                    ? 'Line ' + line + ' selected'
                    : 'Select a line and a fix'
                  : 'Decision ' + (stage + 1) + ' of 2'}
              </span>
              <Choices
                title={debug ? 'Which change fixes the cause?' : decision[0]}
                options={stage ? second : first}
                value={choice}
                set={select}
                locked={!!result}
                answer={debug ? d[4][0] : decision[1]}
              />
            </>
          )}
          {!result && (
            <button className="primary" disabled={!enabled} onClick={review}>
              {cache
                ? 'Evaluate plan'
                : debug
                  ? 'Check fix'
                  : 'Confirm decision'}
              <ArrowRight size={16} />
            </button>
          )}
        </div>
      </div>
      {result && (
        <div className="simFeedback" ref={feedback} role="status">
          <div>
            <strong>
              {cache
                ? result.earned === 100
                  ? 'Optimal allocation'
                  : Math.floor(result.earned) + '% of best savings'
                : debug
                  ? result.earned === 100
                    ? 'Correct diagnosis'
                    : result.earned
                      ? 'Partly correct'
                      : 'Review the highlighted fix'
                  : result.earned
                    ? 'Well supported'
                    : 'Review the evidence'}
            </strong>
            <p>{result.reason}</p>
          </div>
          <button className="primary" onClick={advance}>
            {nextDecision
              ? 'Next decision'
              : last
                ? 'View results'
                : 'Next case'}
            <ArrowRight size={16} />
          </button>
        </div>
      )}
    </div>
  )
}
export default function Simulation({ kind, back }) {
  const { refresh, data } = usePrep()
  const [tier] = useState(
    () => data.adaptive.gameLevels[kind] ?? data.adaptive.index,
  )
  const [cases, reset] = useState(() => deck(kind, tier)),
    [scores, set] = useState([]),
    [saved, status] = useState('')
  const n = scores.length,
    total = Math.round(scores.reduce((a, b) => a + b, 0) / 3)
  const [, I, name, area] = features.find((f) => f[0] === kind)
  const top = useRef()
  useEffect(() => {
    top.current?.scrollIntoView({ block: 'start' })
  }, [n])
  async function save(score) {
    status('Saving…')
    try {
      await post('game', { name: kind, score })
      status('Score saved')
      await refresh()
    } catch (e) {
      status(message(e))
    }
  }
  function finish(x) {
    const updated = [...scores, x]
    set(updated)
    if (n === 2) save(Math.round(updated.reduce((a, b) => a + b, 0) / 3))
  }
  return (
    <section ref={top} className="simSession">
      <div className="between">
        <button className="link" onClick={back}>
          <ChevronLeft size={16} />
          All games
        </button>
        <span className="tag">
          <I size={15} />
          {area}
        </span>
      </div>
      <div className="between">
        <h1>{name}</h1>
        <strong>
          {n === 3 ? 'Session complete' : 'Case ' + (n + 1) + ' / 3'}
        </strong>
      </div>
      <div className="simTrack">
        {cases.map((_, i) => (
          <span key={i} className={n >= i ? 'reached' : ''} />
        ))}
      </div>
      {n < 3 ? (
        <Case
          kind={kind}
          key={n}
          entry={cases[n]}
          submit={finish}
          last={n === 2}
        />
      ) : (
        <div className="simDone panel">
          <span className="eyebrow">Session review</span>
          <h2>Final score · {total}/100</h2>
          <p>
            {total >= 80
              ? 'You earned a star.'
              : 'Aim for an average of 80 to earn a star.'}{' '}
            Each case counts equally.
          </p>
          <Metrics
            pairs={scores.map((s, i) => [
              cases[i].d?.[0] || 'Allocation ' + (i + 1),
              Math.round(s) + '%',
            ])}
          />
          <p role="status">{saved}</p>
          <div className="row">
            <button
              className="primary"
              disabled={saved === 'Saving…'}
              onClick={() => {
                status('')
                reset(deck(kind, tier))
                set([])
              }}
            >
              <RotateCcw size={16} />
              New session
            </button>
            <button className="outline" onClick={back}>
              Browse challenges
            </button>
          </div>
        </div>
      )}
    </section>
  )
}
