// 16 kHz mono Silero VAD. The worker keeps just 64 context samples and recurrent state.
let session, state=new Float32Array(256),context=new Float32Array(64),queue=Promise.resolve()
function fail(e){self.postMessage({error:String(e).slice(0,150)})}
async function init(){
  importScripts('ort.wasm.min.js')
  ort.env.wasm.numThreads=1
  ort.env.wasm.wasmPaths=location.origin+'/assets/face/'
  session=await ort.InferenceSession.create('/assets/face/silero.onnx',{executionProviders:['wasm']})
  self.postMessage({ready:true})
}
async function speech(block){
 const t=new Float32Array(576)
 t.set(context);t.set(block,64)
 context.set(block.subarray(448))
 const result=await session.run({input:new ort.Tensor('float32',t,[1,576]),state:new ort.Tensor('float32',state,[2,1,128]),sr:new ort.Tensor('int64',BigInt64Array.from([16000n]),[])})
 state=result.stateN.data
 self.postMessage({prob:result.output.data[0]})
}
self.onmessage=e=>{queue=queue.then(()=>speech(e.data)).catch(fail)}
init().catch(fail)
