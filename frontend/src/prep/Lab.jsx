import { useRef, useEffect } from 'react'
import MyProblems from './MyProblems'
import { createCompiler } from './localCpp'
import TraceGraph from './TraceGraph'
import CodeQuiz from './CodeQuiz'
import { useState, lazy, Suspense } from 'react'
import {
  ArrowLeft,
  Layers3,
  Braces,
  Brackets,
  TextCursorInput,
  ListTree,
  Network,
  Layers,
  ArrowLeftRight,
  Waypoints,
  CaseSensitive,
  Hash,
  Search,
  PanelsTopLeft,
  GitBranch,
  Binary,
  Calculator,
  Route,
  ChartNoAxesColumn,
  Copy,
  Shuffle,
  ChevronRight,
  Lightbulb,
} from 'lucide-react'
const SourceEditor = lazy(() => import('./SourceEditor'))
const icons = {
  Arrays: Brackets,
  Hashing: Hash,
  'Binary Search': Search,
  'Dynamic Programming': Layers3,
  Graphs: Network,
  Stacks: Layers,
  Queues: ArrowLeftRight,
  Strings: CaseSensitive,
  Sorting: Shuffle,
  'Sliding Window': PanelsTopLeft,
  Trees: ListTree,
  'Linked Lists': GitBranch,
  'Bit Manipulation': Binary,
  'Two Pointers': Waypoints,
  Greedy: Lightbulb,
  'Number Theory': Calculator,
  Backtracking: Route,
  'Heaps and Ranges': ChartNoAxesColumn,
}
const levels = ['Easy', 'Medium', 'Hard']
import {
  Play,
  Send,
  Gamepad2,
  RotateCcw,
  ArrowRight,
  Check,
} from 'lucide-react'
import { post, usePrep, Title, message } from './shared'
const starters = {
  JavaScript:
    'const n = Number(readline())\nconst a = readline().split(" ").map(Number)\n\n// Write your solution. Use trace(value) to save a step.\nlet answer = 0\nprint(answer)',
  Python:
    'n=int(input())\na=list(map(int,input().split()))\n\n# Write your solution\nprint(0)',
  'C++':
    '#include <iostream>\n#include <vector>\nusing namespace std;\nint main(){\n    int n;cin>>n;\n    vector<int> a(n);\n    for(int &x:a)cin>>x;\n    // Compute your answer here.\n    long long answer = 0;\n    cout << answer << "\\n";\n    return 0;\n}',
  Java: 'import java.util.*;\npublic class Main {\n    public static void main(String[] args){\n        Scanner sc=new Scanner(System.in);\n        int n=sc.nextInt();\n        int[] a=new int[n];\n        for(int i=0;i<n;i++)a[i]=sc.nextInt();\n        System.out.println(0);\n    }\n}',
  C: '#include <stdio.h>\nint main(void){\n    int n;scanf("%d",&n);\n    int a[n];\n    for(int i=0;i<n;i++)scanf("%d",&a[i]);\n    printf("0");\n}',
  Go: 'package main\nimport "fmt"\nfunc main(){\n    var n int\n    fmt.Scan(&n)\n    a:=make([]int,n)\n    for i:=range a {fmt.Scan(&a[i])}\n    fmt.Println(0)\n}',
  Ruby: 'n = gets.to_i\na = gets.split.map(&:to_i)\nputs 0',
  Rust: 'use std::io::{self, Read};\nfn main(){\n    let mut s=String::new();\n    io::stdin().read_to_string(&mut s).unwrap();\n    let a:Vec<i64>=s.split_whitespace().skip(1).map(|v|v.parse().unwrap()).collect();\n    println!("0");\n}',
  TypeScript:
    'declare function require(name:string):any;\nconst a:number[] = require("fs").readFileSync(0,"utf8").trim().split(/\\s+/).slice(1).map(Number);\nconsole.log(0);',
  'C#': 'using System;\nclass MainClass {static void Main(){\nint n=int.Parse(Console.ReadLine());\nint[] a=Array.ConvertAll(Console.ReadLine().Split(),int.Parse);\nConsole.WriteLine(0);\n}}',
  Kotlin:
    'fun main(){\n val n=readLine()!!.toInt()\n val a=readLine()!!.split(" ").map{it.toInt()}\n println(0)\n}',
  PHP: '<?php\n$n = intval(fgets(STDIN));\n$a = array_map("intval",explode(" ",trim(fgets(STDIN))));\necho 0;',
  Swift:
    'let n = Int(readLine()!)!\nlet a = readLine()!.split(separator:" ").map {Int($0)!}\nprint(0)',
  Scala:
    'object Main extends App {\n val n=scala.io.StdIn.readInt()\n val a=scala.io.StdIn.readLine().split(" ").map(_.toInt)\n println(0)\n}',
}
function Replay({ values }) {
  const [i, set] = useState(0),
    [guess, write] = useState(''),
    [miss, show] = useState(false)
  const step = values[i]
  return (
    <div className="example stack">
      <h4>Your program · Trace replay</h4>
      <p>
        {values.slice(0, i).join(' → ') || 'Predict the first recorded value.'}
      </p>
      {step !== undefined ? (
        <form
          className="form"
          onSubmit={(e) => {
            e.preventDefault()
            if (guess === step) {
              set(i + 1)
              write('')
              show(false)
            } else show(true)
          }}
        >
          <label>
            Value at trace {i + 1} of {values.length}
            <input value={guess} onChange={(e) => write(e.target.value)} />
          </label>
          {miss && (
            <small>Actual value was {step}. Try entering that value.</small>
          )}
          <div className="between">
            <button
              className="link"
              type="button"
              onClick={() => {
                set(i + 1)
                write('')
                show(false)
              }}
            >
              Reveal
            </button>
            <button className="outline">Predict</button>
          </div>
        </form>
      ) : (
        <small>
          Trace complete. Compare the sequence to the reference strategy.
        </small>
      )}
    </div>
  )
}
function Walk({ task: t, result: r, code, language }) {
  const { refresh, notify } = usePrep(),
    [step, set] = useState(0),
    [guess, write] = useState(''),
    [hint, show] = useState(''),
    [miss, mark] = useState(0),
    [last, explain] = useState(null)
  const [revealed, reveal] = useState(false),
    [skipped, skip] = useState(false)
  const solution = useRef(null)
  useEffect(() => {
    if (revealed)
      solution.current?.scrollIntoView({ block: 'start', behavior: 'smooth' })
  }, [revealed])
  const steps = r.steps,
    s = steps[step]
  async function check(e) {
    e.preventDefault()
    if (!guess.trim() || Number(guess) !== Number(s.state)) {
      mark(miss + 1)
      show('Try again. ' + s.reason)
      return
    }
    explain(null)
    write('')
    set(step + 1)
    show('')
    if (!skipped && step === steps.length - 1) {
      try {
        await post('game', {
          name: 'trace',
          score: Math.max(10, 100 - miss * 10),
        })
        await refresh()
      } catch (e) {
        notify(message(e))
      }
    }
  }
  return (
    <section
      id="quest"
      ref={(node) => {
        if (node && !node.dataset.seen) {
          node.dataset.seen = 'yes'
          node.scrollIntoView({ behavior: 'smooth', block: 'start' })
        }
      }}
      className="panel article"
    >
      <div className="between">
        <h3>Algorithm quest</h3>
        <span className="tag">
          {s ? 'Step ' + (step + 1) + ' / ' + steps.length : 'Complete'}
        </span>
      </div>
      {r.error && <div className="warn">{r.error}</div>}
      {r.stdout != null && (
        <p>
          Your sample output was <b>{r.stdout.trim() || '(empty)'}</b>. The
          sample expects <b>{t.expected}</b>.
        </p>
      )}
      {r.frames?.length > 0 ? (
        <Replay values={r.frames} />
      ) : (
        <small>
          Add trace(value) in JavaScript or print lines starting with TRACE: in
          other languages. Submit to replay up to 40 values from your sample
          run.
        </small>
      )}

      {r.loops.map(([i, line]) => (
        <pre key={i}>
          {i} {line}
        </pre>
      ))}
      <p>{r.tip}</p>
      <div className="example">
        <strong>Reference strategy · {t.topic}</strong>
        <p>{r.method}</p>
        <small>{r.cost}</small>
      </div>
      {s ? (
        <form className="form" onSubmit={check}>
          <div className="graphSteps">
            <TraceGraph frame={s} topic={t.topic} />
            <progress
              aria-label="Walkthrough progress"
              value={step + 1}
              max={steps.length}
            />
            <div className="trail">
              {steps.slice(0, step).map((q, i) => (
                <span key={i}>{q.state}</span>
              ))}
              <span>?</span>
            </div>
          </div>
          {last && <small>Previous step · {last}</small>}
          <label>
            {s.reason}
            <input
              type="number"
              required
              placeholder="Your prediction"
              value={guess}
              onChange={(e) => write(e.target.value)}
            />
          </label>
          {hint && (
            <small>
              Check your prediction. The correct value is {s.state}.
            </small>
          )}
          <button className="primary">
            Check move <ArrowRight size={16} />
          </button>
          <button
            type="button"
            className="outline"
            onClick={() => {
              skip(true)
              explain(s.state)
              show('')
              write('')
              set(step + 1)
            }}
          >
            Reveal step and continue
          </button>
        </form>
      ) : (
        <>
          <div className="callout">
            <Check size={18} />
            You finished the reference run. Final answer {t.expected} ·{' '}
            {skipped
              ? 'Guided replay'
              : Math.max(10, 100 - miss * 10) + ' points'}
          </div>
          <div className="trail">
            {steps.map((q, i) => (
              <span key={i}>{q.state}</span>
            ))}
          </div>
          <div className="row">
            <button
              className="outline"
              onClick={() => {
                set(0)
                skip(true)
                reveal(false)
                write('')
                show('')
                explain(null)
              }}
            >
              Replay steps
            </button>
            <button className="primary" onClick={() => reveal(!revealed)}>
              {revealed
                ? 'Hide solution'
                : 'Show ' + r.reference_language + ' solution'}
            </button>
          </div>
          {revealed && (
            <>
              <div
                ref={solution}
                className="between"
                style={{ scrollMarginTop: '90px' }}
              >
                <h3>{r.reference_language} solution</h3>
                <button
                  type="button"
                  className="outline"
                  onClick={async () => {
                    try {
                      await navigator.clipboard.writeText(r.reference)
                      notify('Solution copied. Your draft is unchanged.')
                    } catch {
                      notify(
                        'Select the reference code and use your keyboard to copy it.',
                      )
                    }
                  }}
                >
                  <Copy size={15} /> Copy code
                </button>
              </div>
              <small>
                {t.algorithm} · {r.cost}. Your draft stays in the editor.
              </small>
              <Suspense fallback={<p>Loading code…</p>}>
                <SourceEditor
                  language={r.reference_language}
                  value={r.reference}
                  example
                />
              </Suspense>
            </>
          )}
        </>
      )}
      <CodeQuiz topic={t.id} code={code} language={language} />
    </section>
  )
}
export default function Lab() {
  const { user, item, data: d, notify, refresh, go } = usePrep()
  const output = useRef(null)
  const compiler = useRef(null)
  if (!compiler.current) compiler.current = createCompiler()
  useEffect(() => () => compiler.current.stop(), [])
  const [progress, report] = useState('')
  const enabled = (l) => d.available.includes(l) || d.localCompiler?.includes(l)
  const options = d.event?.languages.length ? d.event.languages : d.languages
  const tasks = [...d.tasks].sort(
    (a, b) =>
      (d.topics.includes(a.topic) ? d.topics.indexOf(a.topic) : 99) -
      (d.topics.includes(b.topic) ? d.topics.indexOf(b.topic) : 99),
  )
  const [screen, screenSet] = useState(item ? 'solve' : 'topics'),
    [topic, topicSet] = useState(''),
    [level, filter] = useState('All'),
    [query, search] = useState(''),
    [order, sort] = useState('Easy first')
  const [task, choose] = useState(
      tasks.find((x) => x.id === item) ||
        tasks.find((x) => x.topic === item) ||
        tasks[0],
    ),
    [lang, language] = useState(() => {
      const saved = sessionStorage.getItem(user.id + '|labLanguage')
      return options.includes(saved)
        ? saved
        : options.find(enabled) || options[0]
    })
  const local = d.localCompiler?.includes(lang)
  const sample = (t) =>
    t.personal
      ? t.cases[0].stdin
      : t.sample.length + '\n' + t.sample.join(' ') + '\n'
  const key = (t, l) => user.id + '|' + t.id + '|' + l
  const [src, code] = useState(
      sessionStorage.getItem(key(task, lang)) ?? starters[lang],
    ),
    [stdin, input] = useState(sample(task)),
    [busy, wait] = useState(false),
    [result, set] = useState(null),
    [walk, view] = useState(false)
  useEffect(() => {
    if (result && !walk && result.action !== 'review' && output.current) {
      const pane = output.current.closest('.editor')
      if (pane) pane.scrollTop = pane.scrollHeight
    }
  }, [result, walk])
  function change(t, l) {
    choose(t)
    language(l)
    sessionStorage.setItem(user.id + '|labLanguage', l)
    code(sessionStorage.getItem(key(t, l)) ?? starters[l])
    input(sample(t))
    set(null)
    view(false)
  }
  function write(v) {
    code(v)
    sessionStorage.setItem(key(task, lang), v)
    set(null)
    view(false)
  }
  async function run(action) {
    wait(true)
    view(false)
    try {
      set(null)
      const local_outputs =
        local && ['run', 'submit'].includes(action)
          ? await compiler.current.run(
              src,
              lang,
              task.id,
              action,
              stdin,
              report,
            )
          : undefined
      let r = await post('run', {
        local_outputs,
        action,
        topic: task.id,
        code: src,
        stdin,
        language: lang,
      })
      set({ ...r, action })
      view(
        action === 'review' || (action === 'submit' && r.possible_improvement),
      )
      if (action === 'submit') await refresh()
    } catch (e) {
      if (local)
        set({ action: 'run', error: e.response ? message(e) : e.message })
      else notify(message(e))
    } finally {
      wait(false)
      report('')
    }
  }
  function browse(t, queryText = '') {
    onlyUnseen(false)
    topicSet(t)
    screenSet('questions')
    filter('All')
    search(queryText)
    window.scrollTo(0, 0)
  }
  const groups = [...new Set(tasks.map((x) => x.topic))]
  const focus = groups.find((t) => d.weak.includes(t)) || groups[0]
  const [freshLevel, pickLevel] = useState('Medium'),
    [pending, pendingSet] = useState(false)
  const [unseen, onlyUnseen] = useState(false)
  const recentKey = user.id + '|recentDrills'
  const [recent, remember] = useState(() => {
    try {
      return JSON.parse(sessionStorage.getItem(recentKey)) || []
    } catch {
      return []
    }
  })
  function openDrill(t) {
    change(t, lang)
    screenSet('solve')
    window.scrollTo(0, 0)
  }
  async function generate(t, l) {
    pendingSet(true)
    try {
      const next = await post('fresh', { topic: t, level: l })
      const stored = [next, ...recent].slice(0, 12)
      remember(stored)
      for (const expired of recent.slice(11)) {
        for (const language of d.languages)
          sessionStorage.removeItem(key(expired, language))
      }
      sessionStorage.setItem(recentKey, JSON.stringify(stored))
      openDrill(next)
    } catch (e) {
      notify(message(e))
    } finally {
      pendingSet(false)
    }
  }
  const matches = (t) => t.toLowerCase().includes(query.trim().toLowerCase())
  const list = tasks
    .filter(
      (x) =>
        (topic === 'All problems' || x.topic === topic) &&
        (!unseen || !x.solved) &&
        matches(x.topic + ' ' + x.title + ' ' + x.algorithm) &&
        (level === 'All' || level === x.level),
    )
    .sort(
      (a, b) =>
        (order === 'Easy first' ? 1 : -1) *
        (levels.indexOf(a.level) - levels.indexOf(b.level)),
    )
  if (screen === 'personal')
    return <MyProblems back={() => screenSet('topics')} solve={openDrill} />
  if (screen === 'topics')
    return (
      <>
        <Title
          kicker={d.role}
          title="Coding lab"
          desc="Choose a topic to see problems and pick a difficulty."
        >
          <span className="tag">
            {tasks.filter((x) => x.solved).length} / {tasks.length} solved
          </span>
        </Title>
        <div className="topicSummary">
          <div>
            <span className="eyebrow">Next up</span>
            <h2>{focus}</h2>
            <small>
              {d.weak.includes(focus)
                ? 'Your recent attempts suggest extra practice.'
                : 'Based on your active role and plan.'}
            </small>
          </div>
          <div className="row labActions">
            <button className="outline" onClick={() => screenSet('personal')}>
              My problems
            </button>
            <button className="outline" onClick={() => browse('All problems')}>
              Browse all {tasks.length}
            </button>
            <button className="primary" onClick={() => browse(focus)}>
              View problems <ArrowRight size={16} />
            </button>
          </div>
        </div>
        <div className="between sectionRow">
          <h3>All topics · {groups.length}</h3>
          <input
            type="search"
            aria-label="Search coding topics"
            placeholder="Search topics or problems"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
        </div>
        <div className="topicGrid">
          {groups
            .filter(
              (t) =>
                matches(t) ||
                tasks.some(
                  (x) => x.topic === t && matches(x.title + ' ' + x.algorithm),
                ),
            )
            .map((t, i) => {
              const Icon = icons[t] || Braces,
                group = tasks.filter((x) => x.topic === t),
                done = group.filter((x) => x.solved).length
              return (
                <button
                  className="panel topicCard"
                  key={t}
                  aria-label={t}
                  onClick={() => browse(t, matches(t) ? '' : query)}
                >
                  <div className="between">
                    <span
                      className={'glyph ' + ['lilac', 'sky', 'mint'][i % 3]}
                    >
                      <Icon size={20} />
                    </span>
                    <small>
                      {d.weak.includes(t)
                        ? 'Focus'
                        : done + '/' + group.length + ' solved'}
                    </small>
                  </div>
                  <h3>{t}</h3>
                  <progress max={group.length} value={done} />
                </button>
              )
            })}
        </div>
        {query &&
          !tasks.some(
            (x) => matches(x.title + ' ' + x.algorithm) || matches(x.topic),
          ) && <p>No matching topics. Try another search.</p>}
      </>
    )
  if (screen === 'questions')
    return (
      <>
        <button
          className="link crumb"
          onClick={() => {
            screenSet('topics')
            search('')
          }}
        >
          <ArrowLeft size={15} />
          All topics
        </button>
        <Title
          kicker="Problem set"
          title={topic}
          desc={
            d.weak.includes(topic)
              ? 'Priority topic from your submission history.'
              : 'Choose a challenge and start coding.'
          }
        />
        {topic !== 'All problems' && (
          <section className="practiceBar">
            <div>
              <strong>Fresh practice</strong>
              <small>
                One challenge per level with new inputs and six test cases each
                round.
              </small>
            </div>
            <div className="row">
              <select
                aria-label="Practice difficulty"
                value={freshLevel}
                onChange={(e) => pickLevel(e.target.value)}
              >
                {levels.map((l) => (
                  <option key={l}>{l}</option>
                ))}
              </select>
              <button
                disabled={pending}
                className="primary"
                onClick={() => generate(topic, freshLevel)}
              >
                <Shuffle size={16} />
                Generate set
              </button>
            </div>
            {recent.some((x) => x.topic === topic) && (
              <details>
                <summary>Recent sets in this tab</summary>
                {recent
                  .filter((x) => x.topic === topic)
                  .map((t) => (
                    <button
                      key={t.id}
                      className="link"
                      onClick={() => openDrill(t)}
                    >
                      {t.title} · {t.level} · #{t.id.slice(-6)}
                    </button>
                  ))}
              </details>
            )}
          </section>
        )}
        <section className="panel stack">
          <div className="between sectionRow">
            <div className="chips">
              {['All', ...levels].map((v) => (
                <button
                  key={v}
                  className={v === level ? 'active' : ''}
                  onClick={() => filter(v)}
                >
                  {v}
                </button>
              ))}
            </div>
            <button
              className={unseen ? 'outline picked' : 'outline'}
              aria-pressed={unseen}
              onClick={() => onlyUnseen(!unseen)}
            >
              Unsolved only {unseen ? '✓' : ''}
            </button>
            <select
              aria-label="Sort questions"
              value={order}
              onChange={(e) => sort(e.target.value)}
            >
              <option>Easy first</option>
              <option>Hard first</option>
            </select>
          </div>
          <input
            type="search"
            aria-label="Find a problem"
            placeholder="Find a problem"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
          {list.map((x, i) => (
            <button
              className="problemLine"
              key={x.id}
              onClick={() => {
                change(x, lang)
                screenSet('solve')
                window.scrollTo(0, 0)
              }}
            >
              <span className="indexNum">
                {x.solved ? '✓' : String(i + 1).padStart(2, '0')}
              </span>
              <div>
                <strong>{x.title}</strong>
                <small style={{ display: 'block', marginTop: 4 }}>
                  {topic === 'All problems' ? x.topic + ' · ' : ''}
                  {x.algorithm}
                </small>
              </div>
              <span className={'level ' + x.level}>{x.level}</span>
              <ChevronRight size={17} />
            </button>
          ))}
          {!list.length && <p>No problems match this filter.</p>}
        </section>
      </>
    )
  return (
    <>
      <button
        disabled={busy}
        className="link crumb"
        onClick={() => {
          if (task.personal) {
            screenSet('personal')
            window.scrollTo(0, 0)
          } else if (topic === task.topic || topic === 'All problems') {
            screenSet('questions')
            window.scrollTo(0, 0)
          } else browse(task.topic)
        }}
      >
        <ArrowLeft size={15} />
        {task.personal
          ? 'My problems'
          : topic === 'All problems'
            ? topic
            : task.topic + ' problems'}
      </button>
      <div className="lab">
        <div className="stack">
          <section className="panel article">
            <div className="row">
              <span className="tag">{task.topic}</span>
              {!task.personal && (
                <span className={'level ' + task.level}>{task.level}</span>
              )}
              {d.weak.includes(task.topic) ? (
                <small>Focus topic</small>
              ) : (
                d.topics.includes(task.topic) && <small>Role match</small>
              )}
            </div>
            {task.fresh && (
              <div className="between">
                <small>Practice set #{task.id.slice(-6)}</small>
                <button
                  className="link"
                  disabled={busy || pending}
                  onClick={() => generate(task.topic, task.level)}
                >
                  <Shuffle size={15} />
                  New inputs
                </button>
              </div>
            )}
            <h2>{task.title}</h2>
            <p style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>
              {task.description}
            </p>
            {task.personal ? (
              <>
                <small>
                  Adjust the starter to your input format. Submit checks your
                  own cases without adding graded activity. Reference solutions
                  are available for catalogue problems.
                </small>
                {task.cases.map((c, i) => (
                  <details key={i} open={i === 0}>
                    <summary>Case {i + 1}</summary>
                    <h4>Input</h4>
                    <pre>{c.stdin || '(empty)'}</pre>
                    <h4>Expected output</h4>
                    <pre>{c.expected}</pre>
                  </details>
                ))}
              </>
            ) : (
              <>
                <details>
                  <summary>Approach hint</summary>
                  <p>
                    {task.algorithm} · {task.technique}
                  </p>
                </details>
                <small>
                  Read n on line one and n space-separated integers on line two.
                  Print one integer. Unless stated, n ≥ 1.
                </small>
                <button
                  disabled={busy}
                  className="link"
                  onClick={() => go('learn', task.topic + '|' + task.algorithm)}
                >
                  Study this algorithm <ArrowRight size={15} />
                </button>
                <h4>Sample input</h4>
                <pre>{sample(task)}</pre>
                <h4>Expected output</h4>
                <pre>{task.expected}</pre>
                <button
                  className="outline"
                  disabled={busy || !src.trim()}
                  onClick={() => {
                    if (walk) view(false)
                    else if (result && result.action !== 'run') view(true)
                    else run('review')
                  }}
                >
                  <Gamepad2 size={17} />
                  {walk ? 'Close quest' : 'Play solution walkthrough'}
                </button>
              </>
            )}
          </section>
          {walk && result && result.reference_language === lang && (
            <Walk task={task} result={result} code={src} language={lang} />
          )}
        </div>
        <section className="panel editor">
          <div className="between">
            <select
              aria-label="Programming language"
              disabled={busy}
              value={lang}
              onChange={(e) => change(task, e.target.value)}
            >
              {options.map((v) => (
                <option key={v}>{v}</option>
              ))}
            </select>
            <button
              disabled={busy}
              title="Reset code"
              aria-label="Reset code"
              onClick={() => {
                if (confirm('Replace this draft with starter code?'))
                  write(starters[lang])
              }}
            >
              <RotateCcw size={16} />
            </button>
          </div>
          <Suspense fallback={<div className="pad">Loading editor…</div>}>
            <SourceEditor
              key={task.id + lang}
              language={lang}
              readOnly={busy}
              value={src}
              onChange={write}
            />
          </Suspense>
          <div className="pad">
            <small>
              {lang === 'JavaScript'
                ? 'Use trace(value) to record a variable.'
                : 'Print TRACE: followed by a value on its own line.'}{' '}
              {!task.personal && 'Submit to play back your steps.'}
            </small>
            <label>
              Standard input
              <textarea
                rows="2"
                value={stdin}
                disabled={busy}
                onChange={(e) => input(e.target.value)}
              />
            </label>
            {local && (
              <small className="compilerInfo">
                Browser practice ·{' '}
                {lang === 'C++' ? 'Clang C++17' : 'Clang C11'} · 19 MB download
                on first use. The app checks the output from this browser.
              </small>
            )}
            {lang === 'C++' &&
              /(?:^|[;{])\s*return\s+0\s*;\s*(?:std::)?cout\s*<</m.test(
                src.replace(/\/\/[^\n]*|\/\*[\s\S]*?\*\//g, ''),
              ) && (
                <div className="warn">
                  Check your return statement. Output after a return in the same
                  block cannot run.
                </div>
              )}
            {progress && (
              <div className="between" role="status">
                <span>{progress}</span>
                <button
                  className="link"
                  onClick={() => compiler.current.stop()}
                >
                  Cancel
                </button>
              </div>
            )}
            {!enabled(lang) && (
              <div className="warn">
                Enable{' '}
                {['C++', 'C', 'Go', 'Ruby', 'Rust', 'Java', 'Python'].includes(
                  lang,
                )
                  ? 'Docker or '
                  : ''}
                Judge0 in backend/.env to run {lang}. You can still write code
                and play the walkthrough.
              </div>
            )}
            <div className="row">
              <button
                className="outline"
                disabled={busy || !src || !enabled(lang)}
                onClick={() => run('run')}
              >
                <Play size={15} />
                Run
              </button>
              <button
                className="primary"
                disabled={busy || !src || !enabled(lang)}
                onClick={() => run('submit')}
              >
                <Send size={15} />
                {busy ? 'Working…' : 'Submit'}
              </button>
            </div>
            {result && result.action !== 'review' && (
              <>
                <h4 ref={output} role="status">
                  {result.count
                    ? (result.accepted
                        ? task.personal
                          ? 'Personal checks passed'
                          : 'Accepted'
                        : 'Stopped at first failure') +
                      ' · ' +
                      result.passed +
                      '/' +
                      result.count +
                      ' passed'
                    : 'Output'}
                </h4>
                <pre>{result.error || result.stdout || '(empty)'}</pre>
                {result.failed && (
                  <div className="example">
                    <strong>Case {result.failed} · input</strong>
                    <pre>{result.failed_input}</pre>
                    <p>
                      Expected {result.expected_output} · got{' '}
                      {result.actual || '(empty)'}
                    </p>
                  </div>
                )}
                {!task.personal && result.count && (
                  <div className="example">
                    <strong>Efficiency review</strong>
                    <p>{result.tip}</p>
                    <small>
                      Reference · {result.cost}. This is a heuristic comparison.
                    </small>
                  </div>
                )}
                {!task.personal && result.count && (
                  <button
                    className="link"
                    onClick={() => {
                      if (walk)
                        document
                          .getElementById('quest')
                          ?.scrollIntoView({ behavior: 'smooth' })
                      else view(true)
                    }}
                  >
                    Play the reference solution <ArrowRight size={15} />
                  </button>
                )}
              </>
            )}
          </div>
        </section>
      </div>
    </>
  )
}
