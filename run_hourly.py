#!/usr/bin/env python3
"""Hourly job: post the next ready Short, then prepare the following one.

SAFETY STOP: if anything fails even once (video making, sign-in, upload, YouTube error),
this script writes STOPPED.txt with the reason, turns off the hourly schedule, shows a Mac
notification, and does nothing more until you fix it and run ./resume.sh.
"""
import datetime as dt
import json
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

BASE = Path(__file__).resolve().parent
QUEUE, POSTED = BASE / "upload_queue", BASE / "posted"
STOP, LOG, LOCK = BASE / "STOPPED.txt", BASE / "activity.log", BASE / ".running"
LABEL = "com.prisonshorts.hourly"
MAX_PER_DAY = 24  # stays far below YouTube's 100/day API limit


def log(msg):
    line = f"{dt.datetime.now().isoformat(timespec='seconds')}  {msg}"
    print(line, flush=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def notify(msg):
    subprocess.run(["osascript", "-e", f'display notification "{msg}" with title "Prison Shorts"'],
                   capture_output=True)


def stop_everything(reason):
    STOP.write_text(f"{dt.datetime.now().isoformat(timespec='seconds')}\n{reason}\n")
    log(f"STOPPED: {reason.splitlines()[0] if reason else ''}")
    plist = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
    subprocess.run(["launchctl", "unload", str(plist)], capture_output=True)
    notify("Stopped after an error. See STOPPED.txt")


def posted_today():
    today = dt.date.today().isoformat()
    return sum(1 for p in POSTED.glob("*.receipt.json") if json.loads(p.read_text()).get("uploaded_at", "").startswith(today))


def main():
    if STOP.exists():
        log("Skipped: STOPPED.txt exists (fix the problem, then run ./resume.sh).")
        return
    if LOCK.exists():
        stop_everything("Previous run still running or crashed (.running exists).")
        return
    LOCK.write_text(str(dt.datetime.now()))
    try:
        QUEUE.mkdir(exist_ok=True)
        POSTED.mkdir(exist_ok=True)
        import make_video
        import youtube_upload

        if posted_today() >= MAX_PER_DAY:
            log("Daily cap reached, skipping this hour.")
            return
        videos = sorted(QUEUE.glob("*.mp4"))
        if not videos:
            log("Nothing ready, making a video now.")
            make_video.make_one()
            videos = sorted(QUEUE.glob("*.mp4"))
        video = videos[0]
        meta = json.loads(video.with_suffix(".json").read_text())
        log(f"Uploading {video.name}: {meta['title']}")
        resp = youtube_upload.upload(video, meta)
        vid = resp["id"]
        log(f"Posted https://youtu.be/{vid} ({resp['status']['privacyStatus']})")
        shutil.move(str(video), POSTED / video.name)
        shutil.move(str(video.with_suffix(".json")), POSTED / video.with_suffix(".json").name)
        (POSTED / f"{video.stem}.receipt.json").write_text(json.dumps(
            {"video_id": vid, "url": f"https://youtu.be/{vid}", "uploaded_at": dt.datetime.now().isoformat()}, indent=1))
        # Prepare next hour's video now, so a problem is caught early.
        if not list(QUEUE.glob("*.mp4")):
            make_video.make_one()
            log("Next video is ready.")
    except BaseException:
        stop_everything(traceback.format_exc())
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.path.insert(0, str(BASE))
    main()
