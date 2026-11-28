"""Acquire three CC0 recorded swishes; no synthesized ticks, chimes or music.

Source: artisticdude, Swishes Sound Pack (OpenGameArt). Only selected recordings
are shipped. Processing removes rumble, limits the high end, fades edges and
sets source headroom; a measured file does not imply a listening approval.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.agents/skills/insiderforce-audio-design/scripts'))
from audio_utils import ffmpeg_path
PAGE='https://opengameart.org/content/swishes-sound-pack'
URL='https://opengameart.org/sites/default/files/swishes.zip'
SELECTION=[('swish-light','swishes/swish-10.wav'),('swish-short','swishes/swish-11.wav'),('swish-low','swishes/swish-9.wav')]
def digest(blob):return hashlib.sha256(blob).hexdigest()
def acquire(destination:Path):
    blob=urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
    if len(blob)>10*1024*1024:raise ValueError('Unexpected audio archive size')
    archive=zipfile.ZipFile(io.BytesIO(blob));destination.mkdir(parents=True,exist_ok=True);assets=[]
    for aid,entry in SELECTION:
        source=archive.read(entry)
        with tempfile.TemporaryDirectory() as td:
            original=Path(td)/'source.wav';decoded=Path(td)/'filtered.wav';original.write_bytes(source)
            subprocess.run([ffmpeg_path(),'-v','error','-y','-i',str(original),'-af','highpass=f=160,lowpass=f=6000,afade=t=in:d=0.003,areverse,afade=t=in:d=0.010,areverse','-ar','44100','-ac','1','-c:a','pcm_f32le',str(decoded)],check=True)
            sr,audio=wavfile.read(decoded);audio=audio.astype(np.float64);audio-=audio.mean();audio*=10**(-10/20)/max(float(np.max(np.abs(audio))),1e-9)
        fade=min(round(sr*.003),len(audio)//4);audio[:fade]*=np.linspace(0,1,fade);audio[-fade:]*=np.linspace(1,0,fade)
        stereo=np.stack([audio,audio],axis=1);path=destination/(aid+'.wav');wavfile.write(path,sr,np.round(stereo*32767).astype(np.int16))
        hop=round(sr*.005);n=len(audio)//hop;power=np.mean(audio[:n*hop].reshape(n,hop)**2,axis=1);peak=int(np.argmax(power))*hop*1000/sr
        assets.append({'id':aid,'family':'soft_sweep','file':path.name,'duration_ms':round(len(audio)*1000/sr,3),'peak_anchor_ms':round(peak,3),'sample_rate':sr,'channels':2,'sha256':digest(path.read_bytes()),'source_url':URL,'source_page':PAGE,'source_entry':entry,'source_sha256':digest(source),'archive_sha256':digest(blob),'author':'artisticdude','license':'CC0-1.0','license_url':'https://creativecommons.org/publicdomain/zero/1.0/','origin':'CC0 recorded physical swish; selected and processed for headroom, not synthesized','processing':'160Hz high-pass, 6kHz low-pass, 3ms attack/10ms end fade, -10dBFS source peak, centered stereo','listening_status':'pending_user_review'})
    result={'schema_version':2,'name':'Small recorded motion palette','source_page':PAGE,'policy':'Caption motion is silent. Explicit significant visual moves only; no automatic musical bed.','assets':assets,'review':{'listening':'pending_user_review','note':'Source selection and engineering checks do not establish the user likes the timbre.'}}
    (destination/'sound-library.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    (destination/'LICENSE.txt').write_text('Swishes Sound Pack by artisticdude\n'+PAGE+'\nCC0 1.0 Universal: https://creativecommons.org/publicdomain/zero/1.0/\nSelected recordings processed as described in sound-library.json.\n',encoding='utf-8')
    print(f'Acquired {len(assets)} recorded swishes; source and processing hashes retained.')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out-dir',type=Path,default=ROOT/'remotion-test-v2/public/sourced-sfx');args=p.parse_args();acquire(args.out_dir)
if __name__=='__main__':main()
