import React, {useEffect, useId, useState} from 'react';
import {
  AbsoluteFill,
  cancelRender,
  continueRender,
  delayRender,
  Easing,
  Img,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { loadFont } from '@remotion/google-fonts/Inter';
import {layoutWords, TEXT_WEIGHTS, wordTracking, openProgress, TextLayoutMode} from './TextLayout';
import {samplePreset} from './PresetMath';

const interRegular = loadFont('normal', {
  weights: ['400', '500', '600', '700', '800'],
  subsets: ['latin'],
});
const interItalic = loadFont('italic', {
  weights: ['400', '500', '600', '700', '800'],
  subsets: ['latin'],
});

export const INTER_FONT = interRegular.fontFamily;
export const INTER_ITALIC_FONT = interItalic.fontFamily;

const textWidthCache = new Map<string, number>();
let measureCtx: CanvasRenderingContext2D | null = null;

export function measureWordPx(
  text: string,
  fontWeight: number,
  italic: boolean,
  fontSize: number,
  letterSpacingEm: number
): number {
  if (!text) return 0;
  const key = `${text}|${fontWeight}|${italic ? 1 : 0}|${fontSize}|${letterSpacingEm}`;
  const cached = textWidthCache.get(key);
  if (cached !== undefined) return cached;

  let width = text.length * fontSize * 0.56;
  if (typeof document !== 'undefined') {
    if (!measureCtx) {
      const c = document.createElement('canvas');
      measureCtx = c.getContext('2d');
    }
    if (measureCtx) {
      const family = italic ? INTER_ITALIC_FONT : INTER_FONT;
      measureCtx.font = `${italic ? 'italic ' : ''}${fontWeight} ${fontSize}px ${family}`;
      const raw = measureCtx.measureText(text).width;
      const trackingAdjust = Math.max(0, text.length - 1) * (letterSpacingEm * fontSize);
      width = Math.max(4, raw + trackingAdjust);
    }
  }
  textWidthCache.set(key, width);
  return width;
}

/** Wait for the exact measured fonts; fallback metrics are never cached as final geometry. */
export function useMeasuredFonts() {
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender('Loading typography measurement fonts'));
  useEffect(() => {
    let mounted = true;
    Promise.all([interRegular.waitUntilDone(), interItalic.waitUntilDone()])
      .then(() => {if (mounted) {textWidthCache.clear(); setReady(true); continueRender(handle);}})
      .catch(cancelRender);
    return () => {mounted = false; continueRender(handle);};
  }, [handle]);
  return ready;
}

/** True axis-specific Gaussian blur. Presets are implementation choices, not recovered physics. */
export const DirectionalMotionBlur: React.FC<{
  blurX?: number; blurY?: number; children: React.ReactNode;
}> = ({blurX = 0, blurY = 0, children}) => {
  const filterId = `motion-${useId().replace(/[^a-zA-Z0-9_-]/g, '')}`;
  const bx = Math.max(0, Math.min(24, blurX));
  const by = Math.max(0, Math.min(24, blurY));
  const active = bx > 0.05 || by > 0.05;
  return <div style={{filter: active ? `url(#${filterId})` : undefined}}>
    <svg width="0" height="0" aria-hidden style={{position: 'absolute', pointerEvents: 'none'}}>
      <defs><filter id={filterId} x="-50%" y="-50%" width="200%" height="200%" colorInterpolationFilters="sRGB">
        <feGaussianBlur stdDeviation={`${bx} ${by}`} />
      </filter></defs>
    </svg>
    {children}
  </div>;
};

