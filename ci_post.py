#!/usr/bin/env python3
"""GitHub Actions job: make the next Short and post it to YouTube (runs once per hour).

SAFETY STOP: if anything fails even once (video making, sign-in, upload, YouTube error),
this writes STOPPED.txt (committed to the repo) and the workflow turns itself off.
Nothing posts again until you delete STOPPED.txt and re-enable the workflow.

Needs the repository secret YOUTUBE_TOKEN: the full contents of token.json from your Mac.
"""
import datetime as dt
import json
import os
import shutil
import sys
import traceback
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
POSTED, QUEUE = BASE / "posted", BASE / "upload_queue"
STOP, LOG = BASE / "STOPPED.txt", BASE / "activity.log"
MAX_PER_DAY = 3  # Jonas, 2026-12-27: back to 3 a day (5 a day seemed to get suppressed)


def log(msg):
    line = f"{dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}  {msg}"
    print(line, flush=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def posted_today():
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    return sum(1 for p in POSTED.glob("*.receipt.json")
               if json.loads(p.read_text()).get("uploaded_at", "").startswith(today))


SLOTS_UTC = (0, 16, 20)  # ~4 PM, 8 AM, 12 PM Pacific (standard time). Cron retries every 20 min in each slot window.
WINDOW_H = 3.5            # a slot can still post this long after it starts (GitHub often delays or skips cron runs)


def current_slot(now):
    """Start time of the most recent posting slot (UTC)."""
    starts = [now.replace(hour=h, minute=0, second=0, microsecond=0) - dt.timedelta(days=d)
              for d in (0, 1) for h in SLOTS_UTC]
    return max(s for s in starts if s <= now)


def slot_done(slot):
    for p in POSTED.glob("*.receipt.json"):
        t = json.loads(p.read_text()).get("uploaded_at", "")
        if t and dt.datetime.fromisoformat(t) >= slot:
            return True
    return False


def main():
    if STOP.exists():
        log("Skipped: STOPPED.txt exists.")
        return 0
    try:
        POSTED.mkdir(exist_ok=True)
        token = os.environ.get("YOUTUBE_TOKEN", "").strip()
        if not token:
            raise RuntimeError("YOUTUBE_TOKEN secret is missing.")
        (BASE / "token.json").write_text(token)

        now = dt.datetime.now(dt.timezone.utc)
        slot = current_slot(now)
        if slot_done(slot):
            print(f"Slot {slot:%H:%M} UTC already posted, nothing to do.")
            return 0
        if now - slot > dt.timedelta(hours=WINDOW_H):
            print(f"Outside the posting window for slot {slot:%H:%M} UTC, waiting for the next one.")
            return 0
        if posted_today() >= MAX_PER_DAY:
            log("Daily cap reached, skipping this hour.")
            return 0

        import make_video
        import youtube_upload

        video = make_video.make_one()
        meta = json.loads(video.with_suffix(".json").read_text())
        log(f"Uploading {video.name}: {meta['title']}")
        resp = youtube_upload.upload(video, meta)
        vid = resp["id"]
        log(f"Posted https://youtu.be/{vid} ({resp['status']['privacyStatus']})")
        (POSTED / f"{video.stem}.receipt.json").write_text(json.dumps(
            {"video_id": vid, "url": f"https://youtu.be/{vid}", "title": meta["title"],
             "uploaded_at": dt.datetime.now(dt.timezone.utc).isoformat()}, indent=1))
        shutil.rmtree(QUEUE, ignore_errors=True)
        return 0
    except BaseException:
        reason = traceback.format_exc()
        STOP.write_text(f"{dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}\n{reason}\n")
        log(f"STOPPED: {reason.strip().splitlines()[-1]}")
        return 1
    finally:
        (BASE / "token.json").unlink(missing_ok=True)


def needs_post():
    """Cheap check used by the workflow before installing anything."""
    if STOP.exists():
        return False
    now = dt.datetime.now(dt.timezone.utc)
    slot = current_slot(now)
    return not slot_done(slot) and now - slot <= dt.timedelta(hours=WINDOW_H)


if __name__ == "__main__":
    if "--check" in sys.argv:
        print("1" if needs_post() else "0")
        sys.exit(0)
    sys.exit(main())
