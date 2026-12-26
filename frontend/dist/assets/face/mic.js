class VoiceInput extends AudioWorkletProcessor {
 constructor(){super();this.block=new Float32Array(512);this.i=0;this.phase=0}
 process(inputs){
  const signal=inputs[0]?.[0]
  if(signal)for(const value of signal){
   this.phase+=16000
   if(this.phase>=sampleRate){
    this.phase-=sampleRate
    this.block[this.i++]=value
    if(this.i===512){this.port.postMessage(this.block);this.i=0}
   }
  }
  return true
 }
}
registerProcessor('voice-input',VoiceInput)
