"""Apply Jonas's own scripts (stories/jonas/scripts_2026-12-01.txt, from his doc of 2026-12-01) to the queue.

His format is 4 scenes per Short, each with narration plus animation notes. Narration is used word for word
(only TTS spelling fixes like "Dr." -> "Doctor"). The animation notes are stored on each scene as "animation".
Visuals: each of his scenes takes a block of the story's existing animated scenes, and its sentences are
spread across them in order. Scenes with lights_out are kept only where his narration describes a killing.
"""
import json, re
from pathlib import Path

BASE = Path(__file__).resolve().parent
Q = BASE / "queue"
TXT = BASE / "jonas" / "scripts_2026-12-01.txt"
TTS_FIX = [("Dr. ", "Doctor "), ("D. B. Cooper", "D.B. Cooper"), ("—", ", "), ("World War II", "World War Two")]


def parse():
    stories, cur, sc = [], None, None
    for line in TXT.read_text().splitlines():
        line = line.strip()
        m = re.match(r"^(\d\d)\. (.+)$", line)
        if m:
            cur = {"n": int(m.group(1)), "title": m.group(2), "scenes": []}
            stories.append(cur)
        elif line.startswith("SCENE") and cur:
            sc = {"say": "", "animation": ""}
            cur["scenes"].append(sc)
            mode = "say"
        elif line.startswith("ANIMATION") and sc is not None:
            sc["animation"] = line[len("ANIMATION"):].strip()
        elif line and sc is not None and not sc["say"]:
            sc["say"] = line
    return stories


def sentences(text):
    for a, b in TTS_FIX:
        text = text.replace(a, b)
    parts = re.split(r"(?<=[.?!])\s+(?=[A-Z0-9“\"])", text)
    out = []
    for p in parts:  # keep very short fragments with their neighbour
        if out and len(p.split()) < 4:
            out[-1] += " " + p
        else:
            out.append(p)
    return out


def blocks(n_vis, n_blocks):
    base, extra = divmod(n_vis, n_blocks)
    sizes = [base + (1 if i < extra else 0) for i in range(n_blocks)]
    i, out = 0, []
    for s in sizes:
        out.append(list(range(i, i + max(1, s))))
        i += s
    return out


def spread(sents, n):
    """Split a list of sentences into n contiguous groups (n <= len(sents))."""
    n = max(1, min(n, len(sents)))
    base, extra = divmod(len(sents), n)
    out, i = [], 0
    for k in range(n):
        size = base + (1 if k < extra else 0)
        out.append(" ".join(sents[i:i + size]))
        i += size
    return out


KILL_WORDS = ("shot", "killed", "attacked", "murder")


def apply(story_path, js):
    st = json.loads(story_path.read_text())
    vis = st["scenes"]
    new = []
    for blk, jsc in zip(blocks(len(vis), len(js["scenes"])), js["scenes"]):
        sents = sentences(jsc["say"])
        talks_kill = any(w in jsc["say"].lower() for w in KILL_WORDS)
        cand = [vis[i] for i in blk if i < len(vis) and (talks_kill or not vis[i].get("lights_out"))]
        if not cand:
            cand = [dict(vis[min(blk[0], len(vis) - 1)])]
            cand[0].pop("lights_out", None); cand[0].pop("scream", None)
        groups = spread(sents, len(cand))
        for v, say in zip(cand, groups):
            v = dict(v)
            v["say"] = say
            v["animation"] = jsc["animation"]
            v.pop("bubble", None)
            new.append(v)
    st["scenes"] = new
    st["title"] = js["title"]
    st["script_by"] = "Jonas"
    story_path.write_text(json.dumps(st, indent=1))
    return st


if __name__ == "__main__":
    js_all = parse()
    files = sorted(Q.glob("*.json"))
    assert len(js_all) == 28, len(js_all)
    for js, f in zip(js_all, files):
        st = apply(f, js)
        ok = "OK " if st["title"] else "?? "
        print(f"{ok}{f.name:40s} <- {js['n']:02d} {js['title'][:40]} | {len(st['scenes'])} scenes,"
              f" {sum(len(s['say'].split()) for s in st['scenes'])} words")
