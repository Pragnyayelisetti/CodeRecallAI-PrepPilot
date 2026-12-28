import DesignExercise from './DesignExercise'
import { useState } from 'react'
import {
  ArrowRight,
  Check,
  ArrowUpRight,
  Code2,
  Boxes,
  GraduationCap,
  ClipboardList,
  Mic,
  Plus,
  Mail,
  CalendarDays,
  Search,
  Flag,
  Gamepad2,
  ChevronRight,
  Settings2,
  Trash2,
  PenLine,
  Link,
  RefreshCw,
  Target,
  Flame,
} from 'lucide-react'
import { usePrep, post, remove, message, Title, Icon, stamp } from './shared'
import { Summit } from './Summit'

const taskTypes = {
  lesson: ['learn', GraduationCap, 'Lesson', 'lilac'],
  code: ['code', Code2, 'Coding', 'mint'],
  design: ['design', Boxes, 'Design', 'blue'],
  test: ['mocks', ClipboardList, 'Mock test', 'orange'],
  interview: ['mocks', Mic, 'Interview', 'pink'],
}
function TaskList({ day }) {
  const { data: d, go } = usePrep()
  return (
    <div>
      {day.tasks.map((t) => {
        const [page, glyph, name, tone] = taskTypes[t.kind],
          done = day.day === d.today && d.done.includes(t.kind + '|' + t.item)
        return (
          <button
            className={'task ' + (done ? 'done' : '')}
            key={t.kind}
            onClick={() => go(page, t.item)}
          >
            <Icon icon={done ? Check : glyph} tone={done ? 'mint' : tone} />
            <span className="grow">
              <strong>{t.label}</strong>
              <small>
                {name} ·{' '}
                {t.kind === 'code'
                  ? d.tasks.find((x) => x.id === t.item)?.topic
                  : t.item.split('|')[0] !== t.kind
                    ? t.item.split('|')[0]
                    : d.role}
              </small>
            </span>
            <small>{done ? 'Done' : t.minutes + ' min'}</small>
            <ChevronRight size={17} />
          </button>
        )
      })}
    </div>
  )
}
function Week() {
  const { data: d } = usePrep()
  return (
    <section className="panel">
      <div className="between">
        <h3>Practice streak</h3>
        <span className="streak">
          <Flame size={15} />
          {d.streak}d
        </span>
      </div>
      <div className="week">
        {Array.from({ length: 7 }, (_, i) => {
          const date = new Date(d.today + 'T12:00:00Z')
          date.setUTCDate(date.getUTCDate() + i - 6)
          const s = date.toISOString().slice(0, 10)
          return (
            <div key={i} className={i === 6 ? 'today' : ''}>
              <small>{'SMTWTFS'[date.getUTCDay()]}</small>
              <span className={d.dates.includes(s) ? 'hit' : ''}>
                {d.dates.includes(s) ? <Check size={14} /> : date.getUTCDate()}
              </span>
            </div>
          )
        })}
      </div>
      <small>
        {d.dates.includes(d.today)
          ? 'Today counts. Come back tomorrow to keep it going.'
          : 'Finish one activity today to keep your streak going.'}
      </small>
    </section>
  )
}
function Strengths() {
  const { data: d, go } = usePrep()
  return (
    <section className="panel">
      <div className="between">
        <h3>Topic focus</h3>
        <button
          className="link"
          onClick={() => go('profiles')}
          aria-label="Manage profiles"
        >
          <ArrowUpRight size={18} />
        </button>
      </div>
      {d.mastery.length ? (
        <>
          <small>
            Acceptance · {d.tagged} of {d.total} attempts mapped
          </small>
          {d.mastery.slice(0, 5).map((m) => (
            <div className="meter" key={m.topic}>
              <div className="between">
                <strong>{m.topic}</strong>
                <small>
                  {m.accepted}/{m.total} · {m.rate}%
                </small>
              </div>
              <progress value={m.rate} max="100" />
            </div>
          ))}
          <small>
            Below 70% gets extra practice. Small samples may change quickly.
          </small>
        </>
      ) : (
        <>
          <p>
            {d.total
              ? 'No recognizable topics yet. Try a lab problem to get a recommendation.'
              : 'Sync a coding profile or submit a solution to see where to focus.'}
          </p>
          <button className="outline full" onClick={() => go('profiles')}>
            <Link size={16} />{' '}
            {d.profiles ? 'Sync profiles' : 'Connect a profile'}
          </button>
        </>
      )}
    </section>
  )
}
export function Overview() {
  const { data: d, user, go } = usePrep(),
    day = d.plan[0],
    e = d.event,
    review = d.events.filter((e) => e.status === 'review').length
  const done =
    day?.tasks.filter((t) => d.done.includes(t.kind + '|' + t.item)).length || 0
  const next = day?.tasks.find((t) => !d.done.includes(t.kind + '|' + t.item))
  return (
    <>
      <Title
        kicker={stamp(d.today, {
          weekday: 'long',
          month: 'long',
          day: 'numeric',
        })}
        title={'Hi, ' + (user.full_name?.split(' ')[0] || user.username) + '!'}
      >
        <button className="outline" onClick={() => go('inbox')}>
          <Plus size={16} />
          Add opportunity
        </button>
      </Title>
      {review > 0 && (
        <button className="callout full" onClick={() => go('inbox')}>
          <Mail size={18} />
          {review} invitation(s) ready to review
          <ArrowRight size={16} />
        </button>
      )}
      <section className="hero">
        <Summit />
        <div className="heroText">
          <div className="eyebrow">
            <Flag size={14} />
            {e
              ? e.kind + ' · ' + stamp(e.day)
              : d.preferences.mode === 'practice'
                ? 'Independent practice'
                : 'Personal roadmap'}
          </div>
          <h2>{e ? e.title : d.role}</h2>
          <p>
            {!day ? (
              'Your event is today. Take a moment to review your notes.'
            ) : (
              <>
                Today’s focus is <b>{day.topic}</b>.{' '}
                {d.weak.includes(day.topic)
                  ? 'This topic needs extra practice.'
                  : day.tasks.reduce((n, t) => n + t.minutes, 0) +
                    ' minutes across ' +
                    day.tasks.length +
                    ' activities.'}
              </>
            )}
          </p>
          <button
            className="primary"
            onClick={() =>
              next
                ? go(taskTypes[next.kind][0], next.item)
                : go(day ? 'plan' : 'learn')
            }
          >
            {next
              ? done
                ? 'Continue practice'
                : 'Start practice'
              : day
                ? 'See roadmap'
                : 'Review lessons'}{' '}
            <ArrowRight size={17} />
          </button>
        </div>
      </section>
      <div className="columns">
        <div className="stack">
          <section className="panel">
            <div className="between">
              <h3>Today’s plan</h3>
              {day && (
                <span className="tag">
                  {done} of {day.tasks.length} done
                </span>
              )}
            </div>
            {day ? (
              <>
                <TaskList day={day} />
                <button className="link" onClick={() => go('plan')}>
                  View full roadmap <ArrowRight size={15} />
                </button>
              </>
            ) : (
              <p>
                Preparation ended yesterday. Good luck with your{' '}
                {e.kind.toLowerCase()}!
              </p>
            )}
          </section>
          {!e && (
            <section className="panel">
              <div className="row">
                <Icon icon={Mail} tone="blue" />
                <h3>Preparing for an interview?</h3>
              </div>
              <p>
                Bring in an invitation to schedule your last practice round for
                the day before the event.
              </p>
              <button className="link" onClick={() => go('inbox')}>
                Manage invitations <ArrowRight size={15} />
              </button>
            </section>
          )}
          <button className="panel playBanner" onClick={() => go('games')}>
            <Icon icon={Gamepad2} tone="lilac" />
            <span className="grow">
              <strong>Take a game break</strong>
              <small>Play a quick round of Binary Hunt.</small>
            </span>
            <ArrowRight size={18} />
          </button>
        </div>
        <div className="stack">
          <Week />
          <Strengths />
        </div>
      </div>
    </>
  )
}
export function Roadmap() {
  const { data: d, go } = usePrep(),
    [limit, more] = useState(7)
  return (
    <>
      <Title
        kicker={d.event?.title || 'Personal plan'}
        title={d.role}
        desc={
          'Plan through ' +
          stamp(d.end, { day: 'numeric', month: 'long', year: 'numeric' }) +
          ' · ' +
          d.zone
        }
      >
        <button className="outline" onClick={() => go('goals')}>
          <Settings2 size={16} />
          Edit plan
        </button>
      </Title>
      <div className="columns">
        <div className="stack">
          {d.event && (
            <div className="callout">
              <CalendarDays size={18} />
              {d.event.kind} on {stamp(d.event.day)} · Your last practice day is{' '}
              {stamp(d.end)}.
            </div>
          )}
          {!d.plan.length && (
            <section className="panel">
              Your event is today. Switch to a personal plan in My goals to
              continue practicing.
            </section>
          )}
          {d.plan.slice(0, limit).map((day, i) => (
            <details key={day.day} className="panel" open={i === 0}>
              <summary>
                <span className="dayNum">
                  {i === 0 ? 'Today' : stamp(day.day)}
                </span>{' '}
                {day.topic} <small>{day.tasks.length} activities</small>
              </summary>
              <TaskList day={day} />
            </details>
          ))}
          {limit < d.plan.length && (
            <button className="outline" onClick={() => more(limit + 14)}>
              Show more days
            </button>
          )}
        </div>
        <div className="stack">
          <Strengths />
          <Week />
          <section className="panel">
            <h3>Recent practice</h3>
            {d.recent.length ? (
              d.recent.map((a, i) => (
                <div className="history" key={i}>
                  <small>{stamp(a.day)}</small>
                  <strong>{a.item.split('|')[0]}</strong>
                  <small>{a.kind}</small>
                </div>
              ))
            ) : (
              <p>Your completed activities will appear here.</p>
            )}
          </section>
        </div>
      </div>
    </>
  )
}
export function Choices({ list, values, change }) {
  return (
    <div className="chips">
      {list.map((v) => (
        <button
          type="button"
          key={v}
          className={values.includes(v) ? 'active' : ''}
          aria-pressed={values.includes(v)}
          onClick={() =>
            change(
              values.includes(v)
                ? values.filter((x) => x !== v)
                : [...values, v],
            )
          }
        >
          {v}
        </button>
      ))}
    </div>
  )
}
export function Goals() {
  const { data: d, refresh, notify, go } = usePrep(),
    [s, set] = useState(d.preferences)
  async function save(e) {
    e.preventDefault()
    try {
      await post('preferences', s)
      await refresh()
      go('plan')
      notify('Your plan is ready.')
    } catch (e) {
      notify(message(e))
    }
  }
  return (
    <>
      <Title
        kicker="Preferences"
        title="My goals"
        desc="Choose an upcoming event or follow a personal learning plan."
      />
      <div className="columns">
        <form className="panel form" onSubmit={save}>
          <label>
            Active plan
            <select
              value={s.selected}
              onChange={(e) => set({ ...s, selected: e.target.value })}
            >
              <option value="auto">
                Use nearest confirmed invitation when available
              </option>
              <option value="personal">Personal plan only</option>
              {d.events
                .filter((e) => e.status === 'active' && e.day >= d.today)
                .map((e) => (
                  <option key={e.id} value={e.id}>
                    {e.title} · {stamp(e.day)}
                  </option>
                ))}
            </select>
          </label>
          <label>
            Future role
            <select
              value={s.role}
              onChange={(e) => set({ ...s, role: e.target.value })}
            >
              {d.roles.map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
          </label>
          <div>
            <strong>Personal plan type</strong>
            <div className="chips">
              {['roadmap', 'practice'].map((x) => (
                <button
                  key={x}
                  type="button"
                  className={s.mode === x ? 'active' : ''}
                  onClick={() => set({ ...s, mode: x })}
                >
                  {x === 'roadmap' ? 'Guided roadmap' : 'Practice only'}
                </button>
              ))}
            </div>
            <small>
              Guided plans include daily lessons. Practice plans focus on drills
              and mock rounds.
            </small>
          </div>
          <label>
            Personal cycle length in days
            <input
              type="number"
              min="1"
              max="90"
              required
              value={s.duration}
              onChange={(e) => set({ ...s, duration: e.target.value })}
            />
          </label>
          <div>
            <strong>Include design practice</strong>
            <Choices
              list={['LLD', 'System Design']}
              values={s.interests}
              change={(interests) => set({ ...s, interests })}
            />
          </div>
          <button className="primary">
            Build my plan <ArrowRight size={16} />
          </button>
        </form>
        <div className="stack">
          <section className="panel">
            <Icon icon={Target} />
            <h3>How it works</h3>
            <p>
              Confirmed invitations use their own role, date and language
              limits. Personal cycles restart automatically. Your courses,
              solutions and streak carry over.
            </p>
            <button className="link" onClick={() => go('inbox')}>
              Manage opportunities <ArrowRight size={15} />
            </button>
          </section>
          <Strengths />
        </div>
      </div>
    </>
  )
}
export function Inbox() {
  const { data: d, refresh, notify, scan, go } = usePrep()
  const [permission, allow] = useState(false)
  const blank = {
    title: '',
    day: '',
    role: d.preferences.role,
    kind: 'Interview',
    languages: [],
    topics: [],
  }
  const [v, set] = useState(blank),
    [text, paste] = useState(''),
    [busy, pending] = useState(false)
  async function act(callback) {
    pending(true)
    try {
      await callback()
    } catch (e) {
      notify(message(e))
    } finally {
      pending(false)
    }
  }
  function edit(event) {
    set({ ...event, day: event.day || '' })
    paste('')
    document.getElementById('invite').scrollIntoView({ behavior: 'smooth' })
  }
  function save(e) {
    e.preventDefault()
    act(async () => {
      await post('events', v)
      await refresh()
      notify('Invitation confirmed. Your roadmap has been updated.')
      go('plan')
    })
  }
  return (
    <>
      <Title
        kicker="Recruiting inbox"
        title="Opportunities"
        desc="Review the date, role and language rules before building a roadmap."
      />
      <div className="columns">
        <div className="stack">
          <section className="panel">
            <div className="between">
              <div className="row">
                <Icon icon={Mail} tone="blue" />
                <h3>Gmail</h3>
              </div>
              <span className="tag">
                {d.gmail.connected ? 'Connected' : 'Optional'}
              </span>
            </div>
            <p>
              With your permission, CodeRecall checks up to 25 recent recruiting
              emails when you open the app and every 15 minutes while it’s open.
              Only invitation details are saved.
            </p>
            {d.gmail.connected ? (
              <>
                <small>
                  {d.gmail.scanned
                    ? 'Last checked ' +
                      new Date(d.gmail.scanned * 1000).toLocaleString()
                    : 'Waiting for the first scan'}
                </small>
                <button
                  className="outline"
                  disabled={busy}
                  onClick={() => act(() => scan(true))}
                >
                  <RefreshCw size={15} /> Check now
                </button>
              </>
            ) : (
              <>
                <small>
                  Google grants read-only access to the entire mailbox.
                  CodeRecall searches for recent invitations and stores an
                  encrypted token for future checks. Disconnect here to stop
                  access.
                </small>
                {!d.gmail.consent && (
                  <label className="accountCheck">
                    <input
                      type="checkbox"
                      checked={permission}
                      onChange={(e) => allow(e.target.checked)}
                    />
                    Allow Gmail invitation checks
                  </label>
                )}
                <button
                  disabled={
                    busy ||
                    !d.gmail.configured ||
                    (!d.gmail.consent && !permission)
                  }
                  className="outline"
                  onClick={() =>
                    act(async () => {
                      if (!d.gmail.consent) {
                        await post('gmail/consent')
                        await refresh()
                      }
                      if (d.gmail.saved_link) {
                        allow(false)
                        notify('Gmail checks resumed.')
                        return
                      }
                      location.assign((await post('gmail/start')).url)
                    })
                  }
                >
                  {d.gmail.saved_link ? 'Resume Gmail checks' : 'Connect Gmail'}{' '}
                  <ArrowUpRight size={16} />
                </button>
                {!d.gmail.configured && (
                  <small>
                    Gmail needs Google OAuth setup in backend/.env. You can
                    paste an invitation below.
                  </small>
                )}
              </>
            )}
            {(d.gmail.consent || d.gmail.saved_link) && (
              <button
                className="link"
                disabled={busy}
                onClick={() =>
                  act(async () => {
                    const result = await remove('gmail')
                    allow(false)
                    await refresh()
                    notify(
                      result.revoked
                        ? 'Permission removed. Confirmed events kept.'
                        : 'Local access removed. Check Google account permissions to revoke remote access.',
                    )
                  })
                }
              >
                {d.gmail.saved_link ? 'Disconnect' : 'Withdraw permission'}
              </button>
            )}
          </section>
          <form id="invite" className="panel form" onSubmit={save}>
            <div className="between">
              <h3>{v.id ? 'Review invitation' : 'Add an invitation'}</h3>
              {v.id && (
                <button
                  className="link"
                  type="button"
                  onClick={() => set(blank)}
                >
                  Cancel edit
                </button>
              )}
            </div>
            {!v.id && (
              <>
                <label>
                  Paste an email or enter details below
                  <textarea
                    rows="4"
                    placeholder="Your backend engineer interview is scheduled for 12 January 2027. You may use Python or Java."
                    value={text}
                    onChange={(e) => paste(e.target.value)}
                  />
                </label>
                <button
                  className="outline"
                  type="button"
                  disabled={busy || !text.trim()}
                  onClick={() =>
                    act(async () => {
                      const parsed = await post('extract', { text })
                      set({ ...parsed, day: parsed.day || '' })
                      notify('Check the suggested details before confirming.')
                    })
                  }
                >
                  Extract details <ArrowRight size={15} />
                </button>
              </>
            )}
            <label>
              Company or event name
              <input
                required
                maxLength="120"
                value={v.title}
                onChange={(e) => set({ ...v, title: e.target.value })}
                placeholder="Example · Graduate hiring round"
              />
            </label>
            <div className="two">
              <label>
                Round
                <select
                  value={v.kind}
                  onChange={(e) => set({ ...v, kind: e.target.value })}
                >
                  <option>Interview</option>
                  <option>Test</option>
                </select>
              </label>
              <label>
                Date · {d.zone}
                <input
                  type="date"
                  min={d.today}
                  required
                  value={v.day}
                  onChange={(e) => set({ ...v, day: e.target.value })}
                />
              </label>
            </div>
            <label>
              Closest role
              <select
                value={v.role}
                onChange={(e) => set({ ...v, role: e.target.value })}
              >
                {d.roles.map((r) => (
                  <option key={r}>{r}</option>
                ))}
              </select>
            </label>
            <div>
              <strong>Interview topics · up to 7</strong>
              <Choices
                list={d.lessons.map((l) => l.topic)}
                values={v.topics || []}
                change={(topics) =>
                  topics.length <= 7
                    ? set({ ...v, topics })
                    : notify('Choose up to seven topics.')
                }
              />
              <small>
                Confirm the topics from the invitation. Leave empty for the role
                curriculum.
              </small>
            </div>
            <div>
              <strong>Allowed languages</strong>
              <Choices
                list={d.languages}
                values={v.languages}
                change={(languages) => set({ ...v, languages })}
              />
              <small>
                Leave empty if the job has no language restriction. Only
                configured compilers can run code.
              </small>
            </div>
            <button className="primary" disabled={busy}>
              Confirm and build roadmap <ArrowRight size={15} />
            </button>
          </form>
        </div>
        <div className="stack">
          <h3>Invitations · {d.events.length}</h3>
          {!d.events.length && (
            <section className="panel">
              <Icon icon={CalendarDays} />
              <h3>No invitations yet</h3>
              <p>
                Continue preparing for your future role. Your progress will
                carry over when you add an event.
              </p>
              <button className="link" onClick={() => go('goals')}>
                Choose a goal <ArrowRight size={15} />
              </button>
            </section>
          )}
          {d.events.map((e) => (
            <section className="panel" key={e.id}>
              <span className="tag">
                {e.status === 'review'
                  ? 'Needs review'
                  : d.event?.id === e.id
                    ? 'Active plan'
                    : e.day < d.today
                      ? 'Past'
                      : 'Confirmed'}
              </span>
              <h3>{e.title}</h3>
              <p>
                {e.kind} · {stamp(e.day)}
                <br />
                {e.role}
                <br />
                {e.languages.join(' · ') || 'Any supported language'}
              </p>
              <div className="between">
                <button className="link" onClick={() => edit(e)}>
                  <PenLine size={15} />
                  {e.status === 'review' ? 'Review' : 'Edit or activate'}
                </button>
                <button
                  aria-label="Remove invitation"
                  onClick={() => {
                    if (confirm('Remove this invitation from your plans?'))
                      act(async () => {
                        await remove('events/' + e.id)
                        set(blank)
                        await refresh()
                      })
                  }}
                >
                  <Trash2 size={17} />
                </button>
              </div>
            </section>
          ))}
        </div>
      </div>
    </>
  )
}
export { default as Learn } from './Courses'
export function Design() {
  const { data: d, item, refresh, notify, go } = usePrep()
  const target = d.adaptive.level
  const [level, setLevel] = useState('All')
  const ordered = [...d.designs].sort(
    (x, y) =>
      Number(y.level === target) - Number(x.level === target) ||
      Number(!!x.draft) - Number(!!y.draft),
  )
  const [i, set] = useState(d.designs.find((x) => x.id === item) || ordered[0]),
    [answer, write] = useState(i.draft),
    [report, show] = useState(null)
  const [group, filter] = useState('All'),
    [query, search] = useState('')
  const briefs = ordered.filter(
    (b) =>
      (level === 'All' || level === b.level) &&
      (group === 'All' || b.topic === group) &&
      (b.title + ' ' + b.prompt)
        .toLowerCase()
        .includes(query.trim().toLowerCase()),
  )
  async function submit() {
    try {
      show(await post('design', { answer, item: i.id }))
      await refresh()
    } catch (e) {
      notify(message(e))
    }
  }
  return (
    <>
      <Title
        kicker="Architecture practice"
        title="Design studio"
        desc="Work through a low-level or system design brief. Review your answer against a checklist."
      />
      <div className="libraryBar">
        <label>
          <Search size={17} />
          <input
            type="search"
            aria-label="Search design briefs"
            placeholder="Find a design problem"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
        </label>
        <select
          aria-label="Brief difficulty"
          value={level}
          onChange={(e) => setLevel(e.target.value)}
        >
          <option value="All">All levels · {target} first</option>
          {['Easy', 'Medium', 'Hard'].map((t) => (
            <option key={t}>{t}</option>
          ))}
        </select>
        <div className="chips">
          {['All', 'LLD', 'System Design'].map((g) => (
            <button
              key={g}
              className={group === g ? 'active' : ''}
              onClick={() => filter(g)}
            >
              {g}
            </button>
          ))}
        </div>
      </div>
      <div className="reader shelf">
        <section className="panel list">
          <small className="shelfTitle">
            {briefs.length} of {d.designs.length} briefs
          </small>
          {!briefs.length && <p>Try a different keyword.</p>}
          {briefs.map((b) => (
            <button
              className={b.id === i.id ? 'active' : ''}
              key={b.id}
              onClick={() => {
                set(b)
                write(b.draft)
                show(null)
              }}
            >
              <span>
                <small>
                  {b.topic} · {b.level}
                </small>
                {b.title}
              </span>
            </button>
          ))}
        </section>
        <section className="panel article">
          <div className="eyebrow">{i.topic}</div>
          <h2>{i.title}</h2>
          <p>{i.prompt}</p>
          <DesignExercise key={i.id} brief={i} />
          <details>
            <summary>Design review criteria · {i.level}</summary>
            <p>{i.criteria.join(' · ')}</p>
          </details>
          <button className="link" onClick={() => go('learn', i.topic)}>
            Review the lesson <ArrowUpRight size={14} />
          </button>
          <textarea
            rows="10"
            maxLength="6000"
            value={answer}
            onChange={(e) => {
              write(e.target.value)
              show(null)
            }}
            placeholder="Outline the components, data flow, edge cases and trade-offs. Use at least 40 characters."
          />
          <button
            className="primary"
            disabled={answer.trim().length < 40}
            onClick={submit}
          >
            Save and review <ArrowRight size={16} />
          </button>
          {report && (
            <div className="example">
              <strong>Keyword checklist · {report.score}%</strong>
              <p>
                {report.missing.length
                  ? 'Consider covering ' + report.missing.join(', ') + '.'
                  : 'You mentioned every checklist topic.'}
              </p>
              <h4>One possible design</h4>
              <p>{report.reference}</p>
            </div>
          )}
        </section>
      </div>
    </>
  )
}
