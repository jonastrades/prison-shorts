#!/usr/bin/env python3
"""Upload one video to YouTube with the official YouTube Data API.

  python youtube_upload.py --auth     sign in once (opens a browser)
"""
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SECRET, TOKEN = BASE / "client_secret.json", BASE / "token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def credentials(interactive=False):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    elif interactive:
        if not SECRET.exists():
            sys.exit("Missing client_secret.json (see README step 1).")
        creds = InstalledAppFlow.from_client_secrets_file(str(SECRET), SCOPES).run_local_server(port=0)
    else:
        raise RuntimeError("Not signed in to YouTube. Run: .venv/bin/python youtube_upload.py --auth")
    TOKEN.write_text(creds.to_json())
    return creds


def upload(video_path, meta):
    """Upload once. No retries of the whole upload: any error is raised to the caller."""
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    yt = build("youtube", "v3", credentials=credentials(), cache_discovery=False)
    body = {
        "snippet": {"title": meta["title"], "description": meta.get("description", ""),
                    "tags": meta.get("tags", []), "categoryId": str(meta.get("category_id", "27"))},
        "status": {"privacyStatus": meta.get("privacy", "public"),
                   "selfDeclaredMadeForKids": bool(meta.get("made_for_kids", False))},
    }
    media = MediaFileUpload(str(video_path), chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk(num_retries=2)  # only retries a dropped network chunk
    return resp


if __name__ == "__main__":
    if "--auth" in sys.argv:
        credentials(interactive=True)
        print("Signed in. token.json saved.")
    else:
        print(__doc__)
