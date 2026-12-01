"""Maze prison visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "009_maze_prison_1983.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
BARS = [[x, 0.0, x + 0.018, 1.0, [60, 62, 68]] for x in (0.08, 0.3, 0.52, 0.74, 0.94)]
WINDSHIELD = [[-0.1, -0.1, 1.1, 0.16, [200, 60, 50]], [-0.1, -0.1, 0.12, 1.1, [200, 60, 50]],
              [0.88, -0.1, 1.1, 1.1, [200, 60, 50]], [-0.1, 0.74, 1.1, 1.1, [70, 52, 44]]]


def take(t):
    assert t in full, t
    return t


def C(outfit, x, **k):
    d = {"outfit": outfit, "x": x}
    d.update(k)
    return d


def P(kind, x, y, scale=0.6, at=0.0, **k):
    d = {"kind": kind, "x": x, "y": y, "scale": scale, "at": at, "bob": 0}
    d.update(k)
    return d


def runner(x0, x1, at, **k):
    return C("prisoner", x0, silhouette=True, pose="up", path=[[0, x0], [at, x0], [min(1, at + 0.4), x1]], **k)


scenes = [
    {"say": take("Thirty-eight prisoners planned to escape one of Europe’s most secure prisons."), "bg": "prison_gate",
     "props": [P("truck", 0.5, 0.7, 1.3, 0.0, rattle=True, path=[[0, -0.5, 0.7], [1, 0.3, 0.7]])],
     "chars": [C("guard", 0.86, mood="neutral", facing="left", scale=0.9)],
     "stamp": "38 PRISONERS", "stamp_at": 0.55},
    {"say": take("Instead of digging a tunnel, they waited for a food truck."), "bg": "cell_block",
     "props": [P("shovel", 0.5, 0.35, 0.6, 0.0), P("truck", 0.5, 0.3, 0.6, 0.5)],
     "chars": [C("prisoner", 0.25, mood="sly", facing="right"), C("prisoner", 0.75, mood="sly", facing="left")],
     "front": BARS},
    {"say": take("In 1983, the Maze prison in Northern Ireland held members of the Irish Republican Army."), "bg": "prison_gate",
     "props": [P("hblock", 0.5, 0.5, 1.4, 0.3, layer="front")],
     "stamp": "1983", "stamp_at": 0.0,
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.2, 0.5, 0.4]]},
    {"say": take("Six pistols had been smuggled into the prison."), "bg": "cell",
     "props": [P("pistol", 0.3 + 0.2 * (i % 3), 0.3 + 0.14 * (i // 3), 0.35, 0.1 + 0.1 * i) for i in range(6)],
     "stamp": "6 GUNS", "stamp_at": 0.75},
    {"say": take("One afternoon, inmates used them to seize control of their cell block and overpower the guards."),
     "bg": "cell_block", "alarm": [0.3, 1.0],
     "chars": [C("prisoner", 0.2, mood="angry", pose="point", facing="right", path=[[0, -0.2], [0.3, 0.2]]),
               C("guard", 0.6, mood="shock", eyes="wide", pose="up", facing="left", freeze=[[0.35, 1.0]],
                 react=[[0, "neutral", "open", "down"], [0.3, "shock", "wide", "up"]]),
               C("guard", 0.85, mood="shock", eyes="wide", pose="up", facing="left", freeze=[[0.4, 1.0]],
                 react=[[0, "neutral", "open", "down"], [0.35, "shock", "wide", "up"]])],
     "props": [P("hblock", 0.86, 0.14, 0.35, 0.0)]},
    {"say": take("Then they waited for the delivery vehicle."), "bg": "cell_block",
     "props": [P("time", 0.5, 0.25, 0.6, 0.0, text_keys=[[0, "..."]], wobble=6)],
     "chars": [C("prisoner", 0.25, mood="sly", facing="right"), C("prisoner", 0.75, mood="worried", facing="left")]},
    {"say": take("When the food truck arrived, the prisoners took control of it and drove toward the main gate."),
     "bg": "prison_gate",
     "props": [P("truck", 0.5, 0.7, 1.3, 0.0, rattle=True, path=[[0, -0.5, 0.7], [0.4, 0.2, 0.7], [0.6, 0.2, 0.7], [1, 0.42, 0.7]])],
     "chars": [C("prisoner", 0.05, mood="sly", pose="point", silhouette=True, path=[[0, -0.2], [0.45, 0.15], [0.55, 0.15]])],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.2, 0.5, 0.6]]},
    {"say": take("For a moment, it looked as if they might simply drive out."), "bg": "prison_gate",
     "front": WINDSHIELD, "props": [P("time", 0.5, 0.86, 0.01, 0.0)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.06, 0.5, 0.5]]},
    {"say": take("But the guards realized something was wrong."), "bg": "prison_gate",
     "props": [P("truck", 0.42, 0.7, 1.3)],
     "chars": [C("guard", 0.82, mood="shock", eyes="wide", pose="point", facing="left", alert=[[0.3, 0.6]],
                 react=[[0, "neutral", "open", "down"], [0.3, "shock", "wide", "point"]])],
     "alarm": [0.45, 1.0]},
    {"say": take("Prisoners jumped from the truck and ran toward the fences."), "bg": "prison_gate", "alarm": [0, 1.0],
     "props": [P("truck", 0.42, 0.7, 1.3)],
     "chars": [runner(0.4, -0.3, 0.05), runner(0.45, 1.3, 0.2), runner(0.4, -0.2, 0.35), runner(0.45, 1.2, 0.5)]},
    {"say": take("About half were caught within days; the others escaped."), "bg": "prison_gate",
     "props": [P("handcuffs", 0.25, 0.42, 0.6, 0.2, layer="front")],
     "chars": [C("prisoner", 0.15, mood="worried", scale=0.9), C("prisoner", 0.35, mood="worried", scale=0.9),
               C("prisoner", 0.65, silhouette=True, pose="up", scale=0.9, path=[[0, 0.65], [0.5, 0.65], [1, 1.3]]),
               C("prisoner", 0.85, silhouette=True, pose="up", scale=0.9, path=[[0, 0.85], [0.55, 0.85], [1, 1.5]])],
     "stamp": "HALF CAUGHT", "stamp_at": 0.35},
    {"say": take("It became the largest prison break in British history."), "bg": "prison_gate",
     "props": [P("truck", 0.42, 0.7, 1.3)],
     "stamp": "UK RECORD", "stamp_at": 0.5,
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.3, 0.42, 0.62]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
