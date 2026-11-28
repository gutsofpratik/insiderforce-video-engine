"""Compile an authored Muse script map against actual audio, resources and shot recipes.

No LLM call or invented timing. Muse writes the editorial map; this compiler binds
word ranges to final narration, validates sources, and produces renderable JSON.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re

ROLES={'hook','contrast','mechanism','walkthrough','proof','payoff','bridge','showcase','listicle','reveal','comparison'}
TRANSITIONS = Path(__file__).resolve().parents[1] / 'remotion-test-v2/src/transitionPresets.catalog.json'
EDITORIAL = TRANSITIONS.with_name('editorialPresets.catalog.json')
ROLE_HANDOFF = {
    'contrast': 'edge-sweep', 'mechanism': 'focus-window', 'walkthrough': 'track-push',
    'proof': 'scan-gate', 'payoff': 'signal-bridge', 'bridge': 'focus-pull',
    'showcase': 'tile-cascade', 'listicle': 'staggered-rails', 'reveal': 'lens-aperture',
    'comparison': 'split-shutter', 'hook': 'ribbon-pass',
}
TOKEN=re.compile(r"[\w]+(?:['’][\w]+)?")
def tokens(text):return TOKEN.findall(text.lower().replace('’',"'"))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def compile_handoff(request, role, index, shot_frames, fps, catalog):
    if request is None or request == 'cut':
        return None, None
    if not index:
        raise ValueError('A transition requires a previous beat')
    if isinstance(request, str):
        request = {'id': request}
    if not isinstance(request, dict) or set(request) - {'id', 'frames', 'accent'}:
        raise ValueError('Use a transition ID or an object with id, frames and accent')
    variants = catalog['variants']
    selected = request.get('id')
    if selected == 'auto':
        selected = ROLE_HANDOFF[role] + '-' + variants[(index - 1) % len(variants)]['id']
    styles = {
        style['id'] + '-' + variant['id']: {
            **style, 'asset_id': style['sound_ids'][variant_index % len(style['sound_ids'])],
        }
        for style in catalog['styles'] for variant_index, variant in enumerate(variants)
    }
    recipe = styles.get(selected) if isinstance(selected, str) else None
    if recipe is None:
        raise ValueError(f'Unknown shot transition {selected}')
    accent = request.get('accent')
    if 'accent' in request and (not isinstance(accent, str) or not re.fullmatch(r'#[0-9A-Fa-f]{6}', accent)):
        raise ValueError('Transition accent must be a six-digit hex color')
    minimum = max(2, round(.20 * fps))
    maximum = max(minimum, round(.8 * fps))
    duration = request.get('frames', max(minimum, round(recipe['frames'] * fps / 30)))
    if type(duration) is not int or not minimum <= duration <= maximum:
        raise ValueError(f'Transition frames must be an integer between {minimum} and {maximum} at {fps:g} fps')
    duration = min(duration, int(shot_frames) // 3)
    if duration < minimum:
        return None, recipe
    handoff = {'id': selected, 'frames': duration}
    if accent is not None:
        handoff['accent'] = accent
    return handoff, recipe

def compile_plan(plan:dict,timing:dict,root:Path,public:Path,registry:dict)->dict:
    if not isinstance(plan.get('subject'),str) or not plan['subject'].strip():
        raise ValueError('Provide the requested topic or the subject of the supplied script')
    fps=plan.get('fps',30)
    if not math.isfinite(fps) or fps<=0 or timing.get('fps')!=fps:raise ValueError('Plan and actual timing must use the same positive FPS')
    audio_hash=timing.get('source_audio_sha256') or timing.get('source',{}).get('sha256')
    method=timing.get('method') or timing.get('provenance',{}).get('method')
    duration=timing.get('duration_sec') or timing.get('source',{}).get('duration_sec')
    if not isinstance(duration,(int,float)) or not math.isfinite(duration) or duration<=0:raise ValueError('Actual narration duration required')
    voice=root/plan['voice_path']
    try:voice.resolve().relative_to(public.resolve())
    except ValueError:raise ValueError('Narration must be inside the video public workspace')
    if not voice.is_file() or sha(voice)!=audio_hash:raise ValueError('Narration hash differs from actual word timing')
    if method not in {'provider_word_boundaries','acoustic_asr','faster_whisper','acoustic_alignment','faster_whisper_acoustic_asr_word_estimates'}:raise ValueError('Real provider/acoustic timing required; estimated proportional timing is not accepted')
    words=timing['words'];spoken=tokens(' '.join(w['text'] for w in words))
    if spoken!=tokens(plan['script']):raise ValueError('Script differs from final narration transcript')
    if len(words)!=len(spoken):raise ValueError('One timing entry per script token required; resolve contractions/tokenization explicitly')
    previous=-1
    for word in words:
        start=word['startFrame'];end=word['endFrame']
        if not all(isinstance(v,(int,float)) and math.isfinite(v) and int(v)==v for v in [start,end]) or start<previous or start<0 or end<=start or end>math.ceil(duration*fps)+2:raise ValueError('Invalid or unordered actual word boundaries')
        previous=start
    matches=list(TOKEN.finditer(plan['script']));display=[m.group()+plan['script'][m.end():matches[i+1].start() if i+1<len(matches) else len(plan['script'])].strip() for i,m in enumerate(matches)]
    assets={};dependencies={plan['voice_path']:sha(voice)}
    for asset in plan['assets']:
        aid=asset['id']
        if aid in assets:raise ValueError(f'Duplicate resource ID {aid}')
        path=(root/asset['path']).resolve()
        try:path.relative_to(public.resolve())
        except ValueError:raise ValueError(f'Resource outside video public workspace: {aid}')
        if not path.is_file() or not asset.get('source_url'):raise ValueError(f'Missing actual sourced resource {aid}')
        if sha(path)!=asset['sha256']:raise ValueError(f'Stale resource hash {aid}')
        try:relative=path.relative_to(public.resolve()).as_posix()
        except ValueError:raise ValueError(f'Render resource must be inside public: {aid}')
        if asset['kind'] not in {'product_screenshot','product_recording','sourced_logo','sourced_media','live_capture'}:raise ValueError(f'Use acquired real product resources: {aid}')
        if asset.get('width',0)<=0 or asset.get('height',0)<=0:raise ValueError(f'Source dimensions required: {aid}')
        assets[aid]={**asset,'src':relative};dependencies[asset['path']]=asset['sha256']
    recipes={p['id']:p for p in registry['presets']};used=Counter();beats=[];events=[];audio_events=[];covered=0;warnings=[]
    transition_catalog = None
    editorial_catalog = json.loads(EDITORIAL.read_text(encoding='utf-8-sig'))
    editorial_presets = {preset['id']: preset for preset in editorial_catalog['presets']}
    if not plan.get('beats'):raise ValueError('At least one directed beat required')
    if len({b['id'] for b in plan['beats']})!=len(plan['beats']):raise ValueError('Beat IDs must be unique')
    if not isinstance(plan.get('tail_frames',24),int) or plan.get('tail_frames',24)<0:raise ValueError('Tail must be a nonnegative integer frame count')
    for i,beat in enumerate(plan['beats']):
        a,b=beat['word_range']
        if a!=covered or b<=a or b>len(words):raise ValueError('Beat word ranges must cover the script once, in order, without gaps')
        covered=b;role=beat['role']
        if role not in ROLES:raise ValueError(f'Unknown beat role {role}')
        if not beat.get('understanding'):raise ValueError('Each beat needs its intended viewer understanding')
        refs=beat.get('resources',[]);resources=[]
        for ref in refs:
            if ref['asset_id'] not in assets:raise ValueError('Beat references an unacquired asset')
            asset=assets[ref['asset_id']];crop=ref.get('crop',{'x':0,'y':0,'width':1,'height':1})
            if not all(math.isfinite(v) for v in crop.values()) or crop['width']<=0 or crop['height']<=0 or crop['x']<0 or crop['y']<0 or crop['x']+crop['width']>1.00001 or crop['y']+crop['height']>1.00001:raise ValueError('Crop extends beyond actual source pixels')
            is_video=asset['kind']=='product_recording' or asset['kind']=='live_capture' and Path(asset['path']).suffix.lower() in {'.mp4','.webm','.mov'}
            resources.append({'id':asset['id'],'src':asset['src'],'width':asset['width'],'height':asset['height'],'crop':crop,'label':ref.get('label',''),'kind':'video' if is_video else 'image','startFrom':ref.get('start_from',0)})
        preset=beat.get('preset','auto')
        if preset=='auto':
            candidates=[p for p in recipes.values() if role in p['roles'] and p['min_resources']<=len(resources)]
            if candidates:
                preset=min(candidates,key=lambda p:used[p['id']])['id']
            elif not resources:
                preset='editorial-type'
            else:
                raise ValueError(f'Acquire more resources or choose another shot for {role}')
        recipe = recipes.get(preset)
        graphic = editorial_presets.get(preset)
        if preset == 'editorial-type' or graphic:
            if resources:
                raise ValueError('Text-only beats cannot reference visual assets')
        elif recipe is None or recipe['min_resources']>len(resources):
            raise ValueError(f'Preset {preset} lacks required resources')
        # Crop trajectories must sample the same image; otherwise they silently show unrelated pixels.
        if preset in {'detail-relay','document-to-detail','precision-scan'} and len({r['src'] for r in resources})!=1:raise ValueError('A source-focus trajectory must stay on the same actual image')
        used[preset]+=1
        start=0 if i==0 else words[a]['startFrame'];end=words[b]['startFrame'] if b<len(words) else math.ceil(duration*fps)+plan.get('tail_frames',24)
        if recipe and end-start<recipe['min_hold_frames']:warnings.append(f"{beat['id']}: little reading time for {preset}; simplify or extend the spoken beat")
        accent=set(beat.get('accent_word_indices',[]));effects=beat.get('caption_effects',{})
        if any(not key.isdigit() or not a<=int(key)<b for key in effects):raise ValueError('Caption effect index outside its beat')
        for index in accent:
            if index<a or index>=b:raise ValueError('Caption emphasis index outside its beat')
        anchors=[]
        for index in beat.get('motion_anchor_words',[]):
            if not a<=index<b:raise ValueError('Motion anchor must be a word in its beat')
            anchors.append(words[index]['startFrame']-start)
        if any(y<=x for x,y in zip(anchors,anchors[1:])):raise ValueError('Motion anchors must increase')
        if not anchors:anchors=[max(1,round((end-start)*.34)),max(2,round((end-start)*.66))]
        localwords=[]
        for j in range(a,b):
            effect=effects.get(str(j),'')
            if effect not in {'','pill','underline'}:raise ValueError('Unknown caption effect')
            localwords.append({**words[j],'text':display[j],'startFrame':words[j]['startFrame']-start,'endFrame':words[j]['endFrame']-start,'accent':j in accent,'effect':effect,'index':j})
        evidence_mode = beat.get('evidence_mode', 'source_context' if resources else 'editorial')
        compiled={'id':beat['id'],'role':role,'understanding':beat['understanding'],'from':start,'to':end,'preset':preset,'resources':resources,'headline':beat.get('headline',''),'anchors':anchors,'words':localwords,'intensity':beat.get('intensity',.8),'evidence_mode':evidence_mode}
        if compiled['evidence_mode']=='demonstration' and not any(r['kind']=='video' for r in resources):raise ValueError('A still screenshot cannot demonstrate changing behavior')
        if graphic:
            headline = compiled['headline']
            if not isinstance(headline, str) or not headline.strip() or len(headline) > 44:
                raise ValueError(f'{preset} needs a headline of 1–44 characters')
            items = beat.get('graphic_items')
            if (not isinstance(items, list) or not graphic['min_items'] <= len(items) <= graphic['max_items']
                or any(not isinstance(item, str) or not item.strip() or len(item) > 42 for item in items)):
                raise ValueError(f"{preset} needs {graphic['min_items']}–{graphic['max_items']} graphic_items of up to 42 characters each")
            compiled['graphic_items'] = [item.strip() for item in items]
            last_arrival = editorial_catalog['first_item_frame'] + (len(items)-1)*editorial_catalog['item_step_frames']
            if end-start < round((last_arrival + 16)*fps/30):
                warnings.append(f"{beat['id']}: little reading time for {preset}; shorten the items or use fewer")
        elif 'graphic_items' in beat:
            raise ValueError('graphic_items requires an editorial motion preset')
        transition = beat.get('transition')
        if transition is not None and transition != 'cut':
            if transition_catalog is None:
                transition_catalog = json.loads(TRANSITIONS.read_text(encoding='utf-8-sig'))
            handoff, transition_recipe = compile_handoff(transition, role, i, end-start, fps, transition_catalog)
            if handoff:
                compiled['transition'] = handoff
                if beat.get('sound') != 'silent':
                    events.append({
                        'id': f"{beat['id']}-shot-handoff",
                        'transition': handoff['id'],
                        'event_frame': start + round((handoff['frames'] - 1) * transition_recipe['cue']),
                        'sound_family': transition_recipe['sound_family'],
                        'asset_id': transition_recipe['asset_id'],
                        'gain': transition_recipe['gain'],
                        'purpose': transition_recipe['purpose'],
                        'priority': 4,
                    })
            else:
                warnings.append(f"{beat['id']}: transition replaced by a cut to preserve reading time")
        beats.append(compiled)
        for sound in beat.get('sound_events',[]):
            if not sound.get('purpose'):raise ValueError('A selected sound needs a concrete purpose')
            if 'anchor_word' in sound:
                index=sound['anchor_word']
                if not isinstance(index,int) or not a<=index<b:raise ValueError('Sound anchor must be a real word in its beat')
                at=words[index]['startFrame']+sound.get('offset_frames',0)
            else:at=start+sound.get('offset_frames',0)
            if not isinstance(at,(int,float)) or not math.isfinite(at) or not start<=at<end:raise ValueError('Sound event falls outside its visual beat')
            audio_events.append({**sound,'id':f"{beat['id']}-{sound['id']}",'event_frame':at,'sound_family':sound.get('sound_family','movement'),'priority':10})
        if beat.get('sound') == 'silent':
            continue
        if graphic:
            first_arrival = editorial_catalog['first_item_frame']
            for kind, frame in [('entrance', first_arrival), ('finish', last_arrival)]:
                at = start + round((frame + 1)*fps/30)
                if at < end:
                    events.append({'id': f"{beat['id']}-graphic-{kind}", 'event_frame': at,
                                   'sound_family': graphic[f'{kind}_sound'], 'gain': .26,
                                   'purpose': graphic['purpose'], 'priority': 2})
        if preset == 'editorial-type':
            headline = beat.get('headline') or ''
            headline_timing = editorial_catalog['headline']
            lines = [line for line in headline.split('\n') if line.strip()]
            staged_headline = len(lines) == 2 and (end-start)*30/fps >= headline_timing['two_line_min_frames']
            arrival = start + (round(headline_timing['setup' if staged_headline else 'single']*fps/30) if lines else min(4, end-start-1))
            if start <= arrival < end:
                events.append({'id':f"{beat['id']}-type-arrival",'event_frame':arrival,'sound_family':'pop','gain':.25,'purpose':'Animated headline or opening words arrive','priority':2})
            if staged_headline:
                payoff = start + round(headline_timing['payoff']*fps/30)
                events.append({'id':f"{beat['id']}-type-payoff",'event_frame':payoff,'sound_family':'contact','gain':.27,'purpose':'The heavier second line of the headline lands','priority':3})
            for index in sorted(accent):
                cue_frame = words[index]['startFrame'] + 2
                if arrival + round(fps*.33) <= cue_frame < end:
                    events.append({'id':f"{beat['id']}-type-emphasis",'event_frame':cue_frame,'sound_family':'contact','gain':.26,'purpose':'Emphasized word lands','priority':1})
                    break
        if recipe is None:
            continue
        for stage in recipe['stages']:
            if stage.get('requires_headline') and not beat.get('headline'):
                continue
            index = stage.get('anchor_index')
            if index is not None and index >= len(anchors):
                continue
            at=start+stage['offset']+(anchors[index] if index is not None else 0)
            if at>=end:continue
            events.append({'id':f"{beat['id']}-{stage['id']}",'preset':preset,'event_frame':at,'sound_family':stage['sound_family'],'gain':stage['gain'],'purpose':stage.get('purpose',recipe['purpose']),'priority':stage.get('priority',1)})
        # Leave room for one visibly emphasized term in a resource shot.
        for index in sorted(accent):
            cue_frame = words[index]['startFrame'] + 2
            if start+round(fps*.55) <= cue_frame < end:
                family = 'trace' if effects.get(str(index))=='underline' else 'pop'
                events.append({'id':f"{beat['id']}-word-emphasis",'event_frame':cue_frame,'sound_family':family,'gain':.24,'purpose':'Selected caption emphasis arrives','priority':0})
                break
    if covered!=len(words):raise ValueError('Beat map leaves narration unmapped')
    if len({e['id'] for e in audio_events})!=len(audio_events):raise ValueError('Sound event IDs must be unique')
    brand=plan.get('brand_asset_id');brand_src=assets[brand]['src'] if brand else None
    voice_src=voice.resolve().relative_to(public.resolve()).as_posix()
    return {'schema_version':1,'id':plan['id'],'subject':plan['subject'],'script':plan['script'],'canvas':{'width':1080,'height':1920,'fps':fps,'duration_frames':beats[-1]['to']},'voice_src':voice_src,'audio_src':voice_src,'brand_src':brand_src,'beats':beats,'motion_events':events,'audio_events':audio_events,'source_dependencies':dependencies,'warnings':warnings,'reviews':{'script':'pending','motion':'pending','listening':'pending','phone':'pending'},'timing_provenance':{'method':method,'source_audio_sha256':audio_hash,'human_reviewed':timing.get('human_reviewed',False)}}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan',type=Path,required=True);p.add_argument('--timing',type=Path,required=True);p.add_argument('--registry',type=Path,required=True);p.add_argument('--root',type=Path,default=Path.cwd());p.add_argument('--public',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    read=lambda path:json.loads(path.read_text(encoding='utf-8-sig'))
    result=compile_plan(read(args.plan),read(args.timing),args.root,args.public,read(args.registry));args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps({'beats':len(result['beats']),'duration_sec':result['canvas']['duration_frames']/result['canvas']['fps'],'warnings':result['warnings']}))
if __name__=='__main__':main()
