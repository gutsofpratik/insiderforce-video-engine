"""Binding failures that would otherwise create convincing but incorrect video output."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from muse_pipeline import compile_plan
ROOT=Path(__file__).resolve().parents[1]
class MusePlanTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.public=self.root/'public';self.public.mkdir();(self.public/'voice.wav').write_bytes(b'actual fixture audio');(self.public/'ui.png').write_bytes(b'actual fixture source')
        digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        self.words={'fps':30,'duration_sec':2,'method':'provider_word_boundaries','source_audio_sha256':digest(self.public/'voice.wav'),'words':[{'text':w,'startFrame':i*10,'endFrame':i*10+8} for i,w in enumerate(['See','the','actual','changes'])]}
        self.registry=json.loads((ROOT/'remotion-test-v2/src/advancedPresets.catalog.json').read_text())
        self.plan={'id':'test','subject':'An actual product','script':'See the actual changes.','fps':30,'voice_path':'public/voice.wav','assets':[{'id':'ui','kind':'product_screenshot','path':'public/ui.png','width':1920,'height':1080,'sha256':digest(self.public/'ui.png'),'source_url':'https://example.org/original.png'}],'beats':[{'id':'show','word_range':[0,4],'role':'hook','understanding':'Locate the changes','preset':'cinematic-resource','resources':[{'asset_id':'ui'}],'accent_word_indices':[3],'motion_anchor_words':[2]}]}
    def compile(self):return compile_plan(self.plan,self.words,self.root,self.public,self.registry)
    def test_actual_words_bind_semantic_motion_and_accent_without_product_keywords(self):
        result=self.compile();self.assertEqual(result['beats'][0]['anchors'],[20]);self.assertTrue(result['beats'][0]['words'][3]['accent']);self.assertFalse(result['beats'][0]['words'][0]['accent']);self.assertEqual(result['beats'][0]['words'][3]['text'],'changes.')
    def test_changed_voice_or_asset_blocks_stale_map(self):
        for path in ['voice.wav','ui.png']:
            with self.subTest(path=path):
                original=(self.public/path).read_bytes();(self.public/path).write_bytes(b'changed')
                with self.assertRaises(ValueError):self.compile()
                (self.public/path).write_bytes(original)
    def test_script_gap_and_outside_crop_are_rejected(self):
        self.plan['beats'][0]['word_range']=[1,4]
        with self.assertRaises(ValueError):self.compile()
        self.plan['beats'][0]['word_range']=[0,4];self.plan['beats'][0]['resources'][0]['crop']={'x':.9,'y':0,'width':.3,'height':1}
        with self.assertRaises(ValueError):self.compile()
    def test_focus_cannot_slide_between_unrelated_sources(self):
        self.plan['assets'].append({**self.plan['assets'][0],'id':'other','path':'public/other.png'});(self.public/'other.png').write_bytes((self.public/'ui.png').read_bytes())
        self.plan['beats'][0].update(preset='detail-relay',resources=[{'asset_id':'ui'},{'asset_id':'other'}])
        with self.assertRaisesRegex(ValueError,'same actual image'):self.compile()
    def test_invented_timing_or_missing_resources_do_not_render(self):
        self.words['method']='character_proportional'
        with self.assertRaises(ValueError):self.compile()
        self.words['method']='provider_word_boundaries';self.plan['beats'][0]['preset']='workflow-relay'
        with self.assertRaisesRegex(ValueError,'lacks required'):self.compile()
    def test_static_ui_does_not_become_a_behavior_demo(self):
        self.plan['beats'][0]['evidence_mode']='demonstration'
        with self.assertRaisesRegex(ValueError,'still screenshot'):self.compile()
    def test_existing_nested_acoustic_provenance_is_accepted_without_invented_timing(self):
        self.words['source']={'sha256':self.words.pop('source_audio_sha256'),'duration_sec':self.words.pop('duration_sec')}
        self.words['provenance']={'method':'faster_whisper_acoustic_asr_word_estimates'};self.words.pop('method')
        self.assertEqual(self.compile()['timing_provenance']['method'],'faster_whisper_acoustic_asr_word_estimates')
    def test_words_beyond_the_real_recording_are_rejected(self):
        self.words['words'][-1]['endFrame']=200
        with self.assertRaisesRegex(ValueError,'boundaries'):self.compile()
    def test_animation_events_do_not_implicitly_create_sound_events(self):
        result=self.compile();self.assertGreater(len(result['motion_events']),0);self.assertEqual(result['audio_events'],[])
        self.plan['beats'][0]['sound_events']=[{'id':'move','anchor_word':2,'offset_frames':3,'asset_id':'swish-short','purpose':'Camera reaches the detail'}]
        event=self.compile()['audio_events'][0];self.assertEqual(event['event_frame'],23);self.assertEqual(event['id'],'show-move')
    def test_text_led_topic_does_not_inherit_sample_assets_or_copy(self):
        self.plan.update(subject='Personal habits', assets=[])
        self.plan['beats'][0].update(preset='auto', resources=[])
        result = self.compile()
        self.assertEqual(result['subject'], 'Personal habits')
        self.assertEqual(result['script'], self.plan['script'])
        self.assertEqual(result['beats'][0]['preset'], 'editorial-type')
        self.assertEqual(result['beats'][0]['resources'], [])
        self.assertIsNone(result['brand_src'])
        self.assertIn('pop', {event['sound_family'] for event in result['motion_events']})
        self.plan['beats'][0]['sound']='silent'
        self.assertEqual(self.compile()['motion_events'],[])
        self.plan['subject'] = ''
        with self.assertRaisesRegex(ValueError, 'requested topic'):
            self.compile()

    def test_handoff_keeps_word_boundaries_and_cues_the_visual_handoff(self):
        first = self.plan['beats'][0]
        first.update(word_range=[0, 2], accent_word_indices=[], motion_anchor_words=[])
        second = {**first, 'id': 'detail', 'role': 'proof', 'word_range': [2, 4]}
        self.plan['beats'].append(second)
        cut = self.compile()
        second['transition'] = {'id': 'scan-gate-northwest', 'frames': 12, 'accent': '#4d7771'}
        result = self.compile()
        self.assertEqual(result['canvas'], cut['canvas'])
        self.assertEqual(result['beats'][1]['words'], cut['beats'][1]['words'])
        self.assertEqual(result['beats'][1]['transition'], second['transition'])
        cue = next(event for event in result['motion_events'] if 'transition' in event)
        self.assertEqual((cue['event_frame'], cue['asset_id']), (26, 'digital-scan-subtle'))
        second['sound'] = 'silent'
        self.assertTrue(self.compile()['beats'][1]['transition'])
        self.assertFalse(any('transition' in event for event in self.compile()['motion_events']))

    def test_handoff_rejects_unknown_and_first_beat_and_cuts_short_beat(self):
        first = self.plan['beats'][0]
        first.update(word_range=[0, 2], accent_word_indices=[], motion_anchor_words=[])
        second = {**first, 'id': 'second', 'role': 'comparison', 'word_range': [2, 3]}
        third = {**first, 'id': 'third', 'word_range': [3, 4]}
        self.plan['beats'].extend((second, third))
        first['transition'] = 'track-push-up'
        with self.assertRaisesRegex(ValueError, 'previous beat'):
            self.compile()
        first['transition'] = 'cut'
        second['transition'] = 'unknown'
        with self.assertRaisesRegex(ValueError, 'Unknown shot transition'):
            self.compile()
        second['transition'] = 'track-push-up'
        result = self.compile()
        self.assertNotIn('transition', result['beats'][1])
        self.assertIn('transition replaced by a cut', ' '.join(result['warnings']))

    def test_automatic_selection_keeps_a_cut_even_when_the_beat_has_room(self):
        first = self.plan['beats'][0]
        first.update(word_range=[0, 2], accent_word_indices=[], motion_anchor_words=[])
        second = {**first, 'id': 'next', 'role': 'proof', 'word_range': [2, 4]}
        self.plan['beats'].append(second)
        bare = self.compile()
        for request in ('auto', 'cut', {'id': 'auto', 'frames': 10}):
            with self.subTest(request=request):
                second['transition'] = request
                self.assertEqual(self.compile(), bare)

    def test_editorial_graphic_requires_readable_items_and_binds_stage_cues(self):
        self.plan['assets'] = []
        beat = self.plan['beats'][0]
        beat.update(preset='input-output', resources=[], headline='Transform a draft', graphic_items=['Notes'])
        with self.assertRaisesRegex(ValueError, 'graphic_items'):
            self.compile()
        beat['graphic_items'].append('Organized draft')
        result = self.compile()
        self.assertEqual(result['beats'][0]['graphic_items'], beat['graphic_items'])
        graphic_cues = [e for e in result['motion_events'] if '-graphic-' in e['id']]
        self.assertEqual([(e['event_frame'], e['sound_family']) for e in graphic_cues], [(8, 'digital'), (14, 'data')])

    def test_two_line_title_scores_each_landing_when_there_is_room(self):
        first = self.plan['beats'][0]
        first.update(preset='editorial-type', resources=[], headline='The setup\nThe payoff', accent_word_indices=[])
        cues = self.compile()['motion_events']
        self.assertEqual([(e['event_frame'], e['sound_family']) for e in cues], [(9, 'pop'), (19, 'contact')])
        first.update(word_range=[0, 2], motion_anchor_words=[])
        self.plan['beats'].append({**first, 'id': 'next', 'headline': '', 'word_range': [2, 4]})
        self.assertEqual([e['event_frame'] for e in self.compile()['motion_events'] if e['id'].startswith('show-')], [5])
if __name__=='__main__':unittest.main()
