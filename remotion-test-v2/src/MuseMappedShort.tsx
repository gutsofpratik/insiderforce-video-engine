import React from 'react';
import {AbsoluteFill,Audio,Freeze,Img,Sequence,getRemotionEnvironment,staticFile,useCurrentFrame} from 'remotion';
import {AdvancedShot,SourceResource} from './AdvancedMotionPresets';
import {ease} from './AdvancedMotionMath';
import {ShotHandoff, ShotTransition} from './ShotTransitions';
import {EditorialMotion} from './EditorialMotion';
import {INTER_FONT,KineticWordFlow,StudioCanvas} from './Primitives';
type MuseBeat = {
  id: string;
  from: number;
  to: number;
  preset: string;
  resources: SourceResource[];
  headline: string;
  anchors: number[];
  intensity?: number;
  transition?: ShotTransition;
  graphic_items?: string[];
  words: {text: string; startFrame: number; endFrame: number; accent?: boolean; effect?: string}[];
};
export type MuseTimeline={canvas:{width:number;height:number;fps:number;duration_frames:number};audio_src:string;brand_src?:string|null;beats:MuseBeat[]};
export type MuseRenderProps = {timeline: MuseTimeline | null};
const EditorialHeading: React.FC<{headline: string}> = ({headline}) => {
  const frame = useCurrentFrame();
  const reveal = ease(frame,0,10);
  const draw = ease(frame,4,16);
  return <div style={{position:'absolute',left:110,right:110,top:475,textAlign:'center',fontFamily:INTER_FONT}}>
    <div style={{fontSize:94,fontWeight:800,letterSpacing:-4,lineHeight:1.02,opacity:reveal,
      clipPath:`inset(0 0 ${(1-reveal)*100}% 0)`,transform:`translateY(${(1-reveal)*44}px)`}}>{headline}</div>
    <div style={{height:5,width:130,margin:'32px auto 0',background:'#b7684a',borderRadius:4,transform:`scaleX(${draw})`}}/>
  </div>;
};
const BeatVisual: React.FC<{beat: MuseBeat}> = ({beat}) => beat.graphic_items ?
  <EditorialMotion preset={beat.preset} headline={beat.headline} items={beat.graphic_items}/> : <>
  {beat.headline && beat.preset==='editorial-type' && <EditorialHeading headline={beat.headline}/>}
  {beat.headline&&!['type-resource-lockup','impact-poster','editorial-type'].includes(beat.preset)?<div style={{position:'absolute',left:100,right:100,top:380,fontFamily:INTER_FONT,fontSize:78,fontWeight:800,letterSpacing:-3,lineHeight:1.03,textAlign:'center'}}>{beat.headline}</div>:null}
  {beat.preset==='editorial-type'?null:<AdvancedShot preset={beat.preset} resources={beat.resources.map(resource=>({...resource,src:staticFile(resource.src)}))} headline={beat.headline} anchors={beat.anchors} duration={beat.to-beat.from} intensity={beat.intensity??.8} style={{position:'absolute',left:60,top:beat.preset==='type-resource-lockup'?430:510}}/>}
</>;

export const MuseMappedShort:React.FC<MuseRenderProps>=({timeline})=>{
  if (!timeline) {
    if (getRemotionEnvironment().isRendering) {
      throw new Error('A topic-specific timeline is required. Run scripts/muse_job.py with your plan, or pass its props.json to Remotion.');
    }
    return <AbsoluteFill style={{display:'grid',placeItems:'center',padding:110,fontFamily:'sans-serif',fontSize:56,textAlign:'center',backgroundColor:'#f2f2f2'}}>Load props.json from your Muse job to preview your video.</AbsoluteFill>;
  }
  return <StudioCanvas backgroundColor="#f2f2f2" gridType="none" watermark="">
  <Audio src={staticFile(timeline.audio_src)}/>
  {timeline.beats.map((beat,index)=>{
    const previous = timeline.beats[index-1];
    return <Sequence key={beat.id} name={beat.id} from={beat.from} durationInFrames={beat.to-beat.from}>
    {beat.transition && previous ?
      <ShotHandoff transition={beat.transition} incoming={<BeatVisual beat={beat}/>}
        outgoing={<Freeze frame={previous.to-previous.from-1}><BeatVisual beat={previous}/></Freeze>}/>
      : <BeatVisual beat={beat}/>}
    <KineticWordFlow words={beat.words.map(word=>({text:word.text,startFrame:word.startFrame,size:beat.preset==='editorial-type'?72:58,weight:word.accent?'bold' as const:'regular' as const,motionPreset:word.accent?'word-punch' as const:'word-lift' as const,highlightPill:word.effect==='pill',underline:word.effect==='underline'}))} top={beat.preset==='editorial-type'?(beat.headline?860:710):1390} maxWidth={880} baseSize={58} layout="reserved"/>
    </Sequence>;
  })}
  {timeline.brand_src?<Img src={staticFile(timeline.brand_src)} style={{position:'absolute',left:345,top:210,width:390,height:100,objectFit:'contain'}}/>:null}
</StudioCanvas>;
};
