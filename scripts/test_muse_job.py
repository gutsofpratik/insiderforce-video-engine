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
            for name in ['sourced-sfx']:
                (public/name).mkdir();(public/name/'sound-library.json').write_text('{"assets":[]}')
            (public/'voice.wav').write_bytes(b'voice');(public/'words.json').write_text('{"words":[]}')
            plan=root/'plan.json';plan.write_text(json.dumps({'script':'A real script','assets':[{}],'beats':[{}],'voice_path':'remotion-test-v2/public/voice.wav','timing_path':'remotion-test-v2/public/words.json'}))
            job=public/'muse_jobs/cancel-test'
            class FinishedProcess:
                returncode=0
                def __init__(self,*args,**kwargs):(job/'cancel.request').write_text('cancelled during stage')
                def poll(self):return 0
            timeline={'words':[],'beats':[],'motion_events':[],'canvas':{'duration_frames':60,'fps':30}}
            with patch.object(muse_job,'ROOT',root),patch.object(muse_job,'PUBLIC',public),patch.object(muse_job,'compile_plan',return_value=timeline),patch.object(muse_job.subprocess,'Popen',FinishedProcess):
                with self.assertRaises(InterruptedError):muse_job.run_job('cancel-test',plan)
            self.assertEqual(json.loads((job/'status.json').read_text())['status'],'cancelled');self.assertFalse((job/'receipt.json').exists())
if __name__=='__main__':unittest.main()
