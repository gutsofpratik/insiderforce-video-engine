"""Publish a small reproducible default example without packaging users' runtime job folders."""
import argparse
import json
from pathlib import Path
import shutil
from muse_pipeline import compile_plan,sha
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--job-id',required=True);args=p.parse_args();public=ROOT/'remotion-test-v2/public';job=(public/'muse_jobs'/args.job_id).resolve()
    if job.parent!= (public/'muse_jobs').resolve():raise ValueError('Invalid job ID')
    read=lambda path:json.loads(path.read_text(encoding='utf-8-sig'))
    status=read(job/'status.json')
    if status['status']!='complete' or not status['receipt']['ok']:raise ValueError('A completed verified native render is required')
    if sha(job/'video.mp4')!=status['receipt']['output_sha256']:raise ValueError('Encoded video changed after verification')
    destination=public/'muse-demo';destination.mkdir(exist_ok=True);plan=read(job/'plan.json');source_voice=ROOT/plan['voice_path'] if plan.get('voice_path') else job/'voice.wav';source_timing=ROOT/plan['timing_path'] if plan.get('timing_path') else job/'words.json'
    for source,name in [(source_voice,'voice.wav'),(source_timing,'words.json'),(job/'master.wav','master.wav')]:
        if source.resolve()!=(destination/name).resolve():shutil.copyfile(source,destination/name)
    plan['voice_path']=(destination/'voice.wav').relative_to(ROOT).as_posix()
    timeline=compile_plan(plan,read(destination/'words.json'),ROOT,public,read(ROOT/'remotion-test-v2/src/advancedPresets.catalog.json'))
    timeline['audio_src']='muse-demo/master.wav';timeline['audio_master_sha256']=sha(destination/'master.wav');timeline['source_dependencies'][(destination/'master.wav').relative_to(ROOT).as_posix()]=sha(destination/'master.wav');timeline['example_origin']={'native_job_id':args.job_id,'native_output_sha256':status['receipt']['output_sha256'],'reviews':status['receipt']['reviews']}
    (ROOT/'remotion-test-v2/src/production/muse-claude.json').write_text(json.dumps(timeline,indent=2),encoding='utf-8')
    out=ROOT/'remotion-test-v2/out';out.mkdir(exist_ok=True);shutil.copyfile(job/'video.mp4',out/'muse_claude_premium.mp4');shutil.copyfile(job/'receipt.json',out/'muse_claude_premium.qa.json')
    (ROOT/'production/muse/native-smoke-job.json').write_text(json.dumps(status,indent=2),encoding='utf-8');print('Published native preview and reusable default media fixture.')
if __name__=='__main__':main()
