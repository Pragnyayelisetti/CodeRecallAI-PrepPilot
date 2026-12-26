import { useState } from 'react'
import { post, message, usePrep } from './shared'
import { Sparkles, ArrowRight } from 'lucide-react'
export default function CodeQuiz({ topic, code, language }) {
  const { data, notify } = usePrep(),
    [quiz, set] = useState(null),
    [busy, wait] = useState(false),
    [i, next] = useState(0),
    [choice, pick] = useState(null)
  if (!data.coach) return null
  async function generate() {
    wait(true)
    try {
      set(await post('run', { action: 'coach', topic, code, language }))
    } catch (e) {
      notify(message(e))
    } finally {
      wait(false)
    }
  }
  if (!quiz)
    return (
      <div className="example">
        <strong>Optional code coach</strong>
        <p>
          Generate a quiz about specific lines in your program. This sends your
          source and the sample problem to {data.coach}. Remove secrets first.
        </p>
        <button className="outline" disabled={busy} onClick={generate}>
          <Sparkles size={15} />
          {busy ? 'Building quiz…' : 'Send code and create quiz'}
        </button>
      </div>
    )
  const move = quiz.moves[i]
  return (
    <div className="example stack">
      <strong>AI walkthrough · Check predictions against a real run</strong>
      {move ? (
        <>
          <pre>
            {move.line} {code.split('\n')[move.line - 1]}
          </pre>
          <p>{move.prompt}</p>
          {move.choices.map((x, j) => (
            <button
              className={'outline ' + (choice === j ? 'picked' : '')}
              key={j}
              disabled={choice !== null}
              onClick={() => pick(j)}
            >
              {x}
            </button>
          ))}
          {choice !== null && (
            <>
              <small>
                {choice === move.correct
                  ? 'Correct!'
                  : 'Expected ' + move.choices[move.correct] + '.'}{' '}
                {move.why}
              </small>
              <button
                className="link"
                onClick={() => {
                  pick(null)
                  next(i + 1)
                }}
              >
                Continue <ArrowRight size={15} />
              </button>
            </>
          )}
        </>
      ) : (
        <p>{quiz.improvement}</p>
      )}
    </div>
  )
}