/** Studio canvas (#F2F2F2/#ECECEC) + subtle dashed-square/dot architectural grid + watermark. */
export const StudioCanvas: React.FC<{
  backgroundColor?: string;
  gridType?: 'arch-dots' | 'plus' | 'none';
  watermark?: string;
  gridSpacing?: number;
  gridOpacity?: number;
  gridCenter?: [number, number];
  gridDrift?: number;
  children: React.ReactNode;
}> = ({
  backgroundColor = '#F2F2F2',
  gridType = 'none',
  watermark = '',
  gridSpacing = 120,
  gridOpacity = 0.65,
  gridCenter = [50, 48],
  gridDrift = 0,
  children,
}) => {
  const frame = useCurrentFrame();
  const archGridSvg = `url("data:image/svg+xml,%3Csvg width='64' height='64' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M64 0H0v64' fill='none' stroke='%23E3E3E7' stroke-width='1' stroke-dasharray='3 4'/%3E%3Ccircle cx='0' cy='0' r='1.8' fill='%23CCCCD2'/%3E%3C/svg%3E")`;
  const plusGridSvg = `url("data:image/svg+xml,%3Csvg width='56' height='56' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M28 23v10M23 28h10' fill='none' stroke='%23D6D6DC' stroke-width='1.2'/%3E%3C/svg%3E")`;

  return (
    <AbsoluteFill
      style={{
        backgroundColor,
        fontFamily: INTER_FONT,
        overflow: 'hidden',
      }}
    >
      {gridType !== 'none' ? (
        <>
          <AbsoluteFill
            style={{
              backgroundImage: gridType === 'plus' ? plusGridSvg : archGridSvg,
              backgroundSize: `${gridSpacing}px ${gridSpacing}px`,
              backgroundPosition: `0 ${frame * gridDrift}px`,
              opacity: gridOpacity,
              maskImage: `radial-gradient(ellipse 62% 44% at ${gridCenter[0]}% ${gridCenter[1]}%, black 20%, transparent 100%)`,
            }}
          />
          <AbsoluteFill
            style={{
              pointerEvents: 'none',
              background: `radial-gradient(ellipse 78% 72% at 50% 48%, rgba(242,242,242,0) 45%, ${backgroundColor} 100%)`,
            }}
          />
        </>
      ) : null}

      {children}

      {watermark ? (
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            top: 1585,
            textAlign: 'center',
            fontSize: 27,
            fontWeight: 500,
            letterSpacing: '-0.02em',
            color: '#ACACB4',
            pointerEvents: 'none',
          }}
        >
          {watermark}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/**
 * Configurable defocus / vertical transport transition presets:
 * - lens-blur: defocus, opacity, depth; timing is chosen per edit.
 * - slide-up: vertical transport with velocity-coupled axis blur.
 */
export const BlurVignetteScene: React.FC<{
  durationInFrames: number;
  fadeInFrames?: number;
  fadeOutFrames?: number;
  enterMode?: 'lens-blur' | 'slide-up';
  exitMode?: 'lens-blur' | 'slide-up';
  children: React.ReactNode;
}> = ({
  durationInFrames,
  fadeInFrames = 7,
  fadeOutFrames = 7,
  enterMode = 'lens-blur',
  exitMode = 'lens-blur',
  children,
}) => {
  const frame = useCurrentFrame();

  const stateAt = (f: number) => {
    const inT =
      fadeInFrames > 0
        ? interpolate(f, [0, fadeInFrames], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })
        : 1;
    const outT =
      fadeOutFrames > 0
        ? interpolate(f, [durationInFrames - fadeOutFrames, durationInFrames], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          })
        : 0;

    let ty = 0;
    let sc = 1;
    let blur = 0;
    let op = 1;
    let vig = 0;

    if (inT < 1) {
      const eased = Easing.out(Easing.cubic)(inT);
      if (enterMode === 'slide-up') {
        ty += (1 - eased) * 580;
        sc *= interpolate(eased, [0, 1], [0.96, 1]);
        op *= interpolate(inT, [0, 0.28, 1], [0, 0.85, 1]);
        vig += (1 - inT) * 0.16;
      } else {
        blur += (1 - Easing.out(Easing.quad)(inT)) * 16;
        sc *= interpolate(eased, [0, 1], [1.06, 1]);
        op *= interpolate(inT, [0, 0.3, 1], [0, 0.72, 1]);
        vig += (1 - inT) * 0.32;
      }
    }

    if (outT > 0) {
      const easedOut = Easing.in(Easing.cubic)(outT);
      if (exitMode === 'slide-up') {
        ty -= easedOut * 620;
        sc *= interpolate(easedOut, [0, 1], [1, 0.95]);
        op *= interpolate(outT, [0, 0.65, 1], [1, 0.85, 0]);
        vig += outT * 0.16;
      } else {
        blur += Easing.out(Easing.quad)(outT) * 16;
        sc *= interpolate(outT, [0, 1], [1, 0.92]);
        op *= interpolate(outT, [0, 0.62, 1], [1, 0.82, 0]);
        vig += interpolate(outT, [0, 0.8, 1], [0, 0.32, 0.36]);
      }
    }

    return { ty, sc, blur, op, vig };
  };

  const cur = stateAt(frame);
  const prev = stateAt(frame - 1);
  const whipBlurY =
    (enterMode === 'slide-up' && frame < fadeInFrames) ||
    (exitMode === 'slide-up' && frame > durationInFrames - fadeOutFrames)
      ? Math.min(12, Math.abs(cur.ty - prev.ty) * 0.12)
      : 0;

  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          opacity: cur.op,
          filter: cur.blur > 0.25 ? `blur(${cur.blur.toFixed(1)}px)` : undefined,
          transform: `translate3d(0, ${cur.ty.toFixed(2)}px, 0) scale(${cur.sc.toFixed(4)})`,
          willChange: 'transform, opacity',
          backfaceVisibility: 'hidden',
        }}
      >
        <DirectionalMotionBlur blurY={whipBlurY}>
          <div style={{ width: 1080, height: 1920, position: 'relative' }}>{children}</div>
        </DirectionalMotionBlur>
      </AbsoluteFill>
      {cur.vig > 0.005 ? (
        <AbsoluteFill
          style={{
            pointerEvents: 'none',
            opacity: Math.min(1, cur.vig),
            background:
              'radial-gradient(circle at 50% 46%, rgba(0,0,0,0) 34%, rgba(0,0,0,1) 100%)',
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};

/**
 * Thick beveled white frame + deep directional bottom-right studio shadow + velocity-coupled
 * vertical directional motion blur during high-speed spring entry.
 */
export const BeveledMediaFrame: React.FC<{
  enterFrame?: number;
  width?: number;
  borderWidth?: number;
  borderRadius?: number;
  drift?: boolean;
  children: React.ReactNode;
}> = ({
  enterFrame = 0,
  width = 880,
  borderWidth = 10,
  borderRadius = 24,
  drift = true,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = Math.max(0, frame - enterFrame);
  const prevLocal = Math.max(0, local - 1);

  const springCfg = { damping: 17, stiffness: 225, mass: 0.76 };
  const s = spring({ fps, frame: local, config: springCfg });
  const sPrev = spring({ fps, frame: prevLocal, config: springCfg });

  const y = interpolate(s, [0, 1], [54, 0]);
  const yPrev = interpolate(sPrev, [0, 1], [54, 0]);
  const vy = Math.abs(y - yPrev);
  const blurY = local > 0 && local < 10 ? Math.min(9, vy * 0.55) : 0;

  const scale =
    interpolate(s, [0, 1], [0.925, 1]) * (drift ? 1 + Math.min(0.022, local * 0.00028) : 1);
  const opacity = interpolate(local, [0, 3], [0, 1], { extrapolateRight: 'clamp' });

  return (
    <DirectionalMotionBlur blurY={blurY}>
      <div
        style={{
          width,
          padding: borderWidth,
          borderRadius,
          backgroundColor: '#FFFFFF',
          border: '1.5px solid #D9DBE2',
          boxShadow:
            '18px 26px 52px -8px rgba(16, 18, 28, 0.20), 6px 10px 20px -4px rgba(16, 18, 28, 0.10)',
          opacity,
          transform: `translate3d(0, ${y.toFixed(2)}px, 0) scale(${scale.toFixed(4)})`,
          willChange: 'transform, opacity',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            borderRadius: Math.max(8, borderRadius - borderWidth + 2),
            overflow: 'hidden',
            backgroundColor: '#0D1017',
          }}
        >
          {children}
        </div>
      </div>
    </DirectionalMotionBlur>
  );
};

export interface KineticWord {
  text: string;
  startFrame: number;
  weight?: 'regular' | 'medium' | 'semibold' | 'bold' | 'heavy';
  italic?: boolean;
  muted?: boolean;
  size?: number;
  underline?: boolean;
  highlightPill?: boolean;
  highlightSweep?: boolean;
  highlightSweepColor?: string;
  highlightSweepTextColor?: string;
  lineBreakAfter?: boolean;
  motionPreset?: 'word-lift' | 'word-punch';
}

export type KineticWordProps = KineticWord;

/** Measured word layout: reserved editorial positions or frame-deterministic phrase reflow. */
export const KineticWordFlow: React.FC<{
  words: KineticWord[] | KineticWord[][];
  top?: number; baseSize?: number; maxWidth?: number;
  layout?: TextLayoutMode; verticalAnchor?: 'top' | 'center';
  align?: 'left' | 'center' | 'right'; lineGap?: number; gapEm?: number;
}> = ({words, top = 1075, baseSize = 64, maxWidth = 880, layout = 'reflow',
  verticalAnchor = 'top', align = 'center', lineGap = 12, gapEm = 0.26}) => {
  const frame = useCurrentFrame();
  const ready = useMeasuredFonts();
  if (!ready) return null;
  const geometry = layoutWords(words, {frame, maxWidth, baseSize, mode: layout, lineGap, gapEm,
    measure: (word, size) => measureWordPx(word.text, TEXT_WEIGHTS[word.weight ?? 'medium'], Boolean(word.italic), size, wordTracking(size))});
  let cursorY = verticalAnchor === 'center' ? -geometry.totalHeight / 2 : 0;
  return <div style={{position: 'absolute', top, left: (1080 - maxWidth) / 2, width: maxWidth, height: geometry.totalHeight}}>
    {geometry.rows.map((row, li) => {
      if (li) cursorY += lineGap * row.progress;
      const rowY = cursorY;
      cursorY += row.height * row.progress;
      const rowX = align === 'left' ? 0 : align === 'right' ? maxWidth - row.width : (maxWidth - row.width) / 2;
      return <div key={li} style={{position: 'absolute', left: rowX, top: rowY,
        display: 'flex', alignItems: 'baseline', transform: `scale(${row.scale})`, transformOrigin: 'left top',
        height: row.height / row.scale * row.progress, overflow: row.progress < 1 ? 'hidden' : 'visible',
        opacity: row.progress > 0 ? 1 : 0}}>
        {row.slots.map(({word: w, size, rawWidth, width, gap}, wi) => {
          const local = frame - w.startFrame;
          const motion = samplePreset(w.motionPreset ?? 'word-lift', frame, w.startFrame);
          const enter = openProgress(frame, w.startFrame);
          const dry = openProgress(frame, w.startFrame + 1, 6);
          const pill = Boolean(w.highlightPill || w.highlightSweep);
          const ink = w.highlightPill ? [255,255,255] : w.muted ? [102,102,110] : [20,20,24];
          const startInk = w.highlightPill ? [230,230,236] : [162,162,170];
          const color = `rgb(${ink.map((v, i) => Math.round(startInk[i] + (v - startInk[i]) * dry)).join(',')})`;
          const textStyle: React.CSSProperties = {fontFamily: w.italic ? INTER_ITALIC_FONT : INTER_FONT,
            fontStyle: w.italic ? 'italic' : 'normal', fontWeight: TEXT_WEIGHTS[w.weight ?? 'medium'],
            fontSize: size, letterSpacing: `${wordTracking(size)}em`, lineHeight: 1.12, whiteSpace: 'nowrap'};
          return <span key={wi} style={{display: 'inline-flex', flex: '0 0 auto', width, marginRight: gap,
            opacity: local < 0 ? 0 : Math.min(1, local / 2.5), pointerEvents: 'none'}}>
            <span style={{...textStyle, position: 'relative', flexShrink: 0, boxSizing: 'border-box', width: rawWidth,
              display: 'inline-block', color, padding: pill ? '4px 14px 6px' : undefined,
              background: w.highlightPill ? '#141416' : undefined, borderRadius: pill ? 14 : undefined,
              transform: `translateY(${motion.y}px) scale(${motion.scale})`, transformOrigin: 'left bottom'}}>
              {w.text}
              {w.highlightSweep ? <span style={{position: 'absolute', inset: 0, borderRadius: 14,
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                clipPath: `inset(0 ${(1 - openProgress(frame, w.startFrame, 8)) * 100}% 0 0 round 14px)`,
                background: w.highlightSweepColor ?? '#141416', color: w.highlightSweepTextColor ?? '#fff'}}>{w.text}</span> : null}
              {w.underline ? <svg viewBox="0 0 200 18" preserveAspectRatio="none" style={{position: 'absolute', left: 0, bottom: -8, width: '100%', height: 13, overflow: 'visible'}}>
                <path d="M2 12 Q95 2 198 10" fill="none" stroke="#141416" strokeWidth={4.5} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - openProgress(frame, w.startFrame + 3, 7)} />
              </svg> : null}
            </span>
          </span>;
        })}
      </div>;
    })}
  </div>;
};

/** Authentic bullet row paired with REAL fetched official SVG/PNG brand icons + velocity blur. */
export const RealIconBulletRow: React.FC<{
  iconSrc: string;
  label: string;
  startFrame: number;
}> = ({ iconSrc, label, startFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = Math.max(0, frame - startFrame);
  if (frame < startFrame) return null;

  const springCfg = { damping: 17, stiffness: 235, mass: 0.72 };
  const s = spring({ fps, frame: local, config: springCfg });
  const sPrev = spring({ fps, frame: Math.max(0, local - 1), config: springCfg });

  const dy = interpolate(s, [0, 1], [26, 0]);
  const dyPrev = interpolate(sPrev, [0, 1], [26, 0]);
  const blurY = local > 0 && local < 6 ? Math.min(6.5, Math.abs(dy - dyPrev) * 0.55) : 0;
  const opacity = interpolate(local, [0, 3], [0, 1], { extrapolateRight: 'clamp' });

  return (
    <DirectionalMotionBlur blurY={blurY}>
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 24,
          opacity,
          transform: `translateY(${dy.toFixed(2)}px)`,
        }}
      >
        <div
          style={{
            width: 50,
            height: 50,
            borderRadius: 13,
            backgroundColor: '#FFFFFF',
            border: '1px solid #DFDFE5',
            boxShadow: '4px 6px 14px rgba(16, 18, 28, 0.10)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0,
          }}
        >
          <Img src={iconSrc} style={{ width: 29, height: 29, objectFit: 'contain' }} />
        </div>
        <span
          style={{
            fontSize: 44,
            fontWeight: 500,
            letterSpacing: '-0.036em',
            color: '#18181B',
          }}
        >
          {label}
        </span>
      </div>
    </DirectionalMotionBlur>
  );
};

/** Pointer cursor glide with velocity directional motion blur + 4f button depress ripple overlay. */
export const CursorClickOverlay: React.FC<{
  from: [number, number];
  to: [number, number];
  moveStartFrame: number;
  clickFrame: number;
}> = ({ from, to, moveStartFrame, clickFrame }) => {
  const frame = useCurrentFrame();
  const posAt = (f: number) => {
    const u = interpolate(f, [moveStartFrame, clickFrame - 3], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.out(Easing.cubic),
    });
    return {
      x: interpolate(u, [0, 1], [from[0], to[0]]),
      y: interpolate(u, [0, 1], [from[1], to[1]]) - Math.sin(u * Math.PI) * 26,
    };
  };

  const cur = posAt(frame);
  const prev = posAt(frame - 1);
  const blurX = Math.min(6, Math.abs(cur.x - prev.x) * 0.25);
  const blurY = Math.min(6, Math.abs(cur.y - prev.y) * 0.25);

  const clickScale = interpolate(
    frame,
    [clickFrame, clickFrame + 2, clickFrame + 6],
    [1, 0.84, 1],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const rippleProgress = interpolate(frame, [clickFrame, clickFrame + 11], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  if (frame < moveStartFrame - 2) return null;

  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: 0,
        transform: `translate3d(${cur.x.toFixed(1)}px, ${cur.y.toFixed(1)}px, 0)`,
        willChange: 'transform',
        pointerEvents: 'none',
        zIndex: 50,
      }}
    >
      {rippleProgress > 0 && rippleProgress < 1 ? (
        <div
          style={{
            position: 'absolute',
            left: -24,
            top: -24,
            width: 48,
            height: 48,
            borderRadius: 999,
            border: '3px solid #2563EB',
            opacity: 1 - rippleProgress,
            transform: `scale(${0.4 + rippleProgress * 1.4})`,
          }}
        />
      ) : null}
      <DirectionalMotionBlur blurX={blurX} blurY={blurY}>
        <svg
          width="42"
          height="42"
          viewBox="0 0 32 32"
          style={{
            transform: `scale(${clickScale.toFixed(3)})`,
            filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.22))',
          }}
        >
          <path
            d="M6 4 L25 16 L16 18.5 L12 27 Z"
            fill="#111216"
            stroke="#FFFFFF"
            strokeWidth="2.4"
            strokeLinejoin="round"
          />
        </svg>
      </DirectionalMotionBlur>
    </div>
  );
};
