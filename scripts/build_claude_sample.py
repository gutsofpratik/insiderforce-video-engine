"""Build a short from actual published Claude resources, with authored motion around them."""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from build_preset_cues import compile_cues

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'remotion-test-v2/public'


def main():
    assets_dir=PUBLIC/'sourced_claude';audio_dir=assets_dir/'audio';audio_dir.mkdir(exist_ok=True)
    catalog=json.loads((assets_dir/'assets.json').read_text(encoding='utf-8'))
    script="Claude Code has a desktop workspace. Sessions on the left. A preview, code changes, and a terminal beside the conversation. See the work and review the changes in one place."
    voice=audio_dir/'voiceover.wav';timing=audio_dir/'words.json'
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    if not voice.exists() or not timing.exists():
        subprocess.run([sys.executable,str(ROOT/'.agents/skills/insiderforce-audio-design/scripts/generate_voiceover.py'),'--text',script,'--out-wav',str(voice),'--out-json',str(timing),'--rate=+15%','--pitch=+0Hz'],check=True)
    words=json.loads(timing.read_text(encoding='utf-8'))
    if words.get('method')!='provider_word_boundaries' or words.get('source_audio_sha256')!=sha(voice):raise ValueError('Stale source narration; regenerate actual timing')
    normalize=lambda s:re.findall(r"[\w]+(?:['’][\w]+)?",s.lower())
    if normalize(script)!=normalize(' '.join(w['text'] for w in words['words'])):raise ValueError('Narration script mismatch')
    matches=list(re.finditer(r"[\w]+(?:['’][\w]+)?",script));display=[m.group()+script[m.end():matches[i+1].start() if i+1<len(matches) else len(script)].strip() for i,m in enumerate(matches)]
    timed=[{**w,'text':display[i]} for i,w in enumerate(words['words'])]
    sentence_starts=[0]+[i+1 for i,w in enumerate(timed[:-1]) if w['text'].endswith('.')]
    cuts=[0]+[timed[i]['startFrame'] for i in sentence_starts[1:]]
    duration=math.ceil(words['duration_sec']*30)+24
    payload={'subject':'Claude Code desktop','asset_policy':'real_product_assets','script':script,'fps':30,'duration_frames':duration,'cuts':cuts,'words':timed,'sources':catalog['assets'],'audio_master':'sourced_claude/audio/master.wav','asset_note':'Actual published product screenshots and official vector logo. Only framing, crops, typography and motion are authored here.'}
    library_dir=PUBLIC/'motion-sfx';library_path=library_dir/'sound-library.json'
    if not library_path.exists():raise ValueError('Historical sound bank unavailable. Use the Muse build for current curated audio; retired synthesis is not regenerated.')
    library=json.loads(library_path.read_text(encoding='utf-8'))
    events=[{'id':'logo-arrival','preset':'brand-pop','event_frame':8,'sound_family':'card_land','gain':.16,'purpose':'Official logo lands'},
            {'id':'hero-title','preset':'word-punch','event_frame':9,'sound_family':'phrase_lock','gain':.12,'purpose':'Opening title resolves'},
            {'id':'session-arrow','preset':'trace-arrow','event_frame':cuts[1]+14,'sound_family':'underline_write','gain':.10,'purpose':'Arrow traces to actual sessions'},
            {'id':'session-focus','preset':'focus-brackets','event_frame':cuts[1]+16,'sound_family':'focus_tick','gain':.13,'purpose':'Session crop receives focus brackets'},
            {'id':'final-heading','preset':'word-punch','event_frame':cuts[3]+17,'sound_family':'phrase_lock','gain':.14,'purpose':'Final principal thought resolves'}]
    events.extend({'id':f'camera-{i}','preset':'hero-handoff','event_frame':cut+5,'sound_family':'camera_sweep','gain':.21,'purpose':'Camera reframes real screenshot'} for i,cut in enumerate(cuts[1:],1))
    events.extend({'id':f'feature-{i}','preset':'bullet-stagger','event_frame':cuts[2]+i*8+2,'sound_family':'focus_tick','gain':.10,'purpose':'Visible control label enters'} for i in range(3))
    events.append({'id':'code-focus','preset':'focus-brackets','event_frame':cuts[2]+22,'sound_family':'focus_tick','gain':.12,'purpose':'Code diff receives a focus annotation'})
    payload['motion_events']=events
    payload['sound_profile']='rich'
    accents={'claude','code','desktop','sessions','preview','changes','terminal','review','one'}
    cue_words=[{**w,'accent':re.sub(r'[^\w]','',w['text'].lower()) in accents,'effect':'pill' if re.sub(r'[^\w]','',w['text'].lower()) in {'desktop','sessions','terminal'} else 'underline' if re.sub(r'[^\w]','',w['text'].lower()) in {'preview','review'} else ''} for w in timed]
    cue=compile_cues(cue_words,events,library,audio_dir,library_dir,30,'rich')
    (audio_dir/'cues-rich.json').write_text(json.dumps(cue,indent=2),encoding='utf-8')
    subprocess.run([sys.executable,str(ROOT/'.agents/skills/insiderforce-audio-design/scripts/mix_audio.py'),'--voice',str(voice),'--alignment',str(timing),'--music',str(PUBLIC/'production/audio/music_bed_modern.wav'),'--cues',str(audio_dir/'cues-rich.json'),'--out',str(audio_dir/'master-rich.wav'),'--duration',str(duration/30)],check=True)
    rel=lambda p:p.relative_to(ROOT).as_posix()
    actual_assets=[{**a,'origin':a['source_page'],'evidence_scope':['resource_exists','illustrates']} for a in catalog['assets']]
    for aid,name in [('music','music_bed_modern.wav')]:
        p=PUBLIC/'production/audio'/name
        actual_assets.append({'id':aid,'kind':'audio','path':rel(p),'sha256':sha(p),'origin':'Existing original procedural audio asset; independent of the sourced product visuals.','evidence_scope':['illustrates']})
    for asset in library['assets']:
        actual_assets.append({'id':asset['id'],'kind':'audio','path':rel(library_dir/asset['file']),'sha256':asset['sha256'],'origin':asset['origin'],'evidence_scope':['illustrates']})
    beats=[]
    for i,start in enumerate(cuts):
        end=cuts[i+1] if i+1<len(cuts) else duration
        beats.append({'id':f'product-shot-{i+1}','from':start,'to':end,'purpose':'result' if i==0 else 'explanation','visual_action':['Reveal the actual desktop screenshot with official logo','Crop the actual screenshot to the sessions sidebar','Crop the actual screenshot to preview, diff and terminal','Resolve to the actual whole desktop workspace'][i],'asset_ids':['claude-wordmark','desktop-interface'],'claim_ids':[f'visible-ui-{i+1}'],'shows_product_ui':True,'shows_product_logo':True,'words':[{**w,'startFrame':w['startFrame']-start,'endFrame':w['endFrame']-start} for w in timed if start<=w['startFrame']<end]})
    payload.update(schema_version=1,id='sourced-claude',format='workflow',subject_product='Claude Code',canvas={'width':1080,'height':1920,'fps':30,'duration_frames':duration},promise={'audience':'AI and software users','outcome':'See the actual Claude Code desktop workspace and its visible controls.','first_payoff_by_frame':30},narration={'path':rel(voice),'sha256':sha(voice),'timing_path':rel(timing),'timing_method':'provider_word_boundaries'},assets=actual_assets,claims=[{'id':f'visible-ui-{i+1}','text':beat['visual_action'],'scope':'external_product','mode':'context','asset_ids':beat['asset_ids']} for i,beat in enumerate(beats)],beats=beats,sound_cues=[],reviews={gate:{'status':'pending','notes':'Review actual sourced-resource render.'} for gate in ['script','storyboard','motion','silent','listening','phone']},source_dependencies=['remotion-test-v2/src/SourcedClaudeShort.tsx','remotion-test-v2/src/Primitives.tsx','remotion-test-v2/src/TextLayout.ts','remotion-test-v2/src/Root.tsx','production/claude-resources.json'],renderer_manifest_path='remotion-test-v2/src/production/sourced-claude.json')
    payload['source_dependencies'].extend(['remotion-test-v2/src/MotionPresets.tsx','remotion-test-v2/src/PresetMath.ts','remotion-test-v2/src/motionPresets.catalog.json','scripts/build_preset_cues.py',rel(library_path)])
    master=audio_dir/'master-rich.wav';receipt=audio_dir/'master-rich.mix.json'
    payload['audio_master']={'path':rel(master),'sha256':sha(master),'mix_receipt_path':rel(receipt),'mix_receipt_sha256':sha(receipt)}
    payload['sound_cues']=[{'asset_id':c['asset_id'],'event_frame':c['event_frame'],'anchor':'peak','anchor_offset_frames':c['anchor_ms']*.03,'purpose':c['purpose'],'gain':c['gain'],'visual_id':c['visual_id']} for c in cue['cues']]
    (ROOT/'production/manifests/sourced-claude.json').write_text(json.dumps(payload,indent=2),encoding='utf-8')
    target=ROOT/'remotion-test-v2/src/production/sourced-claude.json';target.write_text(json.dumps(payload,indent=2),encoding='utf-8')
    print(f'Sourced Claude sample: {duration/30:.2f}s; cuts {cuts}; {len(timed)} actual provider boundaries')


if __name__=='__main__':main()
