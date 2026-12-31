#!/usr/bin/env python3
"""Turn the next story in stories/queue/ into a finished Short in upload_queue/.

Steps: narration with a free local voice (Kokoro) -> timings -> cartoon render -> metadata.
Raises on any problem (run_hourly.py then stops the schedule).

Story timing keys (at, until, exit_at, enter_at, stamp_at) are FRACTIONS of the scene's
narration length (0..1), so stories don't depend on how fast the voice reads.

Usage:
  python make_video.py            make one video from the next story
  python make_video.py --test     use a silent placeholder voice (for checking visuals)
"""
import argparse
import json
import re
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np

import cartoon

BASE = Path(__file__).resolve().parent
STORIES = BASE / "stories" / "queue"
USED = BASE / "stories" / "used"
OUT = BASE / "upload_queue"
WORK = BASE / "work"
CONFIG = BASE / "config.json"
SR = 24000
GAP_SENT = 0.12   # pause between sentences
GAP_SCENE = 0.22  # pause between scenes
FRACTION_KEYS = ("at", "until", "exit_at", "enter_at", "stamp_at")


def load_config():
    cfg = {"voice": "am_michael", "speed": 1.0}
    if CONFIG.exists():
        cfg.update(json.loads(CONFIG.read_text()))
    return cfg


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]


class KokoroVoice:
    def __init__(self, voice, speed):
        from kokoro import KPipeline  # free, runs locally
        self.pipe = KPipeline(lang_code="a" if voice.startswith("a") else "b")
        self.voice, self.speed = voice, speed

    def __call__(self, text):
        chunks = [np.asarray(audio, dtype=np.float32) for _, _, audio in self.pipe(text, voice=self.voice, speed=self.speed)]
        if not chunks:
            raise RuntimeError(f"voice produced no audio for: {text!r}")
        return np.concatenate(chunks)


class TestVoice:
    """Silent placeholder: ~2.6 words per second."""
    def __call__(self, text):
        return np.zeros(int(SR * max(0.6, len(text.split()) / 2.6)), np.float32)


def narrate(story, tts):
    """Synthesize sentence by sentence; return audio array, per-scene (start,end), word timings."""
    audio, words, spans = [], [], []
    t = story.get("lead", 0.25)
    audio.append(np.zeros(int(SR * t), np.float32))
    for sc in story["scenes"]:
        s0 = t
        for sent in sentences(sc["say"]):
            a = tts(sent)
            # trim leading/trailing near-silence for tight captions
            nz = np.where(np.abs(a) > 0.01)[0]
            if len(nz):
                a = a[max(0, nz[0] - 240): nz[-1] + 480]
            dur = len(a) / SR
            ws = sent.split()
            weights = [len(w) + 2 for w in ws]
            tot, cur = sum(weights), t
            for w, k in zip(ws, weights):
                d = dur * k / tot
                words.append({"w": w, "s": round(cur, 3), "e": round(cur + d, 3)})
                cur += d
            audio.append(a)
            audio.append(np.zeros(int(SR * GAP_SENT), np.float32))
            t += dur + GAP_SENT
        audio.append(np.zeros(int(SR * GAP_SCENE), np.float32))
        t += GAP_SCENE
        spans.append((s0, t))
    return np.concatenate(audio), spans, words


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((a * 32767).astype(np.int16).tobytes())


def to_timeline(story, spans, words, voice_file):
    scenes = []
    for sc, (s, e) in zip(story["scenes"], spans):
        dur = e - s
        out = {k: v for k, v in sc.items() if k != "say"}
        out["start"], out["end"] = round(s, 3), round(e, 3)
        for obj in ([] if str(story.get("visuals", "")).startswith("v7") else
                    [out, out.get("bubble") or {}] + out.get("chars", []) + out.get("props", [])):
            for k in FRACTION_KEYS:
                if k in obj:
                    obj[k] = obj[k] * dur
        scenes.append(out)
    scenes[0]["start"] = 0.0
    tl = {"voice": voice_file, "words": words, "tail": story.get("tail", 1.2), "scenes": scenes}
    for k in ("hook_text", "hook_until", "accent", "caption_y"):
        if k in story:
            tl[k] = story[k]
    return tl


def metadata(story):
    desc = story.get("description", "").strip()
    src = story.get("sources", [])
    body = desc + ("" if story.get("kind") in ("machine", "game") else "\n\nA cartoon retelling of real events.")
    if src:
        body += "\n\nSources:\n" + "\n".join(f"- {s}" for s in src)
    tags_ = {"murder": "#shorts #truecrime #solvedcase #truestory",
             "machine": "#shorts #howitworks #engineering #explained",
             "game": "#shorts #roblox #beeswarmsimulator #gaming"}
    body += "\n\n" + tags_.get(story.get("kind"), "#shorts #prisonbreak #truestory #history")
    return {"title": story["title"][:100], "description": body[:4900], "tags": story.get("tags", []),
            "privacy": story.get("privacy", "public"), "category_id": "20" if story.get("kind") == "game" else "27", "made_for_kids": False}


def next_story():
    files = sorted(STORIES.glob("*.json"))
    if not files:
        raise RuntimeError("Story bank is empty: add stories to stories/queue/")
    return files[0]


def make_one(test=False):
    for d in (USED, OUT, WORK):
        d.mkdir(parents=True, exist_ok=True)
    path = next_story()
    story = json.loads(path.read_text())
    sid = path.stem
    work = WORK / sid
    work.mkdir(exist_ok=True)
    cfg = load_config()
    tts = TestVoice() if test else KokoroVoice(cfg["voice"], story.get("speed", cfg["speed"]))
    audio, spans, words = narrate(story, tts)
    write_wav(work / "voice.wav", audio)
    tl = to_timeline(story, spans, words, "voice.wav")
    (work / "timeline.json").write_text(json.dumps(tl, indent=1))
    video = OUT / f"{sid}.mp4"
    if str(story.get("visuals", "")).startswith("v7"):
        import noir
        if str(story.get("visuals", "")).startswith("v7-bss"):
            import bss  # registers the Bee Swarm shot types
        noir.render(work / "timeline.json", video)
    else:
        cartoon.render(work / "timeline.json", video)
    if not video.exists() or video.stat().st_size < 100_000:
        raise RuntimeError(f"render produced no usable video for {sid}")
    (OUT / f"{sid}.json").write_text(json.dumps(metadata(story), indent=1))
    if not test:
        shutil.move(str(path), USED / path.name)
        shutil.rmtree(work, ignore_errors=True)
    return video


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true")
    print("made", make_one(ap.parse_args().test))
