"""Check meaningful cue relationships and deterministic, bounded sound variants."""
import json
from pathlib import Path
import unittest
from build_preset_cues import compile_cues

ROOT=Path(__file__).resolve().parents[1]


class PresetSoundTests(unittest.TestCase):
    def test_text_cues_follow_actual_word_starts_and_use_variants(self):
        library=json.loads((ROOT/'remotion-test-v2/public/motion-sfx/sound-library.json').read_text())
        words=[{'text':text,'startFrame':i*7,'accent':i==2} for i,text in enumerate(['A','real','desktop','with','clear','words','and','motion'])]
        data=compile_cues(words,[],library,Path('/tmp/out'),Path('/tmp/sfx'),profile='rich')
        text=[c for c in data['cues'] if c['visual_id'].startswith('caption-word')]
        self.assertEqual([c['event_frame'] for c in text],[w['startFrame'] for w in words])
        self.assertGreater(len(set(c['asset_id'] for c in text)),3)
        self.assertEqual(text[2]['family'],'word_pop')
        self.assertGreater(text[2]['gain'],text[0]['gain'])

    def test_profiles_change_mix_choices_without_retiming_visual_events(self):
        library=json.loads((ROOT/'remotion-test-v2/public/motion-sfx/sound-library.json').read_text())
        words=[{'text':'Claude','startFrame':5,'accent':True},{'text':'works','startFrame':17}]
        event={'id':'real-move','sound_family':'camera_sweep','event_frame':30,'purpose':'Camera reaches focus'}
        rich=compile_cues(words,[event],library,Path('/tmp/out'),Path('/tmp/sfx'),profile='rich')
        soft=compile_cues(words,[event],library,Path('/tmp/out'),Path('/tmp/sfx'),profile='minimal')
        self.assertGreater(len(rich['cues']),len(soft['cues']))
        self.assertEqual(next(c for c in rich['cues'] if c['visual_id']=='real-move')['event_frame'],30)
        self.assertTrue(all(c['anchor']=='peak' and c['anchor_ms']>=0 for c in rich['cues']))

    def test_clean_default_keeps_animated_words_silent(self):
        words=[{'text':'Important','startFrame':0,'accent':True,'effect':'pill'}]
        self.assertEqual(compile_cues(words,[],{'assets':[]},Path('/tmp/out'),Path('/tmp/sfx'))['cues'],[])

    def test_clean_omits_crowded_duplicates_and_preserves_selected_recording(self):
        library={'assets':[{'id':'one','family':'soft_sweep','file':'one.wav','peak_anchor_ms':30}]}
        events=[{'id':'focus','event_frame':30,'asset_id':'one','sound_family':'soft_sweep','gain':.2,'purpose':'Focus crop'}, {'id':'redundant','event_frame':35,'sound_family':'soft_sweep','gain':.2,'purpose':'Duplicate move'}]
        data=compile_cues([],events,library,Path('/tmp/out'),Path('/tmp/sfx'))
        self.assertEqual(len(data['cues']),1);self.assertEqual(data['cues'][0]['asset_id'],'one');self.assertEqual(data['skipped'][0]['id'],'redundant')
        self.assertEqual(compile_cues([],events,library,Path('/tmp/out'),Path('/tmp/sfx'),profile='silent')['cues'],[])

    def test_motion_preserves_sync_points_varies_assets_and_prefers_manual_cues(self):
        folder = ROOT/'remotion-test-v2/public/studio-sfx'
        library = json.loads((folder/'sound-library.json').read_text())
        events = [
            {'id':'move-1','event_frame':15,'sound_family':'movement','purpose':'First move'},
            {'id':'move-2','event_frame':26,'sound_family':'movement','purpose':'Second move'},
            {'id':'automatic','event_frame':42,'sound_family':'impact','purpose':'Automatic contact'},
            {'id':'manual','event_frame':43,'asset_id':'click-snap-soft','priority':10,'purpose':'Chosen contact'},
        ]
        result = compile_cues([],events,library,folder,folder,profile='motion')
        cues = result['cues']
        self.assertEqual([cue['visual_id'] for cue in cues],['move-1','move-2','manual'])
        self.assertNotEqual(cues[0]['asset_id'],cues[1]['asset_id'])
        selected = next(asset for asset in library['assets'] if asset['id']=='click-snap-soft')
        self.assertEqual(cues[-1]['anchor_ms'],selected['sync_anchor_ms'])
        self.assertEqual(cues[-1]['anchor'],'sync')


if __name__=='__main__':unittest.main()
