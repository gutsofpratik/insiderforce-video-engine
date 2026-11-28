import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {HeroStatement, SharedObject, DeviceFrame, ComparisonReveal, FocusMedia} from './MotionToolkit';
import {INTER_FONT, INTER_ITALIC_FONT, KineticWordFlow, StudioCanvas} from './Primitives';
import listicle from './production/listicle.json';
import comparison from './production/comparison.json';
import workflow from './production/workflow.json';

type TimedWord = {text:string;startFrame:number;endFrame:number};
type Beat = {id:string;from:number;to:number;view:string;words:TimedWord[]};
export const PROOF_FIRST_EPISODES = {listicle,comparison,workflow};
export type ProofFirstFormat = keyof typeof PROOF_FIRST_EPISODES;

/** Original animated result: a real rendered asset, not footage of a commercial motion pack. */
const MotionArtwork: React.FC<{variant?:number;width?:number;height?:number}> = ({variant=0,width=300,height=380}) => {
  const frame=useCurrentFrame();const t=frame/30;
  const colors=[['#191329','#bda3ff','#f6edcf'],['#cbd7c5','#244939','#e3a67d'],['#f16a49','#192929','#ffedba'],['#151819','#e9ff6d','#f8f6ed'],['#e3e8f2','#3556dd','#fb674d'],['#ded7c9','#2d302c','#ee845b']][variant%6];
  const cx=150+Math.cos(t*.9+variant)*32,cy=190+Math.sin(t*.9+variant)*52;
  return <svg width={width} height={height} viewBox="0 0 300 380" style={{display:'block',borderRadius:20}}>
    <rect width="300" height="380" fill={colors[0]}/>
    {variant%6===0?<>{Array.from({length:7},(_,i)=><ellipse key={i} cx={cx} cy={cy} rx={42+i*17} ry={42+i*17} stroke={colors[1]} strokeWidth={i===3?18:2} fill="none" opacity={.24+i*.09}/>)}<circle cx={150+Math.cos(t*1.7)*89} cy={190+Math.sin(t*1.7)*89} r="26" fill={colors[2]}/></>:null}
    {variant%6===1?<g fill={colors[1]} fontFamily={INTER_FONT} fontWeight="800" letterSpacing="-4"><text x="24" y={150+Math.sin(t)*8} fontSize="71">Less.</text><text x="24" y="220" fontSize="65" opacity={.45+.55*Math.sin(t*.8)**2}>But</text><text x="24" y={290-Math.sin(t)*8} fontSize="71">better.</text></g>:null}
    {variant%6===2?<><path d="M25 250 L85 115 L118 220 L195 100 L165 260 L265 135" fill="none" stroke={colors[2]} strokeWidth="9" strokeLinecap="round" strokeLinejoin="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1-(Math.sin(t*.9)+1)/2}/><circle cx={150+Math.sin(t)*95} cy={185+Math.cos(t*1.4)*55} r="7" fill={colors[1]}/><path d="M240 240V280M220 260H260" stroke={colors[1]} strokeWidth="4" transform={`rotate(${frame*1.1} 240 260)`}/></>:null}
    {variant%6===3?<><g fill="none" stroke={colors[1]} strokeWidth="2"><path d="M150 190V100H55M150 190V100H245M150 190V270H55M150 190V270H245"/></g>{[[55,100],[245,100],[150,190],[55,270],[245,270]].map(([x,y],i)=><circle key={i} cx={x} cy={y} r={i===2?34:20} fill={i===2?colors[1]:colors[2]} opacity={.4+.6*((Math.sin(t*2-i)+1)/2)}/>)}</>:null}
    {variant%6===4?<><text x="28" y="150" fill={colors[1]} fontFamily={INTER_FONT} fontSize="79" fontWeight="800">{String(Math.round(27-19*(Math.sin(t*.7)+1)/2)).padStart(2,'0')}</text>{[0,1,2,3].map(i=><rect key={i} x="28" y={180+i*30} width={65+(Math.sin(t+i)+1)*75} height="14" rx="7" fill={i%2?colors[2]:colors[1]}/>)}<text x="28" y="120" fill={colors[1]} fontSize="12" fontFamily={INTER_FONT}>ILLUSTRATIVE COUNTER</text></>:null}
    {variant%6===5?<>{[0,1,2].map(i=><g key={i} transform={`translate(${20+i*55} ${100+i*22+Math.sin(t+i)*18}) rotate(${-12+i*12} 60 80)`}><rect width="135" height="175" rx="14" fill={i===1?colors[1]:i===2?colors[2]:'#f8f6ee'}/><circle cx="67" cy="73" r="30" fill={i===1?colors[2]:colors[1]}/><rect x="20" y="129" width="90" height="5" fill={i===1?'#f8f6ee':colors[1]}/></g>)}</>:null}
    <text x="24" y="45" fill={colors[2]} fontFamily={INTER_FONT} fontSize="16" letterSpacing="3">FORM / {String(variant+1).padStart(2,'0')}</text>
    <text x="24" y="350" fill={variant%6===1||variant%6===4||variant%6===5?colors[1]:colors[2]} fontFamily={INTER_FONT} fontSize="26" fontWeight="700">{['Move with intent.','Give ideas space.','Make it visible.'][variant%3]}</text>
  </svg>;
};

const Label: React.FC<{children:React.ReactNode;top?:number}> = ({children,top=220}) => <div style={{position:'absolute',top,left:90,right:90,fontSize:24,fontWeight:600,letterSpacing:4,color:'#77776f',textAlign:'center',textTransform:'uppercase'}}>{children}</div>;

const Captions:React.FC<{words:TimedWord[];top?:number}> = ({words,top=1250}) => {
  const frame=useCurrentFrame();
  // Narration is segmented into short editorial phrases; future paragraphs do not reserve space.
  const chunks:TimedWord[][]=[];let current:TimedWord[]=[];
  for(const word of words){current.push(word);if(current.length>=9||/[.!?]$/.test(word.text)){chunks.push(current);current=[];}}
  if(current.length)chunks.push(current);
  const active=chunks.find((chunk,i)=>frame>=Math.max(0,chunk[0].startFrame-2)&&(i===chunks.length-1||frame<chunks[i+1][0].startFrame-2));
  if(!active)return null;
  return <KineticWordFlow top={top} baseSize={64} maxWidth={880} layout="reflow" verticalAnchor="top" words={active.map((word,i)=>({text:word.text,startFrame:word.startFrame,weight:i===0?'bold' as const:'regular' as const,size:64}))}/>;
};

const Showcase:React.FC = ()=>{
  const frame=useCurrentFrame();
  return <>
    <HeroStatement top={160} lines={[{text:'Make the result',size:86},{text:'worth watching.',size:104}]}/>
    <div style={{position:'absolute',left:108,top:475,display:'grid',gridTemplateColumns:'repeat(3, 272px)',gap:24}}>
      {Array.from({length:6},(_,i)=><div key={i} style={{boxShadow:'10px 18px 28px #0002',borderRadius:20,transform:`translateY(${Math.max(0,1-(frame+4-i*2)/12)*50}px)`}}><MotionArtwork variant={i} width={272} height={345}/></div>)}
    </div>
  </>;
};

const Result:React.FC = ()=> <>
  <Label>01 / show the outcome</Label>
  <HeroStatement top={320} lines={[{text:'Result first.',size:142}]}/>
  <SharedObject width={540} height={684} poses={[{frame:0,x:270,y:580,scale:.88},{frame:18,x:270,y:540,scale:1},{frame:180,x:270,y:540,scale:1.04}]}><MotionArtwork width={540} height={684} variant={2}/></SharedObject>
</>;

const TypeCard:React.FC<{clear?:boolean}> = ({clear=false})=><div style={{width:880,height:650,background:clear?'#e9eddf':'#e4e3de',padding:'95px 70px',display:'flex',flexDirection:'column',justifyContent:'center',fontFamily:INTER_FONT}}>
  <div style={{fontSize:clear?28:39,color:'#62665c',marginBottom:24}}>A clear visual hierarchy</div>
  <div style={{fontSize:clear?128:39,lineHeight:clear?.97:1.5,fontWeight:clear?800:400,letterSpacing:clear?-7:-1}}>Make the<br/>idea clear.</div>
  <div style={{fontSize:clear?35:39,color:'#62665c',marginTop:28,lineHeight:1.3}}>Give supporting details<br/>a supporting role.</div>
</div>;

const Comparison:React.FC = ()=> <>
  <Label>02 / same words, different hierarchy</Label>
  <HeroStatement top={345} lines={[{text:'What leads',size:118},{text:'your eye?',size:146}]}/>
  <div style={{position:'absolute',left:100,top:670,boxShadow:'12px 20px 38px #0002'}}><ComparisonReveal width={880} height={650} before={<TypeCard/>} after={<TypeCard clear/>} revealStart={28} revealDuration={24} beforeLabel="Uniform" afterLabel="Deliberate"/></div>
  </>;

const Continuity:React.FC = ()=>{
  const frame=useCurrentFrame();
  return <>
    <HeroStatement top={220} lines={[{text:'Keep the result.',size:116},{text:'Change its role.',size:112}]}/>
    <div style={{position:'absolute',left:350,top:600,opacity:interpolate(frame,[34,50],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})}}><DeviceFrame width={380} height={700}><div style={{height:'100%',background:'#f8f5ed'}}/></DeviceFrame></div>
    <SharedObject width={400} height={507} poses={[{frame:0,x:340,y:590,scale:1.25},{frame:28,x:340,y:590,scale:1.25},{frame:52,x:340,y:660,scale:.86},{frame:155,x:340,y:660,scale:.86}]}><MotionArtwork width={400} height={507} variant={2}/></SharedObject>
  </>;
};

