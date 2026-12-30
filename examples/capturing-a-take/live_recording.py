"""Guide example 21 - capturing a live performance to a Standard MIDI file.

Enables ``record=True`` and ``record_filename`` on ``Composition`` so notes
and tempo changes are captured as the piece plays and saved cleanly when
stopped.

Run: ``uv run python examples/capturing-a-take/live_recording.py``
Inputs: none (press Ctrl+C to stop live playback and finalise the MIDI file).
Expected output: plays an E minor groove and writes the captured take to
``live_recording.mid`` beside this script.
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

RECORD_PATH = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(
	bpm=120,
	key="E",
	scale="minor",
	record=True,
	record_filename=RECORD_PATH,
)
composition.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def drums (p):

	"""Core kick, snare and hat groove captured into the MIDI recording."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)
	p.hit_steps("snare_1", [4, 12], velocity=(80, 94), duration=0.14)
	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(58, 74), duration=0.1)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Anchor each chord change with a clear bass pulse."""

	p.note(chord.bass_note(40), beat=0.0, velocity=(80, 92), duration=2.5)


if __name__ == "__main__":

	composition.play()
