import Social from './Social'
import {
  Grid3X3,
  MessagesSquare,
  AudioLines,
  Mic,
  CircleDot,
} from 'lucide-react'
import { useState, useEffect, useRef } from 'react'
import {
  Crosshair,
  Layers,
  Route,
  RotateCcw,
  ArrowRight,
  Flag,
  Network,
  PanelsTopLeft,
  Trophy,
  Undo2,
  ChevronLeft,
  Star,
} from 'lucide-react'
import { usePrep, post, Title, message, Icon } from './shared'
import { puzzle, neighbours } from './puzzles'
const cards = [
  [
    'route',
    Route,
    'Route Relay',
    'Graphs',
    'Steer a courier around roadblocks. Reach the flag in the fewest moves.',
  ],
  [
    'heap',
    Network,
    'Heap Rescue',
    'Trees',
    'Restore the min-heap by swapping the overloaded root down the tree.',
  ],
  [
    'window',
    PanelsTopLeft,
    'Power Window',
    'Sliding Window',
    'Find the stretch with the highest energy before the window grows.',
  ],
  [
    'search',
    Crosshair,
    'Binary Hunt',
    'Binary Search',
    'Probe a sorted sequence. Find the hidden target in four moves.',
  ],
  [
    'stack',
    Layers,
    'Stack Sprint',
    'Stacks',
    'Follow the pushes and pops. Which item survives on top?',
  ],
  [
    'trace',
    Flag,
    'Algorithm Quest',
    'Coding lab',
    'Play a visual solution step by step and predict how the state changes.',
  ],
  [
    'sudoku',
    Grid3X3,
    'Sudoku',
    'Logic',
    'Fill a unique grid at three difficulty levels. Resume your saved puzzle or try a new board.',
  ],
  [
    'nim',
    CircleDot,
    'Nim',
    'Strategy',
    'Take the last stone against a computer opponent. Learn how the XOR strategy works.',
  ],
  [
    'pitch',
    Mic,
    'Pitch Practice',
    'Speaking',
    'Give a short project pitch, then revise it with a five-point clarity checklist.',
  ],
  [
    'listen',
    AudioLines,
    'Listening Lab',
    'Listening',
    'Hear a team update and spot the deadline, condition or next action.',
  ],
  [
    'brief',
    MessagesSquare,
    'Reply Challenge',
    'Writing',
    'Choose a professional reply to a tricky situation and see why it works.',
  ],
]
const bonus = cards.slice(6).map((c) => c[0])
function Cover({ type }) {
  return (
    <svg
      className={'gameCover ' + type}
      viewBox="0 0 280 105"
      aria-hidden="true"
    >
      {type === 'route' ? (
        <>
          <path
            d="M52 73H98V31H180V73H228"
            stroke="#cdc4ff"
            strokeWidth="4"
            strokeDasharray="7 5"
            fill="none"
          />
          {[
            [52, 73],
            [98, 31],
            [180, 73],
            [228, 73],
          ].map(([x, y], i) => (
            <circle
              key={x}
              cx={x}
              cy={y}
              r={i === 3 ? 12 : 9}
              fill={i === 3 ? '#d1fc78' : '#9c8cff'}
              stroke="#fff"
              strokeWidth="2"
            />
          ))}
          <path
            d="M228 72V25l25 9-25 10"
            fill="#d1fc78"
            stroke="#d1fc78"
            strokeWidth="3"
          />
        </>
      ) : type === 'heap' ? (
        <>
          <path
            d="M53 85L82 52L112 85M82 52L140 20L198 52M168 85L198 52L227 85"
            fill="none"
            stroke="#c2b9fb"
            strokeWidth="3"
          />
          {[
            [53, 85],
            [112, 85],
            [168, 85],
            [227, 85],
            [82, 52],
            [198, 52],
            [140, 20],
          ].map(([x, y], i) => (
            <circle
              key={i}
              cx={x}
              cy={y}
              r={i === 6 ? 15 : 10}
              fill={i === 6 ? '#d1fc78' : '#b7abff'}
            />
          ))}
        </>
      ) : (
        <>
          {[21, 37, 27, 61, 46, 32, 55, 20].map((h, i) => (
            <rect
              key={i}
              x={40 + i * 26}
              y={85 - h}
              width="18"
              height={h}
              rx="5"
              fill={i >= 3 && i <= 5 ? '#d1fc78' : '#a69bf7'}
            />
          ))}
          <rect
            x="114"
            y="15"
            width="78"
            height="76"
            rx="9"
            fill="none"
            stroke="#eeeaff"
            strokeWidth="2"
          />
        </>
      )}
    </svg>
  )
}
export default function Games() {
  const { data, refresh, notify, go, item } = usePrep()
  const [game, choose] = useState(bonus.includes(item) ? item : ''),
    [p, set] = useState({}),
    [hint, show] = useState(''),
    [round, next] = useState(1),
    [points, score] = useState(0),
    [done, finish] = useState(false),
    [combo, chain] = useState(0),
    [best, remember] = useState(0)
  const board = useRef()
  const info = cards.find((c) => c[0] === game)
  useEffect(() => {
    if (game) board.current?.scrollIntoView({ block: 'start' })
  }, [game])
  function start(k) {
    if (k === 'trace') return go('code')
    choose(k)
    if (bonus.includes(k)) return
    set(puzzle(k))
    show('')
    next(1)
    score(0)
    finish(false)
    chain(0)
    remember(data.bests[k] || 0)
  }
  async function award(earned, why) {
    const total = points + earned
    score(total)
    show(why + '  +' + earned + ' points')
    chain(earned === 20 ? combo + 1 : 0)
    if (round === 5) {
      finish(true)
      if (total)
        try {
          await post('game', { name: game, score: total })
          await refresh()
        } catch (e) {
          notify(message(e))
        }
    } else {
      set(puzzle(game, round + 1))
      next(round + 1)
    }
  }
  function play(i) {
    if (done) return
    if (game === 'search') {
      if (p.key === i)
        return award(
          Math.max(2, 20 - Math.max(0, p.moves - 3) * 4),
          'Found in ' + (p.moves + 1) + ' probes.',
        )
      set({
        ...p,
        lo: i < p.key ? i + 1 : p.lo,
        hi: i > p.key ? i - 1 : p.hi,
        moves: p.moves + 1,
        seen: [...p.seen, i],
      })
      return show(
        p.list[i] +
          (i < p.key
            ? ' is too low. Keep the right half.'
            : ' is too high. Keep the left half.'),
      )
    }
    if (game === 'stack')
      return award(
        i === p.answer ? 20 : 0,
        i === p.answer
          ? 'Correct!'
          : 'The top was ' + p.answer + '. Pop removes the most recent push.',
      )
    if (game === 'route') {
      if (!neighbours(p.path.at(-1), p.w).includes(i) || p.rocks.includes(i))
        return
      const path = [...p.path, i]
      if (i === p.w * p.w - 1) {
        const cost = path.length - 1
        return award(
          Math.max(4, 20 - 2 * (cost - p.best)),
          cost + ' moves. Shortest path · ' + p.best + '.',
        )
      }
      set({ ...p, path })
      return show('')
    }
    if (game === 'heap') {
      const list = [...p.list],
        pos = p.pos
      const min = Math.min(list[pos * 2 + 1], list[pos * 2 + 2])
      if ((i !== pos * 2 + 1 && i !== pos * 2 + 2) || list[i] !== min) {
        set({ ...p, mistakes: p.mistakes + 1 })
        return show('Choose the smaller child directly below the lime node.')
      }
      ;[list[i], list[pos]] = [list[pos], list[i]]
      if (i * 2 + 1 >= list.length)
        return award(
          Math.max(4, 20 - 4 * p.mistakes),
          'Heap repaired. Each parent is at most its children.',
        )
      set({ ...p, list, pos: i })
      return show('Good swap. Continue down the same branch.')
    }
    if (game === 'window') {
      const right = p.sums[i] === p.answer,
        first = p.sums.indexOf(p.answer)
      return award(
        right ? 20 : 0,
        (right ? 'Exactly! ' : 'You got ' + p.sums[i] + '. ') +
          'Best window · [' +
          p.list.slice(first, first + p.size).join(', ') +
          '] = ' +
          p.answer +
          '.',
      )
    }
  }
  const suggested =
    cards.find((x) => data.weak.includes(x[3])) ||
    cards[(Number(data.today.slice(-2)) + data.streak) % cards.length]
  if (bonus.includes(game))
    return <Social kind={game} title={info[2]} back={() => choose('')} />
  const medals = cards.filter(([k]) => data.bests[k] >= 80).length
  return (
    <>
      <Title
        kicker="Practice arcade"
        title="Skill games"
        desc="Logic, coding and communication practice. Earn a star at 80 points."
      >
        <span className="tag">
          <Star size={15} />
          {medals} / {cards.length} stars
        </span>
      </Title>
      {!game ? (
        <>
          <div className="topicSummary">
            <div>
              <span className="eyebrow">
                {data.weak.includes(suggested[3])
                  ? 'Focus topic'
                  : 'Daily pick'}{' '}
                · {suggested[3]}
              </span>
              <h2>{suggested[2]}</h2>
              <small>{suggested[4]}</small>
            </div>
            <button className="primary" onClick={() => start(suggested[0])}>
              Start challenge <ArrowRight size={16} />
            </button>
          </div>
          <div className="games arcade">
            {cards.map(([k, I, t, topic, desc], idx) => (
              <button
                key={k}
                className={'panel round gameCard card-' + k}
                onClick={() => start(k)}
              >
                {idx < 3 ? (
                  <Cover type={k} />
                ) : (
                  <Icon icon={I} tone={['sky', 'lilac', 'mint'][idx % 3]} />
                )}
                <div className="between">
                  <small>{topic}</small>
                  <small>
                    {data.bests[k] >= 80 ? '★ ' : ''}Best · {data.bests[k] || 0}
                    /100
                  </small>
                </div>
                <h3>{t}</h3>
                <p>{desc}</p>
                <span className="link">
                  {k === 'trace' ? 'Choose problem' : 'Play now'}{' '}
                  <ArrowRight size={15} />
                </span>
              </button>
            ))}
          </div>
        </>
      ) : (
        <section className="panel board" ref={board}>
          <div className="between">
            <button className="link" onClick={() => choose('')}>
              <ChevronLeft size={16} />
              All games
            </button>
            <strong>{info[2]}</strong>
            <span className="tag">{points} pts</span>
          </div>
          <div className="roundTrack">
            {[1, 2, 3, 4, 5].map((i) => (
              <i
                key={i}
                className={
                  i < round || done ? 'won' : i === round ? 'turn' : ''
                }
              />
            ))}
          </div>
          {!done && (
            <div className="between">
              <strong>Round {round} / 5</strong>
              <small>Perfect rounds in a row · {combo}</small>
            </div>
          )}
          {done ? (
            <>
              <Trophy className="trophy" size={52} />
              <h2>Final score · {points}/100</h2>
              <p>
                {points > best ? 'New personal best! ' : ''}
                {points >= 80
                  ? 'You earned a star.'
                  : 'Try for 80 to earn a star.'}
              </p>
              <div className="row gameActions">
                <button className="primary" onClick={() => start(game)}>
                  <RotateCcw size={16} />
                  Play again
                </button>
                <button className="outline" onClick={() => go('code', info[3])}>
                  Try {info[3]} in the lab
                </button>
              </div>
            </>
          ) : game === 'route' ? (
            <>
              <h2>Reach the flag</h2>
              <p>
                Move one square at a time. Avoid walls. The shortest route takes{' '}
                {p.best} moves.
              </p>
              <div className="routeGrid" style={{ '--size': p.w }}>
                {Array.from({ length: p.w * p.w }, (_, i) => {
                  const pos = p.path.at(-1),
                    wall = p.rocks.includes(i),
                    legal = neighbours(pos, p.w).includes(i) && !wall
                  return (
                    <button
                      aria-label={'Cell ' + (i + 1)}
                      key={i}
                      disabled={!legal}
                      className={
                        wall
                          ? 'wall'
                          : i === pos
                            ? 'here'
                            : p.path.includes(i)
                              ? 'past'
                              : ''
                      }
                      onClick={() => play(i)}
                    >
                      {i === pos ? (
                        '◆'
                      ) : i === p.w * p.w - 1 ? (
                        <Flag size={21} />
                      ) : legal ? (
                        '·'
                      ) : (
                        ''
                      )}
                    </button>
                  )
                })}
              </div>
              <div className="row gameActions">
                <b>{p.path.length - 1} moves</b>
                <button
                  className="outline"
                  disabled={p.path.length === 1}
                  onClick={() => set({ ...p, path: p.path.slice(0, -1) })}
                >
                  <Undo2 size={16} />
                  Undo
                </button>
              </div>
            </>
          ) : game === 'heap' ? (
            <>
              <h2>Restore the min-heap</h2>
              <p>
                Click the smaller child of the lime node until the heap is
                valid. A wrong swap costs four points.
              </p>
              <div className="heapTree">
                {[0, 1, 2, 3]
                  .slice(0, p.list.length === 7 ? 3 : 4)
                  .map((depth) => (
                    <div key={depth}>
                      {p.list
                        .slice(2 ** depth - 1, 2 ** (depth + 1) - 1)
                        .map((n, j) => {
                          const i = 2 ** depth - 1 + j
                          return (
                            <span key={i}>
                              <button
                                aria-label={'Node ' + (i + 1) + ' value ' + n}
                                className={
                                  i === p.pos
                                    ? 'current'
                                    : (i - 1) >> 1 === p.pos
                                      ? 'candidate'
                                      : ''
                                }
                                onClick={() => play(i)}
                              >
                                {n}
                              </button>
                            </span>
                          )
                        })}
                    </div>
                  ))}
              </div>
            </>
          ) : game === 'window' ? (
            <>
              <h2>Pick the highest sum</h2>
              <p>
                Choose the first tile of a window of {p.size} consecutive
                values. Slide the window by subtracting the old left value and
                adding the new right one.
              </p>
              <div className="windowStrip">
                {p.list.map((v, i) => (
                  <button
                    key={i}
                    aria-label={'Start ' + (i + 1) + ' value ' + v}
                    disabled={i >= p.sums.length}
                    onMouseEnter={() => set({ ...p, hover: i })}
                    onFocus={() => set({ ...p, hover: i })}
                    className={
                      i >= (p.hover || 0) && i < (p.hover || 0) + p.size
                        ? 'segment'
                        : ''
                    }
                    onClick={() => play(i)}
                  >
                    {v}
                  </button>
                ))}
              </div>
              <small>
                Violet indicates the preview. Click a starting tile to lock it
                in.
              </small>
            </>
          ) : game === 'search' ? (
            <>
              <h2>Find {p.list[p.key]}</h2>
              <p>
                Probe the middle of the remaining range. Probe {p.moves + 1}
              </p>
              <div className="tiles">
                {p.list.map((x, i) => (
                  <button
                    key={i}
                    aria-label={'Probe ' + (i + 1)}
                    disabled={i < p.lo || i > p.hi}
                    onClick={() => play(i)}
                  >
                    {p.seen.includes(i) ? x : i < p.lo || i > p.hi ? '·' : '?'}
                  </button>
                ))}
              </div>
              <small>
                Numbers are sorted. The best strategy takes at most four moves.
              </small>
            </>
          ) : (
            <>
              <h2>What’s on top?</h2>
              <div className="chips">
                {p.ops.map((op, i) => (
                  <span className="tag" key={i}>
                    {op}
                  </span>
                ))}
              </div>
              <div className="tiles">
                {Array.from({ length: 9 }, (_, i) => (
                  <button key={i} onClick={() => play(i + 1)}>
                    {i + 1}
                  </button>
                ))}
              </div>
            </>
          )}
          {hint && (
            <div className="callout" role="status">
              {hint}
            </div>
          )}
        </section>
      )}
    </>
  )
}
