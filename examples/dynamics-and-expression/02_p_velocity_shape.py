"""Use p.velocity_shape() to turn section energy into dynamic contrast.

The same sixteenth-note line grows louder and gains a wider velocity range
as energy rises. The van der Corput sequence distributes accents across
the placed notes. Change the section energies to reshape the build.

Run: ``uv run python examples/dynamics-and-expression/02_p_velocity_shape.py``
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=114, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("intro", bars=4, energy=0.0),
	subsequence.Section("build", bars=4, energy=0.5),
	subsequence.Section("peak", bars=4, energy=1.0),
	subsequence.Section("release", bars=4, energy=0.25),
], loop=True)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=1, beats=4)
def shaped_line (p, chord):

	"""Raise the accent ceiling faster than the quietest notes."""

	low = round(42 + 22 * p.energy)
	high = round(70 + 50 * p.energy)
	tones = chord.tones(root=60, count=4)
	p.sequence(steps=list(range(16)), pitches=tones * 4, grid=16, durations=0.18)
	p.velocity_shape(low, high)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
