"""Render manifest sound cues and final narration into a measured, phrase-ducked master."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--episode',choices=['listicle','comparison','workflow','all'],default='all')
    args=parser.parse_args()
    for manifest_path in sorted((ROOT/'production/manifests').glob('*.json')):
        episode=manifest_path.stem
        if args.episode not in (episode,'all'):continue
        manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
        directory=ROOT/'remotion-test-v2/public/production'/episode
        assets={a['id']:a for a in manifest['assets']}
        cues={'fps':manifest['canvas']['fps'],'cues':[]}
        for cue in manifest['sound_cues']:
            cues['cues'].append({'asset':os.path.relpath(ROOT/assets[cue['asset_id']]['path'],directory),'event_frame':cue['event_frame'],'anchor':'onset','anchor_ms':cue['anchor_offset_frames']/manifest['canvas']['fps']*1000,'gain':cue['gain']})
        cue_path=directory/'cues.json';cue_path.write_text(json.dumps(cues,indent=2),encoding='utf-8')
        subprocess.run([sys.executable,str(ROOT/'.agents/skills/insiderforce-audio-design/scripts/mix_audio.py'),'--voice',str(ROOT/manifest['narration']['path']),'--alignment',str(ROOT/manifest['narration']['timing_path']),'--music',str(ROOT/assets['music']['path']),'--cues',str(cue_path),'--out',str(directory/'master.wav'),'--duration',str(manifest['canvas']['duration_frames']/manifest['canvas']['fps'])],check=True)
        master=directory/'master.wav';receipt=directory/'master.mix.json'
        sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        manifest['audio_master']={'path':master.relative_to(ROOT).as_posix(),'sha256':sha(master),'mix_receipt_path':receipt.relative_to(ROOT).as_posix(),'mix_receipt_sha256':sha(receipt)}
        for dependency in ['.agents/skills/insiderforce-audio-design/scripts/mix_audio.py','.agents/skills/insiderforce-audio-design/scripts/audio_utils.py']:
            if dependency not in manifest['source_dependencies']:manifest['source_dependencies'].append(dependency)
        for target in [manifest_path,ROOT/'remotion-test-v2/src/production'/(episode+'.json')]:target.write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
    return 0


if __name__=='__main__':raise SystemExit(main())