const Contact:React.FC = ()=>{
  const frame=useCurrentFrame();const settle=48;
  const y=interpolate(frame,[0,settle-5,settle,settle+5,settle+12],[650,740,800,782,800],{extrapolateRight:'clamp'});
  return <><HeroStatement top={250} lines={[{text:'Sound follows',size:118},{text:'the action.',size:150}]}/>
    <div style={{position:'absolute',left:150,right:150,top:1080,height:3,background:'#b5b8aa'}}/>
    <div style={{position:'absolute',left:390,top:y,width:300,height:280,background:'#d97757',borderRadius:44,boxShadow:'16px 24px 35px #0002',display:'flex',alignItems:'center',justifyContent:'center',fontSize:94,fontWeight:800,color:'#fff'}}>01</div>
  </>;
};

const Resolve:React.FC = ()=> {const frame=useCurrentFrame();return <>
  <Label>one idea at a time</Label>
  {frame<125?<HeroStatement top={490} lines={[{text:'A clear promise.',size:118,startFrame:0},{text:'Visible evidence.',size:112,startFrame:10},{text:'A useful result.',size:118,startFrame:20}]}/>:<HeroStatement top={490} lines={[{text:'Build around',size:132,startFrame:125},{text:'the evidence.',size:140,startFrame:132}]}/>}
  <div style={{position:'absolute',top:1065,left:180,right:180,fontFamily:INTER_ITALIC_FONT,fontSize:46,lineHeight:1.2,textAlign:'center',color:'#6b6e64'}}>Build the explanation<br/>around what viewers can see.</div>
</>;};

