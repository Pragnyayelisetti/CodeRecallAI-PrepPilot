// One local session. No image, descriptor, microphone samples or transcripts
// are sent by these checks. The reference is discarded when the attempt ends.
import { loadDetector, observe } from './faceCheck'
const root = '/assets/face/'
const now = () => performance.now()
function snapshot(video, width = 480, height = 360) {
  const c = document.createElement('canvas')
  c.width = width
  c.height = height
  c.getContext('2d').drawImage(video, 0, 0, width, height)
  return c
}
function feedPhone(worker, video) {
  const canvas = snapshot(video, 300, 300)
  const data = canvas.getContext('2d').getImageData(0, 0, 300, 300).data
  const rgb = new Uint8Array(270000)
  for (let i = 0, j = 0; i < data.length; i += 4) {
    rgb[j++] = data[i]
    rgb[j++] = data[i + 1]
    rgb[j++] = data[i + 2]
  }
  worker.postMessage(rgb, [rgb.buffer])
}
export function supervise(stream, reference, report, fail, round, signal) {
  const workers = []
  let closed = false,
    cancel,
    worklet,
    watchdog
  let lastMic = 0,
    lastPhone = 0,
    phoneHits = 0,
    inFlight = false
  let lastCheck = 0,
    match = false,
    mismatch = 0,
    face = null,
    photo = null,
    open = 0,
    movement = 0
  let speech = 0,
    voiceUntil = 0,
    lastVoice = 0,
    lastReadAloud = 0
  const context = new AudioContext({ sampleRate: 16000 })
  const resume = context.resume()
  // Capture from a fresh, verified frame after the click. A busy machine
  // can otherwise leave the preview green while its previous sample expires.
  let pendingPhoto = null
  function finishCapture(value) {
    const pending = pendingPhoto
    if (!pending) return
    clearTimeout(pending.timeout)
    pendingPhoto = null
    pending.resolve(value)
  }
  function onReading(issue, stable) {
    report(issue, stable)
    if (
      !pendingPhoto ||
      !stable ||
      !match ||
      phoneHits ||
      !face ||
      !photo ||
      photo === pendingPhoto.previous ||
      now() - lastCheck > 1500
    )
      return
    const encoded = photo.toDataURL('image/jpeg', 0.85)
    reference.current = new Float32Array(face)
    lastCheck = 0
    finishCapture(encoded)
  }
  function stop() {
    finishCapture(null)
    closed = true
    cancel?.()
    clearInterval(watchdog)
    worklet?.disconnect()
    context.close().catch(() => {})
    for (const w of workers) w.terminate()
    face = null
    photo = null
  }
  function failed(reason = 'Face check unavailable') {
    if (closed) return
    stop()
    fail(reason)
  }
  function startWorker(name, onData) {
    const w = new Worker(root + name + '.js')
    workers.push(w)
    return new Promise((resolve, reject) => {
      w.onerror = () => {
        reject(Error(name))
        failed()
      }
      w.onmessage = (e) => {
        if (closed) return
        if (e.data.error) {
          reject(Error(name))
          failed()
          return
        }
        if (e.data.ready) resolve(w)
        else onData(e.data)
      }
    })
  }
  function audioFrame({ prob }) {
    lastMic = now()
    if (window.speechSynthesis?.speaking) lastReadAloud = lastMic
    if (
      !round() ||
      lastMic - lastReadAloud < 850 ||
      (round() === 'interview' && lastMic - movement < 1200)
    ) {
      speech = 0
      return
    }
    if (prob > 0.75) {
      speech += 32
      lastVoice = lastMic
    } else if (lastMic - lastVoice > 380) speech = 0
    if (speech >= 1600) {
      voiceUntil = lastMic + 1250
      speech = 0
      signal('Unexpected speech')
    }
  }
  async function begin() {
    const [detect, phone, sound] = await Promise.all([
      loadDetector(),
      startWorker('phone', ({ score }) => {
        lastPhone = now()
        inFlight = false
        phoneHits = score > 0.57 ? phoneHits + 1 : 0
        if (phoneHits >= 2) signal('Phone visible')
      }),
      startWorker('speech', audioFrame),
      resume,
      context.audioWorklet.addModule(root + 'mic.js'),
    ])
    if (closed) return
    const api = window.faceapi
    worklet = new AudioWorkletNode(context, 'voice-input', {
      numberOfInputs: 1,
      numberOfOutputs: 1,
    })
    worklet.port.onmessage = ({ data }) => {
      if (!closed) sound.postMessage(data, [data.buffer])
    }
    const source = context.createMediaStreamSource(stream)
    source.connect(worklet)
    const silent = context.createGain()
    silent.gain.value = 0
    worklet.connect(silent).connect(context.destination)
    const boot = now()
    watchdog = setInterval(() => {
      if (closed) return
      const t = now(),
        mic = stream.getAudioTracks()[0]
      if (
        !mic ||
        mic.muted ||
        !mic.enabled ||
        mic.readyState !== 'live' ||
        t - (lastMic || boot) > 5500
      )
        failed('Microphone interrupted')
      else if (t - (lastPhone || boot) > 12000) failed()
    }, 400)
    const scan = async (video) => {
      const requestAtStart = pendingPhoto
      if (!inFlight && now() - lastPhone > 450) {
        inFlight = true
        feedPhone(phone, video)
      }
      const current = snapshot(
        video,
        480,
        Math.round((480 * video.videoHeight) / video.videoWidth),
      )
      const result = await detect(current)
      if (closed) return 'Camera interrupted'
      if (typeof result === 'string') {
        face = null
        match = false
        lastCheck = 0
        return result
      }
      if (!lastMic || !lastPhone) return 'Starting safety checks…'
      if (phoneHits) return 'Phone visible'
      if (now() < voiceUntil) return 'Unexpected speech'
      if (now() - lastMic > 2200) return 'Microphone interrupted'
      if (now() - lastPhone > 6000) return 'Monitoring interrupted'
      const lm = result.landmarks
      const pts = lm.positions
      const dist = (i, j) =>
        Math.hypot(pts[i].x - pts[j].x, pts[i].y - pts[j].y)
      const gap = dist(62, 66) / Math.max(1, dist(48, 54))
      if (Math.abs(gap - open) > 0.043) movement = now()
      open = gap
      if (!face || requestAtStart || now() - lastCheck > (match ? 980 : 280)) {
        const aligned = await api.extractFaces(current, [result.alignedRect])
        const vector = await api.computeFaceDescriptor(aligned[0])
        if (closed) return 'Camera interrupted'
        face = vector
        if (pendingPhoto === requestAtStart) photo = current
        lastCheck = now()
        match =
          !reference.current ||
          api.euclideanDistance(vector, reference.current) < 0.54
        mismatch = match ? 0 : mismatch + 1
        if (mismatch >= 3) signal('Face mismatch')
      }
      return match ? '' : 'Face mismatch'
    }
    cancel = observe(stream, scan, onReading, failed)
  }
  const timer = setTimeout(() => failed(), 50000)
  begin()
    .catch(() => failed())
    .finally(() => clearTimeout(timer))
  return {
    close() {
      clearTimeout(timer)
      stop()
    },
    capture() {
      if (closed || pendingPhoto || reference.current)
        return Promise.resolve(null)
      return new Promise((resolve) => {
        pendingPhoto = {
          resolve,
          previous: photo,
          timeout: setTimeout(() => finishCapture(null), 9000),
        }
      })
    },
  }
}
