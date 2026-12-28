import { useState } from 'react'
import { Shuffle } from 'lucide-react'

function build(brief, variant) {
  const index = ['Easy', 'Medium', 'Hard'].indexOf(brief.level)
  const take = (base, count = 9) =>
    base * (1 + Math.floor(Math.random() * count))
  const amount = take(2 + index) + 3
  const factor = take(1, 4) + index + 1
  const time = take(10, 8)
  const resource = brief.title.split(' · ')[0]
  const lld = brief.topic === 'LLD'
  const trials = lld
    ? [
        [
          'Concurrency guard',
          'The ' +
            resource +
            ' model has ' +
            amount +
            ' available slots. ' +
            (amount + factor) +
            ' distinct clients request one slot each before the next release. Each reservation must be atomic. How many requests must be rejected at minimum?',
          factor,
          'Successful reservations are bounded by the initial capacity. Record the availability check and decrement in the same transaction. Test the last slot with two concurrent requests.',
        ],
        [
          'Retry safety',
          'The ' +
            resource +
            ' service accepts ' +
            amount +
            ' unique mutation keys. Each first attempt commits but its reply is lost. Each client sends ' +
            factor +
            ' more copies using the same key. How many duplicate side effects must your design prevent?',
          amount * factor,
          'Multiply the number of keys by retries per key. Persist the key, request fingerprint and committed result atomically. A replay returns the original result.',
        ],
        [
          'Optimistic locking',
          'In ' +
            resource +
            ', ' +
            factor +
            ' clients read version ' +
            amount +
            ' and prepare conflicting changes. Each tries exactly one compare-and-set against the original version. How many writes must fail if the first commit succeeds?',
          factor - 1,
          'Only one writer can advance version ' +
            amount +
            '. Other writers must reload and revalidate their intent before retrying.',
        ],
      ]
    : [
        [
          'Burst recovery',
          'A ' +
            resource +
            ' worker pool normally runs at capacity, processing ' +
            amount * 100 +
            ' requests/s. Arrival rate rises to ' +
            factor +
            ' times that rate for ' +
            time +
            ' seconds. The queue starts empty. How many requests will await processing at the end?',
          amount * 100 * (factor - 1) * time,
          'Multiply excess arrivals per second by burst duration. To drain the queue, processing capacity must exceed the normal arrival rate after the spike.',
        ],
        [
          'Failure budget',
          'Each ' +
            resource +
            ' replica safely serves ' +
            time * 10 +
            ' requests/s. For a peak of ' +
            amount * 100 +
            ' requests/s, how many replicas must be provisioned to tolerate ' +
            (factor - 1) +
            ' unavailable replicas?',
          Math.ceil((amount * 100) / (time * 10)) + factor - 1,
          'Round peak traffic divided by safe throughput up to the next integer, then add the unavailable count. This assumes balanced traffic and independent replicas.',
        ],
        [
          'Storage planning',
          'The ' +
            resource +
            ' pipeline receives ' +
            amount +
            ' MB of new data per minute. With ' +
            factor +
            ' copies including the primary, how many MB do you need for ' +
            time +
            ' minutes before compression or indexing?',
          amount * factor * time,
          'Multiply the ingestion rate by the retention time and the total copies. Budget separately for write amplification, indexes and rebuilds.',
        ],
      ]
  return trials[variant % 3]
}
export default function DesignExercise({ brief }) {
  const [variant, change] = useState(
    ['Easy', 'Medium', 'Hard'].indexOf(brief.level),
  )
  const [test, set] = useState(() => build(brief, variant))
  const [answer, write] = useState(''),
    [shown, reveal] = useState(false)
  return (
    <details className="designExercise">
      <summary>Try a changing constraint</summary>
      <div className="between">
        <h3>{test[0]}</h3>
        <button
          className="link"
          onClick={() => {
            change(variant + 1)
            set(build(brief, variant + 1))
            write('')
            reveal(false)
          }}
        >
          <Shuffle size={15} />
          New scenario
        </button>
      </div>
      <p>{test[1]}</p>
      <form
        className="revButtons"
        onSubmit={(e) => {
          e.preventDefault()
          reveal(true)
        }}
      >
        <input
          type="number"
          min="0"
          step="1"
          required
          placeholder="Your answer"
          aria-label="Scenario answer"
          value={answer}
          onChange={(e) => {
            write(e.target.value)
            reveal(false)
          }}
        />
        <button className="outline">Check calculation</button>
      </form>
      {shown && (
        <div role="status" className="callout">
          <b>
            {Number(answer) === test[2] ? 'Correct · ' : 'Expected '}
            {test[2]}
          </b>
          <p>{test[3]}</p>
        </div>
      )}
      <small>
        This is an independent extension. Your saved design uses the original
        brief.
      </small>
    </details>
  )
}
