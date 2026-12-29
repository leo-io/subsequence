"""Guide example 01 - selecting a MIDI output port by wildcard pattern.

Configures ``output_device`` with a wildcard pattern so the script targets a
named local synthesiser or virtual MIDI port without hard-coding a device
index. Substitute ``OUTPUT_DEVICE`` with a substring matching your own local
port name (for example ``"IAC Driver*"`` on macOS or ``"Midi Through*"`` on
Linux).

Run: ``uv run python examples/getting-started/output_device.py``
Inputs: optional MIDI output port matching ``OUTPUT_DEVICE``.
Expected output: plays a four-on-the-floor kick and E minor bass pulse to the
selected MIDI output port.
"""

import os

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

# Override via environment variable when targeting a different local port.
OUTPUT_DEVICE = os.environ.get("SUBSEQUENCE_MIDI_OUT", "*Synth*")

composition = subsequence.Composition(bpm=120, key="E", scale="minor", output_device=OUTPUT_DEVICE)
composition.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def drums (p: subsequence.PatternBuilder) -> None:

	"""Simple kick and hat groove routed to the configured output port."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(94, 106), duration=0.2)
	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(58, 74), duration=0.1)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Warm bass anchor tracking the E minor progression."""

	p.note(chord.bass_note(40), beat=0.0, velocity=(78, 90), duration=2.5)


if __name__ == "__main__":

	print(f"Configured output_device wildcard: {OUTPUT_DEVICE!r}")
	composition.play()
