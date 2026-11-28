import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {z} from 'zod';
import {EditorialMotion} from './EditorialMotion';
import {ShotHandoff, transitionPresets} from './ShotTransitions';
import editorial from './editorialPresets.catalog.json';
import sounds from '../public/studio-sfx/sound-library.json';

const RAPID_DEMO_FRAMES = 43;
const EDITORIAL_DEMO_FRAMES = 64;
const examples = transitionPresets.filter((_, index) => index%8 === (Math.floor(index/8) + 1)%8);
export const LIBRARY_REEL_FRAMES = examples.length * RAPID_DEMO_FRAMES + editorial.presets.length * EDITORIAL_DEMO_FRAMES;
const soundById = new Map(sounds.assets.map(sound => [sound.id, sound]));
const fontFamily = 'Arial, sans-serif';
const label: React.CSSProperties = {
  position: 'absolute', top: 1589, left: 76, right: 76, textAlign: 'center',
  fontSize: 42, fontWeight: 700, letterSpacing: -.7, color: '#f6f2e9',
};
const treatments = [
  {background: '#27534b', accent: '#eaf0de', figure: '#b1c7ac'},
  {background: '#252d41', accent: '#f8d4a7', figure: '#80a1bb'},
  {background: '#8d5141', accent: '#f1e5ca', figure: '#e5aa80'},
  {background: '#3e3657', accent: '#f3dbd3', figure: '#b9aad2'},
];

const Panel: React.FC<{index: number}> = ({index}) => {
  const c = treatments[index%treatments.length];
  return <AbsoluteFill style={{background: c.background, color: c.accent, justifyContent: 'center', alignItems: 'center'}}>
    <svg viewBox="0 0 640 650" width={680} height={690} aria-hidden>
      <rect x="13" y="12" width="614" height="626" rx="52" fill="none" stroke={c.figure} strokeWidth="2"/>
      <rect x="46" y="47" width="548" height="556" rx="39" fill="none" stroke={c.figure} opacity=".28"/>
      {index%2 ? <path d="M320 130 520 325 320 520 120 325Z" fill="none" stroke={c.figure} strokeWidth="7"/>
        : <circle cx="320" cy="325" r="204" fill="none" stroke={c.figure} strokeWidth="7"/>}
      <path d="M115 325h410M320 128v395" stroke={c.figure} strokeWidth="3" opacity=".4"/>
      <circle cx="320" cy="325" r="74" fill={c.figure}/>
      <circle cx="320" cy="325" r="31" fill={c.background}/>
    </svg>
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
  return <AbsoluteFill style={{fontFamily, background: treatments[index%4].background}}>
    {frame < start ? <Panel index={index}/> : <Sequence from={start}>
      <ShotHandoff transition={{id, frames: preset.frames, accent: '#e7ae91'}} background={treatments[(index+1)%4].background}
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
      <AbsoluteFill style={{fontFamily, background: '#f2f2f2'}}>
        <EditorialMotion preset={preset.id} {...demo}/>
        <Cue id={forFamily(preset.entrance_sound, index)} at={editorial.first_item_frame+1} gain={.39}/>
        <Cue id={forFamily(preset.finish_sound, index)} at={editorial.first_item_frame+1+(demo.items.length-1)*editorial.item_step_frames} gain={.36}/>
        <div style={{...label, color: '#28534d'}}>{preset.id.replace(/-/g, ' ')}</div>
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
  return <AbsoluteFill style={{fontFamily, background: '#253d35', color: '#f3f5e9', justifyContent: 'center', padding: 95}}>
    <Cue id={soundId} at={at} gain={.9}/>
    <div style={{fontSize: 33, textTransform: 'uppercase', letterSpacing: 3, color: '#b2d3bd'}}>{sound.family}</div>
    <div style={{fontSize: 76, fontWeight: 800, margin: '22px 0'}}>{soundId.replace(/-/g, ' ')}</div>
    <div style={{fontSize: 45, lineHeight: 1.16, marginBottom: 54}}>{sound.description}</div>
    <div style={{height: 13, width: frame >= at ? '100%' : '32%', background: frame >= at ? '#e7ae91' : '#739d89'}}/>
    <div style={{fontSize: 33, marginTop: 35}}>Sync marker {sound.sync_anchor_ms.toFixed(0)} ms into the WAV</div>
  </AbsoluteFill>;
};
