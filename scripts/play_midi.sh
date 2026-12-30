#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <midi-file> [soundfont.sf2] [fluidsynth-args...]" >&2
    exit 1
fi

MIDI_FILE="$1"
shift

if [[ ! -f "$MIDI_FILE" ]]; then
    echo "Error: MIDI file not found: $MIDI_FILE" >&2
    exit 1
fi

SF2="${SF2:-/usr/share/sounds/sf2/FluidR3_GM.sf2}"
if [[ $# -gt 0 && "$1" != -* ]]; then
    SF2="$1"
    shift
fi

GAIN="${GAIN:-1.0}"

exec fluidsynth \
    -n \
    -i \
    -a pipewire \
    -g "$GAIN" \
    -o synth.midi-bank-select=gm \
    "$SF2" \
    "$MIDI_FILE" \
    "$@"
