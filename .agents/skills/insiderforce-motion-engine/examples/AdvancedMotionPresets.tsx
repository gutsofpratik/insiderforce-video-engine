import React from 'react';
import {Img,OffthreadVideo,useCurrentFrame} from 'remotion';
import {DirectionalMotionBlur,INTER_FONT} from './Primitives';
import {Crop,cropGeometry,ease,focusAt,mix,planePose} from './AdvancedMotionMath';
import advancedCatalog from './advancedPresets.catalog.json';
export const ADVANCED_PRESETS=advancedCatalog.presets;
export type SourceResource={id?:string;src:string;width:number;height:number;crop?:Crop;label?:string;kind?:'image'|'video';startFrom?:number};
export type AdvancedPresetId=typeof ADVANCED_PRESETS[number]['id'];
const FULL:Crop={x:0,y:0,width:1,height:1};

/** Every panel displays original pixels. The crop is metadata, never a reconstructed UI. */
export const SourcePanel:React.FC<{resource:SourceResource;width:number;height:number;crop?:Crop;style?:React.CSSProperties;flat?:boolean}>=({resource,width,height,crop=resource.crop??FULL,style,flat=false})=>{
  const geometry=cropGeometry(resource.width,resource.height,width,height,crop);
  const mediaStyle:React.CSSProperties={position:'absolute',...geometry,maxWidth:'none'};
  return <div style={{position:'absolute',width,height,overflow:'hidden',borderRadius:flat?0:18,background:'#191919',boxShadow:flat?'none':'9px 34px 53px -17px #0006,0 7px 15px -5px #0005',outline:flat?'none':'1px solid #ffffff55',...style}}>
    {resource.kind==='video'?<OffthreadVideo src={resource.src} startFrom={resource.startFrom??0} muted style={mediaStyle}/>:<Img src={resource.src} style={mediaStyle}/>}
  </div>;
};
const Tag:React.FC<{text?:string;x:number;y:number;p:number;accent:string}>=({text,x,y,p,accent})=>text?<div style={{position:'absolute',left:x,top:y,opacity:p,transform:`translateY(${(1-p)*18}px)`,fontFamily:INTER_FONT,fontSize:31,fontWeight:600,padding:'11px 20px',borderRadius:12,background:'#fff',color:'#222222',boxShadow:'0 5px 18px #0001',borderLeft:`4px solid ${accent}`}}>{text}</div>:null;

