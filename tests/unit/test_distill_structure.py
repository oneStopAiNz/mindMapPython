"""Five-pass structured distill (2026-12-21): digest, outline, detail, links,
notes. Scripted fake clients dispatch on each pass's prompt marker so every
stage of the refinement — including its failure fallbacks — is tested headless.
"""

import json

from test_video_pipeline import FakeClient


class StructuredClient(FakeClient):
    """Scripted for every pass marker: map / outline / detail / link / notes."""

    def __init__(self):
        super().__init__()
        self.seen = {"outline": 0, "link": 0, "notes": 0}

    def chat_json(self, model, system, user, max_tokens=0, temperature=0.0):
        self.chat_calls += 1
        if "slice of a video transcript" in user:              # MAP
            return json.dumps({
                "topics": [{"title": "Coral bleaching", "note": "heat stress"},
                           {"title": "Zooxanthellae symbiosis", "note": "algae"}],
                "relations": [],
                "props": [{"name": "Coral", "prompt": "a branching coral"}]})
        if "chronological module outline" in user:             # OUTLINE
            self.seen["outline"] += 1
            return json.dumps({"modules": [
                {"title": "Reef biology", "gist": "how coral feeds", "topics": [1]},
                {"title": "Warming stress", "gist": "heatwaves bleach reefs",
                 "topics": [2]}]})
        if "one connected argument" in user:                   # LINK
            self.seen["link"] += 1
            return json.dumps({"relations": [
                {"from": "S2", "to": "S1", "kind": "causes",
                 "note": "heat kills algae"},
                {"from": "S9", "to": "S1", "kind": "causes",
                 "note": "invented id must be dropped"}]})
        if "lack a one-line explanation" in user:              # NOTES
            self.seen["notes"] += 1
            return json.dumps({"notes": [
                {"id": "S1", "summary": "wrong key — not applied"},
                {"id": "S2", "note": "warm water expels the symbiont algae"},
                {"id": "S2.1", "note": "the bleaching cascade step by step"}]})
        return json.dumps({                                     # DETAIL (reduce)
            "subject": "Coral Reef Balance",
            "sections": [
                {"title": "Reef biology", "summary": "how coral feeds",
                 "subsections": [{"title": "Zooxanthellae",
                                  "points": [{"title": "Algae feed coral",
                                              "note": "sugar from photosynthesis"}]}]},
                {"title": "Warming stress",
                 "subsections": [{"title": "Bleaching cascade",
                                  "points": [{"title": "Heat expels algae",
                                              "note": ""},
                                             {"title": "Starved coral pales",
                                              "note": "white skeleton shows"}]}]}],
            "relations": []})


def test_five_pass_build_plan_structure():
    from mindmap.ai import distill
    cands = [
        {"_t": 0.0, "props": [], "relations": [],
         "topics": [{"title": "Coral bleaching", "note": "heat stress"}]},
        {"_t": 300.0, "props": [], "relations": [],
         "topics": [{"title": "Zooxanthellae symbiosis", "note": "algae feed"}]},
    ]
    client = StructuredClient()
    plan = distill.build_plan(cands, client, "m")
    assert client.seen == {"outline": 1, "link": 1, "notes": 1}
    assert [s["title"] for s in plan["sections"]] == ["Reef biology",
                                                      "Warming stress"]
    # LINK pass merged, and the invented S9 endpoint was refused
    assert plan["relations"] and all(
        r["from"].split(".")[0] != "S9" and r["to"].split(".")[0] != "S9"
        for r in plan["relations"])
    assert plan["relations"][0]["kind"] == "causes" and plan["relations"][0]["note"]
    # NOTES pass filled only what was missing, under the right key
    assert plan["sections"][1]["summary"] == "warm water expels the symbiont algae"
    assert plan["sections"][1]["subsections"][0]["note"] == \
        "the bleaching cascade step by step"
    assert plan["sections"][0]["summary"] == "how coral feeds"   # not overwritten


def test_digest_dedupes_numbers_and_thins_to_budget():
    from mindmap.ai import distill
    note = "an explanatory line of substance about the topic"   # 50 chars
    cands = [{"_t": w * 300.0, "props": [], "relations": [],
              "topics": [{"title": f"Unique topic {w}-{k}", "note": note}
                         for k in range(6)]} for w in range(3)]
    cands[0]["topics"].append({"title": "unique TOPIC 0-1", "note": "dup"})
    text, items = distill.format_candidates(cands, budget=4000)
    assert len(items) == 18                        # casefold duplicate dropped
    assert text.startswith("1. [00:00] Unique topic 0-0 — ")
    small, sitems = distill.format_candidates(cands, budget=200)
    assert len(small) < len(text) and len(sitems) < len(items)
    assert "—" not in small                        # notes dropped before topics
    assert sitems[0]["title"] == "Unique topic 0-0"    # each window keeps a head


