// Local COCO SSD Lite. Report just the best cell-phone score, never an image.
let graph
async function init(){
 importScripts('face-api.js')
 const tf=self.faceapi.tf
 tf.setWasmPaths(location.origin+'/assets/face/')
 if(!await tf.setBackend('wasm'))throw Error('WASM')
 await tf.ready()
 graph=await tf.loadGraphModel(location.origin+'/assets/face/model.json')
 await check(new Uint8Array(300*300*3))
 self.postMessage({ready:true})
}
async function check(rgb){
 const tf=self.faceapi.tf, x=tf.tensor4d(rgb,[1,300,300,3],'int32')
 let out
 try{
  out=await graph.executeAsync(x)
  const scores=out.find(t=>t.shape.at(-1)===90)
  const data=await scores.data()
  let confidence=0
  for(let i=76;i<data.length;i+=90)confidence=Math.max(confidence,data[i])
  return confidence
 }finally{tf.dispose([x,...(out||[])])}
}
function fail(e){self.postMessage({error:String(e).slice(0,150)})}
self.onmessage=e=>check(e.data).then(score=>self.postMessage({score})).catch(fail)
init().catch(fail)
