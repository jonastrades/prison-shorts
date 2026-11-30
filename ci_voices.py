#!/usr/bin/env python3
"""Render the same lines with several free Kokoro voices so Jonas can pick one (preview/voices/*.m4a)."""
import subprocess
from pathlib import Path
import numpy as np
import imageio_ffmpeg
import make_video

BASE = Path(__file__).resolve().parent
OUT = BASE / "preview" / "voices"
OUT.mkdir(parents=True, exist_ok=True)
TEXT = ("This man stepped into his prison shower... and never came out. "
        "El Chapo's men dug a tunnel almost a mile long, with lights, air pipes, and a motorbike on rails. "
        "Nobody checked for almost twenty minutes.")
CHOICES = [("1_michael", "am_michael", 1.0), ("2_fenrir", "am_fenrir", 1.0), ("3_puck", "am_puck", 1.0),
           ("4_george_british", "bm_george", 1.0), ("5_heart_female", "af_heart", 1.0), ("6_michael_current_fast", "am_michael", 1.15)]
for name, voice, speed in CHOICES:
    tts = make_video.KokoroVoice(voice, speed)
    parts = []
    for s in make_video.sentences(TEXT):
        parts += [tts(s), np.zeros(int(make_video.SR * 0.15), np.float32)]
    wav = OUT / f"{name}.wav"
    make_video.write_wav(wav, np.concatenate(parts))
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "aac", "-b:a", "128k",
                    str(OUT / f"{name}.m4a")], check=True)
    wav.unlink()
    print("made", name)
