"""Truncation salvage + fair fallback + per-request num_ctx (2026-12-22).

The 64k-context field report showed the OTHER half of the problem: bigger
INPUTS let small models write LONGER plans, which then died at the
num_predict wall with salvage unable to read the corpse. These tests pin the
three counter-measures.
"""

from mindmap.ai.plan_schema import DistillError, salvage_json, validate_plan


# ------------------------------------------------------- truncation salvage
def test_salvage_repairs_plan_cut_mid_value():
    cut = ('{"subject": "Coral", "sections": [{"title": "Reef", "subsections": '
           '[{"title": "Zoox", "points": [{"title": "Algae feed')
    doc = salvage_json(cut)
    assert doc["subject"] == "Coral"
    assert doc["sections"][0]["title"] == "Reef"
    plan = validate_plan(doc)                        # the head survives clamps
    assert plan["sections"][0]["subsections"][0]["title"] == "Zoox"


def test_salvage_repairs_dangling_string_and_commas():
    doc = salvage_json('{"topics": [{"title": "Alpha", "note": "one line')
    assert doc["topics"][0]["title"] == "Alpha"
    doc2 = salvage_json('{"a": [1, 2, {"b": 3},')
    assert doc2["a"] == [1, 2, {"b": 3}]


def test_truncation_repair_beats_interior_fragment():
    """A plan cut right after a COMPLETED inner object must repair the outer
    document — the old candidate scan returned the small balanced fragment
    (e.g. {"b": 3}) first, which was the real 64k-context failure mode."""
    cut = '{"subject": "S", "sections": [{"title": "One", "subsections": [{"a": 1}]}, {"title": "Two"'
    doc = salvage_json(cut)
    assert doc.get("subject") == "S" and len(doc["sections"]) == 2
    assert doc["sections"][1]["title"] == "Two"


def test_salvage_unchanged_for_complete_or_hopeless():
    assert salvage_json('{"ok": [1, 2]}') == {"ok": [1, 2]}
    assert salvage_json('```json\n{"ok": true}\n```') == {"ok": True}
    for bad in ("", "no json here", "]unbalanced", '{"a": }'):
        try:
            salvage_json(bad)
        except DistillError:
            continue
        raise AssertionError(f"{bad!r} must not salvage")


# ------------------------------------------------------------ fair fallback
def test_flat_fallback_samples_the_whole_lecture():
    from mindmap.ai import distill
    cands = [{"topics": [{"title": f"W{w} topic {k}", "note": "n"}
                         for k in range(5)],
              "relations": [], "props": []} for w in range(12)]
    plan = distill._plan_from_candidates(cands)
    blob = " ".join(s["title"] + " " +
                    " ".join(x["title"] for x in s["subsections"])
                    for s in plan["sections"])
    assert "W0 topic" in blob
    assert "W11 topic" in blob, "tail windows must survive the section clamp"


# ---------------------------------------------------------------- num_ctx
def test_num_ctx_is_opt_in_per_request(monkeypatch):
    from mindmap.ai import ollama
    c = ollama.Client()
    sent = {}

    def fake_http(method, path, payload):
        sent.clear()
        sent.update(payload)
        return {"message": {"content": "{}"}}
    monkeypatch.setattr(c, "_http", fake_http)

    monkeypatch.delenv("MINDMAP_NUM_CTX", raising=False)
    c.chat_json("m", "s", "u")
    assert "num_ctx" not in sent["options"]          # never override a tuned server
    monkeypatch.setenv("MINDMAP_NUM_CTX", "8192")
    c.chat_json("m", "s", "u")
    assert sent["options"]["num_ctx"] == 8192
    monkeypatch.setenv("MINDMAP_NUM_CTX", "0")       # 0/garbage = unset
    c.chat_json("m", "s", "u")
    assert "num_ctx" not in sent["options"]
