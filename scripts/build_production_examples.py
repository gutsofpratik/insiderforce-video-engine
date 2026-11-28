"""Build original example narration and manifest-driven shot data.

Generated word timestamps use provider boundaries, not character allocation.
These examples demonstrate our production engine; they do not endorse or prove a
third-party AI product. Existing renders and narration are left intact.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/"remotion-test-v2/public"
FPS=30


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False),encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode",choices=["listicle","comparison","workflow","all"],default="all")
    parser.add_argument("--regenerate-voice",action="store_true")
    args=parser.parse_args()
    episodes=json.loads((ROOT/"production/episodes.json").read_text(encoding="utf-8"))
    generator=ROOT/".agents/skills/insiderforce-audio-design/scripts/generate_voiceover.py"
    for key,episode in episodes.items():
        if args.episode not in (key,"all"):continue
        directory=PUBLIC/"production"/key;directory.mkdir(parents=True,exist_ok=True)
        script=" ".join(c["text"] for c in episode["clauses"])
        voice=directory/"voiceover.wav";timing=directory/"words.json"
        if args.regenerate_voice or not voice.exists() or not timing.exists():
            subprocess.run([sys.executable,str(generator),"--text",script,"--out-wav",str(voice),"--out-json",str(timing),"--rate=+20%","--pitch=+0Hz","--fps",str(FPS)],check=True)
        td=json.loads(timing.read_text(encoding="utf-8"))
        if td.get("method")!="provider_word_boundaries" or td.get("source_audio_sha256")!=digest(voice):
            raise ValueError(f"{key}: cached timing provenance is missing/stale; use --regenerate-voice. Never rebind guessed timings to a new recording.")
        words=td["words"]
        import re
        normalize=lambda t:re.findall(r"[\w]+(?:['’][\w]+)?",t.casefold())
        expected=normalize(script);observed=normalize(" ".join(w["text"] for w in words))
        if expected!=observed:raise ValueError(f"{key}: provider tokenization needs reconciliation before rendering")
        script_matches=list(re.finditer(r"[\w]+(?:['’][\w]+)?",script))
        display_words=[m.group()+script[m.end():script_matches[i+1].start() if i+1<len(script_matches) else len(script)].strip() for i,m in enumerate(script_matches)]
        if len(display_words)!=len(words):raise ValueError("Multi-token provider boundaries need explicit reconciliation")
        duration=max(math.ceil(td["duration_sec"]*FPS)+15,words[-1]["endFrame"]+15)
        beats=[];cursor=0;word_cursor=0
        for i,clause in enumerate(episode["clauses"]):
            wanted=len(normalize(clause["text"]));collected=0;begin=word_cursor
            while word_cursor<len(words) and collected<wanted:
                collected+=len(normalize(words[word_cursor]["text"]));word_cursor+=1
            end=duration if i==len(episode["clauses"])-1 else round(words[word_cursor]["startFrame"])
            beats.append({"id":clause["id"],"from":cursor,"to":end,"purpose":clause["purpose"],"view":clause["view"],"spoken_text":clause["text"],"visual_action":clause["claim"],"asset_ids":["local-ui"] if clause["view"].startswith('live-') else ["original-motion"],"claim_ids":[clause["id"]],"words":[{**w,"text":display_words[begin+j],"startFrame":w["startFrame"]-cursor,"endFrame":w["endFrame"]-cursor} for j,w in enumerate(words[begin:word_cursor])],"transition":"cut or shared object, selected by meaning"})
            cursor=end
        rel=lambda p:p.relative_to(ROOT).as_posix()
        assets=[{"id":"original-motion","kind":"original_animation","path":"remotion-test-v2/src/ProofFirstShort.tsx","origin":"Original frame-addressable animation authored for this calibration; no third-party product outcome claimed.","evidence_scope":["illustrates","demonstrates_result"]}]
        if key=="workflow":
            capture=directory/"layout-interaction.mp4"
            if not capture.exists():raise FileNotFoundError("Run node scripts/capture_layout_fixture.cjs first")
            assets.append({"id":"local-ui","kind":"live_capture","path":rel(capture),"sha256":digest(capture),"capture_sidecar":rel(Path(str(capture)+".provenance.json")),"origin":"Original local interactive layout fixture, captured with a real browser click. Not a third-party tool demonstration.","evidence_scope":["demonstrates_result","demonstrates_interaction"]})
        cues=[]
        for beat in beats:
            view=beat["view"]
            event_spec={"result":("cue-pop",18),"comparison":("cue-air",52),"continuity":("cue-pop",52),"contact":("cue-sub",48),"live-action":("cue-click",50)}.get(view)
            if event_spec:
                cueid,offset=event_spec
                anchor_ms={"cue-click":10,"cue-air":110,"cue-pop":0,"cue-sub":0}[cueid]
                cues.append({"asset_id":cueid,"event_frame":beat["from"]+offset,"anchor":"contact" if cueid=="cue-click" else "peak","anchor_offset_frames":anchor_ms*FPS/1000,"purpose":beat["visual_action"],"gain":.20})
        for aid,filename in [("cue-pop","pop_woody.wav"),("cue-click","click_tactile.wav"),("cue-air","whoosh_air.wav"),("cue-sub","sub_impact.wav"),("music","music_bed_modern.wav")]:
            p=PUBLIC/"production/audio"/filename
            assets.append({"id":aid,"kind":"audio","path":rel(p),"sha256":digest(p),"origin":"Local procedural SFX generator; authored approximation, not extracted reference audio.","evidence_scope":["illustrates"]})
        manifest={"$schema":"../production.schema.json","schema_version":1,"id":f"proof-first-{key}","format":episode["format"],"title":episode["title"],"canvas":{"width":1080,"height":1920,"fps":FPS,"duration_frames":duration},"promise":{"audience":episode["audience"],"outcome":episode["outcome"],"first_payoff_by_frame":30},"script":script,"narration":{"path":rel(voice),"sha256":digest(voice),"timing_path":rel(timing),"timing_method":"provider_word_boundaries"},"assets":assets,"claims":[{"id":c["id"],"text":c["claim"],"mode":"demonstration" if c["view"].startswith('live-') else "illustration","asset_ids":["local-ui"] if c["view"].startswith('live-') else ["original-motion"]} for c in episode["clauses"]],"beats":beats,"sound_cues":cues,"reviews":{gate:{"status":"pending","notes":"Review the actual rendered revision; not automatically approved."} for gate in ["script","storyboard","motion","silent","listening","phone"]}}
        manifest["source_dependencies"]=["remotion-test-v2/src/ProofFirstShort.tsx","remotion-test-v2/src/Primitives.tsx","remotion-test-v2/src/MotionToolkit.tsx","remotion-test-v2/src/TextLayout.ts"]
        manifest["source_dependencies"].extend(["remotion-test-v2/src/Root.tsx","production/episodes.json"])
        if key=="workflow":manifest["source_dependencies"].extend(["remotion-test-v2/public/production/workflow/before.png","remotion-test-v2/public/production/workflow/after.png","production/examples/layout-check.html","scripts/capture_layout_fixture.cjs"])
        manifest["renderer_manifest_path"]=f"remotion-test-v2/src/production/{key}.json"
        for claim in manifest["claims"]:claim["scope"]="own_visual_example"
        previous_path=ROOT/"production/manifests"/(key+".json")
        if previous_path.exists():
            previous=json.loads(previous_path.read_text(encoding="utf-8"))
            # Preserve review receipts; validation checks their revision and flags
            # stale reviews automatically after any source or plan change.
            manifest["reviews"]=previous.get("reviews",manifest["reviews"])
        write(ROOT/"production/manifests"/(key+".json"),manifest)
        # Renderer consumes the same timing/beat payload as validation.
        write(ROOT/"remotion-test-v2/src/production"/(key+".json"),manifest)
        print(f"{key}: {duration/FPS:.2f}s, {len(words)} provider words; manifest generated",flush=True)
    return 0


if __name__=="__main__":raise SystemExit(main())
