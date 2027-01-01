import ExampleDraft from './ExampleDraft'
import { Picks, Workbench } from './Workbench'
import { useRef, useEffect } from 'react'
import MyProblems from './MyProblems'
import { createCompiler } from './localCpp'
import { SolutionReview, Success } from './SolutionReview'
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
  ChartNoAxesCombined,
  RotateCcw,
  ArrowRight,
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
export default function Lab() {
  const { user, item, data: d, notify, refresh, go } = usePrep()
  const output = useRef(null),
    bench = useRef(null)
  const compiler = useRef(null)
  if (!compiler.current) compiler.current = createCompiler()
  useEffect(() => () => compiler.current.stop(), [])
  const [progress, report] = useState('')
  const [cloudIssue, showIssue] = useState('')
  const enabled = (l) => d.available.includes(l) || d.localCompiler?.includes(l)
  const options = d.event?.languages.length ? d.event.languages : d.languages
  const tasks = [...d.tasks].sort(
    (a, b) =>
      (d.topics.includes(a.topic) ? d.topics.indexOf(a.topic) : 99) -
      (d.topics.includes(b.topic) ? d.topics.indexOf(b.topic) : 99),
  )
  const [screen, screenSet] = useState(
      item?.practice?.mode === 'manual' ? 'intake' : item ? 'solve' : 'topics',
    ),
    [topic, topicSet] = useState(''),
    [level, filter] = useState('All'),
    [query, search] = useState(''),
    [order, sort] = useState('For me')
  const [task, choose] = useState(
      (item?.practice?.cases?.length ? item.practice : null) ||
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
    [win, celebrate] = useState(false),
    [walk, view] = useState(false)
  useEffect(() => {
    if (result && !walk && result.action !== 'review' && output.current) {
      const pane = output.current.closest('.editor')
      if (pane) pane.scrollTop = pane.scrollHeight
    }
  }, [result, walk])
  function change(t, l) {
    celebrate(false)
    showIssue('')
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
    celebrate(false)
    showIssue('')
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
              task.fromProfile ? task.cases : undefined,
            )
          : undefined
      let r = await post('run', {
        local_outputs,
        action,
        topic: task.fromProfile ? 'public-examples' : task.id,
        examples: task.fromProfile ? task.cases : undefined,
        practice_id: task.fromProfile ? task.id : undefined,
        practice_title: task.fromProfile ? task.title : undefined,
        code: src,
        stdin,
        language: lang,
      })
      set({ ...r, action, checkedInput: stdin })
      view(action === 'review')
      celebrate(action === 'submit' && !!r.accepted)
      if (action === 'submit') await refresh()
    } catch (e) {
      if (d.cloudCompiler) showIssue(message(e))
      else if (local)
        set({ action: 'run', error: e.response ? message(e) : e.message })
      else notify(message(e))
    } finally {
      wait(false)
      report('')
    }
  }
  async function runChecks(cases, display) {
    const results = []
    showIssue('')
    wait(true)
    set(null)
    try {
      let outputsFromCloud
      if (d.cloudCompiler && cases.length > 1) {
        report('Running ' + cases.length + ' selected cases')
        outputsFromCloud = []
        for (let offset = 0; offset < cases.length; offset += 32) {
          const batch = await post('run-selected', {
            code: src,
            language: lang,
            cases: cases.slice(offset, offset + 32).map((c) => ({
              stdin: c.stdin,
              expected: String(c.expected ?? ''),
            })),
          })
          outputsFromCloud.push(...batch)
        }
      }
      for (const c of cases) {
        report('Running case ' + c.label)
        const outputs = local
          ? await compiler.current.run(
              src,
              lang,
              task.id,
              'run',
              c.stdin,
              report,
            )
          : undefined
        const r = outputsFromCloud
          ? outputsFromCloud[results.length]
          : await post('run', {
              code: src,
              language: lang,
              action: 'run',
              topic: task.fromProfile ? 'public-examples' : task.id,
              examples: task.fromProfile ? task.cases : undefined,
              stdin: c.stdin,
              local_outputs: outputs,
            })
        const actual = r.error || r.stdout?.trim() || ''
        const pass = !r.error && (!c.expected || actual === c.expected.trim())
        results.push({
          ...c,
          pass,
          actual: actual || '(empty)',
          status: r.error
            ? 'Error'
            : !c.expected
              ? 'Ran'
              : pass
                ? 'Passed'
                : 'Mismatch',
        })
        display([...results])
      }
    } catch (e) {
      if (d.cloudCompiler) showIssue(message(e))
      else notify(message(e))
    } finally {
      wait(false)
      report('')
    }
  }
  function restore(v) {
    if (!options.includes(v.language))
      return notify('That language is outside the active invitation.')
    if (
      !window.confirm(
        'Replace the ' + v.language + ' draft with this saved attempt?',
      )
    )
      return
    change(task, v.language)
    code(v.code)
    sessionStorage.setItem(key(task, v.language), v.code)
    document.querySelector('.editor')?.scrollTo(0, 0)
  }
  function browse(t, queryText = '') {
    onlyUnseen(false)
    topicSet(t)
    pickLevel(d.adaptive.perTopic[t]?.level || d.adaptive.level)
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
    .sort((a, b) =>
      order === 'For me'
        ? a.topic === b.topic
          ? d.adaptive.order[a.topic].indexOf(a.id) -
            d.adaptive.order[b.topic].indexOf(b.id)
          : groups.indexOf(a.topic) - groups.indexOf(b.topic)
        : (order === 'Easy first' ? 1 : -1) *
          (levels.indexOf(a.level) - levels.indexOf(b.level)),
    )
  const upcoming = d.adaptive.order[task.topic]
    ?.map((id) => tasks.find((q) => q.id === id))
    .find((x) => x && x.id !== task.id && !x.solved)
  if (screen === 'intake')
    return (
      <MyProblems
        seed={item.practice}
        back={() =>
          item.practice.cases.length
            ? screenSet('solve')
            : go('friends', { back: item.back })
        }
        solve={openDrill}
      />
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
            {tasks.filter((x) => x.solved).length} / {tasks.length} catalogue
            solves
          </span>
        </Title>
        <Picks open={openDrill} />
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
              <option>For me</option>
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
          if (task.fromProfile) go('friends', { back: item.back })
          else if (task.personal) {
            screenSet('personal')
            window.scrollTo(0, 0)
          } else if (topic === task.topic || topic === 'All problems') {
            screenSet('questions')
            window.scrollTo(0, 0)
          } else browse(task.topic)
        }}
      >
        <ArrowLeft size={15} />
        {task.fromProfile
          ? 'Back to public profile'
          : task.personal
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
                {task.fromProfile ? (
                  <>
                    <div className="callout">
                      Local practice ·{' '}
                      {task.mode === 'curated'
                        ? 'Adapted input format'
                        : 'Public examples'}{' '}
                      · Submit checks these examples only. No external
                      submission or official score.
                    </div>
                    <button
                      className="outline"
                      disabled={busy}
                      onClick={() => screenSet('intake')}
                    >
                      Edit examples and save a copy
                    </button>
                  </>
                ) : (
                  <small>
                    Adjust the starter to your input format. Submit checks your
                    own cases and saves attempts to your history. Offline
                    reference solutions are available for catalogue problems.
                  </small>
                )}
                <ExampleDraft key={task.id + lang} task={task} lang={lang} />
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
                  <ChartNoAxesCombined size={17} />
                  Solution analysis
                </button>
              </>
            )}
          </section>
          {win && result?.accepted && (
            <Success
              task={task}
              result={result}
              challenge={() => {
                celebrate(false)
                setTimeout(() => bench.current?.start(), 0)
              }}
              close={() => celebrate(false)}
              review={() => {
                celebrate(false)
                view(true)
              }}
              next={
                !task.personal && upcoming
                  ? () => {
                      change(upcoming, lang)
                      window.scrollTo(0, 0)
                    }
                  : null
              }
            />
          )}
          {walk && result?.reference_language === lang && (
            <SolutionReview
              task={task}
              result={result}
              code={src}
              challenge={() => {
                view(false)
                setTimeout(() => bench.current?.start(), 0)
              }}
              close={() => view(false)}
            />
          )}
        </div>
        <section className="panel editor">
          <div className="between labTools">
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
            <div className="row labButtons">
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
          </div>
          {d.cloudCompiler && (
            <details className="cloudInfo">
              <summary>
                OnlineCompiler.io · Code and tests run in the cloud
              </summary>
              <p>
                Run sends your code and input. Submit also sends test inputs and
                expected outputs. Use sample data without secrets. Each executed
                case uses one shared run.
              </p>
              {lang === 'TypeScript' && (
                <p>
                  TypeScript runs on Deno. Use Deno.stdin or the starter’s
                  readFileSync(0, "utf8") helper.
                </p>
              )}
            </details>
          )}
          {cloudIssue && (
            <div className="runnerSetup" role="alert">
              {cloudIssue}
            </div>
          )}
          {!enabled(lang) && (
            <div className="runnerSetup">
              To run {lang}, configure <b>ONLINECOMPILER_API_KEY</b> on the
              server. For Windows, use Setup-Free-Compiler.cmd and restart
              CodeRecall. Your draft stays in this tab.
            </div>
          )}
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
            <Workbench
              ref={bench}
              key={task.id}
              task={task}
              lang={lang}
              src={src}
              enabled={enabled(lang)}
              busy={busy}
              stdin={stdin}
              input={input}
              runChecks={runChecks}
              result={result}
              restore={restore}
            />
            <details>
              <summary>Trace your program</summary>
              <small>
                {lang === 'JavaScript'
                  ? 'Use trace(value) to record a variable.'
                  : 'Print TRACE: followed by a value on its own line.'}{' '}
                Submit to inspect your trace.
              </small>
            </details>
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
                {local && (
                  <button
                    className="link"
                    onClick={() => compiler.current.stop()}
                  >
                    Cancel
                  </button>
                )}
              </div>
            )}
            {result && result.action !== 'review' && (
              <>
                <h4 ref={output} role="status">
                  {result.count
                    ? (result.accepted
                        ? task.personal
                          ? task.fromProfile
                            ? 'Examples passed'
                            : 'Personal checks passed'
                          : 'Accepted'
                        : 'Stopped at first failure') +
                      ' · ' +
                      result.passed +
                      '/' +
                      result.count +
                      ' passed'
                    : 'Output'}
                </h4>
                <pre>
                  {result.failed
                    ? result.actual || '(empty)'
                    : result.error || result.stdout || '(empty)'}
                </pre>
                {result.submission_id && (
                  <small>
                    Saved in Attempts and Ask my coach · #
                    {result.submission_id.slice(-8)}
                  </small>
                )}
                {result.failed && (
                  <div className="example">
                    <div className="row">
                      <button
                        className="outline"
                        onClick={() => bench.current?.selectFailure()}
                      >
                        Load failing input
                      </button>
                      <button
                        className="primary"
                        onClick={() => bench.current?.saveFailure()}
                      >
                        Save failing case
                      </button>
                    </div>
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
                    <strong>{result.analysis.title}</strong>
                    <p>{result.analysis.evidence}</p>
                    <small>Reference · {result.cost}</small>
                  </div>
                )}
                {!task.personal && result.count && (
                  <button className="link" onClick={() => view(true)}>
                    Review solution <ArrowRight size={15} />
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
