"""Recut queued stories to the 2026-12-02 "cold open + loop" formula.

Jonas (2026-12-02): views stall at 1-2k, try a different formula. Each story keeps its
cartoon scenes but only the strongest lines, ~30-38 s, opens on the twist with a big
on-screen question (hook_text), and ends on a payoff line. The long originals are kept in
stories/jonas/long/. RECUTS[fname] = dict(title, hook, lines=[(scene_index, text_or_None)]).
"""
import json, sys, shutil
from pathlib import Path

Q = Path(__file__).resolve().parent / "queue"
LONG = Path(__file__).resolve().parent / "jonas" / "long"
from recuts_data import RECUTS  # noqa: E402


def recut(fname, spec):
    f = Q / fname
    keep = LONG / fname
    if not keep.exists():
        shutil.copy(f, keep)
    st = json.loads(keep.read_text())
    old = st["scenes"]
    scenes = []
    for idx, text in spec["lines"]:
        sc = json.loads(json.dumps(old[idx]))
        if text:
            sc["say"] = text
        scenes.append(sc)
    st["scenes"] = scenes
    st["title"] = spec["title"]
    st["hook_text"] = spec["hook"]
    st["hook_until"] = spec.get("hook_until", 3.0)
    st["lead"] = 0.05
    st["tail"] = 0.5
    st["visuals"] = "v6-explainer" if "speed" in spec else "v5-cold-open"
    if "speed" in spec:
        st["speed"] = spec["speed"]
    f.write_text(json.dumps(st, indent=1, ensure_ascii=False))
    words = sum(len(s["say"].split()) for s in scenes)
    print(f"{fname}: {len(scenes)} scenes, {words} words (~{words / 2.7:.0f} s)")


if __name__ == "__main__":
    names = sys.argv[1:] or list(RECUTS)
    for n in names:
        recut(n, RECUTS[n])
