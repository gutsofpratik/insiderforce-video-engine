import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {ease, mix} from './AdvancedMotionMath';
import {land, maskedType, studioMono as mono} from './MonochromeStage';
import catalog from './editorialPresets.catalog.json';

const document: React.CSSProperties = {
  background: 'linear-gradient(158deg, #fff, #ececec)', border: '1px solid #d1d1d1',
  borderRadius: 8, boxShadow: mono.shadow, padding: '21px 29px',
};
const inverted: React.CSSProperties = {
  background: 'linear-gradient(150deg, #252525, #0c0c0c)', color: mono.white,
  border: '1px solid #171717', boxShadow: '0 24px 35px -18px #0009, inset 0 1px #fff3',
};
const center: React.CSSProperties = {textAlign: 'center'};
const serial: React.CSSProperties = {fontSize: 24, fontWeight: 680, fontVariantNumeric: 'tabular-nums', letterSpacing: 1.4};
const number = (i: number) => String(i+1).padStart(2, '0');
const visible = (p: number) => Math.min(1, p * 2.45);
const draw = (p: number) => ({pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1-p});
const track = (p: number) => Math.sin(p*Math.PI) * (1-p);
const rise = (p: number, distance = 62): React.CSSProperties => ({
  opacity: visible(p),
  transform: 'translate3d(0,' + (distance*(1-p)-14*track(p)) + 'px,0)',
  filter: p >= .78 ? undefined : 'blur(' + (1-p)*6 + 'px)',
});

