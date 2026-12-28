import CoursePractice from './CoursePractice'
import Reading from './Reading'
import { Fragment, useState, useEffect } from 'react'
import {
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  Check,
  PlayCircle,
  Search,
  Code2,
  GraduationCap,
} from 'lucide-react'
import { usePrep, get, post, Title, message } from './shared'

// The catalogue is local. No course or video request is made before a link is opened.
const readings = {
  dsa: [
    'MIT · Introduction to Algorithms',
    'https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/',
  ],
  SQL: ['Harvard · CS50 SQL', 'https://cs50.harvard.edu/sql/'],
  Statistics: [
    'Khan Academy · Statistics and probability',
    'https://www.khanacademy.org/math/statistics-probability',
  ],
  APIs: [
    'MDN · HTTP reference',
    'https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference',
  ],
  'UI State': [
    'React · Managing state',
    'https://react.dev/learn/managing-state',
  ],
  LLD: [
    'Refactoring Guru · Design patterns',
    'https://refactoring.guru/design-patterns',
  ],
  'System Design': [
    'System Design Primer',
    'https://github.com/donnemartin/system-design-primer',
  ],
  'Bit Manipulation': [
    'CP Algorithms · Bit manipulation',
    'https://cp-algorithms.com/algebra/bit-manipulation.html',
  ],
}
const video = {
  dsa: ['Data structures from easy to advanced', 'RBSGKlAvoiM'],
  SQL: ['SQL database course', 'HXV3zeQKqGY'],
  Statistics: ['Statistics for data science', 'xxpc-HPKN28'],
  APIs: ['APIs for beginners', 'WXsD0ZgxjRw'],
  'UI State': ['Project-based React course', 'u6gSSpfsoOQ'],
  LLD: ['Design patterns · Strategy', 'v9ejT8FO-7I'],
  'System Design': [
    'ByteByteGo · System design channel',
    'https://www.youtube.com/channel/UCZgt6AzoyjslHTC9dz0UoTw',
  ],
  'Dynamic Programming': ['Dynamic programming workshop', 'oBt53YbR9Kk'],
  'Sliding Window': ['Sliding windows and two pointers', '0s6mAXjRoec'],
  'Bit Manipulation': ['Introduction to bit manipulation', 'v62IKeJtj0k'],
  Arrays: ['MIT · Algorithms and computation', 'ZA-tUyM_y7s'],
}
video['Two Pointers'] = video['Sliding Window']
const labs = {
  Arrays: [
    'prefix sum cumulative range',
    'Insert a leading zero into your prefix array. Then the sum from index i through j is P[j+1] − P[i], even when i is zero.',
    'For [2, −1, 6, 4] write the five prefix values. Check that the sum from index 1 through 3 is 9.',
  ],
  Hashing: [
    'hash map dictionary duplicate set',
    'Let the key describe what you need to look up. A set answers whether an item exists. A frequency map also tells you how many matching items arrived earlier.',
    'Count pairs adding to 4 in [2, 2, 2]. Look up the complement before incrementing the count. The three steps add 0, 1 and 2 pairs.',
  ],
  'Binary Search': [
    'lower bound bisect',
    'Use a half-open interval [lo, hi). Every index below lo fails the test, and every index at or above hi passes. Return lo when the interval becomes empty.',
    'Find the first value ≥ 5 in [1, 2, 5, 5, 8]. Test both a repeated boundary and the case where no value qualifies.',
  ],
  'Dynamic Programming': [
    'dp recurrence memoization knapsack',
    'Start with one sentence defining your state. List the legal last moves, give the base cases, and compute smaller dependencies first. Keep only the rows the next step needs.',
    'Try non-adjacent rewards [4, 9, 5, 4]. The running optima are 4, 9, 9, 13. Explain why the last 4 can join the 9.',
  ],
  Graphs: [
    'bfs dfs shortest path traversal',
    'In an unweighted graph a FIFO queue visits vertices in order of distance. Mark a vertex when you enqueue it to prevent duplicate entries from different parents.',
    'Connect A to B and C, then both to D. Run breadth-first search and record the first parent of D. Now add an edge from D back to A.',
  ],
  Stacks: [
    'lifo parentheses monotonic',
    'An unresolved item can wait on a stack until a later item answers it. If each index is pushed and popped at most once, the entire scan takes linear time.',
    'Find the next greater value for [3, 1, 4, 2]. The 4 resolves both 1 and 3. No later value resolves 4 or 2.',
  ],
  Queues: [
    'fifo deque scheduling',
    'The front serves the oldest item. A circular buffer reuses vacant slots by taking each index modulo capacity. Store a size to distinguish a full buffer from an empty one.',
    'With three slots, enqueue A, B, C. Remove A, insert D, then drain. Confirm the result B, C, D even after wraparound.',
  ],
  Sorting: [
    'merge sort comparison rank',
    'A stable sort retains original order among equal keys. That matters when jobs with the same priority should still run in arrival order.',
    'Sort jobs A₂, B₁, C₂ by ascending priority. Show how a stable merge preserves A before C.',
  ],
  Strings: [
    'text palindrome anagram run',
    'A run ends when the symbol changes or the input ends. Track the current run length separately from the best length so a short suffix cannot erase a better answer.',
    'Scan aaabcccc. Compare a run with a frequency count by testing aabaa as well.',
  ],
  SQL: [
    'database join group by query',
    'Define what a row represents before joining tables. Aggregate each many-side table to the intended key first. A LEFT JOIN preserves unmatched records, and COALESCE can turn a missing total into zero.',
    'An order of ₹200 has three items and two payments. Predict the six joined rows, then sketch a payment summary grouped by order ID.',
  ],
  APIs: [
    'http rest backend retry idempotency',
    'Use an operation key for a retryable write. Save its outcome atomically with the write. If the same key returns with a different payload, reject it instead of returning the previous result.',
    'Draw a timeline where the server commits a booking but the response is lost. Explain what the retry returns and how many bookings remain.',
  ],
  'UI State': [
    'react javascript frontend race',
    'Keep one source of truth for each value. Derive filtered results from the query and the data. Attach a version to each request so a late response cannot overwrite a newer selection.',
    'Search for “ca”, then “cat”. Make the shorter query return last and check which results stay visible.',
  ],
  Statistics: [
    'data analysis ml mean median variance',
    'The median depends on rank. The mean depends on every magnitude. Report a high percentile as well when a few slow requests matter to the customer.',
    'Compare [1, 2, 3, 4, 100] and [1, 2, 3, 4, 1000]. The median stays at 3. How far does the mean move?',
  ],
  LLD: [
    'low level design classes objects oop solid',
    'Separate the object that owns a rule from the caller that triggers it. Give changing behaviour a small interface. Start with one concrete use case and specify what must stay true after a failure.',
    'For a parking lot, separate the ticket, space assignment and pricing policy. Write a test for two vehicles trying to claim the last space.',
  ],
  'System Design': [
    'hld architecture cache scale distributed',
    'Estimate peak reads and writes before choosing components. Identify the source of truth, what can be cached and how stale each read can be. Walk through a failed write and its retry.',
    'For a short-link service with 1,000 reads and 10 writes per second, calculate database reads at a 95% cache hit rate. Decide how edits invalidate cached links.',
  ],
  'Sliding Window': [
    'substring interval subarray',
    'If shrinking restores validity, maintain counts as each boundary moves. For a longest valid window update the answer after repairing it. For a count of valid subarrays add the number of allowed starts.',
    'Trace [1, 2, 1, 3] with no repeated symbols. When 1 repeats, move the left edge past its first occurrence. The best length is 3.',
  ],
  'Two Pointers': [
    'pairs sorted palindrome',
    'For a sorted pair sum, if the smallest plus the largest is too small, no partner can rescue the smallest. This justifies moving one boundary and leaves the remaining candidates intact.',
    'Try target 10 in [1, 2, 4, 8]. List the pairs you can safely rule out after testing (1, 8).',
  ],
  Trees: [
    'bst recursion postorder depth',
    'Give the recursive function one precise return value. A path continuing through a parent may use one child. A path ending at this node may combine results from both children.',
    'Draw a root of 3 with leaves 4 and 7. Compare the best downward path with the best path between leaves.',
  ],
  'Linked Lists': [
    'cycle floyd slow fast pointer',
    'Advance one pointer once and another twice. After both enter a cycle the fast pointer gains one step on every move. Reaching a null link establishes that there is no cycle.',
    'Trace next indices [1, 2, 3, 1] from 0. Identify the entry, meeting point and cycle length.',
  ],
  Greedy: [
    'exchange scheduling intervals',
    'Prove the first choice is safe by replacing the first step of an optimal answer without making the rest worse. Look for a counterexample to a tempting alternative.',
    'Compare intervals [0, 9), [1, 3), [3, 6), [6, 8). Contrast choosing the earliest start with choosing the earliest finish.',
  ],
  'Bit Manipulation': [
    'bitmask xor and or binary',
    'For each bit, split the values into those with a zero and those with a one. Each pair drawn across groups differs at that bit, so its total contribution is zeros × ones.',
    'Write 1, 2, 3 as 01, 10, 11. Both columns contribute 2, giving a total Hamming distance of 4.',
  ],
}
function readingFor(name, area) {
  const guide = readings[name] || (area === 'Coding' ? readings.dsa : null)
  const film = video[name] || (area === 'Coding' ? video.dsa : null)
  return (
    <div className="extraLinks">
      {guide && (
        <a href={guide[1]} target="_blank" rel="noopener noreferrer">
          <BookOpen size={18} />
          <span>
            <small>Course or guide</small>
            {guide[0]}
          </span>
          <ArrowUpRight size={16} />
        </a>
      )}
      <a
        target="_blank"
        rel="noopener noreferrer"
        href={
          !film
            ? 'https://www.youtube.com/results?search_query=' +
              encodeURIComponent(
                name + ' complete course in English for placements',
              )
            : film[1].startsWith('https')
              ? film[1]
              : 'https://www.youtube.com/watch?v=' + film[1]
        }
      >
        <PlayCircle size={18} />
        <span>
          <small>YouTube</small>
          {film ? film[0] : 'Search for ' + name + ' classes'}
        </span>
        <ArrowUpRight size={16} />
      </a>
    </div>
  )
}
function Project({ title, course, value, save }) {
  const { user, notify, refresh } = usePrep()
  const key = 'academy-project|' + user.id + '|' + title
  const [text, write] = useState(
      () => sessionStorage.getItem(key) ?? value ?? '',
    ),
    [busy, wait] = useState(false)
  async function submit() {
    try {
      wait(true)
      await post('course-project', { key: title, value: text })
      save(text.trim())
      write(text.trim())
      sessionStorage.removeItem(key)
      notify('Project saved to this account.')
      await refresh()
    } catch (e) {
      notify(message(e))
    } finally {
      wait(false)
    }
  }
  return (
    <>
      <h2>Course project</h2>
      <p>{course.project}</p>
      <div className="example">
        <h4>Self-review</h4>
        <p>
          State your decision, show one concrete example and test a boundary or
          failure. Name one change you would make after feedback.
        </p>
      </div>
      <label>
        Project notes
        <textarea
          rows="9"
          maxLength={5000}
          value={text}
          onChange={(e) => {
            sessionStorage.setItem(key, e.target.value)
            write(e.target.value)
          }}
          placeholder="Describe your approach, evidence and next iteration…"
        />
      </label>
      <small>
        {text.trim().length} characters · 60 minimum. Your project is
        self-reviewed.
      </small>
      <button
        className="primary"
        onClick={submit}
        disabled={busy || text.trim().length < 60 || text === value}
      >
        {busy ? 'Saving…' : value === text ? 'Project saved' : 'Save project'}
      </button>
    </>
  )
}
function Unit({ unit: u, done, onPass, title }) {
  const { go, notify, refresh } = usePrep()
  const [value, write] = useState(''),
    [result, mark] = useState(),
    [busy, wait] = useState(false)
  async function check(x) {
    if (!x.trim()) return
    try {
      wait(true)
      const r = await post(
        u.intro ? 'lesson' : 'unit',
        u.intro ? { item: title, answer: x } : { key: u.key, value: x },
      )
      mark({ ...r, answer: x })
      if (r.passed) {
        onPass()
        await refresh()
      }
    } catch (e) {
      notify(message(e))
    } finally {
      wait(false)
    }
  }
  return (
    <>
      <h2>{u.title}</h2>
      {u.reading ? (
        <Reading u={u} topic={title} />
      ) : (
        <>
          <p>{u.lesson}</p>
          <div className="example">
            <h4>Worked example</h4>
            <p>{u.sample}</p>
            {u.task && (
              <>
                <p>
                  <strong>Input</strong> [{u.values.join(', ')}]
                </p>
                <ol className="workedSteps">
                  {u.steps.map((s, i) => (
                    <li key={i}>
                      <span>
                        {s.reason}{' '}
                        {s.at.length > 0 ? '· index ' + s.at.join(', ') : ''}
                      </span>
                      <b>{s.state}</b>
                    </li>
                  ))}
                </ol>
                <strong>Output · {u.expected}</strong>
              </>
            )}
          </div>
        </>
      )}
      <div>
        <h4>Try it yourself</h4>
        <p>{u.apply}</p>
      </div>
      <hr />
      <h3>Checkpoint {done && '✓'}</h3>
      <p>{u.question}</p>
      {u.options.length ? (
        u.options.map((o) => (
          <button
            className={
              'outline option ' + (o === result?.answer ? 'picked' : '')
            }
            disabled={busy}
            onClick={() => check(o)}
            key={o}
          >
            {o}
          </button>
        ))
      ) : (
        <form
          className="between answerLine"
          onSubmit={(e) => {
            e.preventDefault()
            check(value)
          }}
        >
          <input
            aria-label="Integer answer"
            placeholder="Your answer"
            required
            type="number"
            step="1"
            value={value}
            onChange={(e) => write(e.target.value)}
          />
          <button className="primary" disabled={busy}>
            Check answer
          </button>
        </form>
      )}
      {result && (
        <div role="status" className={result.passed ? 'callout' : 'warn'}>
          <strong>
            {result.passed ? 'Correct. Progress saved.' : 'Try again.'}
          </strong>{' '}
          {result.explanation ||
            (!result.passed
              ? 'Review the example and try another answer.'
              : '')}
          {!result.passed && result.correct && (
            <details>
              <summary>Show answer</summary>
              {result.correct}
            </details>
          )}
        </div>
      )}
      {u.task && (
        <button className="outline" onClick={() => go('code', u.task)}>
          <Code2 size={16} />
          Solve {u.sample.split(' · ')[0]} in the lab
        </button>
      )}
      {['LLD', 'System Design'].includes(title) && (
        <button className="link" onClick={() => go('design', title + '|0')}>
          Open Design studio <ArrowRight size={16} />
        </button>
      )}
      {['Communication', 'Career Skills', 'Verbal Ability'].includes(title) && (
        <button className="link" onClick={() => go('games', 'pitch')}>
          Practise a spoken answer <ArrowRight size={16} />
        </button>
      )}
      {u.intro && (
        <button className="link" onClick={() => go('mocks', title)}>
          Open mock rounds <ArrowRight size={16} />
        </button>
      )}
    </>
  )
}
export default function Courses() {
  const { data: d, item } = usePrep()
  const [s, load] = useState(),
    [err, error] = useState(''),
    [query, search] = useState(''),
    [mode, filter] = useState('All'),
    [title, pick] = useState((item || '').split('|')[0]),
    [active, open] = useState(null)
  useEffect(() => {
    let live = true
    get('academy')
      .then((r) => {
        if (live) load(r)
      })
      .catch((e) => {
        if (live) error(message(e))
      })
    return () => {
      live = false
    }
  }, [])
  if (!s)
    return (
      <section className="panel">
        {err || 'Opening your course library…'}
      </section>
    )
  const invited = d.event?.topics || [],
    track = d.coursesByRole[d.role] || []
  const extra =
    {
      'Data Analyst': ['Statistics', 'SQL', 'DBMS'],
      'ML Engineer': ['Machine Learning', 'Statistics'],
      'Backend Engineer': ['System Design', 'APIs', 'DBMS'],
      'Software Engineer': ['LLD', 'System Design', 'Operating Systems'],
      'Frontend Engineer': ['UI State', 'Testing and Delivery'],
      'Full Stack Engineer': ['APIs', 'UI State', 'System Design'],
      'QA Engineer': ['Testing and Delivery'],
      'DevOps Engineer': ['Computer Networks', 'Operating Systems'],
    }[d.role] || []
  const recommended = [
    ...new Set([
      ...invited,
      ...d.weak,
      ...d.preferences.interests,
      ...extra,
      ...track,
      'Communication',
      'Quantitative Aptitude',
    ]),
  ]
  const all = [...new Set([...recommended, ...Object.keys(s.courses)])].filter(
    (t) => s.courses[t],
  )
  const done = new Set([...s.passed, ...d.completed.map((t) => t + '|basics')])
  const catalog = Object.fromEntries(
    all.map((t) => {
      const c = s.courses[t],
        intro = d.lessons.find((x) => x.topic === t)
      let units = [
        ...c.units.filter((u) => u.reading),
        ...c.units.filter((u) => !u.reading),
      ]
      if (intro)
        units = [
          ...units.filter((u) => u.reading),
          {
            intro: true,
            key: t + '|basics',
            title: intro.title,
            lesson: intro.body + ' ' + (labs[t]?.[1] || ''),
            sample: intro.example,
            apply: labs[t]?.[2],
            question: intro.question,
            options: intro.options,
          },
          ...units.filter((u) => !u.reading),
        ]
      const count = units.filter((u) => done.has(u.key)).length
      return [
        t,
        {
          ...c,
          units,
          count,
          finished: count === units.length && !!s.projects[t],
        },
      ]
    }),
  )
  const reason = (t) =>
    invited.includes(t)
      ? 'Invitation'
      : d.weak.includes(t)
        ? 'Focus'
        : track.includes(t) || extra.includes(t)
          ? 'Role'
          : d.preferences.interests.includes(t)
            ? 'Interest'
            : ''
  function move(i) {
    open(i)
    window.scrollTo(0, 0)
  }
  function enter(t, index = null) {
    pick(t)
    move(index)
  }
  const match = (...fields) =>
    query
      .trim()
      .toLowerCase()
      .split(/\s+/)
      .every((w) => fields.join(' ').toLowerCase().includes(w))
  if (title && catalog[title]) {
    const c = catalog[title],
      list = c.units,
      next = list.findIndex((u) => !done.has(u.key)),
      fromLab = list.findIndex((row) => row.key === item),
      i = active ?? (fromLab >= 0 ? fromLab : next < 0 ? list.length : next),
      u = list[i]
    return (
      <>
        <button className="link crumb" onClick={() => enter('')}>
          ← All courses
        </button>
        <Title
          kicker={c.area + ' · ' + (reason(title) || 'Independent study')}
          title={title}
          desc={
            c.count +
            ' of ' +
            list.length +
            ' modules done · ' +
            (s.projects[title] ? 'Project saved' : 'Project remaining')
          }
        >
          <span className="tag">
            {c.finished
              ? 'Complete'
              : Math.floor(
                  (100 * (c.count + Number(!!s.projects[title]))) /
                    (list.length + 1),
                ) + '%'}
          </span>
        </Title>
        <CoursePractice key={title} topic={title} list={list} move={move} />
        <div className="reader shelf">
          <aside className="panel list courseList">
            <div className="shelfTitle">Course outline</div>
            {list.map((row, j) => (
              <Fragment key={row.key}>
                {row.reading && j === 0 && (
                  <div className="unitGroup">Read &amp; understand</div>
                )}
                {!row.reading && j > 0 && list[j - 1].reading && (
                  <div className="unitGroup">Guided practice</div>
                )}
                <button
                  aria-current={i === j ? 'step' : undefined}
                  key={row.key}
                  className={i === j ? 'active' : ''}
                  onClick={() => move(j)}
                >
                  <span>
                    {j + 1}. {row.title}
                  </span>
                  {done.has(row.key) && <Check size={15} />}
                </button>
              </Fragment>
            ))}
            <button
              className={!u ? 'active' : ''}
              onClick={() => move(list.length)}
            >
              Course project {s.projects[title] ? '✓' : ''}
            </button>
          </aside>
          <section className="panel article courseContent">
            <div className="between">
              <div className="eyebrow">
                {u
                  ? (u.reading ? 'Lesson ' : 'Module ') +
                    (i + 1) +
                    ' / ' +
                    list.length
                  : 'Apply your skills'}
              </div>
              {u?.level && (
                <span className={'level ' + u.level}>{u.level}</span>
              )}
            </div>
            {u ? (
              <Unit
                key={u.key}
                unit={u}
                title={title}
                done={done.has(u.key)}
                onPass={() => {
                  open(i)
                  load((prev) => ({
                    ...prev,
                    passed: [...new Set([...prev.passed, u.key])],
                  }))
                }}
              />
            ) : (
              <Project
                key={title}
                title={title}
                course={c}
                value={s.projects[title]}
                save={(text) =>
                  load((prev) => ({
                    ...prev,
                    projects: { ...prev.projects, [title]: text },
                  }))
                }
              />
            )}
            <div className="between">
              <button
                disabled={i === 0}
                className="outline"
                onClick={() => move(i - 1)}
              >
                Previous
              </button>
              {u ? (
                <button className="primary" onClick={() => move(i + 1)}>
                  {i + 1 === list.length ? 'Course project' : 'Next module'}{' '}
                  <ArrowRight size={16} />
                </button>
              ) : (
                <button
                  className="primary"
                  onClick={() => (next < 0 ? enter('') : move(next))}
                >
                  {next < 0 ? 'All courses' : 'First unfinished module'}
                </button>
              )}
            </div>
            {readingFor(title, c.area)}
          </section>
        </div>
      </>
    )
  }
  const list = all.filter(
    (t) =>
      (mode === 'All' ||
        (mode === 'Recommended' && recommended.includes(t)) ||
        (mode === 'In progress' && catalog[t].count && !catalog[t].finished) ||
        mode === catalog[t].area) &&
      match(
        t,
        catalog[t].area,
        ...catalog[t].units.map((u) =>
          [u.title, u.lesson, u.concept, u.sample].join(' '),
        ),
        ...(labs[t] || []),
      ),
  )
  const focus =
    all.find((t) => catalog[t].count && !catalog[t].finished) ||
    all.find((t) => !catalog[t].finished) ||
    all[0]
  const total = all.reduce((n, t) => n + catalog[t].units.length, 0)
  return (
    <>
      <Title
        kicker={d.role}
        title="Courses"
        desc={
          all.length +
          ' courses · ' +
          total +
          ' modules with practice and projects'
        }
      >
        <span className="tag">
          <GraduationCap size={16} />
          {all.filter((t) => catalog[t].finished).length} completed
        </span>
      </Title>
      {!query && mode === 'All' && (
        <div className="topicSummary">
          <div>
            <span className="eyebrow">
              {catalog[focus].count
                ? 'Continue learning'
                : 'Recommended for you'}
            </span>
            <h2>{focus}</h2>
            <small>
              {catalog[focus].units.find((u) => !done.has(u.key))?.title ||
                'Course project'}
            </small>
          </div>
          <button className="primary" onClick={() => enter(focus)}>
            Open course <ArrowRight size={16} />
          </button>
        </div>
      )}
      <div className="libraryBar">
        <label>
          <Search size={17} />
          <input
            type="search"
            aria-label="Find courses"
            placeholder="Search courses and modules"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
        </label>
      </div>
      <div className="chips courseTabs">
        {[
          'All',
          'Recommended',
          'In progress',
          'Coding',
          'Design',
          'CS Core',
          'Aptitude',
          'Communication',
          'Engineering',
          'Data',
        ].map((k) => (
          <button
            key={k}
            className={mode === k ? 'active' : ''}
            onClick={() => filter(k)}
          >
            {k}
          </button>
        ))}
      </div>
      <div className="courseGrid courseList">
        {list.map((t) => {
          const c = catalog[t],
            byTitle = c.units.findIndex((u) => match(u.title)),
            hit =
              !query.trim() || query.trim().toLowerCase() === t.toLowerCase()
                ? -1
                : byTitle >= 0
                  ? byTitle
                  : c.units.findIndex((u) =>
                      match(u.title, u.lesson, u.sample, u.concept),
                    )
          return (
            <button
              className="panel learningCard"
              key={t}
              aria-label={t}
              onClick={() => enter(t, hit >= 0 ? hit : null)}
            >
              <div className="between">
                <span className="eyebrow">{c.area}</span>
                <small>{reason(t)}</small>
              </div>
              <h3>{t}</h3>
              <p>
                {(hit >= 0 ? [c.units[hit]] : c.units.slice(0, 3))
                  .map((u) => u.title)
                  .join(' · ')}
              </p>
              <progress
                value={c.count + Number(!!s.projects[t])}
                max={c.units.length + 1}
              />
              <div className="between">
                <small>
                  {c.finished
                    ? 'Complete'
                    : c.count + ' / ' + c.units.length + ' modules'}
                </small>
                <ArrowRight size={17} />
              </div>
            </button>
          )
        })}
      </div>
      {!list.length && (
        <div className="panel">
          No matches in this view.{' '}
          <button
            className="link"
            onClick={() => {
              search('')
              filter('All')
            }}
          >
            Reset filters
          </button>
        </div>
      )}
    </>
  )
}
