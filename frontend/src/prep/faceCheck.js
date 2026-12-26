// Self-hosted browser detector. Frames stay in this tab. Only the outcome
// of the presence check is shared with the mock round service.
const dir = '/assets/face/'
let loader
async function initialize() {
  if (!window.faceapi) {
    await new Promise((resolve, reject) => {
      const script = document.createElement('script')
      script.src = dir + 'face-api.js'
      script.onload = resolve
      script.onerror = reject
      document.head.append(script)
    })
  }
  const api = window.faceapi
  if (api.tf.getBackend() !== 'wasm') {
    api.tf.setWasmPaths(dir)
    if (!(await api.tf.setBackend('wasm')))
      throw Error('WebAssembly unavailable')
  }
  await api.tf.ready()
  const detector = api.nets.tinyFaceDetector
  if (!detector.isLoaded) await detector.loadFromUri(dir.slice(0, -1))
  for (const net of [
    api.nets.faceLandmark68TinyNet,
    api.nets.faceRecognitionNet,
  ]) {
    if (!net.isLoaded) await net.loadFromUri(dir.slice(0, -1))
  }
  const options = new api.TinyFaceDetectorOptions({
    inputSize: 288,
    scoreThreshold: 0.42,
  })
  return async (video) => {
    const faces = await api
      .detectAllFaces(video, options)
      .withFaceLandmarks(true)
    if (faces.length > 1) return 'Multiple faces'
    if (!faces.length || faces[0].detection.score < 0.55)
      return 'Face not visible'
    const { x, y, width, height } = faces[0].detection.box
    const w = video.width,
      h = video.height
    if (
      width < w * 0.14 ||
      height < h * 0.18 ||
      x < -w * 0.02 ||
      y < -h * 0.03 ||
      x + width > w * 1.02 ||
      y + height > h * 1.03 ||
      Math.abs((x + width / 2) / w - 0.5) > 0.31 ||
      Math.abs((y + height / 2) / h - 0.5) > 0.34
    )
      return 'Face not visible'
    return faces[0]
  }
}
export function loadDetector() {
  if (!loader)
    loader = initialize().catch((err) => {
      loader = null
      throw err
    })
  return loader
}

// Process only one frame at a time. Stale frames and stalled inference
// must never keep a previously successful check valid.
export function observe(stream, detect, report, fail) {
  const video = document.createElement('video')
  video.muted = true
  video.playsInline = true
  video.srcObject = stream
  let closed = false,
    handle,
    lastTime = -1,
    lastFrame = performance.now(),
    lastResult = lastFrame
  let first = true,
    goodSince = 0,
    samples = 0
  const track = stream.getVideoTracks()[0]
  function reading(issue) {
    const t = performance.now()
    if (issue) {
      goodSince = 0
      samples = 0
    } else {
      goodSince ||= t
      samples++
    }
    report(issue, !issue && samples >= 3 && t - goodSince >= 1500)
  }
  function stop() {
    closed = true
    clearTimeout(handle)
    clearInterval(health)
    video.pause()
    video.srcObject = null
  }
  function failed() {
    if (!closed) {
      stop()
      fail('Face check unavailable')
    }
  }
  const health = setInterval(() => {
    const now = performance.now()
    if (track.readyState !== 'live' || !track.enabled || track.muted) {
      stop()
      fail('Camera interrupted')
    } else if (now - lastResult > (first ? 20000 : 8500)) {
      failed()
    } else if (!first && (now - lastFrame > 2500 || now - lastResult > 2500))
      reading('Camera frame stalled')
  }, 200)
  async function scan() {
    if (closed) return
    if (
      video.readyState >= 2 &&
      video.videoWidth &&
      video.currentTime !== lastTime
    ) {
      lastTime = video.currentTime
      lastFrame = performance.now()
      const issue = await detect(video)
      if (closed) return
      first = false
      lastResult = performance.now()
      reading(lastResult - lastFrame > 2500 ? 'Camera frame stalled' : issue)
    }
    handle = setTimeout(() => scan().catch(failed), 130)
  }
  video.play().then(scan).catch(failed)
  return stop
}