/** Compound shot recipes. `anchors` are local frames derived from final spoken clauses. */
export const AdvancedShot:React.FC<{preset:string;resources:SourceResource[];headline?:string;startFrame?:number;anchors?:number[];duration?:number;width?:number;height?:number;intensity?:number;accent?:string;reducedMotion?:boolean;style?:React.CSSProperties}>=({preset,resources,headline='',startFrame=0,anchors=[24,48],duration=90,width=960,height=820,intensity=1,accent='#181818',reducedMotion=false,style})=>{
  const absolute=useCurrentFrame();const frame=absolute-startFrame;
  if(!ADVANCED_PRESETS.some(p=>p.id===preset))throw new Error(`Unknown advanced preset: ${preset}`);
  if(resources.length<(ADVANCED_PRESETS.find(p=>p.id===preset)?.min_resources??1))throw new Error(`${preset} requires more genuine source resources or crops`);
  const resource=resources[0],second=resources[1]??resource;const power=reducedMotion?0:Math.max(0,Math.min(1.5,intensity));
  const p=ease(frame,0,18),q=ease(frame,anchors[0]??24,18),r=ease(frame,anchors[1]??48,18);
  const full=resource.crop??FULL;
  const panel=(res:SourceResource,w:number,h:number,x:number,y:number,extra:React.CSSProperties={},crop?:Crop)=><SourcePanel resource={res} width={w} height={h} crop={crop} style={{left:x,top:y,...extra}}/>;
  const midY=height*.13;let content:React.ReactNode;
  if (preset === 'orbit-aperture') {
    const opening = ease(frame, 0, 26);
    const arc = Math.sin(opening * Math.PI);
    const radius = mix(2, 76, opening);
    const motion = (1-opening)*power;
    content = <>
      <div style={{position:'absolute',left:width*.06,top:height*.13,width:width*.88,height:height*.70,clipPath:`circle(${radius}% at ${mix(35,50,opening)}% 50%)`}}>
        {panel(resource,width*.88,height*.70,0,0,{transform:`translate(${-66*motion}px,${-44*arc*power}px) rotate(${-7*motion}deg) scale(${1+.16*motion})`})}
      </div>
      <svg width={width} height={height} style={{position:'absolute',pointerEvents:'none'}}>
        <ellipse cx={width*.50} cy={height*.48} rx={width*.44} ry={height*.33}
          transform={`rotate(-12 ${width*.5} ${height*.48})`} fill="none" stroke={accent}
          strokeWidth={3} pathLength={1} strokeDasharray="1" strokeDashoffset={1-opening} opacity={arc*.65}/>
      </svg>
    </>;
  } else if (preset === 'hinge-reveal') {
    const turn = ease(frame, anchors[0]??24, 26);
    const face = turn < .5 ? resource : second;
    const angle = (turn < .5 ? -180*turn : 180*(1-turn)) * (reducedMotion ? 0 : 1);
    content = <div style={{position:'absolute',left:width*.055,top:height*.115,width:width*.89,height:height*.74,perspective:1250}}>
      {panel(face,width*.89,height*.74,0,0,{transform:`rotateY(${angle}deg)`,transformOrigin:'left center',filter:`brightness(${1-Math.sin(Math.PI*turn)*.25*power})`})}
      <div style={{position:'absolute',inset:'0 auto 0 0',width:4,background:accent,opacity:Math.sin(Math.PI*turn)}}/>
    </div>;
  } else if (preset === 'match-cut-wipe') {
    const wipe = ease(frame, anchors[0]??24, 19);
    const travel = 4*wipe*(1-wipe);
    const x = width*.04;
    const w = width*.92;
    content = <>
      {panel(resource,w,height*.70,x,height*.13)}
      {panel(second,w,height*.70,x,height*.13,{clipPath:`inset(0 ${(1-wipe)*100}% 0 0 round 18px)`,filter:`blur(${travel*2.2*power}px)`})}
      <div style={{position:'absolute',top:height*.13,left:x+w*wipe-2,width:4,height:height*.70,background:accent,boxShadow:`0 0 22px ${accent}`,opacity:travel}}/>
    </>;
  } else if (preset === 'precision-scan') {
    const scan = ease(frame, 3, 15);
    const lock = ease(frame, 11, 8);
    const zoom = ease(frame, anchors[0]??25, 17);
    const x = width*.06;
    const y = height*.13;
    const w = width*.88;
    const h = height*.70;
    const area = second.crop??FULL;
    const crop = {x:mix(full.x,area.x,zoom),y:mix(full.y,area.y,zoom),width:mix(full.width,area.width,zoom),height:mix(full.height,area.height,zoom)};
    const bx=x+w*.10, by=y+h*.12, bw=w*.80, bh=h*.76;
    const corner = 32;
    const brackets = `M${bx+corner} ${by}H${bx}v${corner} M${bx+bw-corner} ${by}h${corner}v${corner} M${bx} ${by+bh-corner}v${corner}h${corner} M${bx+bw} ${by+bh-corner}v${corner}h-${corner}`;
    content = <>
      {panel(resource,w,h,x,y,{},crop)}
      <div style={{position:'absolute',left:x,top:y+h*scan,width:w,height:3,background:accent,boxShadow:`0 0 30px 5px ${accent}`,opacity:4*scan*(1-scan)}}/>
      <svg width={width} height={height} style={{position:'absolute',pointerEvents:'none'}}>
        <path d={brackets} fill="none" stroke={accent} strokeWidth={4} opacity={lock*(1-zoom*.7)}/>
      </svg>
    </>;
  } else if (preset === 'mosaic-assemble') {
    const tiles = [
      {x:width*.035,y:height*.10,w:width*.54,h:height*.73},
      {x:width*.60,y:height*.10,w:width*.365,h:height*.35},
      {x:width*.60,y:height*.48,w:width*.365,h:height*.35},
    ];
    content = <>
      {tiles.map((tile,i)=>{
        const dock = ease(frame, i*10, 13);
        const shift = (1-dock)*power;
        return <React.Fragment key={i}>{panel(resources[i],tile.w,tile.h,tile.x,tile.y,{
          opacity:dock,transform:`perspective(900px) translate(${(i===0?-85:85)*shift}px,${75*shift}px) rotateX(${14*shift}deg) scale(${1-.10*shift})`
        })}</React.Fragment>;
      })}
      <div style={{position:'absolute',left:width*.035,top:height*.87,height:3,width:width*.93*ease(frame,34,10),background:accent}}/>
    </>;
  } else if (preset === 'impact-poster') {
    const title = ease(frame, 0, 10);
    const land = ease(frame, 8, 12);
    const rebound = frame >= 20 && frame <= 30 ? Math.sin((frame-20)*Math.PI/10)*.045*power : 0;
    const ring = ease(frame, 20, 16);
    content = <>
      {headline && <div style={{position:'absolute',inset:'0 35px auto',textAlign:'center',fontSize:69,fontWeight:800,letterSpacing:-2,lineHeight:1.03,opacity:title,
        transform:`translateY(${(1-title)*45*power}px) scale(${.89+title*.11})`}}>{headline}</div>}
      {panel(resource,width*.89,height*.60,width*.055,height*.22,{
        opacity:land,transform:`translateY(${(1-land)*210*power}px) scale(${.88+land*.12-rebound})`
      })}
      <div style={{position:'absolute',left:width*.14,top:height*.29,width:width*.72,height:height*.46,boxSizing:'border-box',
        border:`3px solid ${accent}`,borderRadius:22,opacity:frame<20?0:(1-ring)*.68,transform:`scale(${1+.42*ring})`,pointerEvents:'none'}}/>
    </>;
  } else if(preset==='cinematic-resource'){
    const tilt=(1-p)*power;
    content=<><div style={{position:'absolute',inset:'10% 5%',background:`radial-gradient(ellipse,#a5a5a536,transparent 68%)`,opacity:p}}/><div style={{position:'absolute',left:width*.03,top:midY,width:width*.94,height:height*.67,perspective:1600}}>{panel(resource,width*.94,height*.67,0,0,{opacity:p,transform:`translateY(${tilt*90}px) rotateX(${tilt*14}deg) rotateY(${-tilt*12}deg) scale(${1-tilt*.10})`})}</div><Tag text={headline||resource.label} x={width*.08} y={height*.84} p={ease(frame,12,12)} accent={accent}/></>;
  }else if(preset==='ui-plane-explode'){
    const regions=resources.slice(1,4);const spread=(q-ease(frame,(anchors.at(-1)??48)+28,18)*.6)*power;
    content=<>{panel(resource,width*.9,height*.64,width*.05,height*.12,{opacity:1-q*.82,transform:`scale(${1-q*.03})`})}{regions.map((res,i)=>{
      const entry=ease(frame,anchors[i]??(anchors.at(-1)??24)+i*6,14),cx=(i-1)*width*.055*spread;
      const crop=res.crop??FULL,aspect=res.width*crop.width/(res.height*crop.height);
      const wide=regions.every(source=>{const c=source.crop??FULL;return source.width*c.width/(source.height*c.height)>1.6;});
      const pw=width*(wide?.80:.27),ph=wide?Math.max(height*.12,Math.min(height*.25,pw/aspect)):height*.54;
      const px=wide?width*(.07+i*.035)+cx*.25:width*(.065+i*.30)+cx;
      const py=wide?height*(.02+i*.35):height*.17+Math.abs(i-1)*height*.06*spread;
      return <React.Fragment key={i}>{panel(res,pw,ph,px,py,{opacity:entry,transform:`perspective(1400px) translateY(${-spread*25}px) rotateY(${(i-1)*(wide?-3:-8)*spread}deg)`,zIndex:i+1})}<Tag text={res.label||`Detail ${i+1}`} x={px} y={wide?py+ph+7:height*.76} p={entry} accent={accent}/></React.Fragment>;
    })}</>;
  }else if(preset==='detail-relay'||preset==='document-to-detail'){
    const crops=[full,...resources.slice(1).map(res=>res.crop??FULL)];
    const current=focusAt(frame,crops,anchors,reducedMotion?1:14);const before=focusAt(frame-1,crops,anchors,reducedMotion?1:14);
    const speed=Math.abs(current.x-before.x)+Math.abs(current.y-before.y);
    content=<><DirectionalMotionBlur blurX={Math.min(7,speed*90*power)}>{panel(resource,width*.92,height*.72,width*.04,height*.10,{},current)}</DirectionalMotionBlur>{preset==='document-to-detail'?<>{panel(resource,width*.26,height*.19,width*.68,height*.66,{outline:'3px solid #fff',opacity:q},full)}<div style={{position:'absolute',left:width*.70+current.x*width*.22,top:height*.675+current.y*height*.16,width:current.width*width*.22,height:current.height*height*.16,border:`2px solid ${accent}`,opacity:q}}/></>:resources.slice(1).map((res,i)=><Tag key={i} text={res.label||'Detail'} x={width*.06+i*width*.31} y={height*.87} p={ease(frame,anchors[i]??0,10)} accent={accent}/>)}</>;
  }else if(preset==='perspective-carousel'){
    content=<div style={{position:'absolute',inset:0,perspective:1500}}>{resources.slice(0,3).map((res,i)=>{
      const offset=i-1,active=offset===0;const entry=ease(frame,i*4,18);
      return <React.Fragment key={i}>{panel(res,width*.57,height*.62,width*.215+offset*width*.27,height*.18+Math.abs(offset)*height*.05,{opacity:entry*(active?1:.78),zIndex:active?3:1,transform:`translateY(${(1-entry)*70}px) rotateY(${-offset*22*power}deg) scale(${active?1:.82})`})}<Tag text={res.label||''} x={width*.06+i*width*.31} y={height*.86} p={entry} accent={accent}/></React.Fragment>;
    })}</div>;
  }else if(preset==='evidence-waterfall'){
    content=<>{resources.slice(0,3).map((res,i)=>{const entry=ease(frame,anchors[i-1]??i*9,17);return <React.Fragment key={i}>{panel(res,width*.77,height*.29,width*(.07+i*.045),height*(.025+i*.315),{opacity:entry,zIndex:i,transform:`translate(${(1-entry)*-80*power}px,${(1-entry)*42*power}px) rotate(${(1-entry)*-4*power}deg)`})}</React.Fragment>;})}</>;
  }else if(preset==='masked-source-reveal'){
    content=<>{panel(resource,width*.92,height*.70,width*.04,height*.13,{clipPath:`inset(0 ${100*(1-p)}% 0 0 round 18px)`,transform:`translateX(${(1-p)*45*power}px)`})}<div style={{position:'absolute',left:width*.04+width*.92*p,top:height*.13,width:3,height:height*.70,background:accent,opacity:4*p*(1-p)}}/><Tag text={headline||resource.label} x={width*.08} y={height*.88} p={ease(frame,12,12)} accent={accent}/></>;
  }else if(preset==='shared-stage-dock'){
    const w=mix(width*.92,width*.55,q),h=mix(height*.68,height*.66,q);
    content=<>{panel(resource,w,h,mix(width*.04,width*.02,q),mix(height*.12,height*.17,q),{transform:`rotateY(${-q*5*power}deg)`})}<div style={{position:'absolute',left:width*.63,top:height*.29,width:width*.32,opacity:q,transform:`translateX(${(1-q)*55*power}px)`,fontFamily:INTER_FONT,fontSize:54,fontWeight:700,lineHeight:1.06,letterSpacing:-2}}>{headline}</div>{panel(second,width*.32,height*.23,width*.63,height*.56,{opacity:q,transform:`translateY(${(1-q)*45*power}px)`})}</>;
  }else if(preset==='type-resource-lockup'){
    content=<><div style={{position:'absolute',left:width*.05,right:width*.05,top:mix(height*.31,height*.02,p),fontFamily:INTER_FONT,fontSize:mix(105,66,p),fontWeight:800,lineHeight:1.03,letterSpacing:-4,textAlign:'center',opacity:ease(frame,0,8)}}>{headline}</div>{panel(resource,width*.92,height*.65,width*.04,height*.23,{opacity:ease(frame,8,16),transform:`translateY(${(1-p)*120*power}px) scale(${1-(1-p)*.05*power})`})}</>;
  }else if(preset==='split-focus-compare'){
    const seam=mix(.50,.59,q);content=<>{panel(resource,width*seam-10,height*.70,0,height*.12,{opacity:p,transform:`translateX(${-(1-p)*70*power}px)`})}{panel(second,width*(1-seam)-10,height*.70,width*seam+10,height*.12,{opacity:ease(frame,5,18),transform:`translateX(${(1-p)*70*power}px)`})}<div style={{position:'absolute',left:width*seam-1,top:height*.12,height:height*.70,width:2,background:accent,opacity:q}}/><Tag text={resource.label||'First resource'} x={12} y={height*.86} p={p} accent={accent}/><Tag text={second.label||'Second resource'} x={width*seam+12} y={height*.86} p={q} accent={accent}/></>;
  }else if(preset==='depth-stack-resolve'){
    content=<>{[...resources.slice(0,3)].reverse().map((res,i,arr)=>{const index=arr.length-1-i;const pose=planePose(frame,0,18,index,arr.length,power);const collapse=1-q;return <React.Fragment key={i}>{panel(res,width*.78,height*.62,width*.11+index*28*collapse,height*.15+index*24*collapse,{opacity:pose.opacity*(index===0?1:1-q),transform:`perspective(1400px) translateY(${pose.y*collapse}px) rotateX(${pose.rx*collapse}deg) rotateY(${pose.ry*collapse}deg) rotate(${index*-5*collapse*power}deg) scale(${mix(pose.scale,1,q)})`,zIndex:arr.length-index})}</React.Fragment>;})}<Tag text={headline} x={width*.08} y={height*.85} p={q} accent={accent}/></>;
  }else if(preset==='caption-spotlight'){
    const target=resources[1]??resource;const crop=target.crop??full;
    content=<>{panel(resource,width*.94,height*.74,width*.03,height*.08,{filter:`brightness(${1-q*.60})`})}{panel(target,width*.59,height*.49,width*.20,height*.23,{opacity:q,transform:`scale(${1-(1-q)*.10*power})`,outline:`2px solid ${accent}`},crop)}<Tag text={headline||target.label} x={width*.12} y={height*.85} p={q} accent={accent}/></>;
  }else{
    const count=Math.min(resources.length,3);content=<><svg width={width} height={height} style={{position:'absolute',inset:0}}>{resources.slice(0,count-1).map((_,i)=>{const progress=ease(frame,anchors[i]??i*22,16);return <path key={i} d={`M${width*.50} ${height*(.24+i*.31)} V${height*(.34+i*.31)}`} stroke={accent} strokeWidth={3} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1-progress}/>;})}</svg>{resources.slice(0,count).map((res,i)=>{const entry=ease(frame,i===0?0:anchors[i-1]??i*24,14);return <React.Fragment key={i}>{panel(res,width*.76,height*.24,width*.12,height*(.02+i*.31),{opacity:entry,transform:`translateX(${(1-entry)*(i%2?60:-60)*power}px)`})}<div style={{position:'absolute',left:width*.05,top:height*(.10+i*.31),width:38,height:38,borderRadius:20,background:accent,color:'white',fontFamily:INTER_FONT,fontSize:25,textAlign:'center',paddingTop:3,opacity:entry}}>{i+1}</div></React.Fragment>;})}</>;
  }
  return <div style={{position:'relative',width,height,opacity:frame<0?0:1,fontFamily:INTER_FONT,...style}}>{content}</div>;
};
