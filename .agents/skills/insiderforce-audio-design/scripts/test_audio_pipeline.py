"""Regression checks for observed timing, cue placement and mix failure modes."""
import asyncio
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

from align_narration import compare_script
from audio_utils import music_envelope, phrase_intervals, source_hash, validate_alignment
from generate_voiceover import leading_silence_trim, synth_with_boundaries
from mix_audio import peak_anchor_ms, place_cue


class AudioRegressionTests(unittest.TestCase):
    def test_interword_pause_does_not_trim_opening_speech(self):
        self.assertEqual(leading_silence_trim('silence_start: 0.35\nsilence_end: 0.55'), 0)
        self.assertAlmostEqual(leading_silence_trim('silence_start: 0\nsilence_end: 0.24'), .21)

    def test_phrase_duck_holds_between_words_and_recovers_smoothly(self):
        words = [{"start_ms": 1000, "end_ms": 1500}, {"start_ms": 1600, "end_ms": 2000}]
        self.assertEqual(phrase_intervals(words), [(1000., 2000.)])
        gain = music_envelope(4000, 1000, words)
        self.assertAlmostEqual(gain[1550], .15)
        self.assertAlmostEqual(gain[2700], .22)
        self.assertAlmostEqual(gain[0], 0)
        self.assertLess(np.max(np.abs(np.diff(gain))), .002)

    def test_negative_start_trims_effect_instead_of_delaying_impact(self):
        target = np.zeros((20, 2))
        effect = np.repeat(np.arange(1, 11)[:, None], 2, axis=1)
        result = place_cue(target, effect, -5, 1)
        np.testing.assert_array_equal(target[:5, 0], [6, 7, 8, 9, 10])
        self.assertEqual(result['trimmed_start_samples'], 5)

    def test_peak_anchor_measures_asset_not_fixed_prelap(self):
        effect = np.zeros((400, 2))
        effect[150:160] = .5
        self.assertEqual(peak_anchor_ms(effect, 1000), 150)

    def test_stale_audio_and_out_of_bounds_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / 'source.wav'
            source.write_bytes(b'first recording')
            data = {'source': {'sha256': source_hash(source)}, 'words': [
                {'text': 'hello', 'start_ms': 0, 'end_ms': 1200}],
                'provenance': {'method': 'provider_word_boundaries'}}
            source.write_bytes(b'different recording')
            errors = validate_alignment(data, 1000, source)['errors']
            self.assertTrue(any('outside' in error for error in errors))
            self.assertTrue(any('stale' in error for error in errors))

    def test_script_mismatch_is_reported_without_inventing_timings(self):
        words = [{'text': 'use', 'start_ms': 0, 'end_ms': 100, 'review_reasons': []},
                 {'text': 'Claude', 'start_ms': 150, 'end_ms': 400, 'review_reasons': []}]
        report = compare_script('use Claude Code now', words)
        self.assertTrue(report['mismatches'])
        self.assertEqual(len(words), 2)
        self.assertEqual(words[-1]['end_ms'], 400)

    def test_provider_retry_discards_partial_stream(self):
        attempts = []
        class Stream:
            def __init__(self, **_):
                self.index = len(attempts)
                attempts.append(self)
            async def stream(self):
                yield {'type': 'audio', 'data': b'partial' if self.index == 0 else b'final'}
                if self.index == 0:
                    import edge_tts
                    raise edge_tts.exceptions.NoAudioReceived('temporary')
                yield {'type': 'WordBoundary', 'offset': 0, 'duration': 1000000, 'text': 'Hello'}
        async def instant_sleep(_):
            return None
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'raw.mp3'
            with patch('generate_voiceover.edge_tts.Communicate', Stream), patch('generate_voiceover.asyncio.sleep', instant_sleep):
                words = asyncio.run(synth_with_boundaries('Hello', 'test', '+0%', '+0Hz', path))
            self.assertEqual(path.read_bytes(), b'final')
            self.assertEqual(len(words), 1)

    def test_silent_export_reports_failure_as_valid_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'silence.wav'
            wavfile.write(path, 16000, np.zeros(16000, dtype=np.int16))
            result = subprocess.run([sys.executable, str(Path(__file__).with_name('audio_qa.py')),
                                     '--media', str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertFalse(json.loads(result.stdout)['passed'])

    def test_two_pass_master_controls_summed_stem_peaks(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            sr = 44100
            t = np.arange(sr * 3) / sr
            signal = (.6 * np.sin(2 * np.pi * 180 * t)).astype(np.float32)
            voice, music, alignment, master = [directory / name for name in
                                               ('voice.wav', 'music.wav', 'words.json', 'master.wav')]
            wavfile.write(voice, sr, signal)
            wavfile.write(music, sr, signal)
            alignment.write_text(json.dumps({'source': {'sha256': source_hash(voice)},
                'provenance': {'method': 'synthetic_test_intervals'}, 'words': [
                    {'text': 'test', 'start_ms': 500, 'end_ms': 2400}]}), encoding='utf-8')
            result = subprocess.run([sys.executable, str(Path(__file__).with_name('mix_audio.py')),
                '--voice', str(voice), '--music', str(music), '--alignment', str(alignment),
                '--speech-gain', '1', '--idle-gain', '1', '--out', str(master)],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(master.with_suffix('.mix.json').read_text())
            self.assertLessEqual(float(report['final_loudness']['input_tp']), -1.45)
            self.assertAlmostEqual(float(report['final_loudness']['input_i']), -14, delta=.5)


if __name__ == '__main__':
    unittest.main()
