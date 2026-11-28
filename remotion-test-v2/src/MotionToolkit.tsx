import React from 'react';
import {Easing, Img, OffthreadVideo, interpolate, useCurrentFrame} from 'remotion';
import {DirectionalMotionBlur, INTER_FONT, INTER_ITALIC_FONT, KineticWordFlow} from './Primitives';
import {openProgress} from './TextLayout';

/** Deliberate title scale, separate from supporting synchronized narration. */
export const HeroStatement: React.FC<{
  lines: {text: string; size?: number; weight?: 'regular' | 'medium' | 'semibold' | 'bold' | 'heavy'; italic?: boolean; startFrame?: number}[];
  top?: number; width?: number; align?: 'left' | 'center' | 'right';
}> = ({lines, top = 660, width = 900, align = 'center'}) => <KineticWordFlow
  words={lines.map((line) => [{...line, startFrame: line.startFrame ?? 0, size: line.size ?? 160, weight: line.weight ?? 'heavy'}])}
  top={top} maxWidth={width} baseSize={160} layout="reserved" align={align} lineGap={2}
/>;

export type ObjectPose = {frame: number; x: number; y: number; scale?: number; rotate?: number; opacity?: number};
/** Keep one artifact mounted while its role and framing change. Coordinates are top-left. */
export const SharedObject: React.FC<{poses: ObjectPose[]; width: number; height: number; children: React.ReactNode}> = ({poses, width, height, children}) => {
  const frame = useCurrentFrame();
  if (!poses.length) return null;
  const sorted = [...poses].sort((a, b) => a.frame - b.frame);
  const value = (key: 'x' | 'y' | 'scale' | 'rotate' | 'opacity', f: number) => {
    const fallback = key === 'scale' || key === 'opacity' ? 1 : 0;
    if (sorted.length === 1) return sorted[0][key] ?? fallback;
    return interpolate(f, sorted.map((p) => p.frame), sorted.map((p) => p[key] ?? fallback), {
      extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic),
    });
  };
  const x = value('x', frame); const y = value('y', frame);
  return <div style={{position: 'absolute', left: x, top: y, width, height,
    opacity: value('opacity', frame), transform: `scale(${value('scale', frame)}) rotate(${value('rotate', frame)}deg)`, transformOrigin: 'center'}}>
    <DirectionalMotionBlur blurX={Math.min(12, Math.abs(x - value('x', frame - 1)) * 0.2)} blurY={Math.min(12, Math.abs(y - value('y', frame - 1)) * 0.2)}>{children}</DirectionalMotionBlur>
  </div>;
};

