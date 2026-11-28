import {phraseAwareMusicVolume, type AcousticWord} from './audioTimeline';

/** Compatibility for archived examples. These schedules have unverified timing provenance.
 * Smooth gain automation improves discontinuities; it does not make estimates acoustic.
 * New work uses the hash-bound provider/acoustic timing in production manifests.
 */
export const legacySpeechWords = (input:unknown,fps=30):AcousticWord[]=>{
  const payload=input as {words?:unknown[]};
  const values=Array.isArray(input)?input:payload.words??[];
  return values.map(value=>{
    const w=value as Record<string,unknown>;
    return {text:String(w.text??w.word??''),start_ms:typeof w.start_ms==='number'?w.start_ms:Number(w.start_frame??w.startFrame??0)/fps*1000,end_ms:typeof w.end_ms==='number'?w.end_ms:Number(w.end_frame??w.endFrame??0)/fps*1000,review_required:true};
  }).filter(w=>Number.isFinite(w.start_ms)&&Number.isFinite(w.end_ms)&&w.start_ms>=0&&w.end_ms>w.start_ms).sort((a,b)=>a.start_ms-b.start_ms);
};

export const legacyMusicEnvelope = (schedule:unknown,durationInFrames:number,speechGain=.15,idleGain=.22)=>
  phraseAwareMusicVolume(legacySpeechWords(schedule),{durationInFrames,fps:30,speechGain,idleGain});