const LiveProof:React.FC<{view:string}> = ({view})=> {const frame=useCurrentFrame();const action=view==='live-action';return <>
  <Label>actual browser interaction / local fixture</Label>
  <HeroStatement top={320} lines={[{text:view==='live-action'?'Action → result.':view==='live-before'?'Before the change.':'The visible result.',size:104}]}/>
  <div style={{position:'absolute',left:65,top:630,width:950,borderRadius:22,overflow:'hidden',border:'8px solid white',boxShadow:'14px 24px 40px #0002'}}>
    <FocusMedia src={staticFile(action?'production/workflow/layout-interaction.mp4':`production/workflow/${view==='live-before'?'before':'after'}.png`)} kind={action?'video':'image'} width={934} height={680} fromFocus={{x:.5,y:.5,scale:1}} focus={{x:.5,y:.72,scale:action?1.65:1}} focusFrames={[95,125]}/>
  </div>
  {action&&frame>55?<div style={{position:'absolute',top:1170,left:100,right:100,display:'flex',alignItems:'center',justifyContent:'center',gap:28,padding:22,borderRadius:18,background:'#fff',boxShadow:'8px 15px 28px #0002'}}><span style={{fontSize:76,fontWeight:800,color:'#276047'}}>1.6× → 3.5×</span><span style={{fontSize:25,color:'#5c6258',maxWidth:240}}>Measured headline<br/>to body size ratio</span></div>:null}
</>;};

const DirectedBeat:React.FC<{beat:Beat}> = ({beat})=> <AbsoluteFill>
  {beat.view==='showcase'?<Showcase/>:beat.view==='result'?<Result/>:beat.view==='comparison'?<Comparison/>:beat.view==='type'?<><Label>let typography carry the idea</Label><HeroStatement top={480} lines={[{text:'Make the',size:150},{text:'idea clear.',size:184}]}/></>:beat.view==='continuity'?<Continuity/>:beat.view==='contact'?<Contact/>:beat.view.startsWith('live-')?<LiveProof view={beat.view}/>:<Resolve/>}
  <Captions words={beat.words} top={beat.view==='comparison'?1380:beat.view==='continuity'?1420:beat.view.startsWith('live-')?1390:beat.view==='showcase'?1310:1290}/>
</AbsoluteFill>;

/** One manifest binds narration, actual word boundaries, evidence and shot ranges. */
export const ProofFirstShort:React.FC<{format:ProofFirstFormat}> = ({format})=>{
  const manifest=PROOF_FIRST_EPISODES[format];
  const {durationInFrames}=useVideoConfig();
  return <StudioCanvas backgroundColor="#f3f2ed" gridType="none" watermark="">
    <Audio src={staticFile(manifest.audio_master.path.replace('remotion-test-v2/public/',''))} volume={1}/>
    {(manifest.beats as Beat[]).map(beat=><Sequence key={beat.id} from={beat.from} durationInFrames={beat.to-beat.from} name={beat.id}><DirectedBeat beat={beat}/></Sequence>)}
    <div style={{position:'absolute',bottom:100,left:0,right:0,textAlign:'center',fontSize:21,letterSpacing:2,color:'#aaa99e'}}>ORIGINAL PRODUCTION STUDY · {format.toUpperCase()}</div>
    <div style={{position:'absolute',bottom:0,left:0,height:3,width:1080,background:'#d9dbcf'}}><Progress duration={durationInFrames}/></div>
  </StudioCanvas>;
};
const Progress:React.FC<{duration:number}>=({duration})=>{const frame=useCurrentFrame();return <div style={{height:3,width:`${frame/duration*100}%`,background:'#d97757'}}/>;};
