"""Apply Jonas's scripts (2026-12-01) to the queue, keeping each sentence on the matching visual.

Narration is his, word for word (only TTS spelling fixes). Each of his sentences is matched to the existing
animated scene whose previous narration says the same thing (word overlap, kept in story order). Visual scenes
that get no sentence are dropped, so nothing is shown that the narration doesn't mention.
His animation notes are stored on each scene as "animation" for the animation rebuild.
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apply_jonas_scripts import parse, sentences  # noqa: E402

Q = Path(__file__).resolve().parent / "queue"
STOP = set("the a an and but so then that this they them their there with from into onto over under have had has was were been being would could should about after before when while what which who whom his her its our your just only also even very than for of in on at to by as it he she we you is are be not no one two".split())


def words(t):
    return {w.strip(".,!?;:'’\"“”").lower() for w in t.split()} - STOP - {""}


def score(a, b):
    wa, wb = words(a), words(b)
    return len(wa & wb) + 0.01


def align(sents, refs):
    m, n = len(sents), len(refs)
    NEG = -1e9
    best = [[NEG] * n for _ in range(m)]
    back = [[0] * n for _ in range(m)]
    for j in range(n):
        best[0][j] = score(sents[0], refs[j]) - 0.05 * j
    for i in range(1, m):
        run, arg = NEG, 0
        for j in range(n):
            if best[i - 1][j] > run:
                run, arg = best[i - 1][j], j
            best[i][j] = run + score(sents[i], refs[j])
            back[i][j] = arg
    j = max(range(n), key=lambda k: best[m - 1][k])
    path = [j]
    for i in range(m - 1, 0, -1):
        j = back[i][j]
        path.append(j)
    return path[::-1]


def apply(f, js):
    st = json.loads(f.read_text())
    vis = st["scenes"]
    sents, notes = [], []
    for sc in js["scenes"]:
        for s in sentences(sc["say"]):
            sents.append(s)
            notes.append(sc["animation"])
    path = align(sents, [v["say"] for v in vis])
    new = []
    for s, note, j in zip(sents, notes, path):
        if new and new[-1]["_j"] == j:
            new[-1]["say"] += " " + s
            continue
        v = dict(vis[j])
        v["_j"] = j
        v["say"] = s
        v["animation"] = note
        v.pop("bubble", None)
        new.append(v)
    for v in new:
        v.pop("_j")
    st["scenes"] = new
    st["title"] = js["title"]
    st["script_by"] = "Jonas"
    f.write_text(json.dumps(st, indent=1))
    return st, path, len(vis)


if __name__ == "__main__":
    js_all = parse()
    files = sorted(Q.glob("*.json"))
    assert len(js_all) == len(files) == 28
    for js, f in zip(js_all, files):
        st, path, nv = apply(f, js)
        dropped = sorted(set(range(nv)) - set(path))
        print(f"{f.name:38s} {len(st['scenes'])}/{nv} visuals used, dropped {dropped}")
