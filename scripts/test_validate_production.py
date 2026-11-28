"""Behavioral regression checks for production delivery blockers."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from validate_production import validate


class ProductionValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "voice.wav").write_bytes(b"test audio revision")
        digest = hashlib.sha256(b"test audio revision").hexdigest()
        timing = {"fps":30,"method":"provider_word_boundaries","source_audio_sha256":digest,"words":[{"text":"Show","startFrame":0,"endFrame":10},{"text":"results.","startFrame":12,"endFrame":25}]}
        (self.root / "words.json").write_text(json.dumps(timing),encoding="utf-8")
        self.data = {"schema_version":1,"id":"demo","format":"showcase","canvas":{"width":1080,"height":1920,"fps":30,"duration_frames":60},"promise":{"first_payoff_by_frame":20},"script":"Show results.","narration":{"path":"voice.wav","sha256":digest,"timing_path":"words.json","timing_method":"provider_word_boundaries"},"assets":[{"id":"result","kind":"original_animation","origin":"Local renderer","evidence_scope":["demonstrates_result"]}],"claims":[{"id":"c","text":"Visible result","mode":"demonstration","asset_ids":["result"]}],"beats":[{"id":"proof","from":0,"to":60,"purpose":"result","visual_action":"Play result","asset_ids":["result"],"claim_ids":["c"]}],"sound_cues":[],"reviews":{}}
        self.data["promise"].update(audience="Creators",outcome="See the result")
        self.data["claims"][0]["scope"]="own_visual_example"

    def check_error(self, substring):
        result = validate(self.data,self.root)
        self.assertFalse(result["ok"])
        self.assertTrue(any(substring in item for item in result["errors"]),result)

    def test_draft_accepts_actual_result_but_reports_pending_review(self):
        result = validate(self.data,self.root)
        self.assertTrue(result["ok"],result)
        self.assertTrue(any("listening" in x for x in result["warnings"]))

    def test_document_cannot_substitute_for_demonstrated_result(self):
        self.data["assets"][0].update(kind="animated_screenshot",path="voice.wav",evidence_scope=["resource_exists"])
        self.check_error("demonstration needs actual")

    def test_original_animation_cannot_prove_external_product(self):
        self.data["claims"][0]["scope"]="external_product"
        self.check_error("demonstration needs actual")

    def test_invented_ui_cannot_replace_product_screenshot(self):
        self.data['beats'][0]['shows_product_ui']=True
        self.check_error('actual sourced screenshot')

    def test_sourced_screenshot_can_illustrate_product_without_live_demo(self):
        self.data['assets'][0].update(kind='product_screenshot',path='voice.wav',source_url='https://example.com/actual-ui.png',source_page='https://example.com/app',evidence_scope=['illustrates'])
        self.data['claims'][0].update(scope='external_product',mode='context')
        self.data['beats'][0]['shows_product_ui']=True
        result=validate(self.data,self.root)
        self.assertTrue(result['ok'],result)

    def test_product_logo_requires_sourced_brand_asset(self):
        self.data['beats'][0]['shows_product_logo']=True
        self.check_error('sourced logo')

    def test_empty_result_label_cannot_count_as_payoff(self):
        self.data["beats"][0]["claim_ids"]=[]
        self.check_error("payoff needs a claim")

    def test_picture_change_invalidates_a_passed_review(self):
        from validate_production import production_revision
        self.data["reviews"]["motion"]={"status":"passed","reviewer":"test","notes":"Reviewed actual frames","revision_sha256":production_revision(self.data,self.root)}
        self.data["beats"][0]["visual_action"]="A different result"
        result=validate(self.data,self.root)
        self.assertTrue(any("motion review is stale" in x for x in result["warnings"]))

    def test_changed_narration_invalidates_boundaries(self):
        (self.root/"voice.wav").write_bytes(b"a different performance")
        self.check_error("SHA256 mismatch")

    def test_unplanned_visual_gap_is_rejected(self):
        self.data["beats"][0]["from"]=5
        self.check_error("unplanned visual gap")

    def test_delivery_cannot_silently_pass_unreviewed_output(self):
        result=validate(self.data,self.root,"delivery")
        self.assertFalse(result["ok"])
        self.assertTrue(any("phone review" in x for x in result["errors"]))

    def test_sound_peak_cannot_require_negative_playback_start(self):
        self.data["sound_cues"]=[{"asset_id":"result","event_frame":1,"anchor":"peak","anchor_offset_frames":5,"gain":.2,"purpose":"Landing"}]
        self.check_error("outside composition")

    def test_late_payoff_and_script_mismatch_are_rejected(self):
        self.data["beats"]=[{**self.data["beats"][0],"id":"intro","purpose":"context","to":30},{**self.data["beats"][0],"from":30}]
        self.data["script"]="A different promise."
        self.check_error("first useful payoff")
        self.check_error("script and timing tokens differ")

    def attach_master(self):
        from validate_production import sha256
        (self.root / "master.wav").write_bytes(b"a mastered mix")
        receipt = {"source_voice_sha256": self.data["narration"]["sha256"],
                   "alignment_sha256": sha256(self.root / "words.json"),
                   "output_sha256": sha256(self.root / "master.wav"), "duration_sec": 2}
        (self.root / "master.mix.json").write_text(json.dumps(receipt), encoding="utf-8")
        self.data["audio_master"] = {"path": "master.wav", "sha256": sha256(self.root / "master.wav"),
            "mix_receipt_path": "master.mix.json", "mix_receipt_sha256": sha256(self.root / "master.mix.json")}

    def test_malformed_container_types_are_rejected_without_crashing(self):
        for key in ("canvas", "promise", "narration", "assets", "claims", "beats", "sound_cues", "reviews", "source_dependencies"):
            with self.subTest(key=key):
                invalid = copy.deepcopy(self.data)
                invalid[key] = "wrong container"
                result = validate(invalid, self.root)
                self.assertFalse(result["ok"])
                self.assertTrue(any(f"$.{key}" in error for error in result["errors"]), result)

    def test_boolean_is_not_a_numeric_canvas_dimension(self):
        self.data["canvas"]["width"] = True
        self.check_error("expected integer")

    def test_missing_source_dependency_is_rejected(self):
        self.data["source_dependencies"] = ["missing-renderer.tsx"]
        self.check_error("source dependency: file does not exist")

    def test_audio_asset_cannot_be_visible_payoff_evidence(self):
        self.data["assets"][0].update(kind="audio", path="voice.wav")
        self.data["claims"][0]["mode"] = "illustration"
        self.check_error("payoff needs a claim tied to visible")

    def test_word_intervals_cannot_all_overlap(self):
        path = self.root / "words.json"
        timing = json.loads(path.read_text(encoding="utf-8"))
        timing["words"][1]["startFrame"] = 0
        path.write_text(json.dumps(timing), encoding="utf-8")
        self.check_error("word intervals overlap")

    def test_changed_master_and_changed_receipt_are_detected(self):
        self.attach_master()
        self.assertTrue(validate(self.data, self.root)["ok"])
        (self.root / "master.wav").write_bytes(b"a different mix")
        self.check_error("audio master: SHA256 mismatch")

    def test_receipt_cannot_describe_a_different_master(self):
        from validate_production import sha256
        self.attach_master()
        receipt_path = self.root / "master.mix.json"
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        receipt["output_sha256"] = "0" * 64
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        self.data["audio_master"]["mix_receipt_sha256"] = sha256(receipt_path)
        self.check_error("mix receipt is not bound")

    def test_stale_renderer_manifest_is_rejected(self):
        self.data["renderer_manifest_path"] = "renderer.json"
        (self.root / "renderer.json").write_text(json.dumps(self.data), encoding="utf-8")
        self.assertTrue(validate(self.data, self.root)["ok"])
        self.data["beats"][0]["visual_action"] = "Different actual picture"
        self.check_error("renderer manifest differs")

    def test_capture_provenance_changes_invalidate_picture_reviews(self):
        from validate_production import production_revision, sha256
        (self.root / "capture.mp4").write_bytes(b"captured state change")
        sidecar_path = self.root / "capture.provenance.json"
        sidecar = {"asset_kind": "live_capture", "output_sha256": sha256(self.root / "capture.mp4"), "events": ["actual click"]}
        sidecar_path.write_text(json.dumps(sidecar), encoding="utf-8")
        self.data["assets"][0].update(kind="live_capture", path="capture.mp4", capture_sidecar="capture.provenance.json")
        self.data["reviews"]["motion"] = {"status": "passed", "reviewer": "test", "notes": "Reviewed original capture", "revision_sha256": production_revision(self.data, self.root)}
        sidecar["events"] = ["different claimed event"]
        sidecar_path.write_text(json.dumps(sidecar), encoding="utf-8")
        result = validate(self.data, self.root)
        self.assertTrue(any("motion review is stale" in warning for warning in result["warnings"]), result)

    def test_renderer_review_receipts_do_not_create_revision_recursion(self):
        from validate_production import production_revision
        self.data["renderer_manifest_path"] = "renderer.json"
        self.data["source_dependencies"] = ["renderer.json"]
        path = self.root / "renderer.json"
        path.write_text(json.dumps(self.data), encoding="utf-8")
        revision = production_revision(self.data, self.root)
        review = {"status": "passed", "reviewer": "test", "notes": "Inspected picture", "revision_sha256": revision}
        self.data["reviews"]["motion"] = review
        path.write_text(json.dumps(self.data), encoding="utf-8")
        self.assertEqual(revision, production_revision(self.data, self.root))
        result = validate(self.data, self.root)
        self.assertTrue(result["ok"], result)
        self.assertFalse(any("motion review is stale" in warning for warning in result["warnings"]), result)

    def attach_verbatim_captions(self):
        self.data["beats"][0]["words"] = [{"text": "Show!", "startFrame": 0, "endFrame": 10},
                                         {"text": "results?", "startFrame": 12, "endFrame": 25}]

    def test_verbatim_captions_preserve_editorial_punctuation(self):
        self.attach_verbatim_captions()
        result = validate(self.data, self.root)
        self.assertTrue(result["ok"], result)

    def test_changed_embedded_caption_word_is_rejected(self):
        self.attach_verbatim_captions()
        self.data["beats"][0]["words"][1]["text"] = "a different claim"
        self.check_error("embedded verbatim caption tokens differ")

    def test_caption_frames_are_compared_after_adding_beat_offset(self):
        first = {**self.data["beats"][0], "to": 12,
                 "words": [{"text": "Show", "startFrame": 0, "endFrame": 10}]}
        second = {**self.data["beats"][0], "id": "second", "from": 12,
                  "words": [{"text": "results.", "startFrame": 0, "endFrame": 13}]}
        self.data["beats"] = [first, second]
        self.assertTrue(validate(self.data, self.root)["ok"])
        second["words"][0]["startFrame"] = 4
        self.check_error("absolute caption frames differ")

    def test_missing_embedded_caption_frame_is_rejected(self):
        self.attach_verbatim_captions()
        del self.data["beats"][0]["words"][0]["endFrame"]
        self.check_error("missing/invalid local caption frames")

    def test_editorial_condensation_needs_source_refs_and_revision_review(self):
        from validate_production import production_revision
        self.data["caption_mode"] = "editorial"
        self.data["beats"][0]["words"] = [{"text": "Outcome", "startFrame": 0, "endFrame": 25,
                                            "timing_refs": [0, 1]}]
        result = validate(self.data, self.root)
        self.assertTrue(result["ok"], result)
        self.assertTrue(any("captions review has not passed" in warning for warning in result["warnings"]), result)
        delivery = validate(self.data, self.root, "delivery")
        self.assertTrue(any("captions review has not passed" in error for error in delivery["errors"]), delivery)
        self.data["reviews"]["captions"] = {"status": "passed", "reviewer": "test editor",
            "notes": "Condensation preserves the spoken meaning and matches its source interval",
            "revision_sha256": production_revision(self.data, self.root)}
        result = validate(self.data, self.root)
        self.assertFalse(any("captions review" in warning for warning in result["warnings"]), result)
        self.data["beats"][0]["words"][0]["text"] = "A revised condensation"
        result = validate(self.data, self.root)
        self.assertTrue(any("captions review is stale" in warning for warning in result["warnings"]), result)

    def test_editorial_captions_cannot_omit_or_fabricate_timing_refs(self):
        self.data["caption_mode"] = "editorial"
        self.data["beats"][0]["words"] = [{"text": "Outcome", "startFrame": 0, "endFrame": 25}]
        self.check_error("editorial captions need timing_refs")
        self.data["beats"][0]["words"][0]["timing_refs"] = [500]
        self.check_error("editorial captions need timing_refs")

    def test_malformed_embedded_caption_mode_is_rejected_without_crashing(self):
        self.attach_verbatim_captions()
        self.data["caption_mode"] = {"mode": "editorial"}
        self.check_error("caption_mode must be")


if __name__=="__main__":unittest.main()
