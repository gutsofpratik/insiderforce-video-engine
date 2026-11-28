"""Validate production evidence, timeline and timing invariants. No external packages.

Paths in a manifest are relative to the repository root, never its own directory.
Draft validation reports unfinished editorial reviews; delivery requires them.
The validator cannot decide visual appeal or replace a listening review.

Embedded beat.words are verbatim by default and must match source word boundaries
within one frame. Explicit caption_mode="editorial" permits condensed/rephrased
captions with timing_refs (zero-based source word indices) on each displayed word
and a revision-bound reviews.captions gate before delivery.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "production/production.schema.json"
REVIEW_GATES = ("script", "storyboard", "motion", "silent", "listening", "phone")
KINDS = {"live_capture", "screenshot", "animated_screenshot", "terminal_reconstruction", "original_graphic", "original_animation", "reference_excerpt", "audio", "unverified", "sourced_logo", "product_screenshot", "product_recording", "sourced_media"}
SCOPES = {"context", "resource_exists", "illustrates", "demonstrates_result", "demonstrates_interaction"}
PURPOSES = {"hook", "proof", "result", "explanation", "contrast", "context", "cta", "transition"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def tokens(text: str) -> list[str]:
    return re.findall(r"[\w]+(?:['’][\w]+)?", text.casefold())


def reviewable_plan(data: dict) -> dict:
    return {key: value for key, value in data.items() if key not in {"reviews", "render", "revision_sha256"}}


def schema_errors(value, schema: dict, document: dict | None = None, location: str = "$") -> list[str]:
    """Enforce the JSON Schema keywords used by our bundled manifest schema.

    This deliberately is not a general JSON Schema engine. Unsupported validation
    keywords fail explicitly so a future schema change cannot silently weaken checks.
    """
    document = schema if document is None else document
    supported = {"$schema", "$ref", "$defs", "title", "description", "type", "required", "properties",
                 "items", "enum", "const", "minimum", "exclusiveMinimum", "minLength", "pattern", "minItems"}
    unknown = set(schema) - supported
    if unknown:
        return [f"{location}: unsupported schema keyword(s): {', '.join(sorted(unknown))}"]
    if "$ref" in schema:
        reference = schema["$ref"]
        if not reference.startswith("#/"):
            return [f"{location}: only bundled local schema references are supported"]
        target = document
        try:
            for component in reference[2:].split("/"):
                target = target[component.replace("~1", "/").replace("~0", "~")]
        except (KeyError, TypeError):
            return [f"{location}: unresolved schema reference {reference}"]
        return schema_errors(value, target, document, location)
    numeric = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    kinds = {"object": isinstance(value, dict), "array": isinstance(value, list), "string": isinstance(value, str),
             "integer": numeric and float(value).is_integer(), "number": numeric,
             "boolean": isinstance(value, bool), "null": value is None}
    expected = schema.get("type")
    if expected is not None and not kinds.get(expected, False):
        return [f"{location}: expected {expected}"]
    errors = []
    if "const" in schema and (value != schema["const"] or isinstance(value, bool) != isinstance(schema["const"], bool)):
        errors.append(f"{location}: expected constant {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{location}: value is not in the allowed enum")
    if isinstance(value, dict):
        errors += [f"{location}.{key}: required property is missing" for key in schema.get("required", []) if key not in value]
        for key, child in schema.get("properties", {}).items():
            if key in value:
                errors += schema_errors(value[key], child, document, f"{location}.{key}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{location}: too few items")
        if "items" in schema:
            for index, child in enumerate(value):
                errors += schema_errors(child, schema["items"], document, f"{location}[{index}]")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{location}: string is too short")
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            errors.append(f"{location}: string does not match the required pattern")
    if numeric:
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{location}: below minimum")
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            errors.append(f"{location}: below exclusive minimum")
    return errors


def production_revision(data: dict, root: Path = ROOT) -> str:
    """Bind review to the plan and actual asset/code bytes, excluding review/export receipts."""
    plan = reviewable_plan(data)
    dependencies = set(data.get("source_dependencies", []))
    dependencies.update(a["path"] for a in data.get("assets", []) if a.get("path"))
    dependencies.update(a["capture_sidecar"] for a in data.get("assets", []) if a.get("capture_sidecar"))
    narration = data.get("narration", {})
    dependencies.update(p for p in [narration.get("path"),narration.get("timing_path")] if p)
    master = data.get("audio_master", {})
    dependencies.update(p for p in [master.get("path"), master.get("mix_receipt_path")] if p)
    renderer_path = data.get("renderer_manifest_path")
    if renderer_path:
        # The canonical plan is already in the digest and copy equality is checked
        # below. Hashing this JSON's review receipts would create a review cycle.
        dependencies = {p for p in dependencies if (root / p).resolve() != (root / renderer_path).resolve()}
    sources = {p:sha256(root/p) if (root/p).is_file() else "missing" for p in sorted(dependencies)}
    return hashlib.sha256(json.dumps({"plan":plan,"sources":sources},sort_keys=True,ensure_ascii=False).encode("utf-8")).hexdigest()


def validate(data: dict, root: Path = ROOT, profile: str = "draft") -> dict:
    warnings = []
    try:
        errors = schema_errors(data, json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        errors = [f"Cannot load bundled manifest schema: {exc}"]
    if profile not in {"draft", "delivery"}:
        errors.append("profile must be draft or delivery")
    if errors:
        return {"ok": False, "profile": profile, "errors": errors, "warnings": warnings}
    def require(condition, message):
        if not condition:
            errors.append(message)
    def unfinished(message):
        (errors if profile == "delivery" else warnings).append(message)
    def number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    def file(value, label, expected_hash=None):
        if not isinstance(value, str) or not value:
            errors.append(f"{label}: missing path")
            return None
        path = (root / value).resolve()
        if Path(value).is_absolute() or not path.is_relative_to(root.resolve()):
            errors.append(f"{label}: use a repository-relative path within the production root")
            return None
        if not path.is_file():
            errors.append(f"{label}: file does not exist: {value}")
            return None
        if expected_hash and sha256(path) != expected_hash:
            errors.append(f"{label}: SHA256 mismatch; regenerate dependent timings/reviews")
        return path

    require(data.get("schema_version") == 1, "schema_version must be 1")
    require(isinstance(data.get("id"), str) and bool(data["id"].strip()), "production id is required")
    require(data.get("format") in {"listicle", "workflow", "comparison", "showcase", "launch", "calibration"}, "unknown format")
    canvas = data.get("canvas", {})
    fps, duration = canvas.get("fps"), canvas.get("duration_frames")
    require(number(fps) and fps > 0, "fps must be positive")
    require(isinstance(duration, int) and duration > 0, "duration_frames must be a positive integer")
    for dim in ("width", "height"):
        require(isinstance(canvas.get(dim), int) and canvas[dim] > 0, f"canvas {dim} must be positive")
    if errors:
        return {"ok": False, "profile": profile, "errors": errors, "warnings": warnings}

    script = data.get("script", "")
    for dependency in data.get("source_dependencies", []):
        file(dependency, "source dependency")
    for key in ("audience", "outcome"):
        require(isinstance(data.get("promise", {}).get(key), str) and bool(data["promise"][key].strip()), f"promise {key} is required")
    require(bool(tokens(script)), "script is empty")
    narration = data.get("narration", {})
    require(bool(re.fullmatch(r"[a-f0-9]{64}", narration.get("sha256", ""))), "narration requires SHA256")
    file(narration.get("path"), "narration", narration.get("sha256"))
    timing = file(narration.get("timing_path"), "word timing")
    method = narration.get("timing_method")
    require(method in {"provider_word_boundaries", "acoustic_asr", "forced_alignment", "manual_reviewed", "estimated"}, "unknown timing method")
    if method == "estimated":
        unfinished("word timing is estimated; acoustic/provider boundaries and review are required")
    aligned_words = []
    if timing:
        try:
            td = json.loads(timing.read_text(encoding="utf-8"))
            words = td.get("words", [])
            require(bool(words), "word timing contains no words")
            require(td.get("fps") == fps, "timing fps differs from canvas fps")
            source_hash = td.get("source_audio_sha256", td.get("source_sha256"))
            require(source_hash == narration.get("sha256"), "timings are not bound to the final narration hash")
            require(td.get("method", td.get("timing_method")) == method, "timing provenance differs from manifest")
            previous = -1
            for i, word in enumerate(words):
                start, end = word.get("startFrame"), word.get("endFrame")
                valid = number(start) and number(end) and 0 <= start < end <= duration
                require(valid, f"word {i}: invalid/out-of-range interval")
                if valid:
                    require(start >= previous - 1, f"word {i}: word intervals overlap or are out of order")
                    previous = end
                if word.get("review_required"):
                    unfinished(f"word {i} ({word.get('text', '')}): alignment needs review")
            actual = tokens(" ".join(w.get("text", "") for w in words))
            require(actual == tokens(script), "script and timing tokens differ; reconcile narration before animation")
            aligned_words = words
        except (ValueError, TypeError, AttributeError) as exc:
            errors.append(f"invalid timing data: {exc}")

    master = data.get("audio_master")
    if not master:
        unfinished("audio master and its measured mix receipt are not bound to this production")
    else:
        master_path = file(master.get("path"), "audio master", master.get("sha256"))
        receipt_path = file(master.get("mix_receipt_path"), "mix receipt", master.get("mix_receipt_sha256"))
        if receipt_path:
            try:
                receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
                require(receipt.get("source_voice_sha256") == narration.get("sha256"), "mix receipt is stale for the narration")
                if timing:
                    require(receipt.get("alignment_sha256") == sha256(timing), "mix receipt is stale for the word alignment")
                require(receipt.get("output_sha256") == master.get("sha256"), "mix receipt is not bound to the audio master")
                mix_duration = receipt.get("duration_sec")
                require(number(mix_duration) and abs(mix_duration - duration / fps) <= 1 / fps,
                        "mix receipt duration differs from composition")
            except (OSError, ValueError, AttributeError) as exc:
                errors.append(f"invalid mix receipt: {exc}")

    if data.get("renderer_manifest_path"):
        renderer_manifest = file(data["renderer_manifest_path"], "renderer manifest")
        if renderer_manifest:
            try:
                renderer_data = json.loads(renderer_manifest.read_text(encoding="utf-8"))
                require(isinstance(renderer_data, dict) and reviewable_plan(renderer_data) == reviewable_plan(data),
                        "renderer manifest differs from the validated production plan")
            except (OSError, ValueError) as exc:
                errors.append(f"invalid renderer manifest: {exc}")

    assets = {}
    for asset in data.get("assets", []):
        aid = asset.get("id")
        require(bool(aid) and aid not in assets, f"missing/duplicate asset id: {aid}")
        assets[aid] = asset
        require(asset.get("kind") in KINDS, f"asset {aid}: unknown kind")
        require(bool(asset.get("origin")), f"asset {aid}: missing origin")
        require(bool(asset.get("evidence_scope")), f"asset {aid}: missing evidence scope")
        if asset.get("kind") in {"sourced_logo", "product_screenshot", "product_recording", "sourced_media"}:
            require(bool(re.match(r"https?://", asset.get("source_url", ""))), f"asset {aid}: sourced media needs its original source URL")
        require(isinstance(asset.get("evidence_scope"), list) and all(s in SCOPES for s in asset.get("evidence_scope", [])), f"asset {aid}: invalid evidence scope")
        if asset.get("path"):
            if "sha256" in asset:
                require(bool(re.fullmatch(r"[a-f0-9]{64}", asset["sha256"])), f"asset {aid}: invalid SHA256")
            file(asset["path"], f"asset {aid}", asset.get("sha256"))
        else:
            require(asset.get("kind") in {"original_graphic", "original_animation"}, f"asset {aid}: nonprocedural asset needs a path")
            if asset.get("kind") in {"original_graphic", "original_animation"} and not data.get("source_dependencies"):
                unfinished(f"asset {aid}: procedural visuals need source dependencies before delivery")
        if asset.get("kind") == "unverified":
            unfinished(f"asset {aid}: provenance is unverified")
        if asset.get("kind") == "live_capture":
            sidecar = file(asset.get("capture_sidecar"), f"asset {aid} capture sidecar")
            if sidecar:
                try:
                    provenance = json.loads(sidecar.read_text(encoding="utf-8"))
                    require(provenance.get("asset_kind") == "live_capture", f"asset {aid}: sidecar is not a live capture")
                    if asset.get("path"):
                        require(provenance.get("output_sha256") == sha256(root / asset["path"]), f"asset {aid}: capture hash does not match")
                except (ValueError, OSError, AttributeError) as exc:
                    errors.append(f"asset {aid}: invalid capture sidecar: {exc}")

    claims = {}
    for claim in data.get("claims", []):
        cid = claim.get("id")
        require(bool(cid) and cid not in claims, f"missing/duplicate claim id: {cid}")
        claims[cid] = claim
        ids = claim.get("asset_ids", [])
        require(bool(ids), f"claim {cid}: no evidence assigned")
        require(all(a in assets for a in ids), f"claim {cid}: unknown evidence asset")
        mode = claim.get("mode")
        require(isinstance(claim.get("text"), str) and bool(claim["text"].strip()), f"claim {cid}: text is required")
        scope = claim.get("scope")
        require(scope in {"own_visual_example", "external_product"}, f"claim {cid}: declare own_visual_example or external_product scope")
        require(mode in {"illustration", "demonstration", "context"}, f"claim {cid}: invalid mode")
        if mode == "demonstration":
            evidence = [assets[a] for a in ids if a in assets]
            allowed = {"live_capture"} if scope == "external_product" else {"live_capture", "original_animation"}
            require(any(a.get("kind") in allowed and set(a.get("evidence_scope", [])) & {"demonstrates_result", "demonstrates_interaction"} for a in evidence), f"claim {cid}: demonstration needs actual result/interaction evidence; a document or reconstruction is insufficient")

    beats = sorted(data.get("beats", []), key=lambda b: b.get("from", -1))
    require(bool(beats), "no visual beats")
    caption_mode = data.get("caption_mode", "verbatim")
    require(isinstance(caption_mode, str) and caption_mode in {"verbatim", "editorial"}, "caption_mode must be verbatim or editorial")
    embedded_captions = []
    has_caption_payload = any("words" in beat for beat in beats)
    source_caption_words_valid = isinstance(aligned_words, list) and bool(aligned_words) and all(
        isinstance(word, dict) and isinstance(word.get("text"), str)
        and number(word.get("startFrame")) and number(word.get("endFrame"))
        for word in aligned_words)
    cursor, payoff = 0, None
    seen = set()
    for beat in beats:
        bid, start, end = beat.get("id"), beat.get("from"), beat.get("to")
        require(bool(bid) and bid not in seen, f"missing/duplicate beat id: {bid}")
        seen.add(bid)
        require(number(start) and number(end) and 0 <= start < end <= duration, f"beat {bid}: invalid interval")
        if not number(start) or not number(end):
            continue
        require(start <= cursor, f"unplanned visual gap before beat {bid} at frame {cursor}")
        cursor = max(cursor, end)
        require(bool(beat.get("visual_action")), f"beat {bid}: missing visual action")
        require(beat.get("purpose") in PURPOSES, f"beat {bid}: unknown purpose")
        require(all(a in assets for a in beat.get("asset_ids", [])), f"beat {bid}: unknown asset")
        require(all(c in claims for c in beat.get("claim_ids", [])), f"beat {bid}: unknown claim")
        visible_assets = [assets[a] for a in beat.get("asset_ids", []) if a in assets]
        if beat.get("shows_product_ui"):
            require(any(a.get("kind") in {"product_screenshot", "product_recording", "live_capture", "screenshot"} and (a.get("source_url") or a.get("capture_sidecar")) for a in visible_assets), f"beat {bid}: showing a product UI requires an actual sourced screenshot or capture; invented UI cannot substitute")
        if beat.get("shows_product_logo"):
            require(any(a.get("kind") == "sourced_logo" and a.get("source_url") for a in visible_assets), f"beat {bid}: showing a brand requires its sourced logo")
        if "words" in beat:
            payload = beat["words"]
            require(isinstance(payload, list), f"beat {bid}: embedded caption words must be an array")
            if isinstance(payload, list):
                for index, word in enumerate(payload):
                    label = f"beat {bid} caption {index}"
                    if not isinstance(word, dict):
                        require(False, f"{label}: expected a word object")
                        continue
                    text, local_start, local_end = word.get("text"), word.get("startFrame"), word.get("endFrame")
                    valid_text = isinstance(text, str) and bool(tokens(text))
                    valid_frames = number(local_start) and number(local_end) and -1 <= local_start < local_end <= end - start + 1
                    require(valid_text, f"{label}: text is missing or empty")
                    require(valid_frames, f"{label}: missing/invalid local caption frames")
                    if valid_text and valid_frames:
                        embedded_captions.append({"word": word, "text": text, "start": start + local_start,
                                                  "end": start + local_end, "label": label})
                    if word.get("review_required"):
                        unfinished(f"{label}: alignment needs review")
        if beat.get("purpose") in {"proof", "result"}:
            evidence_ids = {aid for aid in beat.get("asset_ids", []) if aid in assets and assets[aid].get("kind") != "audio"}
            tied = [claims[c] for c in beat.get("claim_ids", []) if c in claims and evidence_ids.intersection(claims[c].get("asset_ids", []))]
            require(bool(tied), f"beat {bid}: payoff needs a claim tied to visible evidence")
            if tied and payoff is None:
                payoff = start
    require(cursor == duration, "beat timeline does not cover the full composition")
    budget = data.get("promise", {}).get("first_payoff_by_frame")
    require(number(budget) and 0 <= budget < duration, "first payoff budget must be in the composition")
    require(payoff is not None and number(budget) and payoff <= budget, "first useful payoff exceeds the editorial budget")

    if has_caption_payload:
        require(bool(embedded_captions), "embedded caption payload contains no valid caption words")
        require(source_caption_words_valid, "embedded captions require valid source word timings")
        if source_caption_words_valid and caption_mode == "verbatim":
            source_tokens = [(token, word["startFrame"], word["endFrame"])
                             for word in aligned_words for token in tokens(word["text"])]
            caption_tokens = [(token, word["start"], word["end"], word["label"])
                              for word in embedded_captions for token in tokens(word["text"])]
            same_tokens = [word[0] for word in caption_tokens] == [word[0] for word in source_tokens]
            require(same_tokens, "embedded verbatim caption tokens differ from source narration; use explicit editorial mode for condensation")
            if same_tokens:
                for source_word, caption_word in zip(source_tokens, caption_tokens):
                    require(abs(source_word[1] - caption_word[1]) <= 1 and abs(source_word[2] - caption_word[2]) <= 1,
                            f"{caption_word[3]}: absolute caption frames differ from source timing by more than one frame")
        elif source_caption_words_valid and caption_mode == "editorial":
            for caption in embedded_captions:
                refs = caption["word"].get("timing_refs")
                valid_refs = isinstance(refs, list) and bool(refs) and all(
                    isinstance(index, int) and not isinstance(index, bool) and 0 <= index < len(aligned_words) for index in refs)
                require(valid_refs, f"{caption['label']}: editorial captions need timing_refs with valid zero-based source word indices")
                if valid_refs:
                    source_start = min(aligned_words[index]["startFrame"] for index in refs)
                    source_end = max(aligned_words[index]["endFrame"] for index in refs)
                    require(abs(caption["start"] - source_start) <= 1 and abs(caption["end"] - source_end) <= 1,
                            f"{caption['label']}: editorial caption frames differ from referenced source timing")

    for i, cue in enumerate(data.get("sound_cues", [])):
        require(cue.get("asset_id") in assets, f"cue {i}: unknown asset")
        if cue.get("asset_id") in assets:
            require(assets[cue["asset_id"]].get("kind") == "audio", f"cue {i}: asset is not audio")
        require(cue.get("anchor") in {"onset", "peak", "contact", "tail"}, f"cue {i}: missing anchor type")
        event, offset, gain = cue.get("event_frame"), cue.get("anchor_offset_frames"), cue.get("gain")
        require(number(offset) and offset >= 0 and number(event) and 0 <= event < duration and 0 <= event - offset < duration, f"cue {i}: anchor places sound outside composition")
        require(number(gain) and gain >= 0, f"cue {i}: invalid gain")
        require(bool(cue.get("purpose")), f"cue {i}: missing purpose")

    try:
        revision = production_revision(data, root) if not errors else None
    except (OSError, ValueError) as exc:
        errors.append(f"Cannot bind production revision: {exc}")
        revision = None
    gates = REVIEW_GATES + (("captions",) if has_caption_payload and caption_mode == "editorial" else ())
    for gate in gates:
        review = data.get("reviews", {}).get(gate, {})
        if not isinstance(review, dict):
            require(False, f"{gate} review must be an object")
            continue
        if review.get("status") != "passed":
            unfinished(f"{gate} review has not passed")
        elif not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip() or not isinstance(review.get("notes"), str) or not review["notes"].strip():
            unfinished(f"{gate} review needs reviewer and evidence notes")
        elif review.get("revision_sha256") != revision:
            unfinished(f"{gate} review is stale for this production revision")
    if profile == "delivery":
        render = data.get("render", {})
        require(bool(re.fullmatch(r"[a-f0-9]{64}", render.get("sha256", ""))), "final render requires SHA256")
        file(render.get("path"), "final render", render.get("sha256"))
        qa = file(render.get("qa_path"), "final render QA")
        if qa:
            try:
                report = json.loads(qa.read_text(encoding="utf-8"))
                require(report.get("ok") is True, "final render QA failed")
                require(report.get("source_sha256") == render.get("sha256"), "render QA is stale")
                require(report.get("production_revision_sha256") == revision, "render QA belongs to an older picture/audio production revision")
                require(render.get("production_revision_sha256") == revision, "render receipt belongs to an older production revision")
            except (ValueError, AttributeError) as exc:
                errors.append(f"invalid render QA: {exc}")
    return {"ok": not errors, "profile": profile, "errors": errors, "warnings": warnings,
            "first_payoff_frame": payoff, "production_revision": revision}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--profile", choices=["draft", "delivery"], default="draft")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        result = validate(json.loads(args.manifest.read_text(encoding="utf-8")), args.root, args.profile)
    except (ValueError, OSError, TypeError, AttributeError) as exc:
        result = {"ok": False, "errors": [str(exc)], "warnings": []}
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    print(rendered)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
