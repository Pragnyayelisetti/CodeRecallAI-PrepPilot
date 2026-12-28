import { useEffect, useState } from 'react'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'
import {
  Download,
  FileText,
  LockKeyhole,
  Trash2,
  ChartColumn,
  ArrowUpRight,
} from 'lucide-react'
import { usePrep, message, Title } from './shared'
const names = {
  coderecall: 'Coding lab',
  leetcode: 'LeetCode',
  codeforces: 'Codeforces',
  codechef: 'CodeChef',
}
export function Progress({ compact = false }) {
  const [stats, set] = useState(null),
    [error, warn] = useState(''),
    [busy, wait] = useState(false)
  useEffect(() => {
    let active = true
    api
      .get('/api/auth/statistics')
      .then((r) => {
        if (active) set(r.data)
      })
      .catch((e) => {
        if (active) warn(message(e))
      })
    return () => {
      active = false
    }
  }, [])
  async function download(format) {
    wait(true)
    try {
      const { data } = await api.get('/api/auth/statistics.' + format, {
        responseType: 'blob',
      })
      const a = document.createElement('a')
      a.href = URL.createObjectURL(data)
      a.download =
        format === 'pdf'
          ? 'CodeRecall-Progress-Report.pdf'
          : 'CodeRecall-progress.csv'
      a.click()
      setTimeout(() => URL.revokeObjectURL(a.href), 5000)
    } catch {
      warn('Download failed. Check your session and try again.')
    } finally {
      wait(false)
    }
  }
  return (
    <section className="rc panel stack report">
      <div className="between">
        <h3>
          <ChartColumn size={18} /> Practice report
        </h3>
        <div className="row">
          <button
            className="outline"
            onClick={() => download('csv')}
            disabled={busy}
          >
            <Download size={15} /> Export CSV
          </button>
          <button
            className="primary"
            onClick={() => download('pdf')}
            disabled={busy}
          >
            <FileText size={16} /> Download PDF report
          </button>
        </div>
      </div>
      <small>
        Get a personal analysis of your coding, mock rounds and learning
        progress, with a seven-day practice plan.
      </small>
      {error && (
        <div role="alert" className="warn">
          {error}
        </div>
      )}
      {stats && (
        <>
          <div className="metrics">
            {stats.platforms.map((p) => (
              <div key={p.platform}>
                <small>{names[p.platform] || p.platform}</small>
                <h2>
                  {p.solved} <small>solved</small>
                </h2>
                <progress max="100" value={p.rate} />
                <small>
                  {p.accepted}/{p.attempts} accepted · {p.rate}%
                </small>
              </div>
            ))}
          </div>
          <div className="two">
            {['test', 'interview'].map((kind) => {
              const rounds = stats.rounds.filter((r) => r.kind === kind),
                done = rounds.filter((r) => r.status === 'completed')
              return (
                <div key={kind} className="miniReport">
                  <strong>
                    {kind === 'test'
                      ? 'Knowledge tests'
                      : 'Technical interviews'}
                  </strong>
                  <h2>
                    {done.length
                      ? Math.round(
                          done.reduce((n, r) => n + r.score, 0) / done.length,
                        ) + '%'
                      : '—'}{' '}
                    <small>
                      {kind === 'test' ? 'mean accuracy' : 'mean rubric score'}
                    </small>
                  </h2>
                  <small>
                    {done.length}/{rounds.length} completed ·{' '}
                    {rounds.reduce((n, r) => n + r.violations, 0)} violations
                  </small>
                </div>
              )
            })}
          </div>
          <div className="chips">
            <span className="tag">
              Modules ·{' '}
              {
                new Set(
                  stats.activity
                    .filter((a) => ['lesson', 'unit'].includes(a.kind))
                    .map((a) => a.item),
                ).size
              }
            </span>
            <span className="tag">
              Projects ·{' '}
              {
                new Set(
                  stats.activity
                    .filter((a) => a.kind === 'project')
                    .map((a) => a.item),
                ).size
              }
            </span>
            <span className="tag">
              Game stars ·{' '}
              {
                new Set(
                  stats.activity
                    .filter(
                      (a) =>
                        a.kind === 'game' &&
                        a.item !== 'trace' &&
                        a.score >= 80,
                    )
                    .map((a) => a.item),
                ).size
              }{' '}
              / 13
            </span>
          </div>
          {!compact && stats.topics.length > 0 && (
            <details open>
              <summary>Topics · {stats.topics.length}</summary>
              <div className="topicRates">
                {stats.topics.map((t) => (
                  <div key={t.topic}>
                    <span>{t.topic}</span>
                    <progress value={t.rate} max="100" />
                    <small>
                      {t.accepted}/{t.total} · {t.rate}%
                    </small>
                  </div>
                ))}
              </div>
            </details>
          )}
          {!compact && stats.languages.length > 0 && (
            <div className="chips">
              {stats.languages.map((l) => (
                <span key={l.language} className="tag">
                  {l.language} · {l.count}
                </span>
              ))}
            </div>
          )}
          <small>
            Averages use completed rounds. Your CSV includes each saved
            submission, activity, language, topic and round, including
            interruptions.
          </small>
          {stats.rounds.length > 0 && (
            <details open={!compact}>
              <summary>Round history · {stats.rounds.length}</summary>
              <div className="roundRows">
                {stats.rounds.map((r, i) => (
                  <div key={i}>
                    <strong>
                      {r.kind === 'test' ? 'Test' : 'Interview'} · {r.role}
                    </strong>
                    <small>
                      {new Date(r.date).toLocaleDateString()} · {r.status} ·{' '}
                      {r.answered}/{r.questions} answered · {r.score}% ·{' '}
                      {r.violations} violations
                    </small>
                    <small>{r.topics}</small>
                    {r.reasons && <small>{r.reasons}</small>}
                  </div>
                ))}
              </div>
            </details>
          )}
        </>
      )}
    </section>
  )
}
export default function Account() {
  const { data, user, go } = usePrep(),
    { login } = useAuth()
  const [mode, choose] = useState(''),
    [busy, wait] = useState(false),
    [error, warn] = useState('')
  function open(m) {
    choose(m)
    warn('')
  }
  async function save(e) {
    e.preventDefault()
    const v = Object.fromEntries(new FormData(e.currentTarget))
    if (mode === 'password' && v.password !== v.confirm)
      return warn('Passwords must match.')
    wait(true)
    warn('')
    try {
      const res = await api.post(
        '/api/auth/' +
          (mode === 'password' ? 'change-password' : 'delete-account'),
        {
          current: v.current,
          ...(mode === 'password'
            ? { password: v.password }
            : { confirmation: v.confirmation }),
        },
      )
      for (const k of Object.keys(sessionStorage))
        if (k.startsWith(user.id + '|')) sessionStorage.removeItem(k)
      history.replaceState(null, '', location.pathname)
      login(null)
      window.alert(
        mode === 'password'
          ? 'Password changed. Sign in again on all devices.'
          : res.data.revoked
            ? 'Account deleted.'
            : 'Account deleted. Remove CodeRecall access from your Google account as well.',
      )
    } catch (err) {
      warn(message(err))
    } finally {
      wait(false)
    }
  }
  return (
    <>
      <Title
        kicker="Account"
        title={user.full_name || user.username}
        desc={user.email}
      >
        <button className="outline" onClick={() => go('goals')}>
          {data.role}
          <ArrowUpRight size={16} />
        </button>
      </Title>
      <div className="stack">
        <Progress />
        <section className="panel stack">
          <h3>Account settings</h3>
          <div className="row">
            <button
              className="outline"
              disabled={busy}
              onClick={() => open('password')}
            >
              <LockKeyhole size={16} />
              Change password
            </button>
            <button
              className="outline danger"
              disabled={busy}
              onClick={() => open('delete')}
            >
              <Trash2 size={16} />
              Delete account
            </button>
          </div>
          {mode && (
            <form className="stack accountAction" key={mode} onSubmit={save}>
              {mode === 'delete' ? (
                <div className="warn">
                  This permanently removes this account, its coding history,
                  linked profiles, saved invitations, scores and practice
                  records. Download your report first.
                </div>
              ) : (
                <small>
                  Use 8–128 characters with uppercase, lowercase, a number and a
                  symbol. This signs out all devices.
                </small>
              )}
              <label>
                Current password
                <input
                  required
                  name="current"
                  type="password"
                  autoComplete="current-password"
                />
              </label>
              {mode === 'password' ? (
                <div className="two">
                  <label>
                    New password
                    <input
                      required
                      minLength={8}
                      maxLength={128}
                      type="password"
                      autoComplete="new-password"
                      name="password"
                    />
                  </label>
                  <label>
                    Confirm new password
                    <input
                      required
                      type="password"
                      autoComplete="new-password"
                      name="confirm"
                    />
                  </label>
                </div>
              ) : (
                <label>
                  Type DELETE to confirm
                  <input
                    required
                    pattern="DELETE"
                    name="confirmation"
                    autoComplete="off"
                  />
                </label>
              )}
              {error && (
                <div className="warn" role="alert">
                  {error}
                </div>
              )}
              <div className="row">
                <button
                  className={'primary ' + (mode === 'delete' ? 'destroy' : '')}
                  disabled={busy}
                >
                  {mode === 'password'
                    ? 'Save new password'
                    : 'Permanently delete account'}
                </button>
                <button
                  className="outline"
                  type="button"
                  disabled={busy}
                  onClick={() => open('')}
                >
                  Cancel
                </button>
              </div>
            </form>
          )}
        </section>
      </div>
    </>
  )
}
