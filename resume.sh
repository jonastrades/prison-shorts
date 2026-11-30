#!/bin/bash
# After a safety stop: read STOPPED.txt, fix the cause, then run this.
DIR="$(cd "$(dirname "$0")" && pwd)"
[ -f "$DIR/STOPPED.txt" ] && { echo "Last stop reason:"; head -5 "$DIR/STOPPED.txt"; mv "$DIR/STOPPED.txt" "$DIR/STOPPED.old.txt"; }
rm -f "$DIR/.running"
"$DIR/start_schedule.sh"
