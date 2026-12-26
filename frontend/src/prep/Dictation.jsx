import { useEffect, useRef, useState } from 'react'
import { Mic, Square } from 'lucide-react'
const Speech = window.SpeechRecognition || window.webkitSpeechRecognition
export default function Dictation({ write }) {
  const [active, set] = useState(false),
    [failed, warn] = useState(false),
    recorder = useRef()
  useEffect(
    () => () => {
      const r = recorder.current
      if (r) {
        r.onresult = r.onend = r.onerror = null
        r.abort()
      }
    },
    [],
  )
  if (!Speech) return null
  function toggle() {
    if (active) {
      recorder.current?.stop()
      return
    }
    window.speechSynthesis?.cancel()
    const r = new Speech()
    recorder.current = r
    r.continuous = true
    r.lang = 'en-IN'
    r.interimResults = false
    r.onresult = (e) => {
      for (let i = e.resultIndex; i < e.results.length; i++) {
        if (e.results[i].isFinal) {
          const phrase = e.results[i][0].transcript
          write((old) => (old + ' ' + phrase).trim().slice(0, 5000))
        }
      }
    }
    r.onend = () => set(false)
    r.onerror = () => {
      warn(true)
      set(false)
    }
    try {
      r.start()
      set(true)
      warn(false)
    } catch {
      warn(true)
    }
  }
  return (
    <div>
      <button className="link" onClick={toggle}>
        {active ? <Square size={15} /> : <Mic size={15} />}
        {active ? 'Stop dictation' : 'Dictate answer'}
      </button>
      <small>
        {failed
          ? 'Dictation unavailable. Please type your answer.'
          : 'Optional. Your browser may send microphone audio to its speech provider. Only submitted text goes to CodeRecall.'}
      </small>
    </div>
  )
}
