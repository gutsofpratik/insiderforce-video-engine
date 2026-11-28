import React from 'react';
import {Sequence,staticFile,useCurrentFrame} from 'remotion';
import {INTER_FONT,StudioCanvas} from './Primitives';
import {AdvancedShot,ADVANCED_PRESETS,SourceResource} from './AdvancedMotionPresets';
import advancedCatalog from './advancedPresets.catalog.json';
export const ADVANCED_SLOT=90;
export const ADVANCED_GALLERY_DURATION=ADVANCED_SLOT*ADVANCED_PRESETS.length;
export const claudeResource=(label='Actual Claude desktop',crop?:SourceResource['crop']):SourceResource=>({src:staticFile('sourced_claude/desktop-interface.png'),width:1920,height:1080,label,crop});
export const CLAUDE_DETAIL_RESOURCES:SourceResource[]=[
  claudeResource('Sessions',{x:.083,y:.18,width:.15,height:.25}),
  claudeResource('Conversation',{x:.25,y:.25,width:.33,height:.38}),
  claudeResource('Code changes',{x:.592,y:.345,width:.325,height:.16}),
];
const Shot:React.FC<{index:number}>=({index})=>{
  const def=ADVANCED_PRESETS[index];const frame=useCurrentFrame();
  const crops=['ui-plane-explode','perspective-carousel','workflow-relay','split-focus-compare'].includes(def.id);
  const resourceSet=def.id==='ui-plane-explode'?[claudeResource(),...CLAUDE_DETAIL_RESOURCES]:crops?CLAUDE_DETAIL_RESOURCES:[claudeResource(),...CLAUDE_DETAIL_RESOURCES.slice(0,2)];
  return <><div style={{position:'absolute',left:90,top:190,fontFamily:INTER_FONT,fontSize:25,letterSpacing:3,color:'#878b82'}}>ADVANCED SHOTS / {String(index+1).padStart(2,'0')}</div><div style={{position:'absolute',left:90,right:90,top:270,fontSize:68,fontWeight:800,lineHeight:1.05,letterSpacing:-3}}>{def.id.replaceAll('-',' ')}</div><AdvancedShot preset={def.id} resources={resourceSet} headline={def.id==='type-resource-lockup'?'One workspace.':'Keep the work in view.'} anchors={advancedCatalog.gallery_anchors} style={{position:'absolute',left:60,top:460}}/><div style={{position:'absolute',left:100,right:100,top:1400,fontSize:35,lineHeight:1.18,color:'#656960',textAlign:'center'}}>{def.purpose}</div><div style={{position:'absolute',left:100,right:100,top:1620,fontSize:23,color:'#92968e',textAlign:'center'}}>Original Claude pixels · authored choreography · {frame<18?'establish':frame<54?'direct attention':'resolve'}</div></>;
};
export const AdvancedPresetGallery:React.FC=()=><StudioCanvas backgroundColor="#f2f2f2" gridType="none" watermark="">{ADVANCED_PRESETS.map((def,index)=><Sequence key={def.id} name={def.id} from={index*ADVANCED_SLOT} durationInFrames={ADVANCED_SLOT}><Shot index={index}/></Sequence>)}</StudioCanvas>;
