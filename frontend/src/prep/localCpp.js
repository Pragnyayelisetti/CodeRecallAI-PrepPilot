import api from '../services/api'
import { post } from './shared'

export function createCompiler() {
  let worker, buffer, controller, reject
  function stop() {
    controller?.abort()
    worker?.terminate()
    worker = null
    reject?.(new Error('Run cancelled.'))
  }
  async function run(source, language, topic, action, stdin, status, examples) {
    controller = new AbortController()
    const signal = controller.signal
    if (!buffer) {
      status('Preparing the C/C++ compiler · 19 MB on first use…')
      try {
        buffer = (
          await api.get('/api/prep/compiler', {
            signal,
            responseType: 'arraybuffer',
            timeout: 150000,
          })
        ).data
      } catch (e) {
        if (signal.aborted) throw Error('Run cancelled.')
        throw Error(
          'Could not load the local compiler. Check your internet connection for first use, then retry. See START-HERE.md for offline setup.',
        )
      }
    }
    const inputs =
      action === 'submit'
        ? (examples?.map((c) => c.stdin) ??
          (await post('practice-inputs', { topic, language })).inputs)
        : [stdin]
    if (signal.aborted) throw Error('Run cancelled.')
    return new Promise((resolve, fail) => {
      let timer
      const reset = () => {
        clearTimeout(timer)
        reject = null
      }
      reject = (err) => {
        reset()
        fail(err)
      }
      const deadline = (ms) => {
        clearTimeout(timer)
        timer = setTimeout(() => {
          worker?.terminate()
          worker = null
          reject?.(
            new Error(
              ms === 5000
                ? 'Time limit exceeded. Check your loop termination.'
                : 'Compiler timed out. Retry with fewer headers.',
            ),
          )
        }, ms)
      }
      deadline(90000)
      const pack = worker ? null : buffer
      if (!worker) worker = new Worker('/assets/cpp/compiler.js')
      worker.onerror = (e) => {
        worker?.terminate()
        worker = null
        reject?.(
          new Error(
            'Compiler unavailable in this browser. Use a current Chrome or Edge window on localhost.',
          ),
        )
      }
      worker.onmessage = ({ data }) => {
        if (data.status) {
          status(data.status)
          if (data.run) deadline(5000)
          return
        }
        reset()
        if (data.error) {
          worker.terminate()
          worker = null
          fail(new Error(data.error))
        } else resolve(data.outputs)
      }
      worker.postMessage({ source, language, inputs, pack })
    })
  }
  return { run, stop }
}
