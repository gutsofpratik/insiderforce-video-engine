"""Render manifest-bound examples and verify the actual exported revision.

This runs structural/audio QA, not an automatic creative or listening approval.
Review records remain unchanged. Source changes during rendering invalidate the job.
"""
from __future__ import annotations
import argparse
from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess
import sys

from validate_production import ROOT, production_revision, sha256, validate


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--episode',choices=['sourced-claude','listicle','comparison','workflow','all'],default='sourced-claude')
    parser.add_argument('--concurrency',type=int,default=4)
    args=parser.parse_args()
    if args.concurrency<1:parser.error('concurrency must be positive')
    import static_ffmpeg
    static_ffmpeg.add_paths()
    project=ROOT/'remotion-test-v2'
    cli=project/'node_modules/@remotion/cli/remotion-cli.js'
    node=shutil.which('node');probe=shutil.which('ffprobe')
    if not node or not probe or not cli.exists():raise RuntimeError('Install the project Node dependencies and static_ffmpeg first')
    failures=[]
    for key in ['sourced-claude','listicle','comparison','workflow']:
        if args.episode not in (key,'all'):continue
        manifest_path=ROOT/'production/manifests'/(key+'.json')
        manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
        checked=validate(manifest)
        if not checked['ok']:raise ValueError(json.dumps(checked,indent=2))
        revision=production_revision(manifest)
        output=project/'out'/('claude_desktop_motion_v2.mp4' if key=='sourced-claude' else f'proof_first_{key}.mp4')
        print(f'Rendering {key} from production revision {revision[:12]}',flush=True)
        composition='ClaudeDesktopSourced' if key=='sourced-claude' else f'ProofFirst-{key}'
        subprocess.run([node,str(cli),'render','src/index.ts',composition,str(output),'--codec=h264','--crf=17',f'--concurrency={args.concurrency}','--log=error'],cwd=project,check=True)
        if production_revision(manifest)!=revision:raise RuntimeError('Source changed while rendering; regenerate this export')
        audio_report=output.with_suffix('.audio-qa.json')
        audio_result=subprocess.run([sys.executable,str(ROOT/'.agents/skills/insiderforce-audio-design/scripts/audio_qa.py'),'--media',str(output),'--alignment',str(ROOT/manifest['narration']['timing_path']),'--source-audio',str(ROOT/manifest['narration']['path']),'--target-lufs','-14','--lufs-tolerance','1','--out',str(audio_report)],capture_output=True,text=True,encoding='utf-8')
        if not audio_report.exists():raise RuntimeError(audio_result.stderr or audio_result.stdout)
        audio=json.loads(audio_report.read_text(encoding='utf-8'))
        media=json.loads(subprocess.check_output([probe,'-v','error','-show_streams','-show_format','-of','json',str(output)],text=True,encoding='utf-8'))
        video=next((s for s in media['streams'] if s['codec_type']=='video'),{})
        canvas=manifest['canvas'];errors=list(audio['errors'])
        if video.get('width')!=canvas['width'] or video.get('height')!=canvas['height']:errors.append('Export dimensions differ from manifest')
        if float(Fraction(video.get('avg_frame_rate','0/1')))!=canvas['fps']:errors.append('Export FPS differs from manifest')
        if int(video.get('nb_frames',0))!=canvas['duration_frames']:errors.append('Export frame count differs from manifest')
        expected=canvas['duration_frames']/canvas['fps']
        if abs(float(media['format']['duration'])-expected)>.15:errors.append('Export duration differs from manifest')
        report={'ok':not errors,'source_sha256':sha256(output),'production_revision_sha256':revision,'dimensions':[video.get('width'),video.get('height')],'fps':float(Fraction(video.get('avg_frame_rate','0/1'))),'frame_count':video.get('nb_frames'),'duration_sec':float(media['format']['duration']),'audio':audio,'errors':errors,'limitations':'Structural and measured audio QA only. Editorial, motion playback, listening and phone review remain separate.'}
        qa=output.with_suffix('.qa.json');qa.write_text(json.dumps(report,indent=2),encoding='utf-8')
        manifest['render']={'path':output.relative_to(ROOT).as_posix(),'sha256':report['source_sha256'],'qa_path':qa.relative_to(ROOT).as_posix(),'production_revision_sha256':revision}
        # Render metadata is excluded from the picture plan equality/revision.
        for path in [manifest_path,ROOT/manifest['renderer_manifest_path']]:path.write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
        print(json.dumps({'episode':key,'ok':report['ok'],'output':str(output),'lufs':audio['integrated_lufs'],'true_peak_dbtp':audio['true_peak_dbtp']}),flush=True)
        if errors:failures.append(key)
    return 1 if failures else 0


if __name__=='__main__':raise SystemExit(main())
