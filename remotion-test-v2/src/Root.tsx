import React from 'react';
import { Composition, Folder } from 'remotion';
import {SourcedClaudeShort,SOURCED_CLAUDE_DURATION} from './SourcedClaudeShort';
import {PresetGallery,PRESET_GALLERY_DURATION} from './PresetGallery';
import {AdvancedPresetGallery,ADVANCED_GALLERY_DURATION} from './AdvancedPresetGallery';
import {MuseMappedShort,MUSE_DEFAULT_TIMELINE,MuseTimeline} from './MuseMappedShort';
import {ProofFirstShort, PROOF_FIRST_EPISODES, ProofFirstFormat} from './ProofFirstShort';
import { ClaudeMcpShort } from './ClaudeMcpShort';
import { Top3ClaudeSkillsShort } from './Top3ClaudeSkillsShort';
import {
  TOP3_CLAUDE_SKILLS_DEFAULT_PROPS,
  top3ClaudeSkillsSchema,
} from './top3SkillsTextLayer';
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
      <Composition id="ClaudeDesktopSourced" component={SourcedClaudeShort} durationInFrames={SOURCED_CLAUDE_DURATION} fps={30} width={1080} height={1920}/>
      <Composition id="MotionPresetLibrary" component={PresetGallery} durationInFrames={PRESET_GALLERY_DURATION} fps={30} width={1080} height={1920}/>
      <Composition id="AdvancedMotionLibrary" component={AdvancedPresetGallery} durationInFrames={ADVANCED_GALLERY_DURATION} fps={30} width={1080} height={1920}/>
      <Composition id="MuseMappedShort" component={MuseMappedShort} defaultProps={{timeline:MUSE_DEFAULT_TIMELINE}} durationInFrames={MUSE_DEFAULT_TIMELINE.canvas.duration_frames} fps={30} width={1080} height={1920} calculateMetadata={({props})=>({durationInFrames:(props.timeline as MuseTimeline).canvas.duration_frames,fps:(props.timeline as MuseTimeline).canvas.fps})}/>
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
      <Composition
        id="Top3ClaudeSkillsShort"
        component={Top3ClaudeSkillsShort}
        schema={top3ClaudeSkillsSchema}
        defaultProps={TOP3_CLAUDE_SKILLS_DEFAULT_PROPS}
        durationInFrames={2100}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="ClaudeMcpShort"
        component={ClaudeMcpShort}
        durationInFrames={750}
        fps={30}
        width={1080}
        height={1920}
      />
      </Folder>
    </>
  );
};
