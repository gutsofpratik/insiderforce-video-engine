import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {ease} from './AdvancedMotionMath';
import catalog from './editorialPresets.catalog.json';

const ink = '#192526';
const teal = '#28534d';
const copper = '#ad624d';
const paper = '#e5ebe5';
const number = (i: number) => String(i + 1).padStart(2, '0');
const panel: React.CSSProperties = {background: paper, border: '1px solid #bac8bc', borderRadius: 20, padding: '28px 34px'};
const badge: React.CSSProperties = {fontSize: 27, fontWeight: 760, letterSpacing: 2, color: teal, marginBottom: 14};
const centered: React.CSSProperties = {textAlign: 'center'};
const lift = (p: number, distance = 42): React.CSSProperties => ({opacity: p, transform: 'translateY(' + distance*(1-p) + 'px)'});

export const EditorialMotion: React.FC<{preset: string; headline: string; items: string[]}> = ({preset, headline, items}) => {
  const currentFrame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const frame = currentFrame * 30 / fps;
  const arrive = (i: number, duration = 8) =>
    ease(frame, catalog.first_item_frame + i * catalog.item_step_frames - 3, duration);

  let body: React.ReactNode;
  switch (preset) {
    case 'prompt-stack':
      body = <div style={{display: 'grid', gap: 12}}>
        {items.map((item, i) => {
          const p = arrive(i);
          return <div key={i} style={{...panel, ...lift(p), marginLeft: i*21, display: 'flex', gap: 24,
            boxShadow: '0 10px 20px #142b2916', transform: 'translateX(' + (i%2 ? 95 : -95)*(1-p) + 'px)'}}>
            <span style={{...badge, margin: 0, alignSelf: 'center'}}>{number(i)}</span>{item}
          </div>;
        })}
      </div>;
      break;
    case 'reframe-cut': {
      const strike = arrive(1, 6);
      body = <div style={{display: 'grid', gap: 24}}>
        <div style={{...panel, ...lift(arrive(0)), display: 'flex', gap: 20, color: '#4b5351'}}>
          <span style={{...badge, color: copper, alignSelf: 'center', margin: 0}}>01</span>
          <span style={{position: 'relative'}}>{items[0]}<span style={{position: 'absolute', left: 0, top: '52%', width: 100*strike+'%', height: 5, background: copper}}/></span>
        </div>
        <div style={{...panel, ...lift(arrive(1)), clipPath: 'inset(0 ' + 100*(1-strike) + '% 0 0)', borderLeft: '10px solid '+teal}}>{items[1]}</div>
      </div>;
      break;
    }
    case 'workflow-rail':
      body = <div style={{position: 'relative', display: 'grid', gap: 16}}>
        <div style={{position: 'absolute', left: 34, top: 54, bottom: 54, width: 4, background: teal,
          transform: 'scaleY(' + arrive(items.length-1, 6) + ')', transformOrigin: 'top'}}/>
        {items.map((item, i) => <div key={i} style={{...lift(arrive(i), 28), display: 'flex', alignItems: 'center', gap: 30, minHeight: 103}}>
          <span style={{display: 'grid', placeItems: 'center', flex: '0 0 72px', height: 72, borderRadius: '50%', color: '#fff', background: teal, fontSize: 27}}>{number(i)}</span>
          <span>{item}</span>
        </div>)}
      </div>;
      break;
    case 'comparison-fold':
      body = <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, perspective: 1250}}>
        {items.map((item, i) => <div key={i} style={{...panel, ...centered, minHeight: 270, opacity: arrive(i),
          display: 'grid', alignContent: 'center', transform: 'rotateY(' + (i ? -1 : 1)*75*(1-arrive(i)) + 'deg)',
          transformOrigin: i ? 'left' : 'right', background: i ? '#d4e5dc' : '#e8e3db'}}>
          <div style={badge}>{number(i)}</div>{item}
        </div>)}
      </div>;
      break;
    case 'checklist-stamp':
      body = <div style={{display: 'grid', gap: 14}}>
        {items.map((item, i) => <div key={i} style={{...panel, ...lift(arrive(i), 22), display: 'flex', gap: 24, alignItems: 'center'}}>
          <svg width="48" height="48" viewBox="0 0 48 48" style={{flexShrink: 0}} aria-hidden>
            <rect x="2" y="2" width="44" height="44" rx="11" fill={teal}/>
            <path d="M12 24l8 8 16-17" fill="none" stroke="#fff" strokeWidth="4.5" strokeLinecap="round" strokeLinejoin="round"
              pathLength="1" strokeDasharray="1" strokeDashoffset={1-arrive(i, 6)}/>
          </svg>{item}
        </div>)}
      </div>;
      break;
    case 'input-output':
      body = <div style={{...centered, display: 'grid', justifyItems: 'stretch', gap: 11}}>
        <div style={{...panel, ...lift(arrive(0))}}><div style={badge}>INPUT</div>{items[0]}</div>
        <svg width="64" height="92" viewBox="0 0 64 92" style={{margin: 'auto'}} aria-hidden>
          <path d="M32 6v74m-16-16 16 16 16-16" fill="none" stroke={teal} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"
            pathLength="1" strokeDasharray="1" strokeDashoffset={1-ease(frame, 8, 8)}/>
        </svg>
        <div style={{...panel, ...lift(arrive(1)), background: '#cee4d7'}}><div style={badge}>OUTPUT</div>{items[1]}</div>
      </div>;
      break;
    case 'signal-steps':
      body = <div style={{display: 'grid', gap: 15}}>
        {items.map((item, i) => <div key={i} style={{...lift(arrive(i), 26), display: 'flex', alignItems: 'center', gap: 23, minHeight: 86}}>
          <span style={{minWidth: 91+i*20, overflow: 'hidden', ...badge, margin: 0, background: teal, color: '#fff', borderRadius: 8,
            padding: '15px 19px', clipPath: 'inset(0 ' + 100*(1-arrive(i)) + '% 0 0)'}}>{number(i)}</span>{item}
        </div>)}
      </div>;
      break;
    case 'definition-lockup':
      body = <div style={{...centered, ...panel, position: 'relative', background: '#dce9df', padding: '46px 35px'}}>
        <div style={{...lift(arrive(0), 25), fontSize: 65, fontWeight: 780, lineHeight: 1.02}}>{items[0]}</div>
        <div style={{height: 4, background: copper, margin: '22px auto', width: 144, transform: 'scaleX(' + arrive(1, 5) + ')'}}/>
        <div style={{...lift(arrive(1), 17), color: teal}}>{items[1]}</div>
      </div>;
      break;
    case 'decision-fork':
      body = <div style={{...centered, display: 'grid', gridTemplateColumns: '1fr 1fr'}}>
        <div style={{...panel, ...lift(arrive(0)), gridColumn: 'span 2', margin: '0 74px', background: teal, color: '#fff'}}>{items[0]}</div>
        <svg width="100%" height="127" viewBox="0 0 860 127" preserveAspectRatio="none" style={{gridColumn: 'span 2'}} aria-hidden>
          <path d="M430 0v38q0 25-25 25H240q-25 0-25 25v39 M430 0v38q0 25 25 25h165q25 0 25 25v39"
            fill="none" stroke={teal} strokeWidth="4" pathLength="1" strokeDasharray="1" strokeDashoffset={1-ease(frame, 7, 13)}/>
        </svg>
        {items.slice(1).map((item, i) => <div key={i} style={{...panel, ...lift(arrive(i+1), 20), margin: '0 9px', alignContent: 'center'}}>{item}</div>)}
      </div>;
      break;
    case 'concept-orbit':
      body = <div style={{...centered, position: 'relative', minHeight: 540}}>
        <svg viewBox="0 0 864 540" width="100%" height="540" aria-hidden style={{position: 'absolute', inset: 0}}>
          <ellipse cx="432" cy="255" rx="352" ry="183" fill="none" stroke="#aabfb4" strokeWidth="3"
            pathLength="1" strokeDasharray="1" strokeDashoffset={1-ease(frame, 6, 15)}/>
          <path d="M144 103Q278 158 432 255T720 412" fill="none" stroke={teal} strokeWidth="4"
            pathLength="1" strokeDasharray="1" strokeDashoffset={1-ease(frame, 8, 17)}/>
        </svg>
        <div style={{...panel, ...lift(arrive(0)), position: 'absolute', left: 183, right: 183, top: 186, background: teal, color: 'white'}}>{items[0]}</div>
        {items.slice(1).map((item, i) => <div key={i} style={{...panel, ...lift(arrive(i+1), 20), position: 'absolute',
          ...(i ? {right: 0, top: 355} : {left: 0, top: 0}), width: 340, padding: '20px 24px', fontSize: 32}}>{item}</div>)}
      </div>;
      break;
    case 'rule-spotlight': {
      const p = arrive(0, 8);
      body = <div style={{...centered, ...panel, padding: '43px 30px'}}>
        <div style={{position: 'relative', isolation: 'isolate', maxWidth: 760, margin: 'auto', fontSize: 66, color: '#fff', padding: '16px 28px',
          clipPath: 'inset(0 '+100*(1-p)+'% 0 0)', background: teal, borderRadius: 14}}>{items[0]}</div>
        <div style={{...lift(arrive(1), 18), marginTop: 28, color: teal}}>{items[1]}</div>
      </div>;
      break;
    }
    case 'tradeoff-balance': {
      const tilt = (8*arrive(0)-14*arrive(1)+6*ease(frame, 15, 12));
      body = <div style={{...centered, position: 'relative', paddingTop: 14}}>
        <svg width="148" height="142" viewBox="0 0 148 142" aria-hidden style={{position: 'absolute', top: 242, left: 'calc(50% - 74px)'}}>
          <path d="M74 9 135 126H13Z" fill={teal} opacity={ease(frame, 3, 8)}/>
          <circle cx="74" cy="32" r="9" fill="#ecf3ed"/>
        </svg>
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 68, padding: '0 23px 18px',
          borderBottom: '9px solid '+teal, transform: 'rotate('+tilt+'deg)', transformOrigin: '50% 100%',
          opacity: ease(frame, 0, 8)}}>
          {items.map((item, i) => <div key={i} style={{...panel, ...lift(arrive(i)), height: 212, alignContent: 'center'}}>{item}</div>)}
        </div>
      </div>;
      break;
    }
    default:
      throw new Error('Unknown editorial motion ' + preset);
  }
  return <div style={{position: 'absolute', top: 363, left: 106, right: 106, color: ink,
    fontSize: 43, letterSpacing: -1.15, lineHeight: 1.1, fontWeight: 650, overflowWrap: 'anywhere'}}>
    <div style={{...lift(ease(frame, 0, 8), 30), ...centered, fontSize: 82, fontWeight: 810, letterSpacing: -3.8,
      lineHeight: 1.02, marginBottom: 58}}>{headline}</div>
    {body}
  </div>;
};
