#!/usr/bin/env python3
"""Dry run on GitHub: make the next Short with the real voice, but DON'T upload it.
Writes test_result.json (length, title, any error) so the setup can be checked safely."""
import json, shutil, subprocess, sys, time, traceback
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
res = {"ok": False}
t0 = time.time()
try:
    import make_video
    # .github/dry-run may name a sample story to render instead of the next queued one
    want = (BASE / ".github" / "dry-run").read_text().split()
    sample = next((w for w in want if w.endswith(".json")), None)
    if sample:
        shutil.copy(BASE / sample, BASE / "stories" / "queue" / "000_preview.json")
    story = make_video.next_story()
    res["story"] = story.stem
    video = make_video.make_one()
    meta = json.loads(video.with_suffix(".json").read_text())
    import imageio_ffmpeg
    frames, secs = imageio_ffmpeg.count_frames_and_secs(str(video))
    res.update(ok=True, title=meta["title"], seconds=round(secs, 1), mb=round(video.stat().st_size / 1e6, 1))
    (BASE / "preview").mkdir(exist_ok=True)
    shutil.copy(video, BASE / "preview" / "latest.mp4")
except BaseException:
    res["error"] = traceback.format_exc()[-3000:]
res["render_seconds"] = round(time.time() - t0)
# put the story back: a dry run must not use it up
subprocess.run(["git", "checkout", "--", "stories"], cwd=BASE)
subprocess.run(["git", "clean", "-fdq", "stories/used", "stories/queue"], cwd=BASE)
(BASE / "test_result.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