export type MediaFocus = {x: number; y: number; scale: number};
/** Focus coordinates are normalized 0..1 image positions. Outer frame clips the enlarged artifact. */
export const FocusMedia: React.FC<{
  src: string; width: number; height: number; focus?: MediaFocus; fromFocus?: MediaFocus;
  focusFrames?: [number, number]; kind?: 'image' | 'video'; startFrom?: number;
}> = ({src, width, height, focus = {x: 0.5, y: 0.5, scale: 1}, fromFocus = focus,
  focusFrames = [0, 15], kind = 'image', startFrom = 0}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, focusFrames, [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const blend = (key: keyof MediaFocus) => fromFocus[key] + (focus[key] - fromFocus[key]) * p;
  const scale = Math.max(1, blend('scale'));
  // Clamp translation so a focus near an edge cannot expose blank canvas.
  const tx = Math.max(-width * (scale - 1) / 2, Math.min(width * (scale - 1) / 2, (0.5 - blend('x')) * width * scale));
  const ty = Math.max(-height * (scale - 1) / 2, Math.min(height * (scale - 1) / 2, (0.5 - blend('y')) * height * scale));
  const style: React.CSSProperties = {display: 'block', width: '100%', height: '100%', objectFit: 'cover', transform: `translate(${tx}px, ${ty}px) scale(${scale})`};
  return <div style={{width, height, overflow: 'hidden', position: 'relative'}}>{kind === 'video'
    ? <OffthreadVideo src={src} startFrom={startFrom} muted style={style} /> : <Img src={src} style={style} />}</div>;
};

/** Outcome showcase: use actual examples, not a grid of catalog thumbnails presented as playback. */
export const ShowcaseMosaic: React.FC<{
  items: {src: string; kind?: 'image' | 'video'; startFrom?: number}[];
  top?: number; columns?: number; tileWidth?: number; tileHeight?: number; gap?: number; startFrame?: number;
}> = ({items, top = 350, columns = 3, tileWidth = 270, tileHeight = 360, gap = 22, startFrame = 0}) => {
  const frame = useCurrentFrame();
  const count = Math.max(1, Math.floor(columns)); const width = count * tileWidth + (count - 1) * gap;
  return <div style={{position: 'absolute', top, left: (1080 - width) / 2, width, display: 'grid', gridTemplateColumns: `repeat(${count}, ${tileWidth}px)`, gap}}>
    {items.map((item, i) => {const p = openProgress(frame, startFrame + i * 2, 10); return <div key={`${item.src}-${i}`} style={{width: tileWidth, height: tileHeight,
      overflow: 'hidden', borderRadius: 18, background: '#fff', boxShadow: '8px 16px 24px #0002',
      opacity: p, transform: `translateY(${(1 - p) * 70}px) scale(${0.9 + p * 0.1})`}}>
      <FocusMedia {...item} width={tileWidth} height={tileHeight} />
    </div>;})}
  </div>;
};

export const DeviceFrame: React.FC<{children: React.ReactNode; width?: number; height?: number}> = ({children, width = 380, height = 760}) => <div
  style={{position: 'relative', width, height, background: '#111', borderRadius: width * 0.1, padding: 10, boxSizing: 'border-box', boxShadow: '15px 24px 38px #0003'}}>
  <div style={{width: '100%', height: '100%', overflow: 'hidden', borderRadius: width * 0.075, background: '#fff'}}>{children}</div>
  <div style={{position: 'absolute', width: width * 0.25, height: 18, left: width * 0.375, top: 17, borderRadius: 20, background: '#111'}} />
</div>;

/** Before/after layers stay aligned; reveal only the changed result. */
export const ComparisonReveal: React.FC<{before: React.ReactNode; after: React.ReactNode; width: number; height: number;
  revealStart?: number; revealDuration?: number; beforeLabel?: string; afterLabel?: string}> = ({before, after, width, height, revealStart = 30,
  revealDuration = 18, beforeLabel = 'Before', afterLabel = 'After'}) => {
  const frame = useCurrentFrame(); const p = openProgress(frame, revealStart, revealDuration);
  return <div style={{position: 'relative', width, height, overflow: 'hidden', borderRadius: 20}}>
    <div style={{position: 'absolute', inset: 0}}>{before}</div>
    <div style={{position: 'absolute', inset: 0, clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`}}>{after}</div>
    <div style={{position: 'absolute', left: p * width - 1, top: 0, bottom: 0, width: 2, background: '#fff', opacity: p > 0 && p < 1 ? 1 : 0}} />
    <div style={{position: 'absolute', left: 18, bottom: 18, background: '#111', color: '#fff', padding: '8px 16px', borderRadius: 10, fontFamily: INTER_FONT, fontSize: 28}}>{p >= 0.5 ? afterLabel : beforeLabel}</div>
  </div>;
};

export const StateDiagram: React.FC<{
  nodes: {id: string; x: number; y: number; label: string; iconSrc?: string; revealFrame?: number}[];
  edges: {from: string; to: string; startFrame?: number; duration?: number}[]; width: number; height: number;
}> = ({nodes, edges, width, height}) => {
  const frame = useCurrentFrame();
  return <div style={{position: 'relative', width, height, fontFamily: INTER_FONT}}>
    <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>{edges.map((edge, i) => {
      const a = nodes.find((node) => node.id === edge.from); const b = nodes.find((node) => node.id === edge.to);
      if (!a || !b) return null;
      const p = openProgress(frame, edge.startFrame ?? 0, edge.duration ?? 15);
      return <path key={i} d={`M${a.x} ${a.y} H${(a.x + b.x) / 2} V${b.y} H${b.x}`} stroke="#9EA2AE" strokeWidth={3} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />;
    })}</svg>
    {nodes.map((node) => {const p = openProgress(frame, node.revealFrame ?? 0, 8); return <div key={node.id} style={{position: 'absolute', left: node.x - 80,
      top: node.y - 50, width: 160, textAlign: 'center', opacity: p, transform: `scale(${0.8 + p * 0.2})`}}>
      <div style={{margin: '0 auto', width: 100, height: 100, borderRadius: 50, background: '#fff', boxShadow: '6px 12px 18px #0002', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        {node.iconSrc ? <Img src={node.iconSrc} style={{width: 70, height: 70, objectFit: 'contain'}} /> : <div style={{width: 20, height: 20, borderRadius: 10, background: '#D97757'}} />}
      </div><div style={{fontSize: 28, marginTop: 12, fontWeight: 600}}>{node.label}</div>
    </div>;})}
  </div>;
};

/** A separate lead-in style is useful when type itself carries the explanation. */
export const EditorialAside: React.FC<{children: React.ReactNode}> = ({children}) => <div style={{fontFamily: INTER_ITALIC_FONT, fontStyle: 'italic', fontSize: 64, lineHeight: 1.12, textAlign: 'center'}}>{children}</div>;
