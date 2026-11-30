# Prison Shorts: automatic hourly YouTube Shorts

Makes cartoon Shorts about real prison escapes and heists, then posts one to YouTube every hour.
Everything runs free on your Mac:

- **Story:** taken from the story bank in `stories/queue/` (real events, with sources in each description)
- **Voice:** Kokoro, a free AI voice that runs on your Mac
- **Cartoon:** drawn by code (`cartoon.py`), with captions placed like the reference Short
- **Posting:** YouTube's official upload system

## Safety stop

If **anything** fails even once (making a video, signing in, uploading, any YouTube error),
the job stops itself. It writes the reason to `STOPPED.txt`, turns off the hourly schedule,
and shows a Mac notification. It never retries on its own. Fix the cause, then run `./resume.sh`.
It also never posts more than 24 a day.

## Running on GitHub (recommended: your Mac can sleep)

The workflow in `.github/workflows/post.yml` runs on GitHub's free computers 3 times a day (8 AM, 12 PM and 4 PM Pacific).
Each run makes the next Short from `stories/queue/`, posts it, and saves progress back to this repo
(the used story moves to `stories/used/`, the YouTube link goes in `posted/`, notes go in `activity.log`).

- **Your YouTube sign-in** lives in the repo secret `YOUTUBE_TOKEN` (Settings → Secrets and variables → Actions).
  It is never in the code. `client_secret.json` and `token.json` are never committed.
- **Safety stop:** if a run fails even once, it commits `STOPPED.txt` with the reason and switches the workflow off.
  To restart: fix the cause, delete `STOPPED.txt`, then re-enable the workflow under the **Actions** tab.
- **Turn it off:** Actions tab → "Post a Short (3 a day)" → ⋯ → Disable workflow.
- **Test without posting:** Actions tab → "Dry run" → Run workflow. It makes the next video, saves it as a download, and writes `test_result.json`.
- **Post one now:** Actions tab → "Post a Short (3 a day)" → Run workflow.
- GitHub can start scheduled runs a few minutes late.

## One-time setup (Mac)

1. **Install:** open Terminal in this folder and run `./install_mac.sh`.
   It installs Python 3.12 (via uv, into your home folder) and the libraries. No Homebrew or password needed.
2. **Make a sample without posting:** `./.venv/bin/python make_video.py`
   The first run downloads the free voice model (about 300 MB). Then check the video in `upload_queue/`.
3. **Create your YouTube upload key** (about 10 minutes, in your browser):
   - Go to https://console.cloud.google.com/ and create a project (any name, e.g. "Prison Shorts").
   - Open **APIs & Services → Library**, search **YouTube Data API v3**, and click **Enable**.
   - Open **APIs & Services → OAuth consent screen**: choose External, fill in an app name and your
     email, and add your own Google account under **Test users**.
   - Open **APIs & Services → Credentials → Create credentials → OAuth client ID**, choose **Desktop app**,
     download the JSON file, and save it in this folder as `client_secret.json`.
4. **Sign in once:** `./.venv/bin/python youtube_upload.py --auth` (choose the account that owns the channel).
5. **Turn on hourly posting:** `./start_schedule.sh`

## Things to know

- **Uploads start private.** Google keeps uploads from new API projects private until the project
  passes its YouTube API audit (form: https://support.google.com/youtube/contact/yt_api_form).
  Until then, the videos land on your channel as private, and you can make them public in YouTube Studio.
- **Sign-in expires every 7 days** while the consent screen is in "Testing". When it expires, the job
  safety-stops. Re-run step 4 and `./resume.sh`, or publish the consent screen to avoid this.
- **The Mac must be awake.** Posts happen at the top of each hour while it's on.
- **Stories run out.** The bank has 30 stories to start. Ask Claude to add more, and they go in `stories/queue/`.
- Each video takes a few minutes to render. The next one is made right after each post.

## Everyday commands

| What | Command |
|---|---|
| Turn hourly posting off | `./stop_schedule.sh` |
| Turn it back on after a safety stop | `./resume.sh` |
| Make one video now (no posting) | `./.venv/bin/python make_video.py` |
| See what happened | open `activity.log` |
| Change the voice or speed | edit `config.json` (Kokoro voices like `am_michael`, `am_onyx`, `bm_george`) |

Posted videos and their YouTube links are kept in `posted/`.

## Writing stories (the retention formula)

Every story in the bank follows the same rules, and new ones should too:

1. **Hook in the first 1-2 seconds.** Start mid-action with something strange ("This man walked into his prison shower... and never came out."), never "In 1962 there was a prison...".
2. **Something new every 3-5 seconds.** Each scene is one beat: a surprise, a twist, a consequence or a new problem.
3. **Link beats with BUT and SO (therefore),** never "and then".
4. **Make viewers feel something:** curiosity, fear, sympathy, satisfaction, surprise.
5. **Visuals work on mute:** big expressions, clear poses, reactions, speech bubbles, stamps.
6. **Escalate.** The problem gets worse or stranger.
7. **Payoff ending.** Answer the hook or land a twist. No "Part 2".

Target shape (about 35-50 s): hook 0-3 s, setup 3-10 s, escalation 10-22 s, climax 22-30 s, payoff at the end.
The test for every line: *at this exact second, why would someone want to see the next second?*

## Writing titles

Every title should leave the viewer with a question they need answered:

- Short and simple: under about 50 characters, everyday words.
- Set up the mystery or twist, but never give away the answer (that's the payoff in the video).
- Something strange, a surprising detail, or "then..." suspense ("He Stepped Into the Shower... and Vanished").
- No generic labels ("The Alcatraz Escape Story"), no filler words, and nothing the video doesn't deliver.
