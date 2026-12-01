"""Shared helpers for the visuals_<story>.py builders."""
import json
from pathlib import Path

Q = Path(__file__).resolve().parent / "queue"


def C(outfit, x, **k):
    d = {"outfit": outfit, "x": x}
    d.update(k)
    return d


def P(kind, x, y, scale=0.6, at=0.0, **k):
    d = {"kind": kind, "x": x, "y": y, "scale": scale, "at": at, "bob": 0}
    d.update(k)
    return d


def build(fname, make):
    """make(take) -> scenes. Checks Jonas's narration is unchanged, copies his notes, writes the file."""
    f = Q / fname
    st = json.loads(f.read_text())
    old = st["scenes"]
    full = " ".join(s["say"] for s in old)

    def take(t):
        assert t in full, t
        return t

    scenes = make(take)
    spoken = " ".join(s["say"] for s in scenes)
    assert spoken == full, (spoken, full)
    for s in scenes:
        s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
    st["scenes"] = scenes
    st["visuals"] = "v4-jonas-guide"
    f.write_text(json.dumps(st, indent=1))
    print("ok", fname, len(scenes))
