import { useEffect, useState } from 'react'
import {
  ArrowRight,
  ArrowLeft,
  Eye,
  EyeOff,
  Mail,
  LockKeyhole,
  Code2,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { authApi } from '../services/api'
import { Summit, Brand } from '../prep/Summit'
import { message } from '../prep/shared'
import './Account.css'

const platforms = {
  leetcode: 'LeetCode',
  codechef: 'CodeChef',
  codeforces: 'Codeforces',
}
const initial = {
  full_name: '',
  organization: '',
  stage: '',
  role: '',
  leetcode: '',
  codechef: '',
  codeforces: '',
  github_url: '',
  interests: [],
  terms: false,
  gmail: false,
}
function Password({ label, value, setValue, existing = false }) {
  const [visible, toggle] = useState(false)
  return (
    <div className="pwdBox">
      <label>
        {label}
        <div className="emailField">
          <LockKeyhole size={17} />
          <input
            type={visible ? 'text' : 'password'}
            value={value}
            onChange={(e) => setValue(e.target.value)}
            required
            minLength={existing ? 1 : 8}
            maxLength={128}
            autoComplete={existing ? 'current-password' : 'new-password'}
            placeholder={
              existing
                ? 'Enter your password'
                : label === 'Confirm password'
                  ? 'Repeat your password'
                  : 'At least 8 characters'
            }
          />
        </div>
      </label>
      <button
        aria-label={(visible ? 'Hide ' : 'Show ') + label.toLowerCase()}
        className="reveal"
        type="button"
        onClick={() => toggle(!visible)}
      >
        {visible ? <EyeOff size={17} /> : <Eye size={17} />}
      </button>
    </div>
  )
}
function Box({ checked, onChange, children, required = false }) {
  return (
    <label className="accountCheck">
      <input
        required={required}
        type="checkbox"
        checked={checked}
        onChange={(e) => onChange(e.target.checked)}
      />
      <span>{children}</span>
    </label>
  )
}
function rules(pwd) {
  const s = pwd.normalize('NFC')
  const n = Array.from(s).length
  return [
    ['8–128 characters', n >= 8 && n <= 128],
    ['A–Z', /[A-Z]/.test(s)],
    ['a–z', /[a-z]/.test(s)],
    ['0–9', /[0-9]/.test(s)],
    ['Symbol (! @ #)', /[\p{P}\p{S}]/u.test(s)],
  ]
}
function validGithub(value) {
  const name = value
    .trim()
    .match(
      /^https:\/\/(?:www\.)?github\.com\/([a-z0-9](?:-?[a-z0-9]){0,38})\/?$/i,
    )?.[1]
  return (
    name &&
    name.length <= 39 &&
    !/^(login|signup|settings|orgs|features|explore|topics|marketplace|issues|pulls|search|about|pricing|trending|dashboard|notifications|new)$/i.test(
      name,
    )
  )
}
function checks(pwd, email) {
  const missing = rules(pwd)
    .filter(([, ok]) => !ok)
    .map(([label]) => label)
  if (missing.length) return 'Your password needs ' + missing.join(', ') + '.'
  const s = pwd.normalize('NFC')
  const name = email.split('@')[0].toLowerCase()
  if (
    /^(.{1,8})\1+$/u.test(s) ||
    (name.length >= 5 && s.toLowerCase().includes(name)) ||
    /^(password|passw0rd|qwerty|letmein|welcome|iloveyou|coderecall|admin|abcdef|changeme|1234567890)[0-9]*$/.test(
      s.toLowerCase().replace(/[^a-z0-9]/g, ''),
    )
  )
    return 'Avoid common passwords, repeated patterns and your email name.'
  return ''
}
export default function AuthPage() {
  const { login } = useAuth()
  const [purpose, mode] = useState('login'),
    [page, go] = useState('entry'),
    [busy, wait] = useState(false),
    [error, warn] = useState('')
  const [email, mail] = useState(''),
    [code, otp] = useState(''),
    [channel, via] = useState(''),
    [seconds, tick] = useState(0)
  const [password, pass] = useState(''),
    [confirm, repeat] = useState(''),
    [remember, keep] = useState(true),
    [details, save] = useState(initial),
    [info, setInfo] = useState({})
  const change = (key, value) => {
    warn('')
    save((prev) => ({ ...prev, [key]: value }))
  }
  const signIn = purpose === 'login',
    signup = purpose === 'signup',
    recover = purpose === 'recover'
  const entry = page === 'entry',
    verify = page === 'otp',
    setup = page === 'details',
    reset = page === 'reset',
    profiles = page === 'goals',
    terms = page === 'terms'
  const stage = terms ? 4 : profiles ? 3 : setup ? 2 : 1
  const memory = (
    <Box checked={remember} onChange={keep}>
      Remember me for 30 days on this device
    </Box>
  )
  useEffect(() => {
    if (seconds > 0) {
      const t = setTimeout(() => tick((s) => s - 1), 1000)
      return () => clearTimeout(t)
    }
  }, [seconds])
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [page, purpose])
  function start(next) {
    mode(next)
    go('entry')
    pass('')
    repeat('')
    warn('')
    otp('')
    save(initial)
    setInfo({})
  }
  function done(data, inbox = false) {
    history.replaceState(
      null,
      '',
      location.pathname + (inbox ? '#inbox' : '#home'),
    )
    login(data.user)
  }
  async function submit(event, resend = false) {
    event.preventDefault()
    if (busy) return
    wait(true)
    warn('')
    const address = email.trim()
    try {
      if (entry || resend) {
        const result = await authApi.request({
          email: address,
          purpose,
          ...(signIn ? { password } : {}),
        })
        via(result.channel)
        otp('')
        tick(60)
        go('otp')
      } else if (verify) {
        const result = await authApi.verify({
          email: address,
          purpose,
          code,
          remember,
        })
        if (result.user) {
          done(result)
          return
        }
        pass('')
        repeat('')
        otp('')
        setInfo(result)
        if (result.next === 'reset') go('reset')
        else {
          save({
            ...initial,
            ...result.handles,
            role: result.role,
            interests: result.interests,
          })
          go('details')
        }
      } else if (setup || reset) {
        const reason = checks(password, address)
        if (reason) return warn(reason)
        if (password !== confirm) return warn('The two passwords must match.')
        if (setup && !details.full_name.trim())
          return warn('Enter your full name.')
        if (reset)
          done(await authApi.reset({ email: address, password, remember }))
        else go('goals')
      } else if (profiles) {
        for (const [key, label] of Object.entries(platforms)) {
          const h = details[key].trim()
          if (!h) return warn(label + ' username is required.')
          if (
            !info.handles[key] &&
            (!/[A-Za-z0-9]/.test(h) ||
              !/^[A-Za-z0-9_-][A-Za-z0-9_.-]{0,49}$/.test(h) ||
              h.includes('..'))
          )
            return warn(
              'Enter just your ' +
                label +
                ' username, without a link or spaces.',
            )
        }
        if (!validGithub(details.github_url))
          return warn(
            'Enter your GitHub profile link, e.g. https://github.com/your-name. Remove repository names and extra parameters.',
          )
        go('terms')
      } else {
        const result = await authApi.register({
          ...details,
          email: address,
          password,
          remember,
          terms_version: info.terms_version,
        })
        done(result, details.gmail)
      }
    } catch (err) {
      if (verify && [409, 404].includes(err.response?.status))
        start(err.response.status === 409 ? 'login' : 'signup')
      if ((terms || reset) && err.response?.status === 401) start(purpose)
      if (terms && err.response?.status === 422) go('details')
      warn(message(err))
    } finally {
      wait(false)
    }
  }
  const heading = entry
    ? signIn
      ? 'Welcome back'
      : signup
        ? 'Create your account'
        : 'Set or reset password'
    : verify
      ? 'Check your email'
      : setup
        ? info.legacy
          ? 'Finish your profile'
          : 'Tell us about yourself'
        : reset
          ? 'Choose a new password'
          : profiles
            ? 'What are you aiming for?'
            : 'Your data, your choice'
  const intro = entry
    ? signIn
      ? 'Enter your details to receive a sign-in code.'
      : signup
        ? 'Verify your email first. Then set up your profile and practice goals.'
        : 'Used CodeRecall with only an email code? Verify that address to keep your existing progress. You can also reset a forgotten password here.'
    : verify
      ? channel === 'console'
        ? 'Local development mode. Find the six-digit code in your backend terminal.'
        : 'Enter the six-digit code sent to ' +
          email +
          '. It expires in five minutes.'
      : setup
        ? info.legacy
          ? 'Your existing coding history and practice progress will stay with your account.'
          : 'Email verified · ' + email
        : reset
          ? 'This will sign you out on your other devices.'
          : profiles
            ? 'Your target role shapes the first practice plan. You can change it in My goals.'
            : 'Review the terms and choose how to add interview invitations.'
  const button = entry
    ? 'Send verification code'
    : verify
      ? signIn
        ? 'Verify and log in'
        : 'Verify and continue'
      : setup
        ? 'Continue to goals'
        : profiles
          ? 'Review permissions'
          : reset
            ? 'Save password and log in'
            : info.legacy
              ? 'Finish setup'
              : 'Create account'
  return (
    <div className="rc login accounts">
      <div className="poster">
        <Brand />
        <div className="pitch">
          <div className="posterLabel">
            <i /> INTERVIEW PRACTICE
          </div>
          <h1>
            Your next solve,
            <br />
            <em>mapped out.</em>
          </h1>
          <p>
            Build a daily plan from your coding history. Practice weak topics
            and rehearse your next interview.
          </p>
        </div>
        <Summit />
      </div>
      <section>
        <form onSubmit={submit}>
          {entry && !recover && (
            <div className="accountTabs" aria-label="Account options">
              <button
                type="button"
                aria-pressed={signIn}
                disabled={busy}
                onClick={() => start('login')}
              >
                Log in
              </button>
              <button
                type="button"
                aria-pressed={signup}
                disabled={busy}
                onClick={() => start('signup')}
              >
                Sign up
              </button>
            </div>
          )}
          {(signup || setup || profiles || terms) && (
            <div className="signupPath">
              <span>
                {['Email', 'Profile', 'Goals', 'Permissions'][stage - 1]} ·{' '}
                {stage} / 4
              </span>
              {['Email', 'Profile', 'Goals', 'Permissions'].map((label, i) => (
                <i className={i < stage ? 'filled' : ''} key={label} />
              ))}
            </div>
          )}
          <div className="accountHeading">
            <h2>{heading}</h2>
            <p>{intro}</p>
          </div>
          {entry && (
            <>
              <label>
                Email address
                <div className="emailField">
                  <Mail size={18} />
                  <input
                    required
                    type="email"
                    autoComplete="email"
                    placeholder="you@example.com"
                    value={email}
                    onChange={(e) => mail(e.target.value)}
                  />
                </div>
              </label>
              {signIn && (
                <>
                  <Password
                    label="Password"
                    value={password}
                    setValue={pass}
                    existing
                  />
                  {memory}
                </>
              )}
            </>
          )}
          {verify && (
            <label>
              Verification code
              <input
                className="otp"
                required
                autoFocus
                inputMode="numeric"
                pattern="[0-9]{6}"
                autoComplete="one-time-code"
                placeholder="000000"
                value={code}
                onChange={(e) =>
                  otp(e.target.value.replace(/\D/g, '').slice(0, 6))
                }
              />
            </label>
          )}
          {setup && (
            <>
              <label>
                Full name
                <input
                  required
                  autoComplete="name"
                  maxLength={80}
                  placeholder="Your full name"
                  value={details.full_name}
                  onChange={(e) => change('full_name', e.target.value)}
                />
              </label>
              <div className="accountColumns">
                <label>
                  Career stage
                  <select
                    required
                    value={details.stage}
                    onChange={(e) => change('stage', e.target.value)}
                  >
                    <option value="">Select stage</option>
                    {[
                      'Student',
                      'Graduate',
                      'Professional',
                      'Career change',
                    ].map((x) => (
                      <option key={x}>{x}</option>
                    ))}
                  </select>
                </label>
                <label>
                  College or company
                  <input
                    maxLength={120}
                    autoComplete="organization"
                    value={details.organization}
                    placeholder="Optional"
                    onChange={(e) => change('organization', e.target.value)}
                  />
                </label>
              </div>
            </>
          )}
          {(setup || reset) && (
            <>
              <Password
                label="New password"
                value={password}
                setValue={(v) => {
                  warn('')
                  pass(v)
                }}
              />
              <div
                className="passRules"
                aria-label="Password requirements"
                aria-live="polite"
              >
                {rules(password).map(([label, ok]) => (
                  <span className={ok ? 'met' : ''} key={label}>
                    <span aria-hidden="true">{ok ? '✓' : '○'}</span> {label}
                    <span className="srOnly">{ok ? ' met' : ' needed'}</span>
                  </span>
                ))}
              </div>
              <Password
                label="Confirm password"
                value={confirm}
                setValue={repeat}
              />
              {reset && memory}
            </>
          )}
          {profiles && (
            <>
              <label>
                Target job role
                <select
                  required
                  value={details.role}
                  onChange={(e) => change('role', e.target.value)}
                >
                  <option value="">Choose a role</option>
                  {info.roles.map((role) => (
                    <option key={role}>{role}</option>
                  ))}
                </select>
              </label>
              <div className="trackRow">
                {['LLD', 'System Design'].map((track) => (
                  <Box
                    key={track}
                    checked={details.interests.includes(track)}
                    onChange={(on) =>
                      change(
                        'interests',
                        on
                          ? [...details.interests, track]
                          : details.interests.filter((v) => v !== track),
                      )
                    }
                  >
                    {track === 'LLD' ? 'Low-level design' : track}
                  </Box>
                ))}
              </div>
              <div className="accountHeading handlesHeading">
                <h3>
                  <Code2 size={18} /> Coding profiles
                </h3>
                <p>
                  All four profiles are required. Enter three usernames and a
                  link to your GitHub profile.
                </p>
              </div>
              {Object.entries(platforms).map(([key, label]) => (
                <label className="handleRow" key={key}>
                  {label}
                  <input
                    value={details[key]}
                    readOnly={!!info.handles[key]}
                    onChange={(e) => change(key, e.target.value)}
                    autoComplete="off"
                    maxLength={50}
                    required
                    placeholder="Username"
                  />
                </label>
              ))}
              <label className="handleRow">
                GitHub
                <input
                  required
                  type="url"
                  autoComplete="url"
                  maxLength={100}
                  value={details.github_url}
                  onChange={(e) => change('github_url', e.target.value)}
                  placeholder="https://github.com/username"
                />
              </label>
              {Object.keys(info.handles).length > 0 && (
                <small>
                  Edit previously linked handles in Coding profiles after login.
                </small>
              )}
            </>
          )}
          {terms && (
            <>
              <div className="termsText">
                <h3>Terms &amp; conditions</h3>
                <p>
                  Use your own coding handles and GitHub profile link. Keep your
                  password and codes private. CodeRecall stores your profile,
                  role, practice history and consent choices to build your plan.
                  Practice scores are for learning and do not guarantee a job.
                </p>
                <p>
                  Syncing a profile requests public submissions from that
                  platform. Only submit work you have permission to share.
                </p>
                <p>
                  Mock rounds check face visibility in your browser. Video stays
                  on your device. CodeRecall saves round results and violation
                  reasons.
                </p>
              </div>
              <Box
                checked={details.terms}
                onChange={(v) => change('terms', v)}
                required
              >
                I accept the terms and conditions.
              </Box>
              <div className="mailChoice">
                <Box
                  checked={details.gmail}
                  onChange={(v) => change('gmail', v)}
                >
                  Allow Gmail invitation checks (optional)
                </Box>
                <p>
                  Google’s read-only permission covers your mailbox. CodeRecall
                  checks up to 25 recent matching emails for interviews and
                  tests. It saves invitation details and an encrypted connection
                  token, without saving message bodies.
                </p>
                <p>
                  {info.legacy
                    ? 'An existing Gmail link can resume if you allow it. '
                    : 'Connect with Google in Opportunities after signup. '}
                  Disconnect there anytime, or leave this off and add
                  invitations manually.
                </p>
              </div>
              {memory}
            </>
          )}
          {error && (
            <div role="alert" className="warn">
              {error}
            </div>
          )}
          <button
            type="submit"
            className="primary"
            disabled={busy || (terms && !details.terms)}
          >
            {busy ? 'Please wait…' : button}
            <ArrowRight size={17} />
          </button>
          {entry && signIn && (
            <div className="passwordHelp">
              <span>Forgot your password?</span>
              <button
                type="button"
                className="link"
                disabled={busy}
                onClick={() => start('recover')}
              >
                Set or reset password
              </button>
            </div>
          )}
          {(!entry || recover) && (
            <div className="between">
              <button
                type="button"
                className="link"
                disabled={busy}
                onClick={() => {
                  warn('')
                  if (terms) go('goals')
                  else if (profiles) go('details')
                  else start(verify ? purpose : 'login')
                }}
              >
                <ArrowLeft size={15} />
                {verify
                  ? 'Change details'
                  : profiles || terms
                    ? 'Back'
                    : 'Back to login'}
              </button>
              {verify && (
                <button
                  className="link"
                  type="button"
                  disabled={busy || seconds > 0}
                  onClick={(e) => submit(e, true)}
                >
                  Resend {seconds > 0 ? 'in ' + seconds + 's' : 'code'}
                </button>
              )}
            </div>
          )}
        </form>
      </section>
    </div>
  )
}
