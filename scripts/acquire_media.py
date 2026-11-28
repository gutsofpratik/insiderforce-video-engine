"""Acquire real resources from a source plan; never synthesize replacement UI.

Supports published image/video downloads, exact official inline SVG extraction,
and unmodified screenshot frames from a sourced video. Records source URLs,
timestamps, dimensions and hashes. Downloaded images remain the original assets.
"""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import urllib.request

ROOT=Path(__file__).resolve().parents[1]


def acquire(plan:dict,refresh=False):
    output=ROOT/plan['output_dir'];output.mkdir(parents=True,exist_ok=True)
    catalog_path=output/'assets.json'
    cached=json.loads(catalog_path.read_text(encoding='utf-8')).get('assets',[]) if catalog_path.exists() else []
    cached_by_file={Path(a.get('path',a.get('file',''))).name:a for a in cached}
    resources=[]
    for entry in plan['assets']:
        path=output/entry['file'];action=entry['action']
        old=cached_by_file.get(entry['file'])
        if path.exists() and not refresh:
            if not old or old.get('source_url')!=entry['source_url'] or old.get('sha256')!=hashlib.sha256(path.read_bytes()).hexdigest():
                raise ValueError(f"Cached resource provenance changed for {entry['id']}; use --refresh to reacquire the real source instead of relabeling local bytes")
        if refresh or not path.exists():
            if action in {'download','inline_svg'}:
                req=urllib.request.Request(entry['source_url'],headers={'User-Agent':'Mozilla/5.0'})
                with urllib.request.urlopen(req,timeout=30) as response:blob=response.read()
                if action=='inline_svg':
                    html=blob.decode('utf-8');candidates=re.findall(r'<svg\b[^>]*>.*?</svg>',html,re.S)
                    selected=[svg for svg in candidates if entry['selector_contains'] in svg]
                    if not selected:raise ValueError(f"Official SVG not found: {entry['id']}")
                    blob=re.sub(r' class="[^"]*"','',selected[0]).encode('utf-8')
                elif blob.lstrip().lower().startswith((b'<!doctype html',b'<html')):
                    raise ValueError(f"Expected media, received HTML: {entry['id']}")
                path.write_bytes(blob)
            elif action=='youtube':
                subprocess.run([sys.executable,'-m','yt_dlp','--no-cache-dir','--no-warnings','--socket-timeout','15','--retries','1','-f','bv*[height<=1080][ext=mp4]/best[ext=mp4]','--write-info-json','-o',str(path.with_suffix('.%(ext)s')),entry['source_url']],check=True)
            elif action=='video_frame':
                import cv2
                cap=cv2.VideoCapture(str(output/entry['source_file']))
                cap.set(cv2.CAP_PROP_POS_MSEC,entry['source_timestamp_sec']*1000)
                ok,frame=cap.read();cap.release()
                if not ok:raise ValueError(f"Cannot decode actual source frame: {entry['id']}")
                cv2.imwrite(str(path),frame)
            else:raise ValueError(f'Unknown acquisition action: {action}')
        item={**entry,'path':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'acquired_at_utc':old.get('acquired_at_utc') if old and not refresh else dt.datetime.now(dt.timezone.utc).isoformat(),'method':{'download':'Original published media download','inline_svg':'Original official inline SVG paths; CSS class removed only','video_frame':'Unmodified decoded frame from sourced video','youtube':'Published official source video download'}[action]}
        if path.suffix.lower() in {'.png','.jpg','.jpeg','.webp','.avif'}:
            from PIL import Image
            with Image.open(path) as im:im.verify()
            with Image.open(path) as im:item['dimensions']=list(im.size)
        resources.append(item)
        print(f"{entry['id']}: {path.name}",flush=True)
    (output/'assets.json').write_text(json.dumps({'subject':plan['subject'],'policy':'Real source resources first; author motion around them.','assets':resources},indent=2),encoding='utf-8')
    return resources


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan',type=Path,required=True);p.add_argument('--refresh',action='store_true');args=p.parse_args()
    acquire(json.loads(args.plan.read_text(encoding='utf-8')),args.refresh)


if __name__=='__main__':main()
