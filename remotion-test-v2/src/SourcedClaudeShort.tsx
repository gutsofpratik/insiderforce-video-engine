import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {DirectionalMotionBlur, INTER_FONT, KineticWordFlow, StudioCanvas} from './Primitives';
import sourced from './production/sourced-claude.json';
import {PresetAnnotation,PresetLayer} from './MotionPresets';
import {presetProgress} from './PresetMath';

/** Source pixels stay intact. These are camera crops of an actual published app screenshot. */
const SourceCrop:React.FC<{rect:[number,number,number,number];width:number;height:number;src?:string}>=({rect,width,height,src='desktop-interface.png'})=>{
  const [x,y,w,h]=rect;const scale=Math.max(width/w,height/h);
  return <div style={{width,height,overflow:'hidden',position:'relative',background:'#080808'}}><Img src={staticFile(`sourced_claude/${src}`)} style={{position:'absolute',width:1920*scale,height:1080*scale,maxWidth:'none',left:-x*scale-(w*scale-width)/2,top:-y*scale-(h*scale-height)/2}}/></div>;
};

export const SOURCED_CLAUDE_DURATION=sourced.duration_frames;
export const SourcedClaudeShort:React.FC=()=>{
  const frame=useCurrentFrame();const [c0,c1,c2,c3]=sourced.cuts;
  const stage=frame<c1?0:frame<c2?1:frame<c3?2:3;
  const local=frame-sourced.cuts[stage];
  const enter=interpolate(local,[0,12],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.out(Easing.cubic)});
  const wordmarkWidth=interpolate(frame,[0,c1-10,c1+8],[690,690,360],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const wordmarkTop=interpolate(frame,[0,c1-10,c1+8],[255,255,195],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const sentences:typeof sourced.words[]=[];let current:typeof sourced.words=[];
  sourced.words.forEach(word=>{current.push(word);if(word.text.endsWith('.')){sentences.push(current);current=[];}});if(current.length)sentences.push(current);
  const caption=sentences[stage]??[];
  const shots=[{rect:[143,122,1635,836],width:970,height:496,top:650,left:55},{rect:[143,122,530,836],width:520,height:820,top:405,left:95},{rect:[1080,122,697,836],width:700,height:820,top:405,left:190},{rect:[143,122,1635,836],width:970,height:496,top:655,left:55}];
  const target=shots[stage],previous=shots[Math.max(0,stage-1)];
  const camera=presetProgress(local,0,14);
  const cameraPrev=presetProgress(local-1,0,14);
  const blend=(a:number,b:number)=>a+(b-a)*camera;
  const focus=target.rect.map((v,i)=>blend(previous.rect[i],v));
  const width=blend(previous.width,target.width),height=blend(previous.height,target.height),top=blend(previous.top,target.top),left=blend(previous.left,target.left);
  const panBlur=stage>0?Math.min(8,Math.abs(target.rect[0]-previous.rect[0])*(camera-cameraPrev)*.045):0;
  return <StudioCanvas backgroundColor="#f2f2f2" gridType="none" watermark="">
    <Audio src={staticFile(sourced.audio_master.path.replace('remotion-test-v2/public/',''))} volume={1}/>
    <div style={{position:'absolute',top:wordmarkTop,left:(1080-wordmarkWidth)/2,width:wordmarkWidth}}><PresetLayer preset="brand-pop" startFrame={0} intensity={.65}><Img src={staticFile('sourced_claude/claude-official-wordmark.svg')} style={{display:'block',width:'100%'}}/></PresetLayer></div>
    {stage===0?<PresetLayer preset="word-punch" startFrame={6} intensity={.55} style={{position:'absolute',top:465,left:80,right:80,textAlign:'center',fontFamily:INTER_FONT,fontSize:76,fontWeight:700,letterSpacing:-3}}>Code. On your desktop.</PresetLayer>:null}
    <div style={{position:'absolute',left,top,overflow:'hidden',borderRadius:20,boxShadow:'18px 28px 45px rgba(0,0,0,.20)',transform:`translateY(${stage===0?(1-enter)*35:0}px) scale(${stage===0?.97+.03*enter:1})`,transformOrigin:'center'}}>
      <DirectionalMotionBlur blurX={panBlur}><SourceCrop rect={focus as [number,number,number,number]} width={width} height={height}/></DirectionalMotionBlur>
      {stage===1?<PresetAnnotation preset="focus-brackets" startFrame={c1+14} width={width-30} height={185} color="#dba181" style={{left:15,top:165}}/>:null}
      {stage===2?<PresetAnnotation preset="focus-brackets" startFrame={c2+20} width={width-90} height={180} color="#dba181" style={{left:70,top:258}}/>:null}
    </div>
    {stage===1&&local>=10?<div style={{position:'absolute',left:680,top:680,width:270,fontSize:52,fontWeight:750,letterSpacing:-2,lineHeight:1.13}}>Your<br/>sessions.<PresetAnnotation preset="trace-arrow" startFrame={c1+10} width={190} height={80} style={{left:0,top:145}}/></div>:null}
    {stage===2?<div style={{position:'absolute',left:100,right:100,top:1260,display:'flex',justifyContent:'center',gap:24,fontSize:29,fontWeight:650,color:'#5e605b'}}>{['Preview','Code changes','Terminal'].map((label,i)=><PresetLayer preset="bullet-stagger" startFrame={c2+i*8} key={label} style={{borderBottom:'2px solid #b7684a',paddingBottom:8}}>{label}</PresetLayer>)}</div>:null}
    <KineticWordFlow words={caption.map((word,i)=>{const token=word.text.toLowerCase().replace(/[^\w]/g,'');const accent=['claude','code','desktop','sessions','preview','changes','terminal','review','one'].includes(token);return {text:word.text,startFrame:word.startFrame,size:stage===3?76:68,weight:accent?'bold' as const:'regular' as const,motionPreset:accent?'word-punch' as const:'word-lift' as const,highlightSweep:['desktop','sessions','terminal'].includes(token),underline:['preview','review'].includes(token)};})} top={stage===2?1390:1330} maxWidth={880} layout="reflow"/>
    {stage===3&&local>=13?<PresetLayer preset="word-punch" startFrame={c3+13} style={{position:'absolute',top:510,left:0,right:0,textAlign:'center',fontSize:70,fontWeight:750,letterSpacing:-3}}>One workspace.</PresetLayer>:null}
    <div style={{position:'absolute',bottom:145,left:90,right:90,textAlign:'center',fontSize:21,color:'#92938d'}}>UI: official Claude desktop demo · screenshot crops</div>
  </StudioCanvas>;
};
