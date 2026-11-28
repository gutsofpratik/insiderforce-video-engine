"""Compile narration and explicit visual events into varied, anchored preset cues."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import math

ROOT=Path(__file__).resolve().parents[1]
PROFILES={'motion':(0,0,.30),'clean':(0,0,.22),'silent':(0,0,0),'minimal':(.045,.10,.13),'balanced':(.070,.14,.17),'rich':(.095,.17,.21)}


def compile_cues(words:list[dict],events:list[dict],library:dict,output_dir:Path,library_dir:Path,fps=30,profile='clean'):
    if profile not in PROFILES:raise ValueError('Unknown sound density profile')
    quiet,strong,action=PROFILES[profile];families={}
    for asset in library['assets']:families.setdefault(asset['family'],[]).append(asset)
    index={};cues=[];skipped=[]
    def add(family,event,gain,purpose,visual_id,selected=None):
        options=families.get(family)
        if not options and selected is None:raise ValueError(f'Missing sound family {family}')
        i=index.get(family,0);index[family]=i+1;asset=selected or options[i%len(options)]
        if not math.isfinite(gain) or gain<0:raise ValueError('Effect gain must be finite and nonnegative')
        authored_anchor = asset.get('sync_anchor_ms')
        cues.append({'asset':os.path.relpath(library_dir/asset['file'],output_dir),'asset_id':asset['id'],'family':family,'event_frame':event,'anchor':'sync' if authored_anchor is not None else 'peak','anchor_ms':authored_anchor if authored_anchor is not None else asset['peak_anchor_ms'],'gain':round(gain*(.94+.04*(i%3)),4),'purpose':purpose,'visual_id':visual_id})
    if profile in {'motion','clean','silent'}:
        accepted=[]
        if profile!='silent':
            spacing = round(fps * (.16 if profile == 'motion' else .4))
            for event in sorted(events,key=lambda e:(-e.get('priority',0),e['event_frame'])):
                if event.get('sound')=='silent':continue
                at=event['event_frame'];gain=event.get('gain',action)
                if not isinstance(at,(int,float)) or not math.isfinite(at) or at<0:raise ValueError('Invalid sound event frame')
                if gain>.5:raise ValueError('Clean-profile effects must stay at or below 0.5 gain; balance against narration')
                duplicate=next((old for old in accepted if old['id']==event['id'] or abs(old['event_frame']-at)<spacing and not (event.get('allow_overlap',False) or old.get('allow_overlap',False))),None)
                if duplicate:skipped.append({'id':event['id'],'reason':'Duplicate or crowded audio event','kept':duplicate['id']});continue
                accepted.append(event)
            for event in sorted(accepted,key=lambda e:e['event_frame']):
                if event.get('asset_id'):
                    match=next((asset for asset in library['assets'] if asset['id']==event['asset_id']),None)
                    if not match:raise ValueError(f"Unknown selected sound {event['asset_id']}")
                    add(match['family'],event['event_frame'],event.get('gain',action),event['purpose'],event['id'],selected=match)
                else:add(event['sound_family'],event['event_frame'],event.get('gain',action),event['purpose'],event['id'])
        return {'fps':fps,'profile':profile,'description':'Movement, contact, reveal and editorial cues. Crowded events are omitted.','cues':cues,'skipped':skipped}
    for i,word in enumerate(words):
        # Editorial intent comes from the script map, not a topic-specific keyword list.
        accent=bool(word.get('accent',False));effect=word.get('effect','')
        if profile=='minimal' and not accent:continue
        if word.get('sound')!='silent':add(word.get('sound_family','word_pop' if accent else 'word_tick'),word['startFrame'],strong if accent else quiet,'Text arrives on the spoken word',f'caption-word-{i}')
        if effect=='pill':add('pill_swipe',word['startFrame']+4,quiet*.8,'Dark emphasis sweep resolves',f'caption-pill-{i}')
        if effect=='underline':add('underline_write',word['startFrame']+6,quiet*.8,'Underline draws below the stressed word',f'caption-underline-{i}')
    for event in events:add(event['sound_family'],event['event_frame'],event.get('gain',action),event['purpose'],event['id'])
    cues.sort(key=lambda c:c['event_frame'])
    return {'fps':fps,'profile':profile,'description':'Varied text micro-cues plus explicit visual-action cues; sound count follows the edit, not a channel density claim.','cues':cues}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--timing',type=Path,required=True);p.add_argument('--events',type=Path,required=True);p.add_argument('--library',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--profile',choices=list(PROFILES),default='clean');args=p.parse_args()
    words=json.loads(args.timing.read_text(encoding='utf-8'));events=json.loads(args.events.read_text(encoding='utf-8'));library=json.loads(args.library.read_text(encoding='utf-8'))
    result=compile_cues(words['words'],events['events'],library,args.out.parent,args.library.parent,words.get('fps',30),args.profile);args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2),encoding='utf-8');print(f"{len(result['cues'])} anchored cues")


if __name__=='__main__':main()
