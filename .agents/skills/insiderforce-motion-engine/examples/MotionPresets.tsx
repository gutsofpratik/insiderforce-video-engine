import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {DirectionalMotionBlur,INTER_FONT} from './Primitives';
import {connectorPoint,presetDefinition,presetProgress,samplePreset} from './PresetMath';
export {PRESET_CATALOG,samplePreset,presetDefinition} from './PresetMath';

export const PresetLayer:React.FC<{preset:string;startFrame?:number;duration?:number;intensity?:number;style?:React.CSSProperties;children:React.ReactNode}>=({preset,startFrame=0,duration,intensity=1,style,children})=>{
  const frame=useCurrentFrame();const state=samplePreset(preset,frame,startFrame,{duration,intensity});
  return <div style={{...style,opacity:state.opacity,transform:`translate(${state.x}px,${state.y}px) scale(${state.scale}) rotate(${state.rotate}deg)`,transformOrigin:'center'}}><DirectionalMotionBlur blurX={state.blurX} blurY={state.blurY}>{children}</DirectionalMotionBlur></div>;
};

/** Annotation overlays sit around the original UI; they do not repaint its contents. */
export const PresetAnnotation:React.FC<{preset:'underline-draw'|'focus-brackets'|'marker-circle'|'trace-arrow'|'connector-flow'|'pill-sweep';startFrame:number;width:number;height:number;color?:string;style?:React.CSSProperties}>=({preset,startFrame,width,height,color='#b7684a',style})=>{
  const frame=useCurrentFrame();const p=presetProgress(frame,startFrame,presetDefinition(preset).duration);
  const pulse=connectorPoint(p,width,height);
  if(frame<startFrame)return null;
  const pad=5;let paths:string[]=[];
  if(preset==='underline-draw')paths=[`M${pad} ${height*.65} Q${width*.43} ${height*.18} ${width-pad} ${height*.58}`];
  if(preset==='marker-circle')paths=[`M${width*.1} ${height*.48} C${-width*.1} ${-height*.1} ${width*1.03} ${-height*.12} ${width*.97} ${height*.5} C${width*.94} ${height*1.1} ${width*.03} ${height*1.05} ${width*.1} ${height*.48}`];
  if(preset==='trace-arrow')paths=[`M${width*.94} ${height*.15} Q${width*.4} ${height*.04} ${width*.08} ${height*.83}`,`M${width*.08} ${height*.83} L${width*.12} ${height*.49}`,`M${width*.08} ${height*.83} L${width*.31} ${height*.73}`];
  if(preset==='connector-flow')paths=[`M${pad} ${height*.2} H${width*.45} V${height*.8} H${width-pad}`];
  if(preset==='focus-brackets'){const s=Math.min(25,width*.18,height*.22);paths=[`M${pad} ${pad+s} V${pad} H${pad+s}`,`M${width-pad-s} ${pad} H${width-pad} V${pad+s}`,`M${pad} ${height-pad-s} V${height-pad} H${pad+s}`,`M${width-pad-s} ${height-pad} H${width-pad} V${height-pad-s}`];}
  return <svg width={width} height={height} style={{position:'absolute',overflow:'visible',pointerEvents:'none',...style}}>
    {preset==='pill-sweep'?<rect x={0} y={0} width={width*p} height={height} rx={Math.min(12,height/3)} fill={color}/>:paths.map((d,i)=><path key={i} d={d} fill="none" stroke={color} strokeWidth={preset==='focus-brackets'?3:4} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1-p}/>)}
    {preset==='connector-flow'&&p>0&&p<1?<circle cx={pulse.x} cy={pulse.y} r={5} fill={color}/>:null}
  </svg>;
};

