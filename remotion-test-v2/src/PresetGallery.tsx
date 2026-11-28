import React from 'react';
import {Img,Sequence,staticFile,useCurrentFrame} from 'remotion';
import {INTER_FONT,KineticWordFlow,StudioCanvas} from './Primitives';
import {PRESET_CATALOG,PresetAnnotation,PresetCounter,PresetCursor,PresetHandoff,PresetLayer,PresetReplace,PresetStack} from './MotionPresets';

export const PRESET_GALLERY_SLOT=42;
export const PRESET_GALLERY_DURATION=PRESET_CATALOG.presets.length*PRESET_GALLERY_SLOT;
const image=(name='desktop-interface.png')=><Img src={staticFile(`sourced_claude/${name}`)} style={{display:'block',width:'100%',height:'100%',objectFit:'cover',borderRadius:18}}/>;
const Caption:React.FC<{children:React.ReactNode}>=({children})=><div style={{position:'absolute',left:110,right:110,top:1450,textAlign:'center',fontSize:39,lineHeight:1.2,color:'#62655e'}}>{children}</div>;
const GalleryShot:React.FC<{index:number}>=({index})=>{
  const def=PRESET_CATALOG.presets[index];const frame=useCurrentFrame();let visual:React.ReactNode;
  const base=<div style={{position:'absolute',left:110,top:500,width:860,height:580,overflow:'hidden',borderRadius:18,boxShadow:'12px 20px 35px #0002'}}>{image()}</div>;
  if(def.id==='brand-pop')visual=<PresetLayer preset="brand-pop" startFrame={4} style={{position:'absolute',left:200,top:700,width:680}}><Img src={staticFile('sourced_claude/claude-official-wordmark.svg')} style={{width:'100%'}}/></PresetLayer>;
  else if(def.kind==='entry')visual=<PresetLayer preset={def.id} startFrame={4} style={{position:'absolute',left:110,top:500,width:860,height:580,overflow:'hidden',borderRadius:18,boxShadow:'12px 20px 35px #0002'}}>{image()}</PresetLayer>;
  else if(def.kind==='type')visual=<>{base}<KineticWordFlow words={['Real','assets.','Custom','motion.'].map((text,i)=>({text,startFrame:3+i*6,size:92,weight:i%2?'bold' as const:'regular' as const,motionPreset:def.id==='word-punch'?'word-punch' as const:'word-lift' as const}))} top={1150}/></>;
  else if(def.kind==='overlay')visual=<>{base}{def.id==='pill-sweep'||def.id==='underline-draw'?<KineticWordFlow words={[{text:'Focus here.',startFrame:5,size:105,weight:'bold',highlightSweep:def.id==='pill-sweep',underline:def.id==='underline-draw'}]} top={1160}/>:<PresetAnnotation preset={def.id as 'focus-brackets'|'marker-circle'|'trace-arrow'|'connector-flow'} startFrame={5} width={def.id==='focus-brackets'?430:330} height={def.id==='focus-brackets'?210:180} style={{left:550,top:730}}/>}</>;
  else if(def.id==='hero-handoff')visual=<PresetHandoff from={{x:80,y:500,width:920,height:600}} to={{x:240,y:540,width:600,height:430}} startFrame={4}>{image()}</PresetHandoff>;
  else if(def.kind==='transition')visual=<div style={{position:'absolute',left:110,top:500,width:860,height:580,borderRadius:18,overflow:'hidden'}}><PresetReplace mode={def.id as 'lens-replace'|'whip-replace'} at={9} before={image()} after={image('desktop-preview.png')}/></div>;
  else if(def.id==='stack-fan')visual=<div style={{position:'absolute',left:260,top:600}}><PresetStack items={['desktop-interface.png','desktop-preview.png','desktop-terminal.png'].map(name=>image(name))} startFrame={3} width={560} height={430}/></div>;
  else if(def.id==='cursor-press')visual=<>{base}<PresetCursor x={700} y={760} clickFrame={16}/></>;
  else visual=<>{base}<div style={{position:'absolute',left:0,right:0,top:1110,textAlign:'center',fontSize:115,fontWeight:800}}><PresetCounter value={PRESET_CATALOG.presets.length} startFrame={4}/></div></>;
  return <><div style={{position:'absolute',left:90,right:90,top:190,fontSize:26,letterSpacing:4,color:'#92958c'}}>REUSABLE MOTION / {String(index+1).padStart(2,'0')}</div><div style={{position:'absolute',left:90,right:90,top:275,fontSize:76,fontWeight:800,letterSpacing:-3}}>{def.id.replaceAll('-',' ')}</div>{visual}<Caption>{def.id==='counter-roll'?'Actual preset count in this project.':def.id==='cursor-press'?'Pointer annotation over a real screenshot.':def.kind==='type'?'Word timing and sound share the same event.':'Real Claude resources. Reusable authored motion.'}</Caption><div style={{position:'absolute',bottom:155,left:90,right:90,fontSize:22,color:'#999c92'}}>Sound family: {def.sound_family} · {frame<4?'ready':'preview'}</div></>;
};
export const PresetGallery:React.FC=()=><StudioCanvas backgroundColor="#f2f2f2" gridType="none" watermark="">{PRESET_CATALOG.presets.map((def,index)=><Sequence key={def.id} from={index*PRESET_GALLERY_SLOT} durationInFrames={PRESET_GALLERY_SLOT} name={def.id}><GalleryShot index={index}/></Sequence>)}</StudioCanvas>;
