import { useState, lazy, Suspense } from 'react'
import { message, post, usePrep } from './shared'
const SourceEditor = lazy(() => import('./SourceEditor'))
export default function ExampleDraft({ task, lang }) {
  const { data, notify } = usePrep()
  const [draft, set] = useState(),
    [busy, wait] = useState(false)
  async function generate() {
    wait(true)
    try {
      set(
        await post('example-draft', {
          title: task.title,
          description: task.description,
          cases: task.cases,
          language: lang,
        }),
      )
    } catch (e) {
      notify(message(e))
    } finally {
      wait(false)
    }
  }
  return (
    <details className="draftView">
      <summary>Efficient solution · {lang}</summary>
      {!data.coach ? (
        <p>
          For custom problems, set ENABLE_CODE_COACH=true with a configured AI
          provider in backend/.env and restart. Built-in problems include
          offline solutions.
        </p>
      ) : draft ? (
        <>
          <p>{draft.reasoning}</p>
          <b>{draft.complexity}</b>
          <p>
            AI draft · Review the code and check the examples before using it.
            Complexity is an estimate.
          </p>
          <Suspense fallback="Loading…">
            <SourceEditor language={lang} readOnly example value={draft.code} />
          </Suspense>
          <button
            className="outline"
            onClick={() =>
              navigator.clipboard
                .writeText(draft.code)
                .then(() => notify('Copied'))
                .catch(() => notify('Select the code to copy it.'))
            }
          >
            Copy draft
          </button>
        </>
      ) : (
        <>
          <p>
            Requesting a draft sends the problem statement and up to four
            examples to {data.coach}. Your attempts stay out of this request.
          </p>
          <button disabled={busy} onClick={generate} className="outline">
            {busy ? 'Preparing draft…' : 'Request a ' + lang + ' solution'}
          </button>
        </>
      )}
    </details>
  )
}
