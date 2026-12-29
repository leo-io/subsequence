"""Guide example 18 - mirrored bass across two outputs with latency compensation.

Registers a second MIDI output with ``latency_ms=20`` via
``composition.midi_output()`` and passes its returned port index into the
bass pattern's ``mirrors`` list so both instruments stay aligned during
live playback.

Run: ``uv run python examples/midi-and-external-modulation/mirrored_bass.py``
Inputs: optional second MIDI output port matching ``SECOND_OUTPUT_DEVICE``.
Expected output: plays an E minor bass line mirrored to the second output
channel with 20 ms latency compensation declared.
"""

import os

import subsequence

SECOND_OUTPUT_DEVICE = os.environ.get("SUBSEQUENCE_MIDI_OUT_2", "*BassSynth*")

composition = subsequence.Composition(bpm=120, key="E", scale="minor")
SECOND_PORT = composition.midi_output(SECOND_OUTPUT_DEVICE, name="secondary", latency_ms=20.0)
composition.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)


@composition.pattern(channel=2, beats=4, mirrors=[(SECOND_PORT, 3)])
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Drive a syncopated eighth-note bass mirrored to port SECOND_PORT channel 3."""

	root = chord.bass_note(40)
	fifth = root + 7
	p.sequence(steps=[0, 2, 4, 6, 8, 10, 12, 14], pitches=[root, root, fifth, root], grid=16, velocities=(82, 96), durations=0.35)


if __name__ == "__main__":

	print(f"Mirroring bass (ch 2) to port {SECOND_PORT} ({SECOND_OUTPUT_DEVICE!r}, ch 3, 20 ms latency).")
	composition.play()
