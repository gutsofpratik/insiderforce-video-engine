"""Analyze complete local reference transcripts, preserving evidence and timing limits.

The automatic pass proposes narrative roles across every transcript, not just hooks.
It does not infer audience retention, exact acoustic boundaries, or visual shot cuts.
Six software cases below were read in full and interpreted as complete arcs. Source
anchor phrases locate their reviewed ranges; report output contains paraphrases.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import statistics

ROOT = Path(__file__).resolve().parents[1]
ROLE_PATTERNS = {
    "identity_or_authority": r"(?:tool|repo|it) (?:is |it's )?called|his name|hackathon|github stars|built (?:a |the )",
    "pain_or_constraint": r"\b(?:problem|fails?|broken|skip|slow and heavy|blind spot)\b|does not always|instead of|but never|still ",
    "action_or_setup": r"\b(?:install|run |copy |drag |click|type |point it|give it|connect |set up|setup|publish)\b",
    "mechanism": r"\b(?:handles|gives|lets|extracts|reads|routes|pulling|automatically|turns .* into|rebuild|re?built|learns)\b",
    "concrete_example": r"for example|such as|one for |a portfolio|colors, timing|every color|\b(?:nike|tesla|apple)\b",
    "outcome_or_implication": r"you (?:get|can|just got)|so (?:you|claude|what)|saves|benefit|result|allows|end up|the longer|everything updates|works the way",
    "differentiation_or_escalation": r"different|best part|where .*gets good|on top of|it also|you can also|not a starter|unlike",
    "reframe_or_contrast": r"instead|versus|\bvs\b|not .*but|not what|one is|the other|which one|price tag",
    "engagement_prompt": r"save this|\bcomment\b|make sure you follow|link in (?:my|the) bio",
    "brand_closure": r"follow insider|only sends it to followers",
}
ITEM_START = re.compile(r"^(?:number (?:one|two|three|four|five|six|seven|eight)|first|second|third|fourth|fifth|sixth)(?:\b|,)", re.I)

# Reviewed interpretation, not a universal structure or a performance claim.
# Boundary anchors are resolved against the actual archived auto-caption token stream.
MANUAL_CASES = {
    "001_23cUNfHdJcc": {
        "format": "workflow_expansion", "principle": "Keep the same promised artifact in view while expanding how it is created, shared, updated and managed.",
        "spans": [
            (None, "The tool is called", "promise", "Establishes publication as the concrete outcome before naming the tool.", "result screenshot / real public-link artifact"),
            ("The tool is called", "Now instead", "identity_and_entry", "Names the resource and gives a short entry action.", "genuine logo, actual resource UI and setup detail"),
            ("Now instead", "No server", "causal_workflow", "Replaces manual hosting with an action and a described upload-to-link chain.", "actual app screenshot plus explanatory directional steps"),
            ("No server", "And it does not matter", "obstacle_removal", "Returns to the public-link benefit after removing setup obstacles.", "compact obstacle list beside the same artifact"),
            ("And it does not matter", "And here is the part", "use_cases_and_alternative", "Expands accepted project forms, practical uses and a manual entry route.", "real examples/screenshots and selected crop changes"),
            ("And here is the part", "It works with", "differentiation", "Adds updating, ownership and sharing options after the core workflow is understood.", "persistent artifact with changed state and focused real controls"),
            ("It works with", "Comment shell", "compatibility", "Names compatible agent contexts as a late scope summary.", "genuine product logos with a restrained connector"),
            ("Comment shell", None, "cta", "Closes with a direct-link request and source-channel follow prompt.", "project-appropriate real destination; do not copy source branding"),
        ],
    },
    "003_qGuDcRRJAD4": {
        "format": "causal_listicle", "principle": "Each list item earns its place by connecting a specific failure or task to a capability and consequence.",
        "spans": [
            (None, "Number one", "audience_and_list_promise", "Selects the coding audience and promises a short useful set.", "actual host-product logo and a concise list premise"),
            ("Number one", "Number two", "item_browser", "Explains the gap between generating code and seeing its browser behavior, then describes browser actions.", "real browser-tool resources and relevant UI details"),
            ("Number two", "Number three", "item_database", "Groups database creation, management and querying around staying in one workspace.", "actual database resource and a focused task list"),
            ("Number three", "Number four", "item_security", "Uses a risk-to-diagnosis-to-fix sequence rather than a generic feature slogan.", "actual security-tool resource with clearly illustrative threat annotation"),
            ("Number four", "Number five", "item_design_system", "Makes extraction tangible by enumerating design properties and a reusable file.", "real design specimen and extracted-property graphic"),
            ("Number five", "These five plugins", "item_documentation", "Contrasts stale training knowledge with current documentation retrieval.", "real documentation resource and a version/context cue"),
            ("These five plugins", "Comment human", "synthesis_and_bridge", "Summarizes the list, then changes topic toward the creator's writing offer.", "list recap; optional project-relevant ending"),
            ("Comment human", None, "cta", "The ebook and follow request are a separate commercial ending.", "only a deliverable the user actually has"),
        ],
    },
    "031_g3Mh8Hws-jo": {
        "format": "authority_to_system", "principle": "Authority and a specific source establish the reason to care; an analogy then organizes a large capability set.",
        "spans": [
            (None, "The repo is called", "authority_context", "Introduces a named creator, competition context and completed project before explaining the repository.", "actual creator/source assets; not invented social proof"),
            ("The repo is called", "Instead of just chatting", "resource_and_analogy", "Names the repository and uses a familiar system analogy to organize the explanation.", "real repository crop and a compact explanatory grouping"),
            ("Instead of just chatting", "On top of that", "specialized_roles", "Contrasts undirected chat with distinct task roles and examples.", "role labels around acquired source resources"),
            ("On top of that", "It also has", "scope_escalation", "Adds skills, commands and integrations as another layer of the same system.", "source-backed counts and genuine integration logos"),
            ("It also has", "The whole thing", "learning_mechanism", "Explains a history-to-pattern-to-reusable-skill chain and its personal consequence.", "explanatory chain beside actual repo/documentation assets"),
            ("The whole thing", "Now make sure", "friction_and_payoff", "Covers platform/setup friction and returns to the opening authority/free-access premise.", "supported setup/platform resources and concise recap"),
            ("Now make sure", "Comment human", "offer_bridge", "Transitions from development capability to the creator's writing offer.", "optional user-relevant bridge; not a mandatory act"),
            ("Comment human", None, "cta", "Closes with the separate ebook and follow offer.", "a real user deliverable or clean takeaway"),
        ],
    },
    "046_AAtagrbBOto": {
        "format": "capability_then_editability", "principle": "The second half adds a new verb: revising an existing result, rather than repeating the initial creation promise.",
        "spans": [
            (None, "It is called", "capability_and_tension", "Introduces an attractive creative capability and contrasts it with learning traditional tooling.", "actual animation previews and genuine host-product identity"),
            ("It is called", "Now instead", "identity_and_entry", "Names the tool and gives a compact installation entry point.", "real logo and authentic setup resource"),
            ("Now instead", "And here is the part", "creation_mechanism", "Contrasts manual timeline work with describing a desired creative output and gives output categories.", "actual product previews with short supporting type"),
            ("And here is the part", "It is motion design", "revision_mechanism", "Introduces conversational changes to an existing artifact as a distinct capability.", "actual product/edit resource or clearly annotated screenshots"),
            ("It is motion design", "And if you want", "conceptual_resolution", "Resolves the mechanism into a concise creative-workflow takeaway.", "typographic resolution with the real artifact retained"),
            ("And if you want", None, "offer_bridge_and_cta", "Moves into a separate writing-related offer and follow ending.", "optional real user ending, not an assumed ebook"),
        ],
    },
    "048_enFgYQvI1dM": {
        "format": "contrast_to_explanation", "principle": "Teach the intermediary concept before escalating the feature claims; the middle has an explanation, not only a faster/cheaper slogan.",
        "spans": [
            (None, "The tool is called", "contrast_and_reveal", "Builds a repeated paid-tool contrast before revealing an alternative.", "genuine compared-product identities; verify any price claims separately"),
            ("The tool is called", "Every coding agent", "identity_and_question", "Names the alternative and signals that a concept needs explanation.", "actual product resource and a short explanatory question"),
            ("Every coding agent", "J code rebuilt", "concept_definition", "Defines the intermediary layer through the jobs it performs.", "simple explanatory layers around actual app/logo assets"),
            ("J code rebuilt", "But here is", "implementation_and_comparison", "Connects implementation choice to quantitative comparisons stated by the source.", "primary-source figures if reused; do not invent a benchmark demo"),
            ("But here is", "You can run", "memory_consequence", "Escalates from speed to learning and retrieval over time.", "actual source UI with restrained explanatory state cues"),
            ("You can run", "You just got", "collaboration", "Adds concurrent work and a main-agent/helper relationship.", "genuine resource plus purpose-built relationship diagram"),
            ("You just got", "Comment human", "synthesis_and_offer_bridge", "Summarizes the tool and shifts toward a separate writing offer.", "short recap and user-relevant ending"),
            ("Comment human", None, "cta", "Finishes with the source creator's ebook/follow offer.", "do not copy a deliverable or automation the user does not have"),
        ],
    },
    "062_0JZtdAtJiyk": {
        "format": "outcome_first_listicle", "principle": "Moves directly from the promised outcome into three different problem-to-capability micro-arcs; there is no obligatory setup tutorial.",
        "spans": [
            (None, "First", "specific_outcome_promise", "Promises a recognizable visual improvement and immediately starts the first item.", "genuine host-product identity and outcome-oriented hero type"),
            ("First", "Second", "item_aesthetic_judgment", "Names a generic-output problem and gives the skill a specific corrective role.", "actual skill/source resource and visible design specimens"),
            ("Second", "Third", "item_motion", "Uses inert interfaces as the problem, then explains responsive, purposeful movement.", "actual interface/motion resources; presets around the acquired assets"),
            ("Third", "Run/polish", "item_system", "Groups several design dimensions into a coherent system rather than unrelated features.", "actual source plus selected typography/color/layout specimens"),
            ("Run/polish", "Comment human", "concrete_action", "Gives a short finishing action and its intended consequence.", "real command/source crop with selective emphasis"),
            ("Comment human", None, "cta", "The final ebook/follow segment is separate from the three-item explanation.", "only a real project-appropriate offer"),
        ],
    },
}


def normalized(text):
    return re.findall(r"[\w]+(?:['’][\w]+)?", text.casefold())


def source_words(directory: Path):
    files = sorted(directory.glob("*.en-orig.json3")) or sorted(directory.glob("*.json3"))
    if not files:
        return [], None
    path = files[0]
    data = json.loads(path.read_text(encoding="utf-8"))
    words = []
    for event in data.get("events", []):
        for segment in event.get("segs", []):
            text = re.sub(r"\[[^]]*\]|>>", " ", segment.get("utf8", ""))
            stamp = (event.get("tStartMs", 0) + segment.get("tOffsetMs", 0)) / 1000
            words.extend({"text": word, "time_sec": round(stamp, 3)} for word in text.split())
    return words, path


def anchor_index(words, phrase, default):
    if phrase is None:
        return default
    target = normalized(phrase)
    flat = [(token, i) for i, word in enumerate(words) for token in normalized(word["text"])]
    for i in range(len(flat) - len(target) + 1):
        if [token for token, _ in flat[i:i + len(target)]] == target:
            return flat[i][1]
    raise ValueError(f"Reviewed source anchor not found: {phrase}")


def narrative_units(words, duration):
    boundaries = [0]
    for index, word in enumerate(words[:-1], 1):
        if re.search(r"[.!?][\"'’)]?$", word["text"]):
            boundaries.append(index)
    boundaries = sorted(set(boundaries + [len(words)]))
    units = []
    for begin, end in zip(boundaries, boundaries[1:]):
        text = " ".join(word["text"] for word in words[begin:end])
        roles = [role for role, pattern in ROLE_PATTERNS.items() if re.search(pattern, text, re.I)]
        if not units:
            roles.insert(0, "opening_promise_or_tension")
        if ITEM_START.search(text):
            roles.append("numbered_item")
        units.append({"token_range": [begin, end], "time_range_sec": [words[begin]["time_sec"], words[end]["time_sec"] if end < len(words) else duration],
                      "role_candidates": roles or ["unclassified"], "evidence_status": "rule_based_full_sentence_candidates"})
    return units


def summarize(values):
    return {"count": len(values), "min": round(min(values), 3), "median": round(statistics.median(values), 3),
            "max": round(max(values), 3)} if values else {"count": 0}


def build_report(root: Path):
    index = json.loads((root / "data/channel/index.json").read_text(encoding="utf-8"))
    records, manual = [], []
    for item in index:
        brief_path = root / "analysis/videos" / item["slug"] / "brief.json"
        brief = json.loads(brief_path.read_text(encoding="utf-8"))
        duration = brief["video_meta"]["duration_sec"]
        words, caption_path = source_words(root / "data/videos" / item["slug"])
        if not words:
            raise ValueError(f"No timestamped source captions: {item['slug']}")
        units = narrative_units(words, duration)
        cohort = "software_ai_001_066" if item["index"] <= 66 else "business_psychology_067_087"
        candidates = defaultdict(list)
        for unit in units:
            for role in unit["role_candidates"]:
                candidates[role].append(unit["time_range_sec"][0])
        title = brief["youtube"]["title"]
        format_guess = "numbered_list" if len(candidates["numbered_item"]) >= 2 else (
            "comparison_or_reframe" if re.search(r"\bvs\b|versus|which one|difference", title, re.I) else "capability_or_causal_explanation")
        record = {"slug": item["slug"], "url": item["url"], "title": title, "cohort": cohort,
                  "cohort_status": "curated broad topic groups, not identical visual/narrative eras",
                  "duration_sec": duration, "cleaned_caption_word_count": len(words),
                  "caption_source": caption_path.relative_to(root).as_posix(),
                  "caption_sha256": hashlib.sha256(caption_path.read_bytes()).hexdigest(),
                  "format_candidate": format_guess, "narrative_units": units,
                  "landmark_candidates_sec": {role: round(min(times), 3) for role, times in candidates.items() if times},
                  "last_third_role_candidates": sorted({role for unit in units if unit["time_range_sec"][0] >= duration * 2 / 3 for role in unit["role_candidates"]})}
        records.append(record)
        if item["slug"] in MANUAL_CASES:
            spec = MANUAL_CASES[item["slug"]]
            spans = []
            for begin_anchor, end_anchor, role, summary, resources in spec["spans"]:
                begin = anchor_index(words, begin_anchor, 0)
                end = anchor_index(words, end_anchor, len(words))
                if end <= begin:
                    raise ValueError(f"Nonchronological reviewed range in {item['slug']}: {role}")
                spans.append({"role": role, "token_range": [begin, end],
                              "time_range_sec": [words[begin]["time_sec"], words[end]["time_sec"] if end < len(words) else duration],
                              "paraphrase": summary, "resource_direction": resources})
            manual.append({"slug": item["slug"], "url": item["url"], "format": spec["format"],
                           "review_method": "Full transcript read and semantic interpretation; boundary anchors located in archived automatic captions",
                           "timing_status": "caption-derived approximate time ranges, not manually aligned audio or visual cuts",
                           "principle": spec["principle"], "arc": spans})
    groups = {}
    for cohort in sorted({record["cohort"] for record in records}):
        selected = [record for record in records if record["cohort"] == cohort]
        all_units = [unit for record in selected for unit in record["narrative_units"]]
        phase_roles = [Counter() for _ in range(5)]
        for record in selected:
            for unit in record["narrative_units"]:
                phase = min(4, int(5 * unit["time_range_sec"][0] / record["duration_sec"]))
                phase_roles[phase].update(unit["role_candidates"])
        groups[cohort] = {"video_count": len(selected), "format_candidate_counts": dict(Counter(record["format_candidate"] for record in selected)),
            "role_candidate_coverage": {"total_sentence_units": len(all_units),
                "unclassified_sentence_units": sum(unit["role_candidates"] == ["unclassified"] for unit in all_units),
                "note": "Unclassified units remain visible rather than being forced into a narrative formula; lexical labels require editorial review"},
            "duration_sec": summarize([record["duration_sec"] for record in selected]),
            "first_numbered_item_sec_candidates": summarize([record["landmark_candidates_sec"]["numbered_item"] for record in selected if "numbered_item" in record["landmark_candidates_sec"]]),
            "role_candidate_counts_by_runtime_fifth": [dict(counter.most_common()) for counter in phase_roles],
            "phase_count_note": "Overlapping rule labels on units starting in each runtime fifth; not percentages, shot shares or proof of a five-act structure"}
    return {"schema_version": "1.0", "archived_transcripts_analyzed": len(records), "manually_interpreted_software_arcs": len(manual),
        "method": {"automatic_pass": "Complete timestamped caption streams segmented into sentence units; overlapping lexical rules propose roles throughout each arc",
                   "manual_pass": "Six complete software transcripts read; causal progression interpreted and source-anchored",
                   "cohort_basis": "001–066 software/AI topics; 067–087 broader business/psychology. Topic families retain internal variation.",
                   "not_claimed": ["all 87 manually watched or heard", "accurate retention or conversion inference", "exact shot or acoustic timing", "verified product/performance claims", "universal script formula"],
                   "copyright": "Report stores token positions, labels and paraphrases rather than reproducing complete scripts"},
        "direction_findings": [
            "Choose the narrative format before assigning motion recipes; a list item, mechanism explanation, authority passage and comparison need different pacing.",
            "List items often use local problem → capability → consequence progressions; their visual treatment can vary while the list context persists.",
            "Later novelty changes the explanation: creation → revision, speed → memory/collaboration, publication → updating/management. Repeating the opening benefit is weaker progression.",
            "Some strong reference openings establish authority or define a term before action; time to useful meaning matters more than a universal first-item deadline.",
            "Repeated artifacts carry causal continuity; acquire actual app/logo resources and vary crop, emphasis and role around them.",
            "Creator ebook/follow segments are distinct offers; their prevalence does not make them compulsory or authorize copying the source branding.",
            "Business/psychology scripts often develop principles through examples and implications; do not force software setup/install syntax onto that cohort."
        ], "cohort_summaries": groups, "manual_software_case_studies": manual,
        "cross_cohort_transcript_reading_notes": [
            {"slug": "067_3vj5VFwATHA", "url": "https://www.youtube.com/shorts/3vj5VFwATHA",
             "method": "Full transcript read; summary only, no detailed timing annotation",
             "arc_interpretation": "Distinguishes two business concepts through paired roles, develops a trust consequence, then bridges to a writing-related offer. It does not need an app setup demonstration."},
            {"slug": "070_LWN_Gr5Gzpk", "url": "https://www.youtube.com/shorts/LWN_Gr5Gzpk",
             "method": "Full transcript read; summary only, no detailed timing annotation",
             "arc_interpretation": "Reframes features as customer transformation, develops three named-brand examples, generalizes the principle, then connects it to the creator's writing offer. The examples develop the argument rather than forming software-install chapters."},
            {"slug": "082_GVqRSnXPlqQ", "url": "https://www.youtube.com/shorts/GVqRSnXPlqQ",
             "method": "Full transcript read; summary only, no detailed timing annotation",
             "arc_interpretation": "Starts with a restaurant-pricing question, explains a comparison mechanism through the same example, broadens it to offer design, and ends with a bio-link continuation. This illustrates a different commercial ending from the recurring ebook/follow sequence."}
        ], "all_transcript_candidates": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, default=ROOT / "analysis/SCRIPT_STRUCTURE_REPORT.json")
    args = parser.parse_args()
    report = build_report(args.root.resolve())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Analyzed {report['archived_transcripts_analyzed']} full caption streams; {report['manually_interpreted_software_arcs']} manually interpreted software arcs -> {args.out}")


if __name__ == "__main__":
    main()
