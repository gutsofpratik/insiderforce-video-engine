import catalog from './motionPresets.catalog.json';

export const PRESET_CATALOG=catalog;
export type MotionPresetId=typeof catalog.presets[number]['id'];
export const clamp01=(value:number)=>Math.max(0,Math.min(1,value));
export const presetProgress=(frame:number,start:number,duration:number)=>{
  if(![frame,start,duration].every(Number.isFinite)||duration<=0)throw new Error('Invalid preset clock');
  const p=clamp01((frame-start)/duration);return 1-(1-p)**3;
};
export const presetDefinition=(id:string)=>{
  const definition=catalog.presets.find(p=>p.id===id);
  if(!definition)throw new Error(`Unknown motion preset: ${id}`);
  return definition;
};
export const connectorPoint=(progress:number,width:number,height:number)=>{
  const p=clamp01(progress),x0=5,x1=width*.45,x2=width-5,y0=height*.2,y1=height*.8;
  const a=x1-x0,b=y1-y0,c=x2-x1,d=p*(a+b+c);
  return d<a?{x:x0+d,y:y0}:d<a+b?{x:x1,y:y0+d-a}:{x:x1+d-a-b,y:y1};
};

/** Absolute frame sampling: no mutable state, timers or random seeking differences. */
export const samplePreset=(id:string,frame:number,start=0,options:{duration?:number;intensity?:number}={})=>{
  const def=presetDefinition(id);const duration=options.duration??def.duration;const intensity=options.intensity??1;
  if(!Number.isFinite(intensity)||intensity<0)throw new Error('Intensity must be finite and nonnegative');
  const p=presetProgress(frame,start,duration);const prev=presetProgress(frame-1,start,duration);
  const overshoot=id==='word-punch'||id==='brand-pop'?Math.sin(Math.PI*clamp01((frame-start)/duration))*Math.sin(Math.PI*clamp01((frame-start)/duration))*0.05:0;
  const x=def.x*(1-p)*intensity,y=def.y*(1-p)*intensity;
  return {progress:p,x,y,scale:1+(def.scale_from-1)*(1-p)*intensity+overshoot*intensity,
    rotate:p>=1?0:def.rotate_from*(1-p)*intensity,opacity:frame<start?0:clamp01((frame-start+1)/3),
    blurX:Math.min(9,Math.abs(def.x*(p-prev))*.17*intensity),blurY:Math.min(9,Math.abs(def.y*(p-prev))*.17*intensity)};
};