export type HandoffPose={x:number;y:number;width:number;height:number;rotate?:number};
export const PresetHandoff:React.FC<{from:HandoffPose;to:HandoffPose;startFrame:number;duration?:number;children:React.ReactNode}>=({from,to,startFrame,duration=14,children})=>{
  const frame=useCurrentFrame();const p=presetProgress(frame,startFrame,duration);const prev=presetProgress(frame-1,startFrame,duration);const mix=(a:number,b:number)=>a+(b-a)*p;
  return <div style={{position:'absolute',left:mix(from.x,to.x),top:mix(from.y,to.y),width:mix(from.width,to.width),height:mix(from.height,to.height),transform:`rotate(${mix(from.rotate??0,to.rotate??0)}deg)`}}><DirectionalMotionBlur blurX={Math.min(9,Math.abs(to.x-from.x)*(p-prev)*.12)} blurY={Math.min(9,Math.abs(to.y-from.y)*(p-prev)*.12)}>{children}</DirectionalMotionBlur></div>;
};

export const PresetReplace:React.FC<{mode:'lens-replace'|'whip-replace';at:number;duration?:number;before:React.ReactNode;after:React.ReactNode}>=({mode,at,duration,before,after})=>{
  const frame=useCurrentFrame();const p=presetProgress(frame,at,duration??presetDefinition(mode).duration);
  const prev=presetProgress(frame-1,at,duration??presetDefinition(mode).duration);
  if(frame<at)return <>{before}</>;if(p>=1)return <>{after}</>;
  const lens=mode==='lens-replace';
  const blur=lens?0:Math.min(12,Math.abs(p-prev)*150*.3);
  return <><AbsoluteFill style={{opacity:1-p,filter:lens?`blur(${p*18}px)`:undefined,transform:lens?`scale(${1-p*.05})`:`translateY(${-p*150}px)`}}><DirectionalMotionBlur blurY={blur}>{before}</DirectionalMotionBlur></AbsoluteFill><AbsoluteFill style={{opacity:p,filter:lens?`blur(${(1-p)*18}px)`:undefined,transform:lens?`scale(${1+(1-p)*.04})`:`translateY(${(1-p)*150}px)`}}><DirectionalMotionBlur blurY={blur}>{after}</DirectionalMotionBlur></AbsoluteFill></>;
};

export const PresetStack:React.FC<{items:React.ReactNode[];startFrame:number;width:number;height:number;spread?:number}>=({items,startFrame,width,height,spread=105})=>{
  const frame=useCurrentFrame();return <div style={{position:'relative',width,height}}>{items.map((item,i)=>{const p=presetProgress(frame,startFrame+i*2,14);const offset=i-(items.length-1)/2;return <div key={i} style={{position:'absolute',width,height,opacity:p,transform:`translate(${offset*spread*p}px,${Math.abs(offset)*12}px) rotate(${offset*7*p}deg) scale(${1-Math.abs(offset)*.04})`,boxShadow:'10px 20px 32px #0002',borderRadius:18,overflow:'hidden'}}>{item}</div>;})}</div>;
};

export const PresetCursor:React.FC<{x:number;y:number;clickFrame:number;color?:string}>=({x,y,clickFrame,color='#b7684a'})=>{
  const frame=useCurrentFrame();const press=presetProgress(frame,clickFrame,2)-presetProgress(frame,clickFrame+2,4);const ring=presetProgress(frame,clickFrame,10);
  if(frame<clickFrame-6)return null;
  return <div style={{position:'absolute',left:x,top:y,pointerEvents:'none'}}>{frame>=clickFrame&&ring<1?<div style={{position:'absolute',left:-20,top:-20,width:40,height:40,border:`2px solid ${color}`,borderRadius:'50%',transform:`scale(${.3+ring})`,opacity:1-ring}}/>:null}<svg width="38" height="44" viewBox="0 0 38 44" style={{transform:`scale(${1-press*.16})`}}><path d="M5 3L31 21L20 24L14 37Z" fill="#151515" stroke="white" strokeWidth="2"/></svg></div>;
};

/** Caller supplies a sourced value; the preset never invents a metric. */
export const PresetCounter:React.FC<{value:number;from?:number;startFrame:number;duration?:number;suffix?:string}>=({value,from=0,startFrame,duration=16,suffix=''})=>{
  const frame=useCurrentFrame();if(![value,from].every(Number.isFinite))throw new Error('Counter requires finite sourced values');const p=presetProgress(frame,startFrame,duration);
  return <span style={{fontFamily:INTER_FONT,fontVariantNumeric:'tabular-nums'}}>{Math.round(from+(value-from)*p).toLocaleString('en-US')}{suffix}</span>;
};
