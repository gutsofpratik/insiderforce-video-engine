import React, {useId} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import catalog from './transitionPresets.catalog.json';

export type ShotTransition = {id: string; frames: number; accent?: string};
export const transitionPresets = catalog.styles.flatMap(style =>
  catalog.variants.map((direction, index) => ({
    ...style, style: style.id, direction, id: style.id + '-' + direction.id,
    soundId: style.sound_ids[index % style.sound_ids.length],
  })),
);
const byId = new Map(transitionPresets.map(preset => [preset.id, preset]));
const clamp = (value: number) => Math.max(0, Math.min(1, value));
const smooth = (value: number) => {
  const t = clamp(value);
  return t * t * (3 - 2 * t);
};
const translate = (x: number, y: number) => 'translate(' + x + '%, ' + y + '%)';
const rect = (x: number, y: number, width: number, height: number, key?: number) =>
  <rect key={key} x={x} y={y} width={width} height={height}/>;

type Geometry = {
  incoming?: React.CSSProperties;
  outgoing?: React.CSSProperties;
  mask?: React.ReactNode;
  ink?: React.ReactNode;
};
function geometry(preset: typeof transitionPresets[number], time: number): Geometry {
  const p = smooth(time);
  const left = 1 - p;
  const pulse = Math.sin(p * Math.PI);
  const {x, y} = preset.direction;
  const cx = .5 + .31 * x;
  const cy = .5 + .31 * y;
  const axis = Math.atan2(y, x) * 180 / Math.PI;
  const sweep = (offset: number, thickness: number) =>
    <rect x={offset} y={-1.5} width={thickness} height={3}
      transform={'translate(.5 .5) rotate(' + axis + ')'}/>;
  const boundary = 1.45 * p - .725;

  switch (preset.style) {
    case 'track-push': {
      const tilt = x && y ? y * 13 : y * 100;
      return {
        incoming: {transform: translate(x * 100 * left, tilt * left), boxShadow:'0 0 '+(50*pulse)+'px #0007'},
        outgoing: {transform: translate(-x * 100 * p, -tilt * p), filter: 'brightness(' + (1 - .12 * pulse) + ')'},
      };
    }
    case 'edge-sweep':
      return {
        incoming: {transform: translate(3 * x * left, 3 * y * left)},
        mask: sweep(-boundary, 2),
        ink: sweep(-boundary - .008, .016),
      };
    case 'paper-peel': {
      const fold = 'translate(.5 .5) rotate(' + axis + ')';
      return {
        mask: sweep(-boundary, 2),
        outgoing: {filter: 'brightness(' + (1 - .16 * pulse) + ')', transform: translate(-4 * x * p, -4 * y * p)},
        ink: <g transform={fold} opacity={.8}>
          <polygon points={[[ -boundary - .12 * pulse, -1.1], [-boundary + .07 * pulse, -1.1], [-boundary + .015, 1.1], [-boundary - .035, 1.1]].map(point => point.join(',')).join(' ')}/>
          <rect x={-boundary - .01} y={-1.1} width={.012} height={2.2} fill="#fff"/>
        </g>,
      };
    }
    case 'lens-aperture':
      return {
        mask: <ellipse cx={cx} cy={cy} rx={p * 1.65} ry={p * .96}/>,
        incoming: {transform: 'scale(' + (1 + .11 * left) + ')', transformOrigin: cx * 100 + '% ' + cy * 100 + '%'},
        ink: <ellipse cx={cx} cy={cy} rx={p * 1.65} ry={p * .96} fill="none" stroke="currentColor" strokeWidth={.004} opacity={.8}/>,
      };
    case 'focus-window': {
      const span = .87 * p;
      return {
        mask: <rect x={cx - span} y={cy - span} width={span * 2} height={span * 2} rx={.035 * left}/>,
        ink: <path d={'M' + (cx-span) + ' ' + (cy-span+.05) + 'v-.05h.065 M' + (cx+span) + ' ' + (cy+span-.05) + 'v.05h-.065'}
          fill="none" stroke="currentColor" strokeWidth={.005}/>,
      };
    }
    case 'split-shutter': {
      const pivot = .16;
      return {
        mask: sweep(pivot - .87 * p, 1.74 * p),
        ink: <g>{sweep(pivot - .87 * p, .007)}{sweep(pivot + .87 * p, .007)}</g>,
        outgoing: {transform: 'scale(' + (1 + .075 * p) + ')', filter: 'brightness(' + (1 - .19 * p) + ')'},
      };
    }
    case 'staggered-rails': {
      const horizontal = !y || Boolean(x && x !== y);
      const travel = horizontal ? x || y : y || x;
      const cross = horizontal ? y || x : x || y;
      const count = x && y ? 9 : 7;
      const rails = Array.from({length: count}, (_, i) => {
        const delay = (cross > 0 ? i : count - 1 - i) * .295 / (count - 1);
        const amount = smooth((time - delay) / .69);
        return {amount, offset: i / count, edge: travel > 0 ? 1 - amount : amount};
      });
      return {
        mask: rails.map(({amount, offset}, i) => horizontal
          ? rect(travel > 0 ? 1 - amount : 0, offset, amount, 1/count + .002, i)
          : rect(offset, travel > 0 ? 1 - amount : 0, 1/count + .002, amount, i)),
        ink: rails.map(({amount, offset, edge}, i) => <g key={i} opacity={Math.sin(amount*Math.PI)}>{horizontal
          ? rect(edge, offset, .012, 1/count)
          : rect(offset, edge, 1/count, .007)}</g>),
      };
    }
    case 'tile-cascade': {
      const tiles = Array.from({length: 35}, (_, i) => {
        const col = i % 5;
        const row = Math.floor(i / 5);
        const distance = Math.hypot(col / 4 - cx, row / 6 - cy);
        const amount = smooth((time - distance * .38) / .54);
        return {amount, col, row};
      });
      return {
        mask: tiles.map(({amount, col, row}, i) =>
          rect(col/5+(1-amount)/10, row/7+(1-amount)/14, amount*.201, amount*.144, i)),
        ink: tiles.map(({amount, col, row}, i) => <g key={i} opacity={Math.sin(amount*Math.PI)*.85}>
          {rect(col/5+(1-amount)/10, row/7+(1-amount)/14, amount*.201, .006)}
        </g>),
      };
    }
    case 'hinge-turn': {
      const origin = cx * 100 + '% ' + cy * 100 + '%';
      const turn = (degrees: number) => 'perspective(1700px) rotate3d(' + [y, -x, 0, degrees + 'deg'].join(',') + ')';
      return {
        incoming: {transform: turn(79 * left), transformOrigin: origin, opacity: smooth(time * 2.15)},
        outgoing: {transform: turn(-69 * p), transformOrigin: origin, filter: 'brightness(' + (1 - .25 * p) + ')'},
      };
    }
    case 'focus-pull':
      return {
        incoming: {
          transform: translate(x * 7 * left, y * 7 * left) + ' scale(' + (1 + .22 * left) + ')',
          transformOrigin: cx * 100 + '% ' + cy * 100 + '%',
          filter: 'blur(' + (25 * left) + 'px)', opacity: smooth((time-.14)/.66),
        },
        outgoing: {transform: 'scale(' + (1 + .1 * p) + ')', filter: 'blur(' + (18 * p) + 'px)'},
      };
    case 'ribbon-pass':
      return {
        mask: sweep(-boundary, 2),
        ink: <g>
          {sweep(-boundary - .059 * pulse, .073 * pulse)}
          <g opacity={.84} fill="#fff">{sweep(-boundary - .068 * pulse, .013 * pulse)}</g>
        </g>,
      };
    case 'orbit-match': {
      const span = p * 1.47;
      const r = 'rotate(' + ((55 + 11 * x - 8 * y) * left) + ' ' + cx + ' ' + cy + ')';
      return {
        mask: <rect x={cx-span} y={cy-span} width={2*span} height={2*span} rx={span*.38*left} transform={r}/>,
        ink: <rect x={cx-span} y={cy-span} width={2*span} height={2*span} rx={span*.38*left} transform={r}
          stroke="currentColor" fill="none" strokeWidth={.005} opacity={.8}/>,
        incoming: {transform: 'rotate(' + ((x - y || x) * 4 * left) + 'deg) scale(' + (1 + .16 * left) + ')'},
      };
    }
    case 'scan-gate':
      return {
        mask: sweep(-boundary, 2),
        ink: <g>
          <g opacity={.2}>{sweep(-boundary - .05, .10 * pulse)}</g>
          {sweep(-boundary - .006, .012)}
          <g opacity={.45}>{sweep(-boundary - .055, .005)}{sweep(-boundary - .08, .003)}</g>
        </g>,
        outgoing: {filter: 'saturate(' + (1 - .65 * p) + ')'},
      };
    case 'signal-bridge':
      return {
        mask: <polygon points={[ [cx,cy-2.45*p], [cx+2.45*p,cy], [cx,cy+2.45*p], [cx-2.45*p,cy] ].map(point => point.join(',')).join(' ')}/>,
        ink: [.36, .20, .08].map((lead, i) => <ellipse key={lead} cx={cx} cy={cy} rx={1.7*p+lead} ry={.98*p+lead*.56}
          fill="none" stroke="currentColor" strokeWidth={.004} opacity={.65 - i * .16}/>),
        outgoing: {filter: 'brightness(' + (1 - .17 * pulse) + ')'},
      };
    default:
      throw new Error('Missing transition geometry for ' + preset.style);
  }
}

