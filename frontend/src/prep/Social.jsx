import { useEffect, useRef, useState } from 'react'
import { ArrowLeft, Check, Volume2, Mic, RotateCcw } from 'lucide-react'
import { usePrep, post, message } from './shared'
import {
  nimMove,
  nimStart,
  range,
  sudoku,
  conflict,
  related,
  shuffle,
} from './logic.mjs'
import Dictation from './Dictation'

function Sudoku({ tier, finish, storage }) {
  const [p, set] = useState(() => {
    try {
      let saved = JSON.parse(localStorage.getItem(storage))
      if (
        saved?.grid?.length === 81 &&
        saved.fixed?.length === 81 &&
        saved.solution?.length === 81
      )
        return saved
    } catch {}
    return sudoku(['Easy', 'Medium', 'Hard'][tier])
  })
  const [cell, select] = useState(() => p.grid.indexOf(0)),
    [history, record] = useState([]),
    [info, tell] = useState('')
  useEffect(() => {
    try {
      localStorage.setItem(storage, JSON.stringify(p))
    } catch {}
  }, [p, storage])
  function reset(level) {
    if (
      p.grid.some((v, i) => v !== p.fixed[i]) &&
      !confirm('Replace the saved board with a new puzzle?')
    )
      return
    let b = sudoku(level)
    set(b)
    select(b.grid.indexOf(0))
    record([])
    tell('')
  }
  function put(v, hint = false) {
    const i = cell
    if (i < 0 || p.fixed[i] || v === p.grid[i]) return
    const grid = p.grid.slice()
    grid[i] = v
    const invalid = conflict(grid, i)
    record([...history.slice(-80), { grid: p.grid, cell }])
    const b = {
      ...p,
      grid,
      hints: p.hints + Number(hint),
      mistakes: p.mistakes + Number(invalid),
    }
    tell(
      invalid
        ? 'That digit repeats in the row, column or box. Change it or use Undo.'
        : hint
          ? 'A correct digit has been filled. Look for a new single candidate.'
          : '',
    )
    if (grid.every((v, i) => v === p.solution[i])) {
      try {
        localStorage.removeItem(storage)
      } catch {}
      finish(
        Math.max(10, 100 - 5 * b.hints - 2 * b.mistakes),
        'Solved the ' +
          p.difficulty.toLowerCase() +
          ' puzzle with ' +
          b.hints +
          ' hints and ' +
          b.mistakes +
          ' conflicts.',
      )
      return
    }
    set(b)
  }
  return (
    <div className="puzzleDuo">
      <div
        className="sudokuGrid"
        aria-label="Sudoku grid"
        onKeyDown={(e) => {
          if (/^[1-9]$/.test(e.key)) put(+e.key)
          if (['Backspace', 'Delete', '0'].includes(e.key)) {
            e.preventDefault()
            put(0)
          }
          const shift = {
            ArrowRight: 1,
            ArrowLeft: -1,
            ArrowDown: 9,
            ArrowUp: -9,
          }[e.key]
          if (shift) {
            e.preventDefault()
            const i = (cell + shift + 81) % 81
            select(i)
            e.currentTarget.children[i].focus()
          }
        }}
      >
        {p.grid.map((v, i) => (
          <button
            key={i}
            className={[
              p.fixed[i] ? 'given' : '',
              related(cell, i) ? 'peer' : '',
              i === cell ? 'chosen' : '',
              conflict(p.grid, i) ? 'clash' : '',
            ].join(' ')}
            aria-label={
              'Row ' +
              (1 + Math.floor(i / 9)) +
              ' column ' +
              (1 + (i % 9)) +
              ' ' +
              (v || 'blank')
            }
            aria-pressed={cell === i}
            onClick={() => select(i)}
          >
            {v || ''}
          </button>
        ))}
      </div>
      <section className="stack">
        <span className="eyebrow">
          Logic • {p.grid.filter((v) => !v).length} cells left
        </span>
        <h2>Sudoku</h2>
        <p>
          Use each digit once in every row, column and 3×3 box. Choose a blank
          square, then press a digit. Progress stays on this device.
        </p>
        <div className="between">
          <select
            aria-label="Difficulty"
            value={p.difficulty}
            onChange={(e) => reset(e.target.value)}
          >
            {['Easy', 'Medium', 'Hard'].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
          <button className="link" onClick={() => reset(p.difficulty)}>
            New puzzle
          </button>
        </div>
        <div className="digits">
          {range(9).map((i) => (
            <button className="outline" key={i} onClick={() => put(i + 1)}>
              {i + 1}
            </button>
          ))}
        </div>
        <div className="row">
          <button className="outline" onClick={() => put(0)}>
            Erase
          </button>
          <button
            className="outline"
            disabled={!history.length}
            onClick={() => {
              let last = history.at(-1)
              set({ ...p, grid: last.grid })
              select(last.cell)
              record(history.slice(0, -1))
              tell('')
            }}
          >
            Undo
          </button>
          <button
            className="primary"
            disabled={!!p.fixed[cell] || p.grid[cell] === p.solution[cell]}
            onClick={() => put(p.solution[cell], true)}
          >
            Hint
          </button>
        </div>
        <small>
          Hints {p.hints} (−5 each) · Conflicts {p.mistakes} (−2 each)
        </small>
        <p role="status">{info}</p>
      </section>
    </div>
  )
}

function Nim({ tier, finish }) {
  const [heap, set] = useState(nimStart),
    [index, select] = useState(0),
    [take, amount] = useState(1),
    [hard, level] = useState(tier === 2),
    [log, record] = useState([]),
    [hint, help] = useState(false)
  function play() {
    if (!heap[index] || take > heap[index]) return
    const a = heap.slice()
    a[index] -= take
    if (!a.some(Boolean))
      return finish(
        (hard ? 100 : 90) - (hint ? 15 : 0),
        'You took the last stone. ' +
          (hint
            ? 'Try again without the coach.'
            : 'Look for a zero XOR after each move.'),
      )
    let [i, k] = nimMove(a, hard || Math.random() < 0.45 + tier * 0.2)
    a[i] -= k
    const line =
      'You removed ' +
      take +
      ' from ' +
      (index + 1) +
      '. Computer removed ' +
      k +
      ' from ' +
      (i + 1) +
      '.'
    if (!a.some(Boolean))
      return finish(
        0,
        line +
          ' Computer took the last stone. Try leaving piles with XOR zero.',
      )
    record([line, ...log])
    set(a)
    select(a.findIndex(Boolean))
    amount(1)
  }
  const move = nimMove(heap),
    x = heap.reduce((a, b) => a ^ b)
  return (
    <div className="stack">
      <div className="between">
        <h2>Last stone wins</h2>
        <select
          aria-label="Opponent"
          disabled={log.length > 0}
          value={hard ? 'Expert' : 'Practice'}
          onChange={(e) => level(e.target.value === 'Expert')}
        >
          <option>Practice</option>
          <option>Expert</option>
        </select>
      </div>
      <p>
        Remove any positive number of stones from one pile. The computer replies
        immediately. Take the last stone to win. Expert always chooses a winning
        move when one exists.
      </p>
      <div className="nimPiles">
        {heap.map((v, i) => (
          <button
            key={i}
            aria-pressed={i === index}
            disabled={!v}
            onClick={() => {
              select(i)
              amount(1)
            }}
          >
            <span>
              Pile {i + 1} · {v}
            </span>
            <div>
              {range(v).map((j) => (
                <i key={j} />
              ))}
            </div>
          </button>
        ))}
      </div>
      <div className="between">
        <div className="chips">
          {range(heap[index]).map((i) => (
            <button
              key={i}
              className={take === i + 1 ? 'active' : ''}
              onClick={() => amount(i + 1)}
            >
              {i + 1}
            </button>
          ))}
        </div>
        <button className="primary" onClick={play}>
          Take {take} from pile {index + 1}
        </button>
      </div>
      <div role="status">{log[0]}</div>
      {hint ? (
        <div className="example">
          Pile XOR is {x}.{' '}
          {x
            ? 'Remove ' +
              move[1] +
              ' from pile ' +
              (move[0] + 1) +
              ' to leave XOR zero.'
            : 'Every legal move hands a winning reply to perfect play.'}
        </div>
      ) : (
        <button className="link" onClick={() => help(true)}>
          Show XOR coach · −15 on win
        </button>
      )}
      <small>Practice win · 90 pts. Expert win · 100 pts.</small>
    </div>
  )
}
const brief = [
  [
    'A client asks when the failed export will be fixed. You have no ETA.',
    'I can reproduce the error. I’ll update you by 3 pm after checking the logs.',
    'It should work soon.',
    'Our engineers are looking into everything.',
    'Acknowledge the issue and commit to an update you can control.',
  ],
  [
    'Two requirements conflict. You can deliver faster results or more precise estimates by Friday.',
    'Which matters more for Friday’s demo, speed or accuracy?',
    'We will deliver both with no problems.',
    'I need more details about everything.',
    'State the trade-off and ask for one decision.',
  ],
  [
    'An interviewer asks what you personally contributed.',
    'I wrote the retry handler and reproduced a duplicate order in a test.',
    'We all contributed equally.',
    'The team used many advanced tools.',
    'Use a first-person action with evidence.',
  ],
  [
    'A teammate recommends a costly rewrite. You disagree.',
    'Could we profile the slow query first and compare the cost of both options?',
    'That cannot work here.',
    'I suppose you know better.',
    'Offer a testable next step while keeping the discussion open.',
  ],
  [
    'Report a schedule risk to the lead.',
    'The review is pending. I need a reviewer by noon to keep Friday’s release.',
    'Everyone is making me late.',
    'I am working hard.',
    'A blocker, owner request and deadline let others respond.',
  ],
  [
    'Tell a customer a delayed report is now ready.',
    'Your report is ready. Open Reports and select Download.',
    'The background worker flushed its buffers.',
    'It is done, please check somewhere.',
    'Start with the user outcome and name the next action.',
  ],
  [
    'You are asked to explain an unfamiliar protocol.',
    'I have not used it. I would check its delivery guarantees and try a small failure case.',
    'It guarantees delivery in all conditions.',
    'Can we skip technical questions?',
    'A clear knowledge boundary and verification step are more useful than guessing.',
  ],
  [
    'Write a subject for moving an interview scheduled on 8 May.',
    'Request to reschedule the 8 May interview',
    'Please see this urgently',
    'Important message for you',
    'Make the requested action and relevant date visible together.',
  ],
]
const listen = [
  [
    'We moved the demo from Tuesday to Thursday. Keep the original ten o’clock slot. Priya will share the invite.',
    'When is the revised demo?',
    'Thursday at ten',
    'Tuesday at ten',
    'Thursday at twelve',
    'The day changed. The time stayed the same.',
  ],
  [
    'The payment screen works. The receipt still shows yesterday’s total. Please ask Sam to refresh the report before noon.',
    'What needs correction?',
    'Receipt total',
    'Payment screen',
    'Customer name',
    'The speaker separated the working screen from the stale receipt.',
  ],
  [
    'Review the login form today. Leave the dashboard for next week, unless the customer directly requests it.',
    'What is the unconditional priority today?',
    'Login form',
    'Dashboard',
    'Both screens',
    'The dashboard request depends on a condition.',
  ],
  [
    'The release is approved for staging. Production still needs a second review. Do not announce it yet.',
    'Which action is currently approved?',
    'Deploy to staging',
    'Deploy to production',
    'Announce the launch',
    'Approval was limited to staging.',
  ],
  [
    'I can send the slides by four. The recording will follow tomorrow after captions are added.',
    'What should you expect today?',
    'Slides',
    'Captioned recording',
    'Both files',
    'Listen for the different deadlines attached to each item.',
  ],
  [
    'We expected forty registrations and received sixty. Ten people cancelled this morning.',
    'How many registrations remain?',
    'Fifty',
    'Thirty',
    'Sixty',
    'The estimate was forty. Actual registrations minus cancellations is fifty.',
  ],
  [
    'The customer wants an email update on Friday, even if the issue is unresolved. Only call if service stops.',
    'What should you do on Friday if the service is still working?',
    'Send an email',
    'Call immediately',
    'Wait until the issue is fixed',
    'The email is unconditional. A call needs an outage.',
  ],
]
function Dialogue({ tier, kind, finish }) {
  const audio = kind === 'listen'
  const [deck] = useState(() =>
    shuffle(audio ? listen : brief)
      .slice(0, 5)
      .map((row) => {
        const [stem, correct, d1, d2, why] = audio ? row.slice(1) : row
        return {
          stem,
          correct,
          why,
          script: audio ? row[0] : '',
          choices: shuffle([
            correct,
            ...shuffle([d1, d2]).slice(0, tier === 0 ? 1 : 2),
          ]),
        }
      }),
  )
  const [i, next] = useState(0),
    [selected, pick] = useState(''),
    [points, score] = useState(0),
    [seen, reveal] = useState(false),
    [played, play] = useState(false)
  useEffect(() => () => window.speechSynthesis?.cancel(), [])
  function say() {
    play(true)
    try {
      const voice = new SpeechSynthesisUtterance(q.script)
      voice.lang = 'en-IN'
      voice.rate = [0.9, 1, 1.15][tier]
      voice.onerror = () => reveal(true)
      window.speechSynthesis.cancel()
      window.speechSynthesis.speak(voice)
    } catch {
      reveal(true)
    }
  }
  const q = deck[i],
    won = q.correct === selected
  return (
    <div className="stack">
      <div className="between">
        <span className="eyebrow">Round {i + 1} of 5</span>
        <b>{points} pts</b>
      </div>
      {audio && (
        <>
          <div className="row">
            <button className="primary" onClick={say}>
              <Volume2 size={17} />
              {played ? 'Replay message' : 'Play message'}
            </button>
            <button className="outline" onClick={() => reveal(true)}>
              Read transcript
            </button>
          </div>
          {(seen || selected) && <p className="example">{q.script}</p>}
        </>
      )}
      <h2>{q.stem}</h2>
      {q.choices.map((o) => (
        <button
          key={o}
          disabled={!!selected || (audio && !(played || seen))}
          className={
            'outline option ' + (selected && q.correct === o ? 'picked' : '')
          }
          onClick={() => {
            pick(o)
            if (o === q.correct) score(points + 20)
          }}
        >
          {o}
        </button>
      ))}
      {selected && (
        <>
          <div role="status" className={won ? 'callout' : 'warn'}>
            {won ? 'Correct · +20. ' : 'Best response · ' + q.correct + ' '}
            {q.why}
          </div>
          <button
            className="primary"
            onClick={() => {
              window.speechSynthesis?.cancel()
              if (i === 4)
                finish(
                  points,
                  'You chose ' + points / 20 + ' of 5 responses correctly.',
                )
              else {
                pick('')
                play(false)
                reveal(false)
                next(i + 1)
              }
            }}
          >
            {i === 4 ? 'Finish game' : 'Next scenario'}
          </button>
        </>
      )}
    </div>
  )
}
const prompts = [
  [
    'Explain a project in 60 seconds',
    'What user problem did you solve? Include a decision and a result.',
    'I built a timetable checker because duplicate slots confused our team. I added a check before saving and tested two overlapping classes. The second booking was rejected and the first one stayed visible.',
  ],
  [
    'Explain a technical choice',
    'Compare two approaches to finding repeated IDs. Give one example.',
    'I chose a set because scanning earlier IDs repeatedly took too many comparisons. For example, with 4, 2, 4 the second 4 is already stored. The change reduced repeated work, with an extra memory cost.',
  ],
  [
    'Give a concise blocker update',
    'Name the problem, what you tried and your next step.',
    'I found that login worked locally but the staging inbox stayed empty. I checked the mail response and found a rejected sender. Next I will verify the sender and share an update by 3 pm.',
  ],
  [
    'Respond to constructive feedback',
    'Describe what you changed and how you know it helped.',
    'A reviewer said my setup steps were unclear. I rewrote the first three steps because a new teammate missed the configuration file. We then tested the guide on a fresh machine and the build passed.',
  ],
  [
    'Tell a story about teamwork',
    'Explain your role in settling a disagreement. Include evidence.',
    'Our team disagreed on whether to add another dashboard. I asked two students to find their next problem. Both missed the existing button, so I moved it above the list. They then found the problem on their first try.',
  ],
]
function Pitch({ tier, finish }) {
  const seconds = [75, 60, 45][tier]
  const [prompt] = useState(() => shuffle(prompts)[0])
  const [text, write] = useState(''),
    [start, begin] = useState(0),
    [left, clock] = useState(seconds),
    [report, show] = useState(false)
  useEffect(() => {
    if (!start || report) return
    const t = setInterval(() => {
      const remaining = Math.max(
        0,
        seconds - Math.floor((Date.now() - start) / 1000),
      )
      clock(remaining)
      if (!remaining) clearInterval(t)
    }, 250)
    return () => clearInterval(t)
  }, [start, report])
  const count = text.trim().split(/\s+/).filter(Boolean).length
  const checks = [
    [count >= 30 && count <= 140, 'Keep the answer between 30 and 140 words.'],
    [
      /\b(i|my|we|our)\b/i.test(text),
      'Identify your contribution with I, my, we or our.',
    ],
    [
      /\b(because|so|instead|since|to avoid|but|therefore|while)\b/i.test(text),
      'Connect a decision to a reason or contrast.',
    ],
    [
      /\d|\b(example|tested|measured|observed|once|case|one|two|three|first)\b/i.test(
        text,
      ),
      'Include a concrete example or test.',
    ],
    [
      /\b(result|helped|reduced|increased|saved|fixed|passed|rejected|improved|found|learned|next|will|resolved|finished)\b/i.test(
        text,
      ),
      'Describe an outcome or next step.',
    ],
  ]
  return (
    <div className="stack">
      <span className="eyebrow">Speaking practice · {count} words</span>
      <h2>{prompt[0].replace('60', seconds)}</h2>
      <p>{prompt[1]}</p>
      <div className="between">
        <button
          className="outline"
          disabled={report}
          onClick={() => {
            clock(seconds)
            begin(Date.now())
          }}
        >
          <Mic size={16} />
          {start ? 'Restart timer' : 'Start optional timer'}
        </button>
        <b>{left ? left + ' seconds' : 'Time is up. Finish your thought.'}</b>
      </div>
      {!report && <Dictation write={write} />}
      <textarea
        aria-label="Practice response"
        disabled={report}
        value={text}
        rows="6"
        maxLength={5000}
        onChange={(e) => write(e.target.value)}
        placeholder="Speak using dictation or type your answer here…"
      />
      <small>
        Practice checklist · 20 points for each text signal. This does not
        evaluate pronunciation, accuracy or fluency.
      </small>
      {report ? (
        <>
          {checks.map(([ok, s]) => (
            <div key={s} className={ok ? 'callout' : 'example'}>
              {ok ? '✓ ' : 'Try this · '}
              {s}
            </div>
          ))}
          <div className="example">
            <h4>Sample response</h4>
            <p>{prompt[2]}</p>
          </div>
          <div className="row">
            <button
              className="outline"
              onClick={() => {
                begin(0)
                clock(seconds)
                show(false)
              }}
            >
              Revise
            </button>
            <button
              className="primary"
              onClick={() =>
                finish(
                  checks.filter((c) => c[0]).length * 20,
                  'Checklist score. Practise again with a different example.',
                )
              }
            >
              Save score
            </button>
          </div>
        </>
      ) : (
        <button
          className="primary"
          disabled={count < 5}
          onClick={() => show(true)}
        >
          Review my answer
        </button>
      )}
    </div>
  )
}

export default function Social({ kind, title, back }) {
  const { user, refresh, notify, data } = usePrep()
  const [tier] = useState(
    () => data.adaptive.gameLevels[kind] ?? data.adaptive.index,
  )
  const [result, end] = useState(),
    [round, restart] = useState(0)
  const saving = useRef(false)
  async function finish(score, note) {
    if (saving.current) return
    saving.current = true
    end({ score, note })
    try {
      await post('game', { name: kind, score })
      await refresh()
    } catch (e) {
      notify(message(e))
    } finally {
      saving.current = false
    }
  }
  return (
    <section className="panel club stack">
      <div className="between">
        <button className="link" onClick={back}>
          <ArrowLeft size={16} /> All games
        </button>
        <b>{title}</b>
        <span className="tag">Best · {data.bests[kind] || 0}/100</span>
      </div>
      {result ? (
        <>
          <h2>Final score · {result.score}/100</h2>
          <p>{result.note}</p>
          <button
            className="primary"
            onClick={() => {
              end(null)
              restart(round + 1)
            }}
          >
            <RotateCcw size={15} /> Play again
          </button>
        </>
      ) : (
        <div key={round}>
          {kind === 'sudoku' ? (
            <Sudoku
              tier={tier}
              finish={finish}
              storage={'sudoku.v1.' + user.id}
            />
          ) : kind === 'nim' ? (
            <Nim tier={tier} finish={finish} />
          ) : kind === 'pitch' ? (
            <Pitch tier={tier} finish={finish} />
          ) : (
            <Dialogue tier={tier} kind={kind} finish={finish} />
          )}
        </div>
      )}
    </section>
  )
}
