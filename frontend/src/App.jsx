import { useState, useEffect, useCallback, useRef } from 'react'
import {
  LayoutDashboard,
  Map,
  Mail,
  GraduationCap,
  Code2,
  Boxes,
  Mic,
  Gamepad2,
  Database,
  UserRound,
  Search,
  MessagesSquare,
  Users,
  ChartColumn,
  LogOut,
  Menu,
  PanelLeftClose,
  PanelLeftOpen,
  X,
  Flame,
  Settings2,
} from 'lucide-react'
import { AuthProvider, useAuth } from './context/AuthContext'
import AuthPage from './pages/AuthPage'
import DashboardPage from './pages/DashboardPage'
import MyProfilesPage from './pages/MyProfilesPage'
import SubmissionsPage from './pages/SubmissionsPage'
import SearchPage from './pages/SearchPage'
import ChatPage from './pages/ChatPage'
import PublicProfilesPage from './pages/PublicProfilesPage'
import { Prep, get, post, message } from './prep/shared'
import { Brand } from './prep/Summit'
import {
  Overview,
  Roadmap,
  Inbox,
  Goals,
  Learn,
  Design,
} from './prep/Workspace'
import Lab from './prep/Lab'
import Mocks from './prep/Mocks'
import Games from './prep/Games'
import './prep/style.css'
import './Studio.css'
import Account from './prep/Account'
import './Practice.css'
import './Learning.css'
import './Professional.css'
import './Adaptive.css'