export const EditorialMotion: React.FC<{preset: string; headline: string; items: string[]}> = ({preset, headline, items}) => {
  const currentFrame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const frame = currentFrame * 30 / fps;
  const arrive = (i: number) => land(frame, catalog.first_item_frame + i * catalog.item_step_frames + 1);
  const complete = arrive(items.length - 1);
  const titleSize = headline.length > 33 ? 95 : headline.length > 24 ? 108 : 126;
  let body: React.ReactNode;

  switch (preset) {
    case 'prompt-stack':
      body = <div style={{display:'grid',gap:12,perspective:1500}}>
        {items.map((item,i) => {
          const p = arrive(i);
          return <div key={i} style={{...document,...(i===items.length-1 ? inverted : {}),...rise(p),
            marginLeft:i*22, marginRight:(items.length-1-i)*18, display:'flex',alignItems:'center',gap:25,
            transform:'translate3d('+((i%2 ? 118 : -118)*(1-p))+'px,'+(46*(1-p))+'px,0) rotateX('+(-34*(1-p))+'deg) rotateZ('+((i%2 ? 7 : -7)*(1-p))+'deg)'}}>
            <span style={{...serial,opacity:.62}}>{number(i)}</span>{item}
          </div>;
        })}
      </div>;
      break;
    case 'reframe-cut': {
      const replacement = arrive(1);
      body = <div style={{...center,display:'grid',justifyItems:'center',gap:42}}>
        <div style={{...maskedType(arrive(0)),position:'relative',fontSize:51,fontWeight:540,color:mono.secondary}}>
          {items[0]}<span style={{position:'absolute',left:0,right:0,top:'51%',height:4,background:mono.ink,
            transformOrigin:'left',transform:'scaleX('+replacement+')'}}/>
        </div>
        <div style={{...document,...inverted,...rise(replacement,30),padding:'24px 38px',fontSize:61,letterSpacing:-2.5,
          clipPath:replacement < 1 ? 'inset(-24px '+100*(1-replacement)+'% -70px -20px)' : undefined}}>{items[1]}</div>
      </div>;
      break;
    }
    case 'workflow-rail':
      body = <div style={{position:'relative',display:'grid',gap:18,padding:'0 25px'}}>
        <div aria-hidden style={{position:'absolute',left:64,top:50,bottom:50,width:3,background:mono.ink,
          transform:'scaleY('+complete+')',transformOrigin:'top'}}/>
        {items.map((item,i) => <div key={i} style={{...rise(arrive(i),25),display:'grid',gridTemplateColumns:'78px 1fr',
          alignItems:'center',gap:31,minHeight:90}}>
          <span style={{...document,...(i===items.length-1 ? inverted : {}),...serial,display:'grid',placeItems:'center',
            padding:0,height:78,borderRadius:'50%'}}>{number(i)}</span>
          <span style={{borderBottom:i===items.length-1 ? undefined : '1px solid '+mono.hairline,padding:'9px 0 17px'}}>{item}</span>
        </div>)}
      </div>;
      break;
    case 'comparison-fold':
      body = <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:17,perspective:1450}}>
        {items.map((item,i) => {
          const p = arrive(i);
          return <div key={i} style={{...document,...(i ? inverted : {}),...center,minHeight:327,display:'grid',alignContent:'center',
            opacity:visible(p),fontSize:48,transform:'translateZ('+(-80*(1-p))+'px) rotateY('+((i ? -1 : 1)*(80*(1-p)-9*track(p)))+'deg)',
            transformOrigin:i ? 'left' : 'right'}}>
            <div style={{...serial,opacity:.55,marginBottom:21}}>{number(i)}</div>{item}
          </div>;
        })}
      </div>;
      break;
    case 'checklist-stamp':
      body = <div style={{display:'grid',gap:14}}>
        {items.map((item,i) => {
          const p = arrive(i);
          return <div key={i} style={{...maskedType(p,24),display:'flex',gap:28,alignItems:'center',fontSize:48,
            borderBottom:'2px solid '+mono.hairline,padding:'9px 14px 19px',minHeight:84}}>
            <svg width="57" height="57" viewBox="0 0 48 48" aria-hidden style={{flexShrink:0,overflow:'visible',
              transform:'scale('+mix(1.45,1,p)+') rotate('+(-14*(1-p))+'deg)',filter:'drop-shadow(0 5px 5px #0003)'}}>
              <rect x="2" y="2" width="44" height="44" rx="7" fill={mono.ink}/>
              <path d="M12 24l8 8 16-17" stroke={mono.white} fill="none" strokeWidth="4" strokeLinecap="round"
                strokeLinejoin="round" {...draw(ease(frame,catalog.first_item_frame+i*catalog.item_step_frames-1,9))}/>
            </svg>{item}
          </div>;
        })}
      </div>;
      break;
    case 'input-output':
      body = <div style={{...center,display:'grid',gap:7,margin:'0 71px'}}>
        <div style={{...document,...rise(arrive(0))}}><div style={{...serial,opacity:.58,marginBottom:10}}>INPUT</div>{items[0]}</div>
        <svg width="64" height="88" viewBox="0 0 64 88" style={{margin:'auto'}} aria-hidden>
          <path d="M32 6v70m-16-16 16 16 16-16" fill="none" stroke={mono.ink} strokeWidth="4" strokeLinecap="round"
            strokeLinejoin="round" {...draw(ease(frame,7,10))}/>
        </svg>
        <div style={{...document,...inverted,...rise(arrive(1))}}><div style={{...serial,opacity:.64,marginBottom:10}}>OUTPUT</div>{items[1]}</div>
      </div>;
      break;
    case 'signal-steps':
      body = <div style={{display:'grid',gap:14}}>
        {items.map((item,i) => {
          const p = arrive(i);
          return <div key={i} style={{...maskedType(p,35),display:'grid',gridTemplateColumns:'72px 1fr',alignItems:'center',gap:22,
            padding:'12px 0 15px',minHeight:82,borderBottom:'1px solid '+mono.hairline}}>
            <span style={{...serial,...inverted,padding:'12px 0',textAlign:'center',borderRadius:3}}>{number(i)}</span>{item}
          </div>;
        })}
      </div>;
      break;
    case 'definition-lockup':
      body = <div style={{...center,position:'relative',display:'grid',justifyItems:'center',gap:29}}>
        <div style={{...document,...inverted,...rise(arrive(0)),fontSize:77,lineHeight:1.01,padding:'25px 36px',
          transform:'scale('+mix(.86,1,arrive(0))+') translateY('+65*(1-arrive(0))+'px)'}}>{items[0]}</div>
        <div style={{width:110,height:3,background:mono.ink,transform:'scaleX('+complete+')'}}/>
        <div style={{...maskedType(complete,24),fontSize:48,fontWeight:520,color:mono.secondary}}>{items[1]}</div>
      </div>;
      break;
    case 'decision-fork':
      body = <div style={{...center,display:'grid',gridTemplateColumns:'1fr 1fr'}}>
        <div style={{...document,...inverted,...rise(arrive(0)),gridColumn:'span 2',margin:'0 65px'}}>{items[0]}</div>
        <svg width="100%" height="129" viewBox="0 0 860 129" preserveAspectRatio="none" style={{gridColumn:'span 2'}} aria-hidden>
          <path d="M430 0v39q0 25-25 25H240q-25 0-25 25v40" fill="none" stroke={mono.ink} strokeWidth="3" {...draw(ease(frame,8,10))}/>
          <path d="M430 0v39q0 25 25 25h165q25 0 25 25v40" fill="none" stroke={mono.ink} strokeWidth="3" {...draw(ease(frame,10,13))}/>
        </svg>
        {items.slice(1).map((item,i) => <div key={i} style={{...document,...rise(arrive(i+1),25),margin:'0 12px',alignContent:'center'}}>{item}</div>)}
      </div>;
      break;
    case 'concept-orbit':
      body = <div style={{...center,position:'relative',height:498}}>
        <svg width="100%" height="498" viewBox="0 0 860 498" aria-hidden style={{position:'absolute',inset:0,overflow:'visible'}}>
          <ellipse cx="430" cy="241" rx="339" ry="131" fill="none" stroke="#a5a5a5" strokeWidth="2.5"
            transform="rotate(22 430 241)" {...draw(ease(frame,3,21))}/>
          <path d="M166 105Q305 153 430 244T686 391" stroke={mono.ink} strokeWidth="3" fill="none" {...draw(ease(frame,8,16))}/>
        </svg>
        <div style={{...document,...inverted,...rise(arrive(0)),position:'absolute',left:184,right:184,top:172}}>{items[0]}</div>
        {items.slice(1).map((item,i) => <div key={i} style={{...document,...rise(arrive(i+1),33),position:'absolute',fontSize:34,
          width:332,...(i ? {right:0,top:341} : {left:0,top:0})}}>{item}</div>)}
      </div>;
      break;
    case 'rule-spotlight':
      body = <div style={{...center,margin:'0 30px'}}>
        <div style={{...document,...inverted,...rise(arrive(0),36),fontSize:66,letterSpacing:-2.4,padding:'23px 26px',
          clipPath:arrive(0)<1 ? 'inset(-15px '+(1-arrive(0))*100+'% -65px -18px)' : undefined}}>{items[0]}</div>
        <div style={{...maskedType(complete,36),borderTop:'2px solid '+mono.hairline,padding:'26px 20px 0',margin:'34px auto 0',
          fontSize:49,fontWeight:530}}>{items[1]}</div>
      </div>;
      break;
    case 'tradeoff-balance': {
      const tilt = 7*arrive(0)-13*arrive(1)+6*ease(frame,15,16);
      body = <div style={{...center,position:'relative',height:391}}>
        <svg width="148" height="150" viewBox="0 0 148 150" aria-hidden style={{position:'absolute',top:244,left:'calc(50% - 74px)',filter:'drop-shadow(0 8px 9px #0004)'}}>
          <path d="M74 5 135 135H13Z" fill={mono.ink} opacity={ease(frame,3,10)}/>
          <circle cx="74" cy="35" r="8" fill={mono.white} opacity={ease(frame,9,8)}/>
        </svg>
        <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:85,padding:'0 20px 16px',
          opacity:ease(frame,2,8),borderBottom:'9px solid '+mono.ink,transform:'rotate('+tilt+'deg)',transformOrigin:'50% 100%'}}>
          {items.map((item,i) => <div key={i} style={{...document,...(i ? inverted : {}),...rise(arrive(i)),minHeight:237,alignContent:'center'}}>{item}</div>)}
        </div>
      </div>;
      break;
    }
    default:
      throw new Error('Unknown editorial motion '+preset);
  }

  return <div style={{position:'absolute',top:329,left:100,right:100,color:mono.ink,
    fontSize:44,fontWeight:665,letterSpacing:-1.5,lineHeight:1.08,overflowWrap:'anywhere'}}>
    <div style={{...center,...maskedType(land(frame,5),67),fontSize:titleSize,fontWeight:840,letterSpacing:-.053*titleSize,
      lineHeight:.96,textWrap:'balance',marginBottom:68}}>{headline}</div>
    {body}
  </div>;
};