export const ShotHandoff: React.FC<{
  transition: ShotTransition;
  incoming: React.ReactNode;
  outgoing: React.ReactNode;
  background?: string;
}> = ({transition, incoming, outgoing, background = '#ededed'}) => {
  const frame = useCurrentFrame();
  const maskId = 'shot-handoff-' + useId().replace(/[^a-z\d-]/gi, '');
  const preset = byId.get(transition.id);
  if (!preset) throw new Error('Unknown shot transition ' + transition.id);
  // Keep the same incoming component mounted when the handoff finishes.
  const active = frame < transition.frames - 1;
  const t = clamp(frame / (transition.frames - 1));
  const layers = active ? geometry(preset, t) : {};
  return <AbsoluteFill style={{overflow: 'hidden'}}>
    {active && layers.mask && <svg width="0" height="0" style={{position: 'absolute'}}>
      <defs><clipPath id={maskId} clipPathUnits="objectBoundingBox">{layers.mask}</clipPath></defs>
    </svg>}
    {active && <AbsoluteFill style={{background, ...layers.outgoing}}>{outgoing}</AbsoluteFill>}
    <AbsoluteFill style={{clipPath: layers.mask ? 'url(#' + maskId + ')' : undefined}}>
      <AbsoluteFill style={{background, ...layers.incoming}}>{incoming}</AbsoluteFill>
    </AbsoluteFill>
    {layers.ink && <svg width="100%" height="100%" viewBox="0 0 1 1" preserveAspectRatio="none"
      aria-hidden style={{position: 'absolute', color: transition.accent ?? '#181818', fill: 'currentColor',
        filter: 'drop-shadow(0 1px 2px #fff8)', opacity: Math.sin(Math.PI*t), pointerEvents: 'none'}}>
      {layers.ink}
    </svg>}
  </AbsoluteFill>;
};