def test_validate_outline_rules():
    from mindmap.ai import distill
    doc = {"modules": [
        {"title": "Foundations", "gist": "basics",
         "topics": ["1", 2, "#3", 99, 1, -4]},       # refs: strings, #, out, dup
        {"title": "Applications", "gist": "uses", "topics": [4]},
        {"title": "", "topics": [5]}]}
    out = distill.validate_outline(doc, 6)
    assert [(m["title"], m["topics"]) for m in out] == [
        ("Foundations", [1, 2, 3]), ("Applications", [4])]
    assert distill.validate_outline({"modules": [{"title": "Solo",
                                                 "topics": [1]}]}, 3) == []
    assert distill.validate_outline({"garbage": 1}, 3) == []


def test_validate_links_id_discipline():
    from mindmap.ai import distill
    doc = {"relations": [
        {"from": "S1", "to": "S3", "kind": "produces", "note": "n"},
        {"from": "S1", "to": "S9", "kind": "causes"},                  # unknown
        {"from": "bleaching", "to": "reef biology", "kind": "causes"},  # titles
        {"from": "S2", "to": "S2", "kind": "vs"}]}                     # self
    assert distill.validate_links(doc, {"S1", "S2", "S3"}) == [
        {"from": "S1", "to": "S3", "kind": "causes", "note": "n"}]


def test_fill_notes_noop_when_plan_is_prose_complete():
    from mindmap.ai import distill
    plan = {"subject": "x", "relations": [], "sections": [
        {"id": "S1", "title": "a", "summary": "s", "subsections": [
            {"id": "S1.1", "title": "b", "note": "n",
             "points": [{"id": "S1.1.1", "title": "c", "note": "d"}]}]}]}

    class NoChat:
        def chat_json(self, *a, **k):
            raise AssertionError("notes pass must not run when nothing is missing")
    distill.fill_notes(plan, NoChat(), "m")


def test_plan_from_outline_fallback_groups_by_modules():
    from mindmap.ai import distill
    items = [{"t": i * 10.0, "title": f"Topic {i}", "note": f"note {i}"}
             for i in range(9)]
    outline = [{"title": "First module", "gist": "g1",
                "topics": [1, 2, 3, 4, 5, 6, 7]},
               {"title": "Second module", "gist": "g2", "topics": [8, 9]}]
    plan = distill._plan_from_outline(outline, items, [])
    assert [s["title"] for s in plan["sections"]] == ["First module",
                                                      "Second module"]
    s1 = plan["sections"][0]
    assert s1["summary"] == "g1"
    assert len(s1["subsections"]) == 6                     # MAX_SUBS respected
    assert s1["subsections"][0]["note"] == "note 0"
    assert s1["subsections"][-1]["points"], "overflow topics became points"
    assert plan["subject"]


def test_subsection_note_shows_on_the_box():
    from mindmap.ai import tree2scene
    plan = {"subject": "S", "relations": [], "sections": [
        {"id": "S1", "title": "a", "subsections": [
            {"id": "S1.1", "title": "sub title here", "note": "sub note text",
             "points": []}]}]}
    state, _ = tree2scene.build_state(plan, fillers=[])
    assert any("sub note text" in t["message"] for t in state["topics"])


def test_outline_detail_link_note_run_in_pipeline_end_to_end(tmp_path, monkeypatch):
    """The GUI worker's real entry (pipeline.run) with the full five-pass
    flow over a subtitle-fed transcript — no ffmpeg, no whisper."""
    from mindmap.ai import pipeline
    video = tmp_path / "reef.mp4"
    video.write_bytes(b"x")
    vtt = tmp_path / "reef.vtt"
    cues = "\n\n".join(f"00:{m:02d}:00.000 --> 00:{m:02d}:10.000\n"
                       f"coral reef discussion segment number {m}"
                       for m in range(4))
    vtt.write_text("WEBVTT\n\n" + cues, encoding="utf-8")
    client = StructuredClient()
    out = tmp_path / "analysis"
    res = pipeline.run(str(video), out_dir=out, client=client,
                       subtitles=str(vtt), assets_dir=out / "assets")
    assert res["plan"]["sections"][0]["title"] == "Reef biology"
    assert res["counts"]["links"] >= 3        # tree + cross-link connector
