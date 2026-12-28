import { useEffect, useState } from 'react'
import { Plus, Trash2, ArrowLeft, ChevronRight } from 'lucide-react'
import { get, post, remove, message, Title, usePrep } from './shared'
const empty = () => ({ stdin: '', expected: '' })
export default function MyProblems({ back, solve, seed }) {
  const { notify, user, data } = usePrep()
  const [rows, load] = useState([]),
    [more, show] = useState(false),
    [busy, wait] = useState(false)
  const [form, edit] = useState(!!seed),
    [cases, set] = useState(seed?.cases?.length ? seed.cases : [empty()])
  async function fetchList(start = 0) {
    wait(true)
    try {
      const r = await get('my-problems?offset=' + start)
      load((prev) => (start ? [...prev, ...r.items] : r.items))
      show(r.more)
    } catch (e) {
      notify(message(e))
    } finally {
      wait(false)
    }
  }
  useEffect(() => {
    fetchList()
  }, [])
  async function discard(t) {
    if (
      !confirm(
        'Delete this personal problem, its test cases and the drafts in this tab?',
      )
    )
      return
    wait(true)
    try {
      await remove('my-problems/' + t.id)
      for (const l of data.languages)
        sessionStorage.removeItem(user.id + '|' + t.id + '|' + l)
      load(rows.filter((r) => r.id !== t.id))
    } catch (e) {
      notify(message(e))
    } finally {
      wait(false)
    }
  }
  async function add(e) {
    e.preventDefault()
    const { title, description } = Object.fromEntries(
      new FormData(e.currentTarget),
    )
    wait(true)
    try {
      solve(await post('my-problems', { title, description, cases }))
    } catch (e) {
      notify(message(e))
      wait(false)
    }
  }
  return (
    <>
      <button className="link crumb" onClick={back}>
        <ArrowLeft size={15} />
        {seed ? 'Back' : 'All topics'}
      </button>
      <Title
        title="My problems"
        kicker="Coding lab"
        desc="Save your own problem statements and test cases to this account. Attempts and successful solves count in your history. Example checks do not affect mastery."
      >
        <button className="primary" onClick={() => edit(!form)}>
          {form ? (
            'Show my list'
          ) : (
            <>
              <Plus size={16} />
              Add a problem
            </>
          )}
        </button>
      </Title>
      {form && seed && (
        <div className="callout">
          {seed.mode === 'manual'
            ? 'This platform did not supply a complete public problem and test pair. Add the statement and examples you have permission to use here.'
            : 'Adjust the local input format or add your own tests. Save to create a personal copy.'}
        </div>
      )}
      {form ? (
        <form className="panel stack personalForm" onSubmit={add}>
          <label>
            Problem title
            <input
              defaultValue={seed?.title}
              name="title"
              placeholder="Example: Sum two numbers"
              maxLength={110}
              required
            />
          </label>
          <label>
            Problem statement
            <textarea
              defaultValue={seed?.description}
              name="description"
              rows="4"
              placeholder="Describe what to calculate and the input and output format."
              maxLength={9000}
              required
            />
          </label>
          {cases.map((c, i) => (
            <div key={i} className="personalCase">
              <div className="between">
                <strong>Case {i + 1}</strong>
                {cases.length > 1 && (
                  <button
                    aria-label={'Remove case ' + (i + 1)}
                    className="link"
                    type="button"
                    onClick={() => set(cases.filter((_, j) => i !== j))}
                  >
                    <Trash2 size={15} />
                    Remove
                  </button>
                )}
              </div>
              <div>
                {['stdin', 'expected'].map((k) => (
                  <label key={k}>
                    {k === 'stdin' ? 'Input' : 'Expected output'}
                    <textarea
                      rows="2"
                      aria-label={
                        'Case ' +
                        (i + 1) +
                        ' ' +
                        (k === 'stdin' ? 'input' : 'output')
                      }
                      value={c[k]}
                      onChange={(e) =>
                        set(
                          cases.map((v, j) =>
                            i === j ? { ...v, [k]: e.target.value } : v,
                          ),
                        )
                      }
                      maxLength={k === 'stdin' ? 4000 : 2000}
                      required={k === 'expected'}
                    />
                  </label>
                ))}
              </div>
            </div>
          ))}
          <div className="between">
            <button
              className="outline"
              type="button"
              disabled={cases.length >= 8}
              onClick={() => set([...cases, empty()])}
            >
              <Plus size={15} />
              Add test case
            </button>
            <button className="primary" disabled={busy} type="submit">
              Save and solve
            </button>
          </div>
        </form>
      ) : (
        <section className="stack panel">
          {rows.length === 0 && (
            <p>
              {busy
                ? 'Loading…'
                : 'Choose Add a problem to practise a question from your notes with your own examples.'}
            </p>
          )}
          {rows.map((t) => (
            <div className="between privateRow" key={t.id}>
              <button className="link" onClick={() => solve(t)}>
                {t.title}
                <ChevronRight size={16} />
              </button>
              <button
                className="link"
                disabled={busy}
                onClick={() => discard(t)}
                aria-label={'Delete ' + t.title}
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))}
          {more && (
            <button
              disabled={busy}
              className="outline"
              onClick={() => fetchList(rows.length)}
            >
              Load more
            </button>
          )}
        </section>
      )}
    </>
  )
}
