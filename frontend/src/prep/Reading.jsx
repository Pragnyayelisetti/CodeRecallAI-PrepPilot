import { useState } from 'react'
import { RotateCcw, Copy, Check, Lightbulb } from 'lucide-react'

const initial = [8, 3, 5, 2, 7]
function ArrayLab() {
  const [a, put] = useState(initial),
    [idx, select] = useState(2),
    [value, write] = useState('9'),
    [note, say] = useState('Select a cell to inspect its index and address.')
  const invalid =
    value.trim() === '' || !Number.isInteger(+value) || Math.abs(+value) > 99
  function edit(action) {
    let next = [...a]
    if (action === 'Replace') {
      say(
        'Changed a[' +
          idx +
          '] from ' +
          a[idx] +
          ' to ' +
          value +
          '. No other cell moved.',
      )
      next[idx] = +value
    } else if (action === 'Insert before') {
      next.splice(idx, 0, +value)
      say(
        'Shifted ' +
          (a.length - idx) +
          ' element(s) right and inserted ' +
          value +
          ' at index ' +
          idx +
          '.',
      )
    } else if (action === 'Delete') {
      next.splice(idx, 1)
      say(
        'Removed ' +
          a[idx] +
          ' and shifted ' +
          (a.length - idx - 1) +
          ' element(s) left.',
      )
      select(Math.min(idx, next.length - 1))
    } else if (action === 'Rotate right') {
      next.unshift(next.pop())
      select((idx + 1) % a.length)
      say(
        'Moved the last value to index 0. All other values moved one position right.',
      )
    } else {
      next = [...initial]
      select(2)
      write('9')
      say('Back to five elements.')
    }
    put(next)
  }
  return (
    <div className="arrayDemo">
      <div className="between">
        <strong>Array playground</strong>
        <button className="link" onClick={() => edit('Reset')}>
          <RotateCcw size={14} />
          Reset
        </button>
      </div>
      <div className="cells">
        {a.map((x, i) => (
          <button
            key={i}
            aria-label={'Index ' + i + ', value ' + x}
            aria-pressed={i === idx}
            onClick={() => {
              select(i)
              say('Selected index ' + i + '. Its byte offset is ' + 4 * i + '.')
            }}
          >
            <small>[{i}]</small>
            <b>{x}</b>
            <small>{1000 + i * 4}</small>
          </button>
        ))}
      </div>
      <small>Index above · Address below · 4 bytes per integer</small>
      <div className="cellInfo">
        <span>
          a[{idx}] = <b>{a[idx]}</b>
        </span>
        <span>
          Address <b>{1000 + idx * 4}</b>
        </span>
        <span>
          Sum through [{idx}]{' '}
          <b>{a.slice(0, idx + 1).reduce((x, y) => x + y, 0)}</b>
        </span>
      </div>
      <div className="cellEdit">
        <input
          type="number"
          min="-99"
          max="99"
          aria-label="Cell value"
          value={value}
          onChange={(e) => write(e.target.value)}
        />
        {['Replace', 'Insert before', 'Delete', 'Rotate right'].map((s, i) => (
          <button
            key={s}
            className="outline"
            disabled={
              (i < 2 && invalid) ||
              (i === 1 && a.length === 8) ||
              (i === 2 && a.length <= 1)
            }
            onClick={() => edit(s)}
          >
            {s}
          </button>
        ))}
      </div>
      <p aria-live="polite">
        {invalid ? 'Enter a whole number between −99 and 99.' : note}{' '}
        {a.length === 8 ? 'The playground holds eight cells.' : ''}
      </p>
    </div>
  )
}
export default function Reading({ u, topic }) {
  const [copied, set] = useState('')
  return (
    <div className="textbook">
      <p>{u.lesson}</p>
      <h3>How it works</h3>
      <p>{u.concept}</p>
      {topic === 'Arrays' && u.title === 'What is an array?' && <ArrayLab />}
      <div className="workedReading">
        <h4>Worked example</h4>
        <p>{u.sample}</p>
      </div>
      <div className="lessonCode">
        <div className="between">
          <span>
            {u.language === 'C++'
              ? 'C++ · inside main, with standard headers and namespace std'
              : u.language}
          </span>
          <button
            onClick={async () => {
              try {
                await navigator.clipboard.writeText(u.snippet)
                set('Copied')
              } catch {
                set('Select to copy')
              }
              setTimeout(() => set(''), 2000)
            }}
          >
            {copied === 'Copied' ? <Check size={14} /> : <Copy size={14} />}
            {copied || 'Copy'}
          </button>
        </div>
        <pre>
          <code>{u.snippet}</code>
        </pre>
      </div>
      <h3>
        {['Pseudocode', 'C++'].includes(u.language)
          ? 'Cost and trade-offs'
          : 'What to consider'}
      </h3>
      <p>{u.tradeoff}</p>
      <div className="lessonTrap">
        <Lightbulb size={20} />
        <div>
          <h4>Common mistake</h4>
          <p>{u.trap}</p>
        </div>
      </div>
      {topic === 'Arrays' && u.title !== 'What is an array?' && (
        <details>
          <summary>Experiment in the array playground</summary>
          <ArrayLab />
        </details>
      )}
    </div>
  )
}
