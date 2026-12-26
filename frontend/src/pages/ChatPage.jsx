import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import React, { useState, useRef, useEffect } from 'react'
import {
  MessageSquareCode,
  Send,
  Sparkles,
  Bot,
  User as UserIcon,
  RefreshCw,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { ragApi } from '../services/api'

const SAMPLE_QUESTIONS = [
  'How did I approach binary search?',
  'What mistakes do I make in graph problems?',
  'How can I improve my greedy solutions?',
  'What is my approach to prefix sums?',
]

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
const ChatPage = () => {
  const { user } = useAuth()
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'assistant',
      text: `Hi ${user?.full_name?.split(' ')[0] || user?.username || 'there'}! Which topic or submission would you like to revisit?`,
      sources: [],
      timestamp: new Date().toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit',
      }),
    },
  ])
  const [inputQuery, setInputQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const thread = useRef()
  useEffect(() => {
    const box = thread.current
    if (box) box.scrollTop = box.lastElementChild?.offsetTop - box.offsetTop - 8
  }, [messages, loading])
  const handleSend = async (e, customQuery = null) => {
    if (e) e.preventDefault()
    const queryText = customQuery || inputQuery
    if (!queryText.trim() || loading) return

    const userTimestamp = new Date().toLocaleTimeString([], {
      hour: '2-digit',
      minute: '2-digit',
    })

    const userMessage = {
      id: Date.now(),
      sender: 'user',
      text: queryText.trim(),
      timestamp: userTimestamp,
    }

    setMessages((prev) => [...prev, userMessage])
    setInputQuery('')
    setLoading(true)
    setError('')

    try {
      const data = await ragApi.queryKnowledge(queryText.trim(), 5)

      const assistantMessage = {
        id: Date.now() + 1,
        sender: 'assistant',
        text: data.answer,
        sources: data.sources || [],
        retrievalCount: data.retrieval_count || 0,
        hasRelevantContext: data.has_relevant_context,
        timestamp: new Date().toLocaleTimeString([], {
          hour: '2-digit',
          minute: '2-digit',
        }),
      }

      setMessages((prev) => [...prev, assistantMessage])
    } catch (err) {
      const detail = err.response?.data?.detail
      let msg = 'Failed to generate answer from backend.'
      if (typeof detail === 'string') {
        msg = detail
      } else if (detail && typeof detail === 'object') {
        msg = JSON.stringify(detail)
      } else if (err.message) {
        msg = err.message
      }
      setError(msg)

      const errorMessage = {
        id: Date.now() + 1,
        sender: 'assistant',
        isError: true,
        text: `Error: ${msg}`,
        sources: [],
        timestamp: new Date().toLocaleTimeString([], {
          hour: '2-digit',
          minute: '2-digit',
        }),
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={styles.container}>
      {/* Page Header Banner */}
      <div className="glass-panel" style={styles.headerBanner}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
          <div style={styles.iconBox}>
            <MessageSquareCode size={24} color="#5848d4" />
          </div>
          <div>
            <h1 style={styles.title}>Knowledge chat</h1>
            <p style={styles.subtitle}>
              Ask questions about your saved solutions and practice history.
            </p>
          </div>
        </div>

        <div style={styles.statusBadge}>
          <Sparkles size={14} color="#08735c" />
          <span>Practice coach</span>
        </div>
      </div>

      {/* Main Chat Panel */}
      <div className="glass-panel" style={styles.chatPanel}>
        {/* Messages Container */}
        <div
          ref={thread}
          role="log"
          style={{ ...styles.messagesContainer, position: 'relative' }}
        >
          {messages.map((msg) => (
            <div
              key={msg.id}
              style={{
                ...styles.messageRow,
                justifyContent:
                  msg.sender === 'user' ? 'flex-end' : 'flex-start',
              }}
            >
              {msg.sender === 'assistant' && (
                <div style={styles.botAvatar}>
                  <Bot size={18} color="#5848d4" />
                </div>
              )}

              <div
                style={{
                  ...styles.messageBubble,
                  ...(msg.sender === 'user'
                    ? styles.userBubble
                    : styles.assistantBubble),
                  ...(msg.isError ? styles.errorBubble : {}),
                }}
              >
                {msg.sender === 'assistant' && !msg.isError ? (
                  <div className="mentorText">
                    <Markdown
                      skipHtml
                      remarkPlugins={[remarkGfm, tidyAnswer]}
                      components={{
                        img: () => null,
                        a: ({ href, children }) =>
                          /^https?:\/\//i.test(href || '') ? (
                            <a
                              href={href}
                              target="_blank"
                              rel="noopener noreferrer"
                            >
                              {children}
                            </a>
                          ) : (
                            <span>{children}</span>
                          ),
                      }}
                    >
                      {msg.text}
                    </Markdown>
                  </div>
                ) : (
                  <div style={styles.messageText}>{msg.text}</div>
                )}

                <div
                  style={{
                    ...styles.timestamp,
                    color: msg.sender === 'user' ? '#edebff' : 'var(--muted)',
                  }}
                >
                  {msg.timestamp}
                </div>
              </div>

              {msg.sender === 'user' && (
                <div style={styles.userAvatar}>
                  <UserIcon size={18} color="#fff" />
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div style={{ ...styles.messageRow, justifyContent: 'flex-start' }}>
              <div style={styles.botAvatar}>
                <Bot size={18} color="#5848d4" />
              </div>
              <div
                style={{
                  ...styles.messageBubble,
                  ...styles.assistantBubble,
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.6rem',
                }}
              >
                <RefreshCw size={16} className="spin" color="#5848d4" />
                <span style={{ fontSize: '0.85rem', color: 'var(--muted)' }}>
                  Reviewing your submissions…
                </span>
              </div>
            </div>
          )}
        </div>

        {/* Preset Sample Suggestions */}
        <div style={styles.samplesRow}>
          <span
            style={{
              fontSize: '0.78rem',
              color: 'var(--muted)',
              fontWeight: '600',
            }}
          >
            Try a question
          </span>
          {SAMPLE_QUESTIONS.map((q, idx) => (
            <button
              key={idx}
              disabled={loading}
              onClick={(e) => {
                setInputQuery(q)
                handleSend(e, q)
              }}
              style={styles.sampleChip}
            >
              {q}
            </button>
          ))}
        </div>

        {/* Input Bar */}
        <form onSubmit={(e) => handleSend(e)} style={styles.inputForm}>
          <input
            type="text"
            placeholder="Ask about a submission or topic…"
            value={inputQuery}
            onChange={(e) => setInputQuery(e.target.value)}
            disabled={loading}
            className="input-field"
            style={{ paddingRight: '3.5rem', fontSize: '0.92rem' }}
          />
          <button
            type="submit"
            aria-label="Send question"
            className="btn-primary"
            disabled={loading || !inputQuery.trim()}
            style={styles.sendBtn}
          >
            {loading ? (
              <RefreshCw size={16} className="spin" />
            ) : (
              <Send size={16} />
            )}
          </button>
        </form>
      </div>
    </div>
  )
}

const styles = {
  container: {
    padding: '2rem',
    display: 'flex',
    flexDirection: 'column',
    gap: '1.25rem',
    height: 'calc(100dvh - 69px)',
    minHeight: '650px',
  },
  headerBanner: {
    padding: '1.25rem 2rem',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: '1rem',
    flexWrap: 'wrap',
  },
  iconBox: {
    width: '42px',
    height: '42px',
    borderRadius: '10px',
    background: 'var(--pale)',
    border: '1px solid #dcd7ff',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
  },
  title: {
    fontSize: '1.5rem',
    fontWeight: '800',
    color: 'var(--ink)',
  },
  subtitle: {
    fontSize: '0.85rem',
    color: 'var(--muted)',
    marginTop: '0.15rem',
  },
  statusBadge: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.4rem',
    background: 'rgba(16, 185, 129, 0.12)',
    border: '1px solid rgba(16, 185, 129, 0.3)',
    padding: '0.4rem 0.85rem',
    borderRadius: '20px',
    fontSize: '0.8rem',
    color: '#08735c',
    fontWeight: '600',
  },
  chatPanel: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    overflow: 'hidden',
    padding: '1.25rem',
    gap: '1rem',
  },
  messagesContainer: {
    flex: 1,
    overflowY: 'auto',
    display: 'flex',
    flexDirection: 'column',
    gap: '1.25rem',
    paddingRight: '0.5rem',
  },
  messageRow: {
    display: 'flex',
    alignItems: 'flex-start',
    gap: '0.75rem',
  },
  botAvatar: {
    width: '34px',
    height: '34px',
    borderRadius: '50%',
    background: 'var(--pale)',
    border: '1px solid #dcd7ff',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    flexShrink: 0,
  },
  userAvatar: {
    width: '34px',
    height: '34px',
    borderRadius: '50%',
    background: '#4f46e5',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    flexShrink: 0,
  },
  messageBubble: {
    maxWidth: 'min(88%, 760px)',
    minWidth: 0,
    padding: '0.9rem 1.2rem',
    borderRadius: '14px',
    display: 'flex',
    flexDirection: 'column',
    gap: '0.5rem',
    lineHeight: '1.5',
    fontSize: '0.9rem',
  },
  userBubble: {
    background: '#4f46e5',
    color: '#ffffff',
    borderBottomRightRadius: '2px',
  },
  assistantBubble: {
    background: 'var(--paper)',
    border: '1px solid var(--line)',
    color: 'var(--ink)',
    borderBottomLeftRadius: '2px',
  },
  errorBubble: {
    background: '#fff0f1',
    border: '1px solid rgba(239, 68, 68, 0.3)',
    color: '#ba334f',
  },
  messageText: {
    whiteSpace: 'pre-wrap',
  },
  timestamp: {
    fontSize: '0.7rem',
    color: 'var(--muted)',
    alignSelf: 'flex-end',
    marginTop: '0.25rem',
  },
  sourcesBox: {
    marginTop: '0.5rem',
    paddingTop: '0.65rem',
    borderTop: '1px solid var(--line)',
    display: 'flex',
    flexDirection: 'column',
    gap: '0.5rem',
  },
  sourcesHeader: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.4rem',
    fontSize: '0.78rem',
    fontWeight: '700',
    color: '#5141c4',
  },
  sourcesGrid: {
    display: 'flex',
    flexDirection: 'column',
    gap: '0.4rem',
  },
  sourceChip: {
    background: 'var(--paper)',
    border: '1px solid var(--line)',
    borderRadius: '6px',
    padding: '0.5rem 0.75rem',
    fontSize: '0.78rem',
  },
  sourceTitle: {
    fontWeight: '600',
    color: 'var(--ink)',
  },
  sourceMeta: {
    fontSize: '0.72rem',
    color: 'var(--muted)',
    display: 'flex',
    gap: '0.4rem',
    marginTop: '0.15rem',
  },
  noContextBadge: {
    marginTop: '0.4rem',
    padding: '0.35rem 0.65rem',
    borderRadius: '6px',
    background: 'rgba(245, 158, 11, 0.1)',
    border: '1px solid rgba(245, 158, 11, 0.25)',
    color: '#975111',
    fontSize: '0.75rem',
    display: 'flex',
    alignItems: 'center',
    gap: '0.4rem',
  },
  samplesRow: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem',
    flexWrap: 'wrap',
    paddingTop: '0.5rem',
    borderTop: '1px solid var(--line)',
  },
  sampleChip: {
    background: 'var(--paper)',
    border: '1px solid var(--line)',
    color: '#5141c4',
    fontSize: '0.78rem',
    padding: '0.25rem 0.65rem',
    borderRadius: '6px',
    cursor: 'pointer',
    transition: 'all 0.2s',
  },
  inputForm: {
    position: 'relative',
    display: 'flex',
    alignItems: 'center',
  },
  sendBtn: {
    position: 'absolute',
    right: '0.4rem',
    top: '50%',
    transform: 'translateY(-50%)',
    padding: '0.45rem 0.75rem',
  },
}

export default ChatPage
