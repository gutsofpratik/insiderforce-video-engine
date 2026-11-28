import React from 'react';
import {AbsoluteFill} from 'remotion';
import {clamp01, ease} from './AdvancedMotionMath';

export const studioMono = {
  ink: '#111111',
  secondary: '#555555',
  paper: '#ededed',
  white: '#ffffff',
  hairline: '#c9c9c9',
  shadow: '0 30px 40px -18px #0005, 0 5px 12px #0002, inset 0 1px #fff',
};

export const MonochromeField: React.FC = () => <AbsoluteFill aria-hidden style={{
  backgroundColor: studioMono.paper,
  backgroundImage:
    'radial-gradient(ellipse at 47% 38%, #fff9 0%, transparent 62%), radial-gradient(ellipse at 55% 86%, #0000000b, transparent 66%), radial-gradient(#0000000a 1px, transparent 1.3px)',
  backgroundSize: '100% 100%, 100% 100%, 44px 44px',
  pointerEvents: 'none',
}}/>;

/** Standard 30 fps units. The action passes its midpoint close to the cue and settles without drift. */
export function land(frame: number, cueFrame: number) {
  return ease(frame, cueFrame - 5, 12);
}

export function maskedType(progress: number, travel = 45): React.CSSProperties {
  const p = clamp01(progress);
  return {
    opacity: Math.min(1, p * 2.6),
    transform: 'translateY(' + (1-p)*travel + 'px)',
    clipPath: 'inset(0 0 ' + 99*(1-p) + '% 0)',
    filter: p >= .8 ? undefined : 'blur(' + (1-p)*4 + 'px)',
  };
}
