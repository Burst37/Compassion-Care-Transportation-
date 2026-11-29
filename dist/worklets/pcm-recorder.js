// Mic capture worklet (same as the Private Nightclub concierge). The AudioContext runs at 16 kHz,
// so frames arrive at the rate Gemini Live wants; buffer them, convert to 16-bit PCM and post them.
class PCMRecorder extends AudioWorkletProcessor{
 constructor(){super();this._buf=new Int16Array(2048);this._n=0;}
 process(inputs){
  const ch=inputs[0]&&inputs[0][0];if(!ch)return true;
  for(let i=0;i<ch.length;i++){let s=ch[i];if(s>1)s=1;else if(s<-1)s=-1;this._buf[this._n++]=s<0?s*0x8000:s*0x7fff;
   if(this._n===this._buf.length){this.port.postMessage(this._buf.slice(0,this._n));this._n=0;}}
  return true;
 }
}
registerProcessor('pcm-recorder',PCMRecorder);
