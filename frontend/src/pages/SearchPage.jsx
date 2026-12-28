import { useState, lazy, Suspense, useRef } from 'react'
import {
  Search,
  Copy,
  Check,
  ChevronDown,
  ChevronUp,
  ArrowUpRight,
  FileCode2,
} from 'lucide-react'
import { usePrep, post, message, Title } from '../prep/shared'
const Editor = lazy(() => import('../prep/SourceEditor'))
const names = {
  cpp: 'C++',
  cxx: 'C++',
  cs: 'C#',
  csharp: 'C#',
  js: 'JavaScript',
  ts: 'TypeScript',
  py: 'Python',
  golang: 'Go',
  kt: 'Kotlin',
  rs: 'Rust',
}
function CodeResult({ r }) {
  const { go, data, notify } = usePrep()
  const lang =
    names[r.language.toLowerCase()] ||
    data.languages.find((l) => l.toLowerCase() === r.language.toLowerCase()) ||
    r.language
  const [source, set] = useState(''),
    [open, toggle] = useState(false),
    [busy, wait] = useState(false),
    [copied, copy] = useState(false)
  async function load() {
    if (source) return source
    wait(true)
    try {
      const d = await post('source', { topic: r.id })
      set(d.code)
      return d.code
    } catch (e) {
      notify(message(e))
      return ''
    } finally {
      wait(false)
    }
  }
  const ok = ['ACCEPTED', 'OK', 'AC'].includes(r.verdict)
  return (
    <article className="foundAnswer panel">
      <div className="between">
        <span className="findMeta">
          {r.platform} · {lang} · {r.date}
        </span>
        <span className={'findVerdict ' + (ok ? 'ok' : '')}>
          {ok ? 'Accepted' : r.verdict.toLowerCase().replaceAll('_', ' ')}
        </span>
      </div>
      <h2>{r.title}</h2>
      <p>
        {r.reason} · Line {r.line}
      </p>
      {open && source ? (
        <Suspense fallback={<p>Loading editor…</p>}>
          {data.languages.includes(lang) ? (
            <Editor example value={source} language={lang} />
          ) : (
            <pre>{source}</pre>
          )}
        </Suspense>
      ) : (
        <div className="matchCode">
          {r.snippet.split('\n').map((s, i) => (
            <div key={i} className={i + r.start === r.line ? 'focusLine' : ''}>
              <span>{i + r.start}</span>
              <code>{s || ' '}</code>
            </div>
          ))}
        </div>
      )}
      <div className="between">
        <button
          className="link"
          disabled={busy}
          onClick={async () => {
            if (open) toggle(false)
            else if (await load()) toggle(true)
          }}
        >
          {open ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          {open ? 'Collapse' : 'View full code'}
        </button>
        <div className="row">
          <button
            className="outline"
            disabled={busy}
            onClick={async () => {
              const code = await load()
              if (!code) return
              try {
                await navigator.clipboard.writeText(code)
                copy(true)
                setTimeout(() => copy(false), 2000)
              } catch {
                toggle(true)
                notify('Select the code in the editor to copy it.')
              }
            }}
          >
            {copied ? <Check size={15} /> : <Copy size={15} />}
            {copied ? 'Copied' : 'Copy code'}
          </button>
          {r.task && (
            <button className="primary" onClick={() => go('code', r.task)}>
              Open problem <ArrowUpRight size={15} />
            </button>
          )}
        </div>
      </div>
    </article>
  )
}
export default function SearchPage() {
  const { data } = usePrep()
  const [q, set] = useState(''),
    [hits, show] = useState(null),
    [query, last] = useState(''),
    [busy, wait] = useState(false),
    [error, fail] = useState(''),
    [lang, filter] = useState('All'),
    [verdict, status] = useState('All')
  const counter = useRef(0)
  async function find(s) {
    s = s.trim()
    if (!s) return
    const token = ++counter.current
    set(s)
    last(s)
    fail('')
    wait(true)
    filter('All')
    status('All')
    show(null)
    try {
      const res = await post('find', { query: s })
      if (token === counter.current) show(res.items)
    } catch (e) {
      if (token === counter.current) fail(message(e))
    } finally {
      if (token === counter.current) wait(false)
    }
  }
  const results = (hits || []).filter(
    (x) =>
      (lang === 'All' || x.language === lang) &&
      (verdict === 'All' ||
        ['ACCEPTED', 'OK', 'AC'].includes(x.verdict) ===
          (verdict === 'Accepted')),
  )
  return (
    <div className="rc findAnswers">
      <Title
        title="Find my code"
        kicker="Coding history"
        desc="Search your saved answers by problem, technique or function name."
      />
      <form
        className="findForm"
        onSubmit={(e) => {
          e.preventDefault()
          find(q)
        }}
      >
        <Search size={20} />
        <input
          type="search"
          aria-label="Search saved code"
          value={q}
          maxLength={500}
          onChange={(e) => set(e.target.value)}
          placeholder="How did I implement binary search?"
        />
        <button className="primary" disabled={busy || !q.trim()}>
          Search
        </button>
      </form>
      <div className="findIdeas">
        {[
          'Recent submissions',
          'Binary search',
          'Prefix sums',
          'BFS',
          'Wrong answers',
        ].map((x) => (
          <button key={x} onClick={() => find(x)}>
            {x}
          </button>
        ))}
      </div>
      {error && <p role="alert">{error}</p>}
      {busy && <p role="status">Checking your code…</p>}
      {hits && (
        <>
          <div className="between">
            <h2>
              {results.length} {results.length === 1 ? 'answer' : 'answers'} for
              “{query}”
            </h2>
            <div className="row">
              <select
                aria-label="Filter language"
                value={lang}
                onChange={(e) => filter(e.target.value)}
              >
                <option value="All">All languages</option>
                {[...new Set(hits.map((x) => x.language))].map((l) => (
                  <option key={l}>{l}</option>
                ))}
              </select>
              <select
                aria-label="Filter verdict"
                value={verdict}
                onChange={(e) => status(e.target.value)}
              >
                <option value="All">All results</option>
                <option>Accepted</option>
                <option>Unsuccessful</option>
              </select>
            </div>
          </div>
          {!results.length && (
            <p className="panel">
              {hits.length
                ? 'Clear the language or result filter.'
                : 'No matching source code. Try a problem title or attach your answer in Submissions. Results without code stay in history.'}
            </p>
          )}
          {results.map((r) => (
            <CodeResult key={r.id} r={r} />
          ))}
        </>
      )}
      {!hits && !busy && !error && (
        <section className="panel emptyFind">
          <FileCode2 size={32} />
          <h2>{data.adaptive.attempts} lab attempts</h2>
          <p>
            Find a past solution or revisit the exact version that failed a
            test.
          </p>
          <button className="link" onClick={() => find('Recent submissions')}>
            Browse recent code <ArrowUpRight size={16} />
          </button>
        </section>
      )}
    </div>
  )
}
