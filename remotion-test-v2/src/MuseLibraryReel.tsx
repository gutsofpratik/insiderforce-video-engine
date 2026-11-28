import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {z} from 'zod';
import {INTER_FONT} from './Primitives';
import {MonochromeField, studioMono} from './MonochromeStage';
import {EditorialMotion} from './EditorialMotion';
import {ShotHandoff, transitionPresets} from './ShotTransitions';
import editorial from './editorialPresets.catalog.json';
import sounds from '../public/studio-sfx/sound-library.json';

const RAPID_DEMO_FRAMES = 43;
const EDITORIAL_DEMO_FRAMES = 64;
const examples = transitionPresets.filter((_, index) => index%8 === (Math.floor(index/8) + 1)%8);
export const LIBRARY_REEL_FRAMES = examples.length * RAPID_DEMO_FRAMES + editorial.presets.length * EDITORIAL_DEMO_FRAMES;
const soundById = new Map(sounds.assets.map(sound => [sound.id, sound]));
const label: React.CSSProperties = {
  position: 'absolute', top: 1592, left: 175, right: 175, textAlign: 'center', padding: '13px 20px',
  justifySelf: 'center', borderRadius: 5, background: '#121212', color: '#fff',
  fontSize: 30, fontWeight: 630, letterSpacing: -.45,
};
const labels = [
  {title: 'Agent Skills', detail: 'Read the source', layout: 'whole'},
  {title: 'One useful detail', detail: 'Get close enough to read it', layout: 'crop'},
  {title: 'Give the idea space.', detail: 'Hold the useful point', layout: 'type'},
  {title: 'Find the context', detail: 'Show where it lives', layout: 'wide'},
];
const screen = staticFile('skills_v4/web/agentskills_home.png');

