#!/bin/bash
# One-time setup on a Mac. No Homebrew and no password needed. Safe to run again.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null; then
  echo "Installing uv (Python manager, installs into your home folder)..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
[ -x .venv/bin/python ] || uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -c "import imageio_ffmpeg, kokoro; print('ffmpeg:', imageio_ffmpeg.get_ffmpeg_exe())"
echo "Installed. Next: ./.venv/bin/python make_video.py"
