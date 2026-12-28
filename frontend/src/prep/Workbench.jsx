import {
  useState,
  useEffect,
  useRef,
  forwardRef,
  useImperativeHandle,
  lazy,
  Suspense,
} from 'react'
import {
  Plus,
  Bookmark,
  History,
  Play,
  Trash2,
  FlaskConical,
  ArrowRight,
  X,
  ShieldCheck,
} from 'lucide-react'
import { usePrep, post, remove, message } from './shared'
import { buildAudit } from './audit.mjs'
const Editor = lazy(() => import('./SourceEditor'))
export function Picks({ open }) {
  const { data } = usePrep(),
    a = data.adaptive
  return (
    <div className="personalPicks">
      <div className="between">
        <div>
          <h2>Today's practice</h2>
          <small>
            {a.evidence
              ? 'Based on ' + a.evidence + ' recent attempts'
              : 'Start with your role. Your results will tune the next set.'}
          </small>
        </div>
        <span className="tag">
          {a.level} · {a.attempts} attempts · {a.solved} unique solves
        </span>
      </div>
      <div className="choiceStrip">
        {a.selected.slice(0, 3).map((id) => {
          const q = data.tasks.find((t) => t.id === id)
          return (
            <button key={id} onClick={() => open(q)}>
              <span>
                {q.topic} · {q.level}
              </span>
              <strong>
                {q.title} <ArrowRight size={15} />
              </strong>
              <small>{a.perTopic[q.topic].reason}</small>
            </button>
          )
        })}
      </div>
    </div>
  )
}
function Audit({ task, deck, tier, close, onSave }) {
  const dlg = useRef()
  const [picks, change] = useState([]),
    [done, finish] = useState(false)
  const active = deck.faults.map((f) => picks.some((i) => f.breaks.includes(i)))
  const caught = active.filter(Boolean).length
  const score = Math.round(
    ((100 * caught) / deck.faults.length) *
      Math.min(1, deck.min / Math.max(1, picks.length)),
  )
  useEffect(() => {
    const d = dlg.current
    d.showModal()
    return () => d.close()
  }, [])
  return (
    <dialog
      className="rc proDialog audit"
      aria-label="Test design challenge"
      ref={dlg}
      onCancel={(e) => {
        e.preventDefault()
        close()
      }}
    >
      <div className="between reviewHeader">
        <div>
          <div className="eyebrow">
            Test design · {['Guided', 'Independent', 'Advanced'][tier]}
          </div>
          <h2>{task.title}</h2>
        </div>
        <button
          aria-label="Close challenge"
          className="outline"
          onClick={close}
        >
          <X size={16} />
        </button>
      </div>
      <div className="auditBody">
        <p>
          Build the smallest test suite that exposes every simulated defect. A
          test catches a defect when the faulty behaviour changes its expected
          output.
        </p>
        <div className="auditStatus">
          <div>
            <strong>{picks.length}</strong> tests selected
          </div>
          <div>
            <strong>{deck.min}</strong> optimal size
          </div>
          <div>
            <strong>
              {done || tier === 0 ? caught : '?'}/{active.length}
            </strong>{' '}
            detected
          </div>
        </div>
        <div className="auditSplit">
          <section>
            <h3>Candidate inputs</h3>
            {deck.cases.map((c, i) => (
              <button
                key={i}
                aria-pressed={picks.includes(i)}
                disabled={done}
                onClick={() =>
                  change(
                    picks.includes(i)
                      ? picks.filter((j) => j !== i)
                      : [...picks, i],
                  )
                }
              >
                <b>{String.fromCharCode(65 + i)}</b>
                <code>{c.stdin.trim() || '(empty)'}</code>
                <span>→ {c.expected}</span>
              </button>
            ))}
          </section>
          <section>
            <h3>Fault model</h3>
            {deck.faults.map((f, i) => (
              <div
                className={
                  'fault ' + ((done || tier === 0) && active[i] ? 'caught' : '')
                }
                key={i}
              >
                <b>{f.title}</b>
                <p>{f.detail}</p>
                {(done || tier === 0) && (
                  <small>
                    {active[i] ? 'Caught' : 'Missed'}
                    {done
                      ? ' · Exposed by ' +
                        f.breaks
                          .map((k) => String.fromCharCode(65 + k))
                          .join(', ')
                      : ''}
                  </small>
                )}
              </div>
            ))}
          </section>
        </div>
        {!done ? (
          <button
            className="primary"
            disabled={!picks.length}
            onClick={() => {
              finish(true)
              onSave(score)
            }}
          >
            Evaluate coverage
          </button>
        ) : (
          <div className="callout" role="status">
            <strong>
              {score}/100 ·{' '}
              {caught === active.length
                ? 'All defects caught'
                : 'A gap remains'}
            </strong>
            <p>
              One minimum suite is{' '}
              {deck.plan.map((i) => String.fromCharCode(65 + i)).join(' + ')}.
              Score combines coverage with how few tests you used.
            </p>
            <button
              className="link"
              onClick={() => {
                finish(false)
                change([])
              }}
            >
              Retry this challenge
            </button>
          </div>
        )}
      </div>
    </dialog>
  )
}
export const Workbench = forwardRef(function Workbench(
  { task, busy, enabled, src, lang, stdin, input, runChecks, result, restore },
  ref,
) {
  const { data, notify, refresh } = usePrep()
  const [book, set] = useState({ examples: [], history: [], saved: [] }),
    [tab, select] = useState('Tests'),
    [expected, want] = useState(String(task.expected ?? '')),
    [marked, mark] = useState([]),
    [outcomes, report] = useState([]),
    [audit, play] = useState(null),
    [view, display] = useState(null),
    [issue, error] = useState(''),
    [loaded, ready] = useState(false)
  const serial = useRef(0)
  const cases = [...(task.personal ? task.cases : book.examples), ...book.saved]
  const tier = data.adaptive.perTopic[task.topic]
    ? ['Easy', 'Medium', 'Hard'].indexOf(
        data.adaptive.perTopic[task.topic].level,
      )
    : data.adaptive.index
  async function reload() {
    const id = ++serial.current
    try {
      const b = await post('cases', { topic: task.id })
      if (id === serial.current) {
        set(b)
        ready(true)
        error('')
      }
    } catch (e) {
      if (id === serial.current) error(message(e))
    }
  }
  useEffect(() => {
    reload()
    return () => {
      serial.current++
    }
  }, [task.id, result?.submission_id])
  useEffect(() => {
    report([])
  }, [src, lang])
  function choose(c) {
    input(c.stdin)
    want(c.expected)
    select('Tests')
  }
  async function save(c) {
    try {
      await post('save-case', { topic: task.id, ...c })
      await reload()
      notify('Saved in My cases.')
      select('Tests')
    } catch (e) {
      notify(message(e))
    }
  }
  async function erase(id) {
    try {
      await remove('cases/' + id)
      await reload()
      mark([])
    } catch (e) {
      notify(message(e))
    }
  }
  function start() {
    const deck = buildAudit(
      Array.from(
        new Map(
          cases
            .filter((c) => String(c.expected).trim())
            .map((c) => [c.stdin.trim(), c]),
        ).values(),
      ),
      tier,
      result?.failed_input != null
        ? result
        : book.history.find((v) => v.stdin != null),
    )
    if (deck) play(deck)
    else
      notify('Add a second distinct example to start a test design challenge.')
  }
  useImperativeHandle(ref, () => ({
    start,
    saveFailure: () =>
      save({
        stdin: result.failed_input,
        expected: String(result.expected_output),
      }),
    selectFailure: () =>
      choose({
        stdin: result.failed_input,
        expected: String(result.expected_output),
      }),
  }))
  async function open(h) {
    if (view?.id === h.id) return display(null)
    try {
      display({ ...(await post('source', { topic: h.id })), id: h.id })
    } catch (e) {
      notify(message(e))
    }
  }
  const current = expected.trim()
  return (
    <div className="casebook">
      <div className="between">
        <div className="bookTabs">
          {['Tests', 'Attempts'].map((t) => (
            <button
              key={t}
              disabled={busy}
              onClick={() => select(t)}
              aria-pressed={tab === t}
            >
              {t === 'Tests' ? (
                <FlaskConical size={15} />
              ) : (
                <History size={15} />
              )}
              {t} {t === 'Attempts' ? book.total : cases.length}
            </button>
          ))}
        </div>
        <button className="link" disabled={busy || !loaded} onClick={start}>
          <ShieldCheck size={16} />
          Test design challenge
        </button>
      </div>
      {issue && (
        <button className="warn" onClick={reload}>
          {issue} · Retry
        </button>
      )}
      {audit && (
        <Audit
          task={task}
          deck={audit}
          close={() => play(null)}
          tier={tier}
          onSave={async (score) => {
            try {
              await post('audit', { topic: task.id, score })
              await refresh()
            } catch (e) {
              notify(message(e))
            }
          }}
        />
      )}
      {tab === 'Tests' ? (
        <>
          <small>
            Pick a case to edit its input. Tick several for a comparison run.
          </small>
          <div className="caseChips">
            {cases.map((c, i) => (
              <div
                key={c.id || i}
                className={c.stdin === stdin ? 'current' : ''}
              >
                <input
                  aria-label={'Mark case ' + (i + 1)}
                  type="checkbox"
                  disabled={busy}
                  checked={marked.includes(i)}
                  onChange={() =>
                    mark(
                      marked.includes(i)
                        ? marked.filter((v) => v !== i)
                        : [...marked, i],
                    )
                  }
                />
                <button disabled={busy} onClick={() => choose(c)}>
                  {c.id ? 'Saved ' : 'Case '}
                  {i + 1}
                </button>
                {c.id && (
                  <button
                    aria-label={'Remove case ' + (i + 1)}
                    disabled={busy}
                    onClick={() => erase(c.id)}
                  >
                    <Trash2 size={13} />
                  </button>
                )}
              </div>
            ))}
            <button
              className="link"
              disabled={busy}
              onClick={() => choose({ stdin: '', expected: '' })}
            >
              <Plus size={14} />
              Custom
            </button>
          </div>
          <div className="caseFields">
            <label>
              Standard input
              <textarea
                rows="3"
                value={stdin}
                disabled={busy}
                onChange={(e) => {
                  input(e.target.value)
                  want('')
                }}
              />
            </label>
            <label>
              Expected output
              <textarea
                rows="3"
                disabled={busy}
                value={expected}
                placeholder="Optional"
                onChange={(e) => want(e.target.value)}
              />
            </label>
          </div>
          <div className="between">
            <button
              className="link"
              disabled={busy}
              onClick={() => save({ stdin, expected })}
            >
              <Bookmark size={15} />
              Save case
            </button>
            <button
              className="outline"
              disabled={busy || !enabled || !src || !marked.length}
              onClick={async () => {
                report([])
                await runChecks(
                  marked.map((i) => ({ ...cases[i], label: i + 1 })),
                  report,
                )
              }}
            >
              <Play size={13} />
              Run selected ({marked.length})
            </button>
          </div>
          {result?.action === 'run' &&
            result.checkedInput === stdin &&
            current && (
              <div
                role="status"
                className={
                  result.stdout?.trim() === current && !result.error
                    ? 'caseOK'
                    : 'caseBad'
                }
              >
                {result.stdout?.trim() === current && !result.error
                  ? 'Matches expected output'
                  : 'Output differs'}{' '}
                · Expected {current}
              </div>
            )}
          {outcomes.map((r) => (
            <div key={r.label} className={r.pass ? 'caseOK' : 'caseBad'}>
              Case {r.label} · {r.status} · Received {r.actual}
              {r.expected && ' · Expected ' + r.expected}
            </div>
          ))}
          <small>
            Submit checks all supplied tests. Saved cases are for your own runs.
          </small>
        </>
      ) : (
        <>
          {book.total > 25 && (
            <small>Showing your latest 25 submissions.</small>
          )}
          {loaded && !book.history.length && (
            <p>Submit an answer to keep a version here.</p>
          )}
          {book.history.map((h) => (
            <div className="attemptLine" key={h.id}>
              <div className="between">
                <strong>
                  {h.verdict === 'ACCEPTED' ? 'Accepted' : 'Wrong answer'}{' '}
                  {h.count && ' · ' + h.passed + '/' + h.count}
                </strong>
                <button className="link" onClick={() => open(h)}>
                  {view?.id === h.id ? 'Close code' : 'View attempt'}
                </button>
              </div>
              <small>
                {h.language} · {new Date(h.date).toLocaleString()}
              </small>
              {h.stdin != null && (
                <div className="caseBad">
                  Expected {h.expected} · Received {h.got || '(empty)'}
                  <div className="row">
                    <button className="link" onClick={() => choose(h)}>
                      Load failing input
                    </button>
                    <button
                      className="link"
                      onClick={() =>
                        save({ stdin: h.stdin, expected: h.expected })
                      }
                    >
                      Save failing case
                    </button>
                  </div>
                </div>
              )}
              {view?.id === h.id && (
                <>
                  <Suspense fallback={<p>Loading…</p>}>
                    <Editor
                      example
                      value={view.code}
                      language={view.language}
                    />
                  </Suspense>
                  <button
                    className="outline"
                    disabled={busy}
                    onClick={() => restore(view)}
                  >
                    Restore in editor
                  </button>
                </>
              )}
            </div>
          ))}
        </>
      )}
    </div>
  )
})
