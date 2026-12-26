import api, { API_BASE_URL } from '../services/api'
import { supervise } from './presence'
import Dictation from './Dictation'
import { useEffect, useRef, useState } from 'react'
import {
  Video,
  Mic,
  ClipboardList,
  ShieldCheck,
  Volume2,
  ArrowRight,
  Clock,
} from 'lucide-react'
import { usePrep, post, message, Title, Icon } from './shared'

const proof = {
  face: 'single',
  fullscreen: true,
  camera_match: true,
  audio: true,
  phone_clear: true,
}
const time = (n) => Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0')
export default function Mocks() {
  const { item, data, refresh, lock, notify } = usePrep()
  const [kind, choose] = useState(item === 'interview' ? 'interview' : 'test'),
    [topic, setTopic] = useState(
      data.lessons.some((l) => l.topic === item) ? item : '',
    ),
    [photo, setPhoto] = useState(''),
    [agreed, agree] = useState(false),
    [session, set] = useState(null),
    [answer, write] = useState(''),
    [busy, wait] = useState(false),
    [camera, ready] = useState(false),
    [face, showFace] = useState(''),
    [saving, savingStrike] = useState(false),
    [paused, pause] = useState(''),
    [error, warn] = useState(''),
    [left, tick] = useState(0)
  const mounted = useRef(true),
    video = useRef(),
    cancelScan = useRef(null),
    reference = useRef(null),
    validAt = useRef(0),
    lost = useRef(0),
    heartbeat = useRef(0),
    checking = useRef(false),
    stream = useRef(),
    active = useRef(null),
    blocked = useRef(false),
    queue = useRef(Promise.resolve()),
    deadline = useRef(0),
    pending = useRef(false),
    leaving = useRef(false)
  const live = session?.status === 'live',
    test = (session?.kind || kind) === 'test'
  function cameraOff() {
    cancelScan.current?.close()
    cancelScan.current = null
    validAt.current = 0
    lost.current = 0
    showFace('')
    stream.current?.getTracks().forEach((t) => t.stop())
    stream.current = null
    ready(false)
    if (!active.current) {
      reference.current = null
      setPhoto('')
    }
  }
  function stop() {
    window.speechSynthesis?.cancel()
    cameraOff()
    pending.current = false
    savingStrike(false)
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {})
    lock(false)
  }
  function hasCamera() {
    const s = stream.current
    return (
      s?.getVideoTracks().length &&
      s.getAudioTracks().length &&
      s
        .getTracks()
        .every((t) => t.readyState === 'live' && t.enabled && !t.muted)
    )
  }
  function visible() {
    return (
      hasCamera() &&
      validAt.current &&
      performance.now() - validAt.current <= 2500
    )
  }
  function inRound() {
    return (
      visible() &&
      document.fullscreenElement &&
      !document.hidden &&
      document.hasFocus()
    )
  }
  function observeFace(issue, stable) {
    const now = performance.now()
    validAt.current = stable ? now : 0
    showFace(issue || (stable ? 'Ready' : 'Hold still for a moment'))
    if (
      issue &&
      !['Phone visible', 'Unexpected speech', 'Face mismatch'].includes(issue)
    ) {
      lost.current ||= now
      if (now - lost.current >= 1800) strike(issue)
    } else lost.current = 0
  }
  function failCamera(reason) {
    cameraOff()
    warn(
      reason +
        '. Restore your camera to continue. If this persists, reopen in Chrome or Edge.',
    )
    strike(reason)
  }
  async function enable() {
    warn('')
    wait(true)
    try {
      if (
        !navigator.mediaDevices?.getUserMedia ||
        !document.documentElement.requestFullscreen
      )
        throw Error()
      const s = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: 'user',
          width: { ideal: 640 },
          height: { ideal: 480 },
        },
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        },
      })
      if (!mounted.current) {
        s.getTracks().forEach((t) => t.stop())
        return
      }
      cameraOff()
      stream.current = s
      if (video.current) video.current.srcObject = s
      ready(true)
      showFace('Loading local face check…')
      for (const track of s.getTracks()) {
        track.onended = track.onmute = () => {
          if (stream.current === s)
            failCamera(
              track.kind === 'audio'
                ? 'Microphone interrupted'
                : 'Camera interrupted',
            )
        }
      }
      showFace('Starting camera, mic and phone checks…')
      cancelScan.current = supervise(
        s,
        reference,
        observeFace,
        failCamera,
        () => (blocked.current ? null : active.current?.kind),
        strike,
      )
    } catch {
      warn(
        'Camera, microphone and fullscreen are required. Allow both devices on localhost or HTTPS in a desktop browser, then retry.',
      )
    } finally {
      wait(false)
    }
  }
  function apply(s) {
    active.current = s
    set(s)
    deadline.current = Date.now() + s.seconds * 1000
    tick(s.seconds)
    if (s.paused) {
      blocked.current = true
      pause(s.strikes.at(-1) || 'Check your camera again')
    }
    if (s.status !== 'live') {
      active.current = null
      blocked.current = false
      pause('')
      stop()
      refresh()
    }
  }
  function send(action, params = {}) {
    const request = async () => {
      const a = active.current
      if (!a) return
      try {
        const needsProof = ['answer', 'resume', 'check'].includes(action)
        if (
          needsProof &&
          (!inRound() || (action !== 'resume' && blocked.current))
        )
          return
        const { data: s } = await api.post(
          '/api/prep/mock/' + a.id,
          { action, ...params, ...(needsProof ? { ready: proof } : {}) },
          { timeout: 7500 },
        )
        if (!mounted.current || active.current?.id !== a.id) return
        apply(s)
        if (action === 'resume' && !s.paused && s.status === 'live') {
          blocked.current = false
          pause('')
          heartbeat.current = Date.now()
          if (!inRound()) strike('Monitoring interrupted')
        }
        if (action === 'answer' && s.index > params.index) {
          write('')
          window.speechSynthesis?.cancel()
        }
        if (action === 'strike') {
          pending.current = false
          savingStrike(false)
        }
        warn('')
      } catch (e) {
        if (action === 'check') strike('Monitoring interrupted')
        warn(message(e))
        if (action === 'strike') {
          savingStrike(false)
          pending.current = params.reason
          pause('Connection lost. Reconnect to save the violation.')
        }
      }
    }
    queue.current = queue.current.then(request, request)
    return queue.current
  }
  function strike(reason) {
    if (!active.current || blocked.current) return
    blocked.current = true
    pause(reason)
    validAt.current = 0
    if (stream.current) showFace('Checking your camera…')
    savingStrike(true)
    window.speechSynthesis?.cancel()
    pending.current = true
    send('strike', { reason })
  }
  async function start() {
    if (
      !visible() ||
      !reference.current ||
      pending.current ||
      document.hidden ||
      !document.hasFocus()
    ) {
      warn('Wait for a clear, single face and keep this window active.')
      return
    }
    wait(true)
    warn('')
    try {
      if (!document.fullscreenElement)
        await document.documentElement.requestFullscreen()
      if (!active.current) {
        if (!inRound()) throw Error()
        const s = await post('mock/start', {
          kind,
          topic: data.event ? '' : topic,
          ...proof,
        })
        if (!mounted.current) return
        heartbeat.current = Date.now()
        lock(true)
        apply(s)
        if (s.kind !== kind)
          notify(
            'Resumed your existing round. Its original timer still applies.',
          )
      } else await send('resume')
      if (!document.fullscreenElement) strike('Fullscreen closed')
      else if (!hasCamera()) strike('Camera interrupted')
      else if (document.hidden || !document.hasFocus())
        strike('Tab or window changed')
    } catch (e) {
      if (!active.current && document.fullscreenElement)
        document.exitFullscreen().catch(() => {})
      warn(
        e.response
          ? message(e)
          : 'Could not enter fullscreen. Use a desktop browser and allow fullscreen.',
      )
    } finally {
      wait(false)
    }
  }
  useEffect(() => {
    if (video.current) video.current.srcObject = stream.current
  }, [camera, live, paused])
  useEffect(() => {
    mounted.current = true
    const fs = () => {
      if (!document.fullscreenElement) strike('Fullscreen closed')
    }
    const blur = () => strike('Tab or window changed')
    const vis = () => {
      if (document.hidden) blur()
    }
    const clip = (e) => {
      if (active.current) {
        e.preventDefault()
        strike('Clipboard used')
      }
    }
    const restricted = (e) => {
      if (!active.current) return
      const cmd = e.ctrlKey || e.metaKey,
        key = e.key?.toLowerCase()
      if (
        e.type === 'contextmenu' ||
        key === 'f12' ||
        (cmd &&
          (['p', 'u', 's'].includes(key) ||
            ((e.shiftKey || e.altKey) && ['i', 'j', 'c'].includes(key))))
      ) {
        e.preventDefault()
        strike(
          e.type === 'contextmenu'
            ? 'Context menu used'
            : 'Restricted shortcut',
        )
      }
    }
    const exit = () => {
      const a = active.current
      if (!a || leaving.current) return
      leaving.current = true
      fetch(API_BASE_URL + '/api/prep/mock/' + a.id, {
        method: 'POST',
        keepalive: true,
        credentials: 'include',
        headers: {
          'X-CodeRecall': 'web',
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ action: 'end' }),
      }).catch(() => {})
    }
    const events = [
      [document, 'fullscreenchange', fs],
      [document, 'visibilitychange', vis],
      [window, 'blur', blur],
      [document, 'keydown', restricted],
      [document, 'contextmenu', restricted],
      [window, 'pagehide', exit],
      ...['paste', 'copy', 'cut'].map((x) => [document, x, clip]),
    ]
    events.forEach(([obj, key, fn]) => obj.addEventListener(key, fn))
    const timer = setInterval(() => {
      if (active.current) {
        const l = Math.max(0, Math.ceil((deadline.current - Date.now()) / 1000))
        tick(l)
        if (
          !checking.current &&
          !pending.current &&
          (!l ||
            (!blocked.current &&
              inRound() &&
              Date.now() - heartbeat.current >= 4000))
        ) {
          checking.current = true
          heartbeat.current = Date.now()
          send(l ? 'check' : 'status').finally(() => {
            checking.current = false
          })
        }
        if (!hasCamera()) strike('Camera interrupted')
        if (!document.fullscreenElement) fs()
      }
    }, 700)
    return () => {
      mounted.current = false
      clearInterval(timer)
      events.forEach(([obj, key, fn]) => obj.removeEventListener(key, fn))
      active.current = null
      reference.current = null
      cancelScan.current?.close()
      stream.current?.getTracks().forEach((t) => t.stop())
      window.speechSynthesis?.cancel()
    }
  }, [])
  const verified = camera && face === 'Ready'
  const preview = (
    <div className="monitor">
      <div className={'camera ' + (verified ? 'verified' : '')}>
        {camera && <span className="finder" />}
        <video ref={video} autoPlay muted playsInline />
        {!camera && (
          <div>
            <Video size={22} />
            Camera off
          </div>
        )}
      </div>
      {camera && (
        <div
          role="status"
          className={'faceStatus ' + (verified ? 'verified' : '')}
        >
          <span />
          {verified
            ? 'One face in view'
            : face === 'Face not visible'
              ? 'Face not visible · Center your face in good light'
              : face === 'Multiple faces'
                ? 'Multiple faces · Only you should be in view'
                : face}
        </div>
      )}
    </div>
  )
  if (!session)
    return (
      <>
        <Title
          kicker={data.role}
          title="Mock rounds"
          desc="Choose a timed round. Questions are shown one at a time and submitted answers are final."
        />
        <div className="columns">
          <div className="stack">
            <section className="panel stack">
              {data.event ? (
                <>
                  <div className="eyebrow">Scheduled · {data.event.day}</div>
                  <h3>{data.event.title}</h3>
                  <small>
                    Topics from your confirmed invitation or role plan
                  </small>
                  <div className="chips">
                    {(data.event.topics.length
                      ? data.event.topics
                      : data.coursesByRole[data.role].slice(0, 7)
                    ).map((t) => (
                      <span className="tag" key={t}>
                        {t}
                      </span>
                    ))}
                  </div>
                </>
              ) : (
                <label>
                  Round topic
                  <select
                    disabled={busy}
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                  >
                    <option value="">Mixed · weak topics and role</option>
                    {data.lessons.map((l) => (
                      <option key={l.topic}>{l.topic}</option>
                    ))}
                  </select>
                </label>
              )}
            </section>
            {[
              [
                'test',
                ClipboardList,
                'Knowledge test',
                '12 questions · 18 minutes',
                'Answer multiple-choice questions drawn from your role and practice topics.',
              ],
              [
                'interview',
                Mic,
                'Technical interview',
                '10 questions · 25 minutes',
                'Introduce yourself, solve a role scenario and handle a follow-up. Answer by typing or use browser dictation where supported.',
              ],
            ].map(([k, I, t, limit, p]) => (
              <button
                key={k}
                disabled={busy}
                aria-pressed={kind === k}
                onClick={() => choose(k)}
                className={'panel round ' + (kind === k ? 'picked' : '')}
              >
                <div className="row">
                  <Icon icon={I} tone={k === 'test' ? 'lilac' : 'mint'} />
                  <h3>{t}</h3>
                </div>
                <p>{p}</p>
                <strong>{limit}</strong>
              </button>
            ))}
            <section className="panel">
              <div className="row">
                <ShieldCheck size={18} />
                <h3>Round rules</h3>
              </div>
              <p>
                Keep one face visible and stay in fullscreen. A missing or extra
                face for about 2 seconds pauses the round. Camera loss, leaving
                this window, exiting fullscreen, clipboard use, right-click and
                restricted shortcuts also count. The third violation ends the
                round.
              </p>
              <small>
                The timer continues during interruptions. Closing or refreshing
                can end the attempt. The browser checks face visibility locally.
                The photo and mic samples stay in memory. Monitoring reports
                check status and reasons. A different face, a phone or sustained
                unexpected speech can cause a violation.
              </small>
            </section>
          </div>
          <section className="panel stack">
            <div className="between">
              <h3>Room check</h3>
              <span className="tag">
                <ShieldCheck size={14} /> On device
              </span>
            </div>
            <small>
              Take a reference photo in good light. Keep your face in view and
              phones away. Stay silent in tests. In interviews, speech without
              visible mouth movement may be flagged. Use headphones.
            </small>
            <label className="consentLine">
              <input
                type="checkbox"
                disabled={camera || busy}
                checked={agreed}
                onChange={(e) => agree(e.target.checked)}
              />
              I agree to on-device photo matching, phone detection and
              microphone checks for this round.
            </label>
            {preview}
            {photo && (
              <div className="photoLine">
                <img alt="Your reference for this round" src={photo} />
                <div>
                  <strong>Reference captured</strong>
                  <small>Cleared when this round ends</small>
                </div>
                <button
                  className="link"
                  type="button"
                  disabled={busy}
                  onClick={() => {
                    reference.current = null
                    setPhoto('')
                  }}
                >
                  Retake
                </button>
              </div>
            )}
            {error && <div className="warn">{error}</div>}
            {camera ? (
              <>
                {!photo ? (
                  <button
                    className="primary"
                    disabled={busy || !verified}
                    onClick={async () => {
                      const monitor = cancelScan.current
                      warn('')
                      wait(true)
                      try {
                        const img = await monitor?.capture()
                        if (!mounted.current || monitor !== cancelScan.current)
                          return
                        if (img) setPhoto(img)
                        else
                          warn(
                            'No clear frame yet. Center your face and retry the photo.',
                          )
                      } finally {
                        if (mounted.current) wait(false)
                      }
                    }}
                  >
                    {busy
                      ? 'Capturing a clear frame…'
                      : 'Capture reference photo'}
                  </button>
                ) : (
                  <button
                    className="primary"
                    disabled={busy || !verified}
                    onClick={start}
                  >
                    Enter fullscreen and start <ArrowRight size={16} />
                  </button>
                )}
                <button className="link" disabled={busy} onClick={cameraOff}>
                  Turn devices off
                </button>
              </>
            ) : (
              <button
                className="primary"
                disabled={busy || !agreed}
                onClick={enable}
              >
                <Video size={17} />
                Enable camera and mic
              </button>
            )}
            <small>
              Use a desktop browser. Starting again closes an earlier unfinished
              round. Checks can make mistakes and cannot verify liveness.
            </small>
          </section>
        </div>
      </>
    )
  if (!live)
    return (
      <>
        <Title
          kicker={session.role}
          title={
            session.status === 'completed'
              ? 'Round complete'
              : session.status === 'terminated'
                ? 'Round ended after 3 violations'
                : session.status === 'expired'
                  ? 'Time is up'
                  : 'Round ended'
          }
          desc={
            session.strikes.length +
            ' violations · ' +
            session.index +
            ' of ' +
            session.count +
            ' answered'
          }
        >
          <button
            className="primary"
            onClick={() => {
              set(null)
              agree(false)
              write('')
              warn('')
              pending.current = false
            }}
          >
            New round
          </button>
        </Title>
        <section className="panel article">
          <h2>
            {session.score}% {test ? 'correct' : 'prompt coverage'}
          </h2>
          <p>
            {test
              ? 'Unanswered questions count as incorrect.'
              : 'Interview feedback uses keywords and answer length. Use it as a rehearsal checklist.'}
          </p>
          {session.review.map((q, i) => (
            <div className="example" key={i}>
              <h4>
                {i + 1}. {q.prompt}
              </h4>
              <p>
                {q.answer || 'Unanswered'} · {q.score}%
              </p>
              <strong>{q.hint}</strong>
            </div>
          ))}
        </section>
      </>
    )
  return (
    <div className="exam">
      <div className="between">
        <h3>
          {session.role} · {test ? 'Test' : 'Interview'}
        </h3>
        <span className="streak">
          <Clock size={16} />
          {time(left)}
        </span>
      </div>
      <progress value={session.index} max={session.count} />
      <div className="columns">
        <section className="panel article">
          {error && <div className="warn">{error}</div>}
          {paused ? (
            <>
              <h2>Round interrupted</h2>
              <p>{paused}. The timer is running.</p>
              {typeof pending.current === 'string' ? (
                <button
                  className="primary"
                  disabled={saving}
                  onClick={() => {
                    savingStrike(true)
                    send('strike', { reason: pending.current })
                  }}
                >
                  Retry connection
                </button>
              ) : !camera ? (
                <button className="primary" disabled={busy} onClick={enable}>
                  Restore devices
                </button>
              ) : (
                <button
                  className="primary"
                  disabled={busy || saving || !verified || !left}
                  onClick={start}
                >
                  Resume in fullscreen
                </button>
              )}
            </>
          ) : (
            <>
              {!verified && (
                <div className="warn" role="alert">
                  Room check interrupted. Follow the device status to continue.
                </div>
              )}
              <div className="eyebrow">
                Question {session.index + 1} of {session.count} ·{' '}
                {session.topic}
              </div>
              <h2>{session.prompt}</h2>
              {test ? (
                session.options.map((o) => (
                  <button
                    key={o}
                    className={
                      'option outline ' + (answer === o ? 'picked' : '')
                    }
                    disabled={!verified || busy}
                    onClick={() => write(o)}
                  >
                    {o}
                  </button>
                ))
              ) : (
                <>
                  {window.speechSynthesis && (
                    <button
                      className="link"
                      onClick={() => {
                        window.speechSynthesis.cancel()
                        window.speechSynthesis.speak(
                          new SpeechSynthesisUtterance(session.prompt),
                        )
                      }}
                    >
                      <Volume2 size={16} />
                      Read prompt aloud
                    </button>
                  )}
                  <Dictation key={session.index} write={write} />
                  <textarea
                    disabled={!verified || busy}
                    rows="7"
                    placeholder="Explain your reasoning, decisions and trade-offs…"
                    maxLength="5000"
                    value={answer}
                    onChange={(e) => write(e.target.value)}
                  />
                </>
              )}
              <button
                className="primary"
                disabled={!answer.trim() || busy || !left || !verified}
                onClick={async () => {
                  wait(true)
                  await send('answer', { answer, index: session.index })
                  wait(false)
                }}
              >
                {session.index + 1 === session.count
                  ? 'Finish round'
                  : 'Lock answer and continue'}{' '}
                <ArrowRight size={16} />
              </button>
            </>
          )}
        </section>
        <section className="panel stack">
          {preview}
          <strong>Violations · {session.strikes.length}/3</strong>
          <div className="strikeMeter" aria-hidden="true">
            {[0, 1, 2].map((i) => (
              <i key={i} className={i < session.strikes.length ? 'used' : ''} />
            ))}
          </div>
          {session.strikes.map((s, i) => (
            <small key={i}>
              {i + 1}. {s}
            </small>
          ))}
          <button className="outline" onClick={() => send('end')}>
            End round early
          </button>
        </section>
      </div>
    </div>
  )
}
