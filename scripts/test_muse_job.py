"""Cancellation must win even when a subprocess exits before its polling loop."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import muse_job
class JobCancellationTests(unittest.TestCase):
    def test_cancel_during_an_immediately_finished_stage_never_commits_a_video(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);public=root/'remotion-test-v2/public';public.mkdir(parents=True)
            (root/'remotion-test-v2/src').mkdir();(root/'remotion-test-v2/src/advancedPresets.catalog.json').write_text('{"presets":[]}')
            (public/'voice.wav').write_bytes(b'voice');(public/'words.json').write_text('{"words":[]}')
            plan=root/'plan.json';plan.write_text(json.dumps({'subject':'My topic','script':'A real script','assets':[{}],'beats':[{}],'voice_path':'remotion-test-v2/public/voice.wav','timing_path':'remotion-test-v2/public/words.json'}))
            job=public/'muse_jobs/cancel-test'
            class FinishedProcess:
                returncode=0
                def __init__(self,*args,**kwargs):(job/'cancel.request').write_text('cancelled during stage')
                def poll(self):return 0
            timeline={'words':[],'beats':[],'motion_events':[],'canvas':{'duration_frames':60,'fps':30}}
            with patch.object(muse_job,'ROOT',root),patch.object(muse_job,'PUBLIC',public),patch.object(muse_job,'compile_plan',return_value=timeline),patch.object(muse_job.subprocess,'Popen',FinishedProcess):
                with self.assertRaises(InterruptedError):muse_job.run_job('cancel-test',plan)
            self.assertEqual(json.loads((job/'status.json').read_text())['status'],'cancelled');self.assertFalse((job/'receipt.json').exists())

    def test_user_library_resolves_selected_file_and_rejects_changed_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            public = Path(directory)
            library = public / 'user-sfx'
            library.mkdir()
            sound = library / 'move.wav'
            sound.write_bytes(b'user-selected effect fixture')
            manifest = library / 'sound-library.json'
            manifest.write_text(json.dumps({'assets': [{
                'id': 'approved-move',
                'family': 'transition',
                'file': sound.name,
                'peak_anchor_ms': 50,
                'sha256': muse_job.sha(sound),
            }]}), encoding='utf-8')
            assets = muse_job.load_user_sounds(manifest, public)
            self.assertEqual(assets[0]['file'], 'user-sfx/move.wav')
            sound.write_bytes(b'changed fixture')
            with self.assertRaisesRegex(ValueError, 'bytes differ'):
                muse_job.load_user_sounds(manifest, public)

if __name__=='__main__':unittest.main()