const Panel: React.FC<{index: number}> = ({index}) => {
  const shot = labels[index % labels.length];
  const close = shot.layout === 'crop';
  const type = shot.layout === 'type';
  return <AbsoluteFill style={{color: studioMono.ink}}>
    <MonochromeField/>
    {close && <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, #303030, #0b0b0b 72%)'}}/>}
    <div style={{position: 'absolute', top: type ? 625 : 316, left: 102, right: 102,
      textAlign: 'center', color: close ? '#fff' : studioMono.ink}}>
      <div style={{fontSize: type ? 161 : 109, letterSpacing: type ? -9 : -6, lineHeight: .94, fontWeight: 835,
        textWrap: 'balance'}}>{shot.title}</div>
      {type && <div style={{width: 125, height: 4, background: studioMono.ink, margin: '45px auto 0'}}/>}
    </div>
    {!type && <div style={{position: 'absolute', left: close ? 120 : 88, right: close ? 120 : 88,
      top: close ? 673 : 562, height: close ? 416 : 553, overflow: 'hidden',
      borderRadius: close ? 10 : 19, background: '#0e0e0e',
      transform: shot.layout === 'wide' ? 'perspective(1720px) rotateX(8deg) rotateY(-12deg) scale(.92)' : undefined,
      boxShadow: close ? '0 33px 74px -24px #000c, 0 0 0 1px #fff4' : '0 57px 96px -33px #0007, 0 8px 20px #0005'}}>
      <Img src={screen} style={close ? {position: 'absolute',width: 1470, left: -419, top: -193}
        : {position: 'absolute',width: '114.3%',left: '-7%',top: '-7%'}}/>
    </div>}
    <div style={{position: 'absolute', left: 90, right: 90, top: type ? 1140 : 1208, textAlign: 'center',
      fontSize: 47, fontWeight: 570, letterSpacing: -1.8, color: close ? '#d2d2d2' : studioMono.secondary}}>{shot.detail}</div>
  </AbsoluteFill>;
};

const Cue: React.FC<{id: string; at: number; gain: number}> = ({id, at, gain}) => {
  const sound = soundById.get(id);
  if (!sound) throw new Error('Unknown studio sound ' + id);
  const offset = Math.round(sound.sync_anchor_ms * .03);
  return <Sequence from={Math.max(0, at - offset)} layout="none">
    <Audio src={staticFile('studio-sfx/' + sound.file)} trimBefore={Math.max(0, offset-at)} volume={gain}/>
  </Sequence>;
};
const forFamily = (family: string, index: number) => {
  const assets = sounds.assets.filter(asset => asset.family === family);
  return assets[index%assets.length].id;
};
const HandoffDemo: React.FC<{id: string; index?: number}> = ({id, index = 0}) => {
  const preset = transitionPresets.find(entry => entry.id === id);
  const frame = useCurrentFrame();
  if (!preset) throw new Error('Unknown transition ' + id);
  const start = 9;
  return <AbsoluteFill style={{fontFamily: INTER_FONT, background: studioMono.paper}}>
    {frame < start ? <Panel index={index}/> : <Sequence from={start}>
      <ShotHandoff transition={{id, frames: preset.frames}}
        outgoing={<Panel index={index}/>} incoming={<Panel index={index+1}/>}/>
    </Sequence>}
    <Cue id={preset.soundId} at={start+Math.round((preset.frames-1)*preset.cue)} gain={preset.gain*1.55}/>
    <div style={label}>{preset.style.replace(/-/g, ' ')} <span style={{opacity: .66}}>· {preset.direction.id}</span></div>
  </AbsoluteFill>;
};
const [firstTransition, ...otherTransitions] = transitionPresets.map(preset => preset.id);
export const transitionAuditionSchema = z.object({transitionId: z.enum([firstTransition, ...otherTransitions])});
export const TransitionAudition: React.FC<z.infer<typeof transitionAuditionSchema>> = ({transitionId}) => <HandoffDemo id={transitionId}/>;

const graphicDemos = [
  {headline: 'Build the prompt', items: ['Context', 'Constraints', 'Examples', 'Format']},
  {headline: 'Make it specific', items: ['Make it cleaner', 'Remove repeated claims']},
  {headline: 'Review the draft', items: ['Read for meaning', 'Verify the sources', 'Check the handoff']},
  {headline: 'Choose a method', items: ['One detailed example', 'Three short examples']},
  {headline: 'Before you ship', items: ['Sources attached', 'Names verified', 'Claims reviewed']},
  {headline: 'Structure the input', items: ['Interview notes', 'Tagged answers']},
  {headline: 'Build a workflow', items: ['Summarize', 'Compare', 'Verify', 'Publish']},
  {headline: 'Define the term', items: ['Context window', 'What the model can see']},
  {headline: 'Choose the next step', items: ['Sources included?', 'Review the claims', 'Ask for the source']},
  {headline: 'Map the pieces', items: ['Editor handoff', 'Draft', 'References']},
  {headline: 'Set one clear rule', items: ['Name the evidence', 'Use a source the reader can open']},
  {headline: 'Weigh the tradeoff', items: ['More detail', 'Faster review']},
];

export const MuseLibraryReel: React.FC = () => <>
  {examples.map((preset, index) =>
    <Sequence key={preset.id} from={index*RAPID_DEMO_FRAMES} durationInFrames={RAPID_DEMO_FRAMES}>
      <HandoffDemo id={preset.id} index={index}/>
    </Sequence>,
  )}
  {editorial.presets.map((preset, index) => {
    const demo = graphicDemos[index];
    return <Sequence key={preset.id} from={examples.length*RAPID_DEMO_FRAMES+index*EDITORIAL_DEMO_FRAMES} durationInFrames={EDITORIAL_DEMO_FRAMES}>
      <AbsoluteFill style={{fontFamily: INTER_FONT, background: studioMono.paper}}>
        <MonochromeField/>
        <EditorialMotion preset={preset.id} {...demo}/>
        <Cue id={forFamily(preset.entrance_sound, index)} at={editorial.first_item_frame+1} gain={.39}/>
        <Cue id={forFamily(preset.finish_sound, index)} at={editorial.first_item_frame+1+(demo.items.length-1)*editorial.item_step_frames} gain={.36}/>
        <div style={label}>{preset.id.replace(/-/g, ' ')}</div>
      </AbsoluteFill>
    </Sequence>;
  })}
</>;

export const soundAuditionFrames = (soundId: string) =>
  36 + Math.ceil((soundById.get(soundId)?.duration_ms ?? 0) * .03);
const [firstSound, ...otherSounds] = sounds.assets.map(asset => asset.id);
export const soundAuditionSchema = z.object({soundId: z.enum([firstSound, ...otherSounds])});
export const StudioSoundAudition: React.FC<z.infer<typeof soundAuditionSchema>> = ({soundId}) => {
  const sound = soundById.get(soundId);
  const frame = useCurrentFrame();
  if (!sound) throw new Error('Unknown studio sound ' + soundId);
  const at = 12 + Math.round(sound.sync_anchor_ms * .03);
  return <AbsoluteFill style={{fontFamily: INTER_FONT, background: '#181818', color: '#f3f3f3', justifyContent: 'center', padding: 95}}>
    <Cue id={soundId} at={at} gain={.9}/>
    <div style={{fontSize: 33, textTransform: 'uppercase', letterSpacing: 3, color: '#d0d0d0'}}>{sound.family}</div>
    <div style={{fontSize: 76, fontWeight: 800, margin: '22px 0'}}>{soundId.replace(/-/g, ' ')}</div>
    <div style={{fontSize: 45, lineHeight: 1.16, marginBottom: 54}}>{sound.description}</div>
    <div style={{height: 13, width: frame >= at ? '100%' : '32%', background: frame >= at ? '#fff' : '#898989'}}/>
    <div style={{fontSize: 33, marginTop: 35}}>Sync marker {sound.sync_anchor_ms.toFixed(0)} ms into the WAV</div>
  </AbsoluteFill>;
};
