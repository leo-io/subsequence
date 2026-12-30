#!/usr/bin/env bash
set -euo pipefail

SF2="${1:-/usr/share/sounds/sf2/FluidR3_GM.sf2}"
if [[ $# -gt 0 ]]; then
    shift
fi

PORT_NAME="${PORT_NAME:-SubsequenceSF2}"
GAIN="${GAIN:-1.0}"

exec fluidsynth \
    -a pipewire \
    -m alsa_seq \
    -s \
    -g "$GAIN" \
    -o synth.midi-bank-select=gm \
    -o midi.portname="$PORT_NAME" \
    "$SF2" \
    "$@"