const pages = {
  account: ['My profile', UserRound, Account],
  home: ['Overview', LayoutDashboard, Overview],
  inbox: ['Opportunities', Mail, Inbox],
  plan: ['My roadmap', Map, Roadmap],
  learn: ['Courses', GraduationCap, Learn],
  code: ['Coding lab', Code2, Lab],
  design: ['Design studio', Boxes, Design],
  mocks: ['Mock rounds', Mic, Mocks],
  games: ['Skill games', Gamepad2, Games],
  profiles: ['Coding profiles', UserRound, MyProfilesPage],
  history: ['Statistics', ChartColumn, DashboardPage],
  submissions: ['Submissions', Database, SubmissionsPage],
  chat: ['Ask my coach', MessagesSquare, ChatPage],
  search: ['Find my code', Search, SearchPage],
  friends: ['Public profiles', Users, PublicProfilesPage],
  goals: ['My goals', Settings2, Goals],
}
const groups = [
  ['Plan', ['home', 'inbox', 'plan']],
  ['Practice', ['learn', 'code', 'design', 'mocks', 'games']],
  [
    'Coding history',
    ['profiles', 'history', 'submissions', 'chat', 'search', 'friends'],
  ],
]
const query = new URLSearchParams(location.search)
const callback = query.has('state') && (query.has('code') || query.has('error'))
if (callback) history.replaceState(null, '', location.pathname + '#inbox')
function Shell() {
  const { user, logout, expire } = useAuth()
  const [page, navigate] = useState(
    Object.hasOwn(pages, location.hash.slice(1))
      ? location.hash.slice(1)
      : 'home',
  )
  const [item, select] = useState(''),
    [data, load] = useState(null),
    [notice, toast] = useState(''),
    [open, menu] = useState(false),
    [locked, lock] = useState(false)
  const navKey = user.id + '|sidebar'
  const [small, setSmall] = useState(
    () => matchMedia('(max-width: 960px)').matches,
  )
  const [fold, collapse] = useState(() => {
    try {
      return localStorage.getItem(navKey) === 'closed'
    } catch {
      return false
    }
  })
  const toggleRef = useRef(),
    closeRef = useRef()
  useEffect(() => {
    const media = matchMedia('(max-width: 960px)')
    const resize = () => {
      setSmall(media.matches)
      menu(false)
    }
    media.addEventListener('change', resize)
    return () => media.removeEventListener('change', resize)
  }, [])
  useEffect(() => {
    try {
      localStorage.setItem(navKey, fold ? 'closed' : 'open')
    } catch {}
  }, [fold, navKey])
  useEffect(() => {
    if (locked) return
    const handle = (e) => {
      if (e.key === 'Escape' && open) {
        menu(false)
        requestAnimationFrame(() => toggleRef.current?.focus())
      }
      if (
        (e.ctrlKey || e.metaKey) &&
        e.key.toLowerCase() === 'b' &&
        !e.target.closest('textarea,input,select,[contenteditable]')
      ) {
        e.preventDefault()
        if (small) menu((x) => !x)
        else collapse((x) => !x)
      }
    }
    document.addEventListener('keydown', handle)
    if (open) closeRef.current?.focus()
    return () => document.removeEventListener('keydown', handle)
  }, [open, small, locked])
  const first = useRef(true),
    timer = useRef(0)
  const notify = useCallback((t) => {
    toast(t)
    clearTimeout(timer.current)
    timer.current = setTimeout(() => toast(''), 6500)
  }, [])
  const refresh = useCallback(async () => {
    try {
      let d = await get('home')
      load(d)
      return d
    } catch (e) {
      if (e.response?.status === 401) expire()
      else toast(message(e))
    }
  }, [expire])
  const go = useCallback(
    (tab, id = '') => {
      if (locked) return
      select(id)
      navigate(tab)
      history.replaceState(null, '', '#' + tab)
      menu(false)
      window.scrollTo(0, 0)
    },
    [locked],
  )
  async function scan(manual = false) {
    try {
      let r = await post('gmail/scan')
      await refresh()
      if (manual || r.added)
        notify(
          r.added
            ? r.added + ' new invitation(s) to review.'
            : r.recent
              ? 'Inbox was just checked.'
              : 'No new invitations found.',
        )
    } catch (e) {
      notify(message(e))
    }
  }
  useEffect(() => {
    if (!first.current) return
    first.current = false
    async function init() {
      if (callback && query.has('state')) {
        try {
          if (query.has('code')) {
            await post('gmail/finish', {
              code: query.get('code'),
              state: query.get('state'),
            })
            notify('Gmail connected. Checking for interviews and tests.')
          } else notify('Gmail connection cancelled.')
        } catch (e) {
          notify(message(e))
        }
        query.delete('code')
        query.delete('state')
      }
      const d = await refresh()
      if (d?.gmail.connected && Date.now() / 1000 - d.gmail.scanned >= 900)
        scan()
    }
    init()
  }, [])
  useEffect(() => {
    if (!data?.gmail.connected || locked) return
    const id = setInterval(() => {
      if (!document.hidden) scan()
    }, 900000)
    return () => clearInterval(id)
  }, [data?.gmail.connected, locked])
  useEffect(() => {
    if (
      ['home', 'plan', 'goals', 'mocks', 'learn', 'code'].includes(page) &&
      data
    )
      refresh()
  }, [page])
  if (!data)
    return (
      <div className="rc loading">
        <Brand />
        {notice || 'Preparing your workspace…'}
        {notice && <button onClick={refresh}>Retry</button>}
      </div>
    )
  const [label, , Page] = pages[page],
    legacy = groups[2][1].includes(page),
    pending = data.events.filter((e) => e.status === 'review').length
  const nav = (id) => {
    const [name, Icon] = pages[id]
    return (
      <button
        key={id}
        className={page === id ? 'selected' : ''}
        aria-current={page === id ? 'page' : undefined}
        onClick={() => go(id)}
      >
        <Icon size={18} />
        {name}
        {id === 'inbox' && pending > 0 && <b>{pending}</b>}
      </button>
    )
  }
  return (
    <Prep.Provider
      value={{ user, data, go, item, refresh, notify, lock, scan }}
    >
      <div
        className={
          'shell ' +
          (locked
            ? 'locked'
            : (fold ? 'folded ' : '') + (page === 'chat' ? 'coaching' : ''))
        }
      >
        {!locked && (
          <>
            <aside
              id="app-menu"
              aria-label="Main navigation"
              inert={small ? !open : fold}
              className={'rc rail ' + (open ? 'open' : '')}
            >
              <div className="between">
                <Brand />
                <button
                  ref={closeRef}
                  className="mobile"
                  onClick={() => {
                    menu(false)
                    requestAnimationFrame(() => toggleRef.current?.focus())
                  }}
                  aria-label="Close menu"
                >
                  <X />
                </button>
              </div>
              <nav>
                {groups.map(([t, ids]) => (
                  <section key={t}>
                    <div className="navlabel">{t}</div>
                    {ids.map(nav)}
                  </section>
                ))}
              </nav>
              <footer>
                {nav('goals')}
                <div className="row">
                  <button
                    className="profileButton"
                    aria-label="Open profile settings"
                    onClick={() => go('account')}
                  >
                    <span className="avatar">
                      {(user.full_name || user.username)
                        .slice(0, 2)
                        .toUpperCase()}
                    </span>
                    <strong title={user.email}>
                      {user.full_name || user.username}
                    </strong>
                  </button>
                  <button
                    onClick={async () => {
                      try {
                        await logout()
                      } catch (e) {
                        notify(message(e))
                      }
                    }}
                    aria-label="Sign out"
                    title="Sign out"
                  >
                    <LogOut size={17} />
                  </button>
                </div>
              </footer>
            </aside>
            {open && <div className="shade" onClick={() => menu(false)} />}
          </>
        )}
        <div className="body" inert={open && !locked}>
          {!locked && (
            <header className="rc top">
              <div className="row">
                <button
                  ref={toggleRef}
                  className="navSwitch"
                  aria-controls="app-menu"
                  aria-expanded={small ? open : !fold}
                  title={
                    small
                      ? 'Menu'
                      : (fold ? 'Show sidebar' : 'Hide sidebar') + ' (Ctrl+B)'
                  }
                  onClick={() => (small ? menu(true) : collapse((x) => !x))}
                  aria-label={
                    small ? 'Menu' : fold ? 'Show sidebar' : 'Hide sidebar'
                  }
                >
                  {small ? (
                    <Menu size={20} />
                  ) : fold ? (
                    <PanelLeftOpen size={20} />
                  ) : (
                    <PanelLeftClose size={20} />
                  )}
                </button>
                <span className="location">
                  {groups.find(([, ids]) => ids.includes(page))?.[0] ||
                    'Settings'}{' '}
                  <span>/</span>
                </span>
                <strong>{label}</strong>
              </div>
              <div className="row">
                <span className="streak">
                  <Flame size={16} />
                  {data.streak} day{data.streak !== 1 ? 's' : ''}
                </span>
                <button className="ghost role" onClick={() => go('goals')}>
                  {data.role}
                  <Settings2 size={15} />
                </button>
              </div>
            </header>
          )}
          <main data-view={page} className={legacy ? 'legacy' : 'rc content'}>
            <Page key={page + '-' + item} />
          </main>
        </div>
        {notice && (
          <div className="rc toast" role="status" onClick={() => toast('')}>
            {notice} <X size={15} />
          </div>
        )}
      </div>
    </Prep.Provider>
  )
}
function Main() {
  const { user, loading } = useAuth()
  return loading ? (
    <div className="rc loading">
      <Brand />
    </div>
  ) : user ? (
    <Shell key={user.id} />
  ) : (
    <AuthPage />
  )
}
export default function App() {
  return (
    <AuthProvider>
      <Main />
    </AuthProvider>
  )
}
