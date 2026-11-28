import React from 'react';
import {AbsoluteFill,Audio,Freeze,Img,Sequence,getRemotionEnvironment,staticFile,useCurrentFrame,useVideoConfig} from 'remotion';
import {AdvancedShot,SourceResource} from './AdvancedMotionPresets';
import {ShotHandoff, ShotTransition} from './ShotTransitions';
import {EditorialMotion} from './EditorialMotion';
import {MonochromeField, land, maskedType, studioMono} from './MonochromeStage';
import editorialCatalog from './editorialPresets.catalog.json';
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
const EditorialHeading: React.FC<{headline: string; duration: number; overSource?: boolean}> = ({headline, duration, overSource}) => {
  const current = useCurrentFrame();
  const {fps} = useVideoConfig();
  const frame = current * 30 / fps;
  const size = overSource ? (headline.length>31 ? 72 : 93) : (headline.length>32 ? 103 : 144);
  const lines = headline.split(/\r?\n/).map(line => line.trim()).filter(Boolean);
  const [setup, payoff] = lines;
  const timing = editorialCatalog.headline;
  const staged = !overSource && lines.length === 2 && duration*30/fps >= timing.two_line_min_frames;
  const setupProgress = land(frame,timing.setup);
  const payoffProgress = land(frame,timing.payoff);
  const setupSize = Math.min(83, 1330 / Math.max(setup?.length ?? 1, 1));
  const payoffSize = Math.min(130, 1460 / Math.max(payoff?.length ?? 1, 1));
  const top = overSource ? 323 : staged ? 596 : 466;
  return <div style={{position:'absolute',left:98,right:98,top,textAlign:'center',fontFamily:INTER_FONT,
    color:studioMono.ink,fontSize:size,fontWeight:830,letterSpacing:-size*.053,lineHeight:.98,textWrap:'balance'}}>
    {staged ? <>
      <div style={{marginBottom:14}}>
        <span style={{display:'inline-block',fontSize:setupSize,letterSpacing:-setupSize*.048,opacity:Math.min(setupProgress*2.45,1),
          clipPath:`inset(-4px ${(1-setupProgress)*58}% -4px 0)`,
          transform:`translateX(${-82*(1-setupProgress)}px)`}}>{setup}</span>
      </div>
      <div style={{fontSize:payoffSize,letterSpacing:-payoffSize*.056,opacity:Math.min(payoffProgress*1.85,1),
        transform:`translateY(${(1-payoffProgress)*29}px) scale(${.91+payoffProgress*.09})`}}>{payoff}</div>
    </> : <div style={maskedType(land(frame,timing.single),overSource ? 32 : 68)}>{headline}</div>}
  </div>;
};
const BeatVisual: React.FC<{beat: MuseBeat}> = ({beat}) => {
  const embeddedHeadline = ['type-resource-lockup','impact-poster','shared-stage-dock'].includes(beat.preset);
  return <>
    <MonochromeField/>
    {beat.graphic_items ? <EditorialMotion preset={beat.preset} headline={beat.headline} items={beat.graphic_items}/> : <>
      {beat.headline && !embeddedHeadline && <EditorialHeading headline={beat.headline} duration={beat.to-beat.from} overSource={beat.preset!=='editorial-type'}/>}
      {beat.preset!=='editorial-type' && <AdvancedShot preset={beat.preset} resources={beat.resources.map(resource=>({...resource,src:staticFile(resource.src)}))}
        headline={embeddedHeadline ? beat.headline : undefined} anchors={beat.anchors} duration={beat.to-beat.from}
        intensity={beat.intensity??.8} accent={studioMono.ink} style={{position:'absolute',left:60,top:beat.preset==='type-resource-lockup'?430:527}}/>}
    </>}
  </>;
};

export const MuseMappedShort:React.FC<MuseRenderProps>=({timeline})=>{
  if (!timeline) {
    if (getRemotionEnvironment().isRendering) {
      throw new Error('A topic-specific timeline is required. Run scripts/muse_job.py with your plan, or pass its props.json to Remotion.');
    }
    return <AbsoluteFill style={{display:'grid',placeItems:'center',padding:110,fontFamily:'sans-serif',fontSize:56,textAlign:'center',backgroundColor:'#f2f2f2'}}>Load props.json from your Muse job to preview your video.</AbsoluteFill>;
  }
  return <StudioCanvas backgroundColor={studioMono.paper} gridType="none" watermark="">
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
