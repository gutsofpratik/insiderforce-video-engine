import React from 'react';
import {AbsoluteFill,Audio,Img,Sequence,getRemotionEnvironment,staticFile} from 'remotion';
import {AdvancedShot,SourceResource} from './AdvancedMotionPresets';
import {INTER_FONT,KineticWordFlow,StudioCanvas} from './Primitives';
export type MuseTimeline={canvas:{width:number;height:number;fps:number;duration_frames:number};audio_src:string;brand_src?:string|null;beats:{id:string;from:number;to:number;preset:string;resources:SourceResource[];headline:string;anchors:number[];intensity?:number;words:{text:string;startFrame:number;endFrame:number;accent?:boolean;effect?:string}[]}[]};
export type MuseRenderProps = {timeline: MuseTimeline | null};
export const MuseMappedShort:React.FC<MuseRenderProps>=({timeline})=>{
  if (!timeline) {
    if (getRemotionEnvironment().isRendering) {
      throw new Error('A topic-specific timeline is required. Run scripts/muse_job.py with your plan, or pass its props.json to Remotion.');
    }
    return <AbsoluteFill style={{display:'grid',placeItems:'center',padding:110,fontFamily:'sans-serif',fontSize:56,textAlign:'center',backgroundColor:'#f2f2f2'}}>Load props.json from your Muse job to preview your video.</AbsoluteFill>;
  }
  return <StudioCanvas backgroundColor="#f2f2f2" gridType="none" watermark="">
  <Audio src={staticFile(timeline.audio_src)}/>
  {timeline.brand_src?<Img src={staticFile(timeline.brand_src)} style={{position:'absolute',left:345,top:210,width:390,height:100,objectFit:'contain'}}/>:null}
  {timeline.beats.map(beat=><Sequence key={beat.id} name={beat.id} from={beat.from} durationInFrames={beat.to-beat.from}>
    {beat.headline&&beat.preset!=='type-resource-lockup'?<div style={{position:'absolute',left:100,right:100,top:beat.preset==='editorial-type'?490:380,fontFamily:INTER_FONT,fontSize:78,fontWeight:800,letterSpacing:-3,lineHeight:1.03,textAlign:'center'}}>{beat.headline}</div>:null}
    {beat.preset==='editorial-type'?null:<AdvancedShot preset={beat.preset} resources={beat.resources.map(resource=>({...resource,src:staticFile(resource.src)}))} headline={beat.headline} anchors={beat.anchors} duration={beat.to-beat.from} intensity={beat.intensity??.8} style={{position:'absolute',left:60,top:beat.preset==='type-resource-lockup'?430:510}}/>}
    <KineticWordFlow words={beat.words.map(word=>({text:word.text,startFrame:word.startFrame,size:58,weight:word.accent?'bold' as const:'regular' as const,motionPreset:word.accent?'word-punch' as const:'word-lift' as const,highlightPill:word.effect==='pill',underline:word.effect==='underline'}))} top={beat.preset==='editorial-type'?860:1390} maxWidth={880} baseSize={58} layout="reserved"/>
  </Sequence>)}
</StudioCanvas>;
};
