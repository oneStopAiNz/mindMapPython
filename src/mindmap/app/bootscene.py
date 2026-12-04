"""Boot scene content (docs/parity-spec.md §6): the web app's opening map.

Qt-free data helpers so the fillers/topics/links layout stays testable without
a widget context (tests/unit/test_fillers.py imports these directly).
"""

from __future__ import annotations

import numpy as np

from mindmap.spec_constants import TOPIC, WORLD


def boot_topics() -> list[dict]:
    p = [
        {"uid": "topic1", "pos": [-100, 70, -190], "rot": [0, 0, 0], "scale": [50, 100, 50], "color": (1.0, 0.0, 0.0), "message": "Topic 1\nEdited Stuff"},
        {"uid": "subtopic1", "pos": [-100, 30, -200], "rot": [0, 0, 0], "scale": [45, 50, 50], "color": (0.5, 0.0, 0.0), "message": "SubTopic 1"},
        {"uid": "topic2", "pos": [200, 70, -190], "rot": [0, 0, 0], "scale": [50, 100, 50], "color": (0.0, 1.0, 0.0), "message": "Topic 2\nComponents"},
        {"uid": "topic3", "pos": [150, 70, 190], "rot": [0, 0, 0], "scale": [50, 100, 50], "color": (0.5, 0.9, 1.0), "message": "Topic 3\nSecurity"},
    ]
    for t in p:
        t["light_off"] = False
        t["_box_y"] = TOPIC.box_y_offset
    return p


def boot_links() -> list[dict]:
    # createLine(): topics[0]-topics[3] and topics[0]-topics[2]
    return [{"a": "topic1", "b": "topic3"}, {"a": "topic1", "b": "topic2"}]


# filler spec (docs/parity-spec.md §2): 3 clusters x 500 boxes,
# x in [-800,800], z in [-800,800]+800*gridPoint, footprint 20x20,
# height 10..90, colors NOT clamped, random every fresh boot (as the web).
def boot_fillers(rng=None) -> list[dict]:
    rng = rng or np.random.default_rng()
    clusters = []
    for spec in WORLD.filler_clusters:
        gp = spec["gridPoint"]
        colors = spec["colors"]
        cubes = []
        for _ in range(WORLD.filler_count_per_cluster):
            h = rng.uniform(*WORLD.filler_height_range)
            cubes.append({
                "pos": [float(rng.uniform(-800, 800)), h / 2.0,
                        float(rng.uniform(-800, 800) + 800.0 * gp)],
                "rot": [0.0, 0.0, 0.0],
                "scale": [WORLD.filler_footprint[0], float(h), WORLD.filler_footprint[1]],
                "_box_y": 0.0,
            })
        clusters.append({"gridPoint": gp, "colors": tuple(colors), "cubes": cubes})
    return clusters
