#!/bin/bash
# HELP: RECORDER - USB microphone and WAV player
# ICON: recorder
# GRID: RECORDER
cd "$(dirname "$0")" || exit 1
export XDG_RUNTIME_DIR=/run
exec python3 -B recorder.py
