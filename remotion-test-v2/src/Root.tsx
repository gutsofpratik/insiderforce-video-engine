import React from 'react';
import { Composition, Folder } from 'remotion';
import {PresetGallery,PRESET_GALLERY_DURATION} from './PresetGallery';
import {AdvancedPresetGallery,ADVANCED_GALLERY_DURATION,MotionUpdateReel,MOTION_UPDATE_DURATION} from './AdvancedPresetGallery';
import {MuseMappedShort} from './MuseMappedShort';
import {
  LIBRARY_REEL_FRAMES, MuseLibraryReel, StudioSoundAudition, TransitionAudition,
  soundAuditionFrames, soundAuditionSchema, transitionAuditionSchema,
} from './MuseLibraryReel';
import {ProofFirstShort, PROOF_FIRST_EPISODES, ProofFirstFormat} from './ProofFirstShort';
import { KraftoMcpShort } from './KraftoMcpShort';
import {
  KRAFTO_MCP_DEFAULT_PROPS,
  kraftoMcpShortSchema,
} from './kraftoTextLayer';
import { KraftoAudioShort } from './KraftoAudioShort';
import {
  KRAFTO_AUDIO_DEFAULT_PROPS,
  kraftoAudioShortSchema,
} from './kraftoAudioTextLayer';
import { KraftoMotionShort } from './KraftoMotionShort';
import {
  KRAFTO_MOTION_DEFAULT_PROPS,
  kraftoMotionShortSchema,
} from './kraftoMotionTextLayer';

export const RemotionRoot: React.FC = () => {
  return (
    <>

      <Composition id="MotionPresetLibrary" component={PresetGallery} durationInFrames={PRESET_GALLERY_DURATION} fps={30} width={1080} height={1920}/>
      <Composition id="MotionUpdateReel" component={MotionUpdateReel} durationInFrames={MOTION_UPDATE_DURATION} fps={30} width={1080} height={1920}/>
      <Composition id="AdvancedMotionLibrary" component={AdvancedPresetGallery} durationInFrames={ADVANCED_GALLERY_DURATION} fps={30} width={1080} height={1920}/>
      <Folder name="Muse-preset-library">
        <Composition id="MuseLibraryReel" component={MuseLibraryReel} durationInFrames={LIBRARY_REEL_FRAMES} fps={30} width={1080} height={1920}/>
        <Composition id="TransitionAudition" component={TransitionAudition} schema={transitionAuditionSchema} defaultProps={{transitionId:'scan-gate-northwest'}} durationInFrames={43} fps={30} width={1080} height={1920}/>
        <Composition id="StudioSoundAudition" component={StudioSoundAudition} schema={soundAuditionSchema} defaultProps={{soundId:'digital-scan-subtle'}} durationInFrames={48} fps={30} width={1080} height={1920} calculateMetadata={({props})=>({durationInFrames:soundAuditionFrames(props.soundId)})}/>
      </Folder>

      <Composition id="MuseMappedShort" component={MuseMappedShort} defaultProps={{timeline:null}} durationInFrames={1} fps={30} width={1080} height={1920} calculateMetadata={({props})=>props.timeline ? {durationInFrames:props.timeline.canvas.duration_frames,fps:props.timeline.canvas.fps} : {}}/>
      <Folder name="Original-engine-tests">
      {(['listicle','comparison','workflow'] as ProofFirstFormat[]).map(format=>(
        <Composition key={format} id={`ProofFirst-${format}`} component={ProofFirstShort}
          defaultProps={{format}} durationInFrames={PROOF_FIRST_EPISODES[format].canvas.duration_frames}
          fps={30} width={1080} height={1920}/>
      ))}
      </Folder>
      <Folder name="Legacy-study-only">
      <Composition
        id="KraftoMotionShort"
        component={KraftoMotionShort}
        schema={kraftoMotionShortSchema}
        defaultProps={KRAFTO_MOTION_DEFAULT_PROPS}
        durationInFrames={2034}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="KraftoAudioShort"
        component={KraftoAudioShort}
        schema={kraftoAudioShortSchema}
        defaultProps={KRAFTO_AUDIO_DEFAULT_PROPS}
        durationInFrames={2034}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="KraftoMcpShort"
        component={KraftoMcpShort}
        schema={kraftoMcpShortSchema}
        defaultProps={KRAFTO_MCP_DEFAULT_PROPS}
        durationInFrames={1980}
        fps={30}
        width={1080}
        height={1920}
      />
      </Folder>
    </>
  );
};
