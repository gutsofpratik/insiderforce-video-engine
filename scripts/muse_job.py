"""Durable, fixed-command Muse video job. Writes status/receipts; never executes plan code."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import time
from muse_pipeline import compile_plan
from build_preset_cues import compile_cues

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'remotion-test-v2/public'
AUDIO=ROOT/'.agents/skills/insiderforce-audio-design/scripts'
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,payload):
    temporary=path.with_suffix('.tmp');temporary.write_text(json.dumps(payload,indent=2),encoding='utf-8');temporary.replace(path)

def load_user_sounds(manifest_path: Path, public: Path, directory='user-sfx') -> list[dict]:
    """Resolve a sound library inside its designated media directory."""
    library_root = (public / directory).resolve()
    manifest_path = manifest_path.resolve()
    if not manifest_path.is_relative_to(library_root) or not library_root.is_relative_to(public.resolve()):
        raise ValueError(f'Put the sound library manifest inside public/{directory}')
    assets = []
    ids = set()
    for entry in read(manifest_path)['assets']:
        asset = (manifest_path.parent / entry['file']).resolve()
        if not asset.is_relative_to(library_root) or not asset.is_file():
            raise ValueError(f"Missing sound inside public/{directory}: {entry['id']}")
        if entry['id'] in ids:
            raise ValueError(f"Duplicate sound asset ID: {entry['id']}")
        ids.add(entry['id'])
        anchor = entry.get('sync_anchor_ms', entry.get('peak_anchor_ms'))
        if not isinstance(anchor, (int, float)) or not math.isfinite(anchor) or anchor < 0:
            raise ValueError(f"Invalid sound anchor: {entry['id']}")
        if sha(asset) != entry['sha256']:
            raise ValueError(f"Sound bytes differ from the supplied manifest: {entry['id']}")
        assets.append({**entry, 'file': asset.relative_to(public.resolve()).as_posix()})
    return assets

def run_job(job_id:str,plan_path:Path,prepare_only=False):
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,80}',job_id):raise ValueError('Invalid job ID')
    job=PUBLIC/'muse_jobs'/job_id;job.mkdir(parents=True,exist_ok=True)
    state={'job_id':job_id,'status':'running','started_at':dt.datetime.now(dt.timezone.utc).isoformat(),'stage':'validate','review_status':'Technical checks do not approve creative quality or listening.'}
    def check_cancel():
        if (job/'cancel.request').exists():raise InterruptedError('Muse video job cancelled')
    def status(stage,**kwargs):state.update(stage=stage,**kwargs);save(job/'status.json',state)
    def command(args,stage,cwd=ROOT):
        check_cancel()
        status(stage)
        with (job/(stage+'.log')).open('w',encoding='utf-8') as log:
            check_cancel()
            process=subprocess.Popen(args,cwd=cwd,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=='win32' else 0)
            while process.poll() is None:
                if (job/'cancel.request').exists():
                    if sys.platform=='win32':subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                    else:process.terminate()
                    process.wait();raise InterruptedError('Muse video job cancelled')
                time.sleep(.25)
            if process.returncode:raise RuntimeError(f'{stage} failed: '+(job/(stage+'.log')).read_text(encoding='utf-8')[-5000:])
        check_cancel()
    try:
        check_cancel()
        plan=read(plan_path)
        if not str(plan.get('subject','')).strip() or not plan.get('script') or not isinstance(plan.get('assets'), list) or not plan.get('beats'):
            raise ValueError('Provide the requested subject, its script, an assets list, and directed beats')
        if plan.get('voice_path'):
            voice=ROOT/plan['voice_path'];timing=ROOT/plan['timing_path']
            for path in (voice,timing):
                try:path.resolve().relative_to(PUBLIC.resolve())
                except ValueError:raise ValueError('Supplied narration/timing must be in video public workspace')
        else:
            voice=job/'voice.wav';timing=job/'words.json'
            cached=read(timing) if timing.exists() and voice.exists() else {}
            from muse_pipeline import tokens
            valid=cached.get('source_audio_sha256')==sha(voice) if voice.exists() else False
            if not valid or tokens(plan['script'])!=tokens(' '.join(w['text'] for w in cached.get('words',[]))):
                command([sys.executable,str(AUDIO/'generate_voiceover.py'),'--text',plan['script'],'--out-wav',str(voice),'--out-json',str(timing),'--rate=+10%','--pitch=+0Hz'],'narration')
            plan['voice_path']=voice.relative_to(ROOT).as_posix()
        registry=read(ROOT/'remotion-test-v2/src/advancedPresets.catalog.json');timeline=compile_plan(plan,read(timing),ROOT,PUBLIC,registry)
        profile = plan.get('sound_profile', 'motion')
        if profile in {'minimal', 'balanced', 'rich'}:
            profile = 'motion'
        if profile not in {'motion', 'clean', 'silent'}:
            raise ValueError('Muse sound_profile must be motion, clean or silent')
        sound_events = list(timeline.get('audio_events', []))
        if profile == 'motion':
            sound_events.extend(timeline.get('motion_events', []))
        libraries = []
        assets = {}
        if profile != 'silent' and sound_events:
            studio_library = PUBLIC / 'studio-sfx' / 'sound-library.json'
            libraries.append(studio_library)
            assets.update((asset['id'],asset) for asset in load_user_sounds(studio_library,PUBLIC,'studio-sfx'))
            if manifest := plan.get('sound_library_path'):
                user_library = (ROOT / manifest).resolve()
                libraries.append(user_library)
                assets.update((asset['id'],asset) for asset in load_user_sounds(user_library,PUBLIC))
        words=[{**word,'startFrame':word['startFrame']+beat['from'],'endFrame':word['endFrame']+beat['from']} for beat in timeline['beats'] for word in beat['words']]
        cues=compile_cues(words,sound_events,{'assets':list(assets.values())},job,PUBLIC,plan.get('fps',30),profile)
        timeline['audio_policy']={'profile':profile,'automatic_stage_sounds':profile=='motion','selected_cues':len(cues['cues']),'libraries':[path.relative_to(PUBLIC).as_posix() for path in libraries],'music':'supplied track' if plan.get('music_path') else 'none'}
        save(job/'cues.json',cues);master=job/'master.wav'
        args=[sys.executable,str(AUDIO/'mix_audio.py'),'--voice',str(voice),'--alignment',str(timing),'--cues',str(job/'cues.json'),'--out',str(master),'--duration',str(timeline['canvas']['duration_frames']/timeline['canvas']['fps'])]
        if plan.get('music_path'):
            music=ROOT/plan['music_path']
            try:music.resolve().relative_to(PUBLIC.resolve())
            except ValueError:raise ValueError('Music must be inside video public workspace')
            args.extend(['--music',str(music)])
        command(args,'mix')
        timeline['audio_src']=master.relative_to(PUBLIC).as_posix();timeline['audio_master_sha256']=sha(master)
        timeline['source_dependencies'][plan['voice_path']]=sha(voice)
        # Bind the complete source, selected sound files, timing and actual resource bytes.
        dependencies={**timeline['source_dependencies']}
        check_cancel()
        for path in sorted((ROOT/'remotion-test-v2/src').rglob('*')):
            if path.suffix in {'.ts','.tsx','.json'} and 'production' not in path.parts:dependencies[path.relative_to(ROOT).as_posix()]=sha(path)
        for cue in cues['cues']:
            path=(job/cue['asset']).resolve();dependencies[path.relative_to(ROOT).as_posix()]=sha(path)
        dependencies[timing.relative_to(ROOT).as_posix()]=sha(timing)
        build_sources=[Path(__file__),ROOT/'scripts/muse_pipeline.py',ROOT/'scripts/build_preset_cues.py',AUDIO/'mix_audio.py',AUDIO/'audio_utils.py',AUDIO/'audio_qa.py',plan_path.resolve(),job/'cues.json',master,master.with_suffix('.mix.json')]
        build_sources.extend(libraries)
        if plan.get('music_path'):build_sources.append(ROOT/plan['music_path'])
        for path in build_sources:dependencies[path.resolve().relative_to(ROOT).as_posix()]=sha(path)
        timeline['source_dependencies']=dependencies
        save(job/'timeline.json',timeline);save(job/'props.json',{'timeline':timeline})
        revision=hashlib.sha256(json.dumps(timeline,sort_keys=True).encode()).hexdigest()
        check_cancel()
        if prepare_only:status('prepared',status='prepared',timeline_path=str(job/'timeline.json'),warnings=timeline['warnings']);return timeline
        output=job/'video.mp4';project=ROOT/'remotion-test-v2'
        command(['node',str(project/'node_modules/@remotion/cli/remotion-cli.js'),'render','src/index.ts','MuseMappedShort',str(output),'--props',str(job/'props.json'),'--codec=h264','--crf=17','--concurrency=4','--log=error'],'render',project)
        if any(not (ROOT/path).is_file() or sha(ROOT/path)!=digest for path,digest in dependencies.items()):raise RuntimeError('Production sources changed during render; output is stale')
        command([sys.executable,str(AUDIO/'audio_qa.py'),'--media',str(output),'--alignment',str(timing),'--source-audio',str(voice),'--out',str(job/'audio-qa.json')],'audio-qa')
        import static_ffmpeg
        static_ffmpeg.add_paths()
        check_cancel()
        media=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(output)],text=True))
        video=next(s for s in media['streams'] if s['codec_type']=='video');canvas=timeline['canvas']
        from fractions import Fraction
        if int(video['nb_frames'])!=canvas['duration_frames'] or video['width']!=1080 or video['height']!=1920 or float(Fraction(video['avg_frame_rate']))!=canvas['fps']:raise RuntimeError('Rendered video differs from compiled timeline')
        if abs(float(media['format']['duration'])-canvas['duration_frames']/canvas['fps'])>.15:raise RuntimeError('Encoded duration differs from compiled timeline')
        check_cancel()
        receipt={'ok':True,'job_id':job_id,'output_path':str(output),'output_sha256':sha(output),'production_revision_sha256':revision,'dimensions':[1080,1920],'frames':int(video['nb_frames']),'duration_sec':float(media['format']['duration']),'audio':read(job/'audio-qa.json'),'cue_count':len(cues['cues']),'reviews':timeline['reviews'],'warnings':timeline['warnings']}
        save(job/'receipt.json',receipt);check_cancel();status('complete',status='complete',receipt=receipt)
        return timeline
    except Exception as exc:
        status('cancelled' if isinstance(exc,InterruptedError) else 'failed',status='cancelled' if isinstance(exc,InterruptedError) else 'failed',error=str(exc));raise

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--job-id',required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--prepare-only',action='store_true');args=p.parse_args();run_job(args.job_id,args.plan,args.prepare_only)
if __name__=='__main__':main()
