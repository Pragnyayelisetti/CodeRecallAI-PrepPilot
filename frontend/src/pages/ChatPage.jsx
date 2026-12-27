import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import React, { useState, useRef, useEffect } from 'react'
import {
  ArrowUp,
  ArrowDown,
  Copy,
  Check,
  Sparkles,
  RefreshCw,
  Square,
  History,
  SquarePen,
  Trash2,
  BookOpen,
  Route,
  Code2,
  Lightbulb,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { ragApi } from '../services/api'
// Clean up stray emphasis left by some providers only in prose nodes.
// Code spans, code fences and arithmetic are preserved.
function tidyAnswer() {
  return (tree) => {
    function walk(node) {
      if (node.type === 'text') {
        node.value = node.value
          .replace(/\*{3,}/g, '')
          .replace(/(^|\s)\*\*(?=\S)|\*\*(?=\s|$)/g, '')
          .replace(/^[💡⚠🚀]\uFE0F?\s*/u, '')
      }
      node.children?.forEach(walk)
    }
    walk(tree)
  }
}

const prompts = [
  [
    Route,
    'Plan my practice',
    'Which topic should I work on next based on my submissions?',
  ],
  [Code2, 'Review my approach', 'How did I approach binary search?'],
  [Lightbulb, 'Spot a pattern', 'What mistakes do I make in graph problems?'],
  [BookOpen, 'Improve a solution', 'How can I improve my greedy solutions?'],
]
function Clipboard({ text, label = 'Copy answer' }) {
  const [status, set] = useState('')
  return (
    <button
      type="button"
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(text)
          set('Copied')
        } catch {
          set('Select text to copy')
        }
        setTimeout(() => set(''), 2000)
      }}
    >
      {status === 'Copied' ? <Check size={15} /> : <Copy size={15} />}
      {status || label}
    </button>
  )
}
const markdown = {
  img: () => null,
  a: ({ href, children }) =>
    /^https?:\/\//i.test(href || '') ? (
      <a href={href} target="_blank" rel="noopener noreferrer">
        {children}
      </a>
    ) : (
      <span>{children}</span>
    ),
  pre: ({ children }) => (
    <div className="snippet">
      <div>
        <span>
          {children?.props?.className?.replace('language-', '') || 'Code'}
        </span>
        <Clipboard
          label="Copy code"
          text={String(children?.props?.children || '')}
        />
      </div>
      <pre>{children}</pre>
    </div>
  ),
  table: ({ children }) => (
    <div className="scrollTable">
      <table>{children}</table>
    </div>
  ),
}
const Answer = React.memo(function Answer({ msg }) {
  return (
    <article className="coachReply">
      <div className="byCoach">
        <Sparkles size={17} />
        CodeRecall
      </div>
      <div className="mentorText">
        <Markdown
          skipHtml
          remarkPlugins={[remarkGfm, tidyAnswer]}
          components={markdown}
        >
          {msg.text}
        </Markdown>
      </div>
      <div className="responseTools">
        <Clipboard text={msg.text} />
        {msg.sources?.length > 0 && (
          <details>
            <summary>
              {msg.sources.length} related submission
              {msg.sources.length > 1 ? 's' : ''}
            </summary>
            {msg.sources.map((s, i) => (
              <p key={i}>
                <b>{s.problem_title}</b> · {s.platform} · {s.language} · #
                {s.submission_id}
                {!s.has_source_code ? ' · Result only' : ''}
              </p>
            ))}
          </details>
        )}
      </div>
    </article>
  )
})
function blank() {
  return { id: Date.now(), messages: [] }
}
export default function ChatPage() {
  const { user } = useAuth(),
    key = user.id + '|coach-v1'
  const [saved, update] = useState(() => {
    try {
      return JSON.parse(sessionStorage.getItem(key)) || []
    } catch {
      return []
    }
  })
  const [current, set] = useState(() => saved[0] || blank()),
    [query, type] = useState(''),
    [busy, wait] = useState(false),
    [history, toggle] = useState(false),
    [down, more] = useState(false)
  const log = useRef(),
    area = useRef(),
    req = useRef(),
    latest = useRef(),
    scroll = useRef(true)
  const { messages } = current
  useEffect(() => () => req.current?.abort(), [])
  useEffect(() => {
    try {
      sessionStorage.setItem(
        key,
        JSON.stringify(
          saved.map((s) => ({ ...s, messages: s.messages.slice(-30) })),
        ),
      )
    } catch {
      try {
        sessionStorage.removeItem(key)
      } catch {}
    }
  }, [key, saved])
  useEffect(() => {
    let t = area.current
    t.style.height = 'auto'
    t.style.height = t.scrollHeight + 'px'
  }, [query])
  function position() {
    const b = log.current
    more(b.scrollHeight - b.clientHeight - b.scrollTop > 90)
  }
  useEffect(() => {
    const b = log.current
    if (scroll.current && latest.current)
      b.scrollTop = latest.current.offsetTop - 16
    scroll.current = true
    position()
    const ro = new ResizeObserver(position)
    ro.observe(b)
    return () => ro.disconnect()
  }, [messages, busy])
  function change(next) {
    req.current?.abort()
    req.current = null
    wait(false)
    type('')
    toggle(false)
    set(next)
  }
  function save(rows) {
    const next = { id: current.id, messages: rows }
    set(next)
    update((old) => [next, ...old.filter((s) => s.id !== next.id)].slice(0, 8))
  }
  async function send(raw, again = false) {
    const q = raw.trim()
    if (!q || busy || req.current) return
    const before = again ? messages.slice(0, -2) : messages
    const rows = [...before, { me: true, text: q }]
    const previous = before
      .filter((m, i) => m.me && before[i + 1] && !before[i + 1].error)
      .slice(-2)
      .map((m) => m.text.slice(0, 680))
      .join('\n')
    const control = new AbortController()
    req.current = control
    type('')
    wait(true)
    set({ id: current.id, messages: rows })
    toggle(false)
    area.current.focus()
    try {
      const data = await ragApi.queryKnowledge(q, 5, control.signal, previous)
      if (!control.signal.aborted)
        save([...rows, { text: data.answer, sources: data.sources }])
    } catch (e) {
      if (!control.signal.aborted)
        save([
          ...rows,
          {
            error: true,
            text:
              typeof e.response?.data?.detail === 'string'
                ? e.response.data.detail
                : 'Could not reach your coach. Check your connection and retry.',
          },
        ])
    } finally {
      if (req.current === control) {
        req.current = null
        wait(false)
      }
    }
  }
  function stop() {
    req.current?.abort()
    req.current = null
    wait(false)
    save([...messages, { error: true, text: 'Response stopped.' }])
  }
  return (
    <div
      className="coach"
      onKeyDown={(e) => {
        if (e.key === 'Escape') toggle(false)
      }}
    >
      <div className="coachNav">
        <button aria-expanded={history} onClick={() => toggle(!history)}>
          <History size={17} />
          Recent
        </button>
        <button
          onClick={() => {
            change(blank())
            area.current.focus()
          }}
        >
          <SquarePen size={16} />
          New chat
        </button>
        {history && (
          <>
            <button
              className="historyShade"
              aria-label="Close recent chats"
              onClick={() => toggle(false)}
            />
            <div className="historyList">
              <b>Recent chats</b>
              <small>Up to 8 chats in this tab · Last 15 exchanges each</small>
              {saved.length === 0 && <p>No saved conversations yet.</p>}
              {saved.map((s) => (
                <div key={s.id}>
                  <button onClick={() => change(s)}>
                    {s.messages[0].text}
                  </button>
                  <button
                    aria-label="Delete chat"
                    onClick={() => {
                      update(saved.filter((x) => x.id !== s.id))
                      if (s.id === current.id) change(blank())
                    }}
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
      <div
        className="coachLog"
        role="log"
        aria-label="Conversation"
        ref={log}
        onScroll={() => {
          position()
          if (busy)
            scroll.current =
              log.current.scrollHeight -
                log.current.clientHeight -
                log.current.scrollTop <
              100
        }}
      >
        {!messages.length ? (
          <div className="welcomeCoach">
            <span>
              <Sparkles size={25} />
            </span>
            <h1>What would you like to work on?</h1>
            <p>Ask about your code, past attempts or what to practise next.</p>
            <div className="coachTopics">
              {prompts.map(([Icon, label, q]) => (
                <button key={label} onClick={() => send(q)}>
                  <Icon size={19} />
                  <span>
                    <b>{label}</b>
                    {q}
                  </span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="thread">
            {messages.map((m, i) => (
              <div ref={i === messages.length - 1 ? latest : null} key={i}>
                {m.me ? (
                  <div className="myQuestion">{m.text}</div>
                ) : m.error ? (
                  <div className="coachError" role="alert">
                    {m.text}
                    {i === messages.length - 1 && (
                      <button onClick={() => send(messages[i - 1].text, true)}>
                        <RefreshCw size={15} />
                        Retry
                      </button>
                    )}
                  </div>
                ) : (
                  <Answer msg={m} />
                )}
              </div>
            ))}
            {busy && (
              <div role="status" className="byCoach">
                <Sparkles size={17} />
                Reviewing your submissions…
              </div>
            )}
          </div>
        )}
      </div>
      <div className="writeCoach">
        {down && messages.length > 0 && (
          <button
            aria-label="Jump to latest"
            className="toLatest"
            onClick={() =>
              log.current.scrollTo({
                top: log.current.scrollHeight,
                behavior: 'smooth',
              })
            }
          >
            <ArrowDown size={19} />
          </button>
        )}
        <form
          onSubmit={(e) => {
            e.preventDefault()
            send(query)
          }}
        >
          <textarea
            rows={1}
            aria-label="Ask your coach"
            ref={area}
            maxLength={6000}
            value={query}
            placeholder="Ask about your code or practice…"
            onChange={(e) => type(e.target.value)}
            onKeyDown={(e) => {
              if (
                e.key === 'Enter' &&
                !e.shiftKey &&
                !e.nativeEvent.isComposing
              ) {
                e.preventDefault()
                send(query)
              }
            }}
          />
          {busy ? (
            <button
              type="button"
              key="stop"
              aria-label="Stop response"
              onClick={stop}
            >
              <Square size={15} fill="currentColor" />
            </button>
          ) : (
            <button
              type="submit"
              key="submit"
              aria-label="Send message"
              disabled={!query.trim()}
            >
              <ArrowUp size={20} strokeWidth={2.6} />
            </button>
          )}
        </form>
        <small>
          Check important details against your submissions.
          <span> Shift + Enter for a new line.</span>
        </small>
      </div>
    </div>
  )
}
