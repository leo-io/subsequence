"""Velocity tuples for a recurring eighth-note phrase.

The same line moves from fixed velocity through narrow and wide ranges
to a 3+3+2 accent pattern. Each tuple gives inclusive MIDI velocity bounds.
Change ACCENTS to move the stresses without changing the notes.

Run: ``uv run python examples/dynamics-and-expression/01_velocity_tuples.py``
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BASS_CHANNEL = 4
ACCENTS = {0, 3, 6}  # Zero-based eighth-note indices.
SPREAD = {"fixed": 0, "subtle": 5, "wide": 24, "grouped": 8}

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.form([subsequence.Section(name, bars=4) for name in SPREAD], loop=True)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=1, beats=4)
def arpeggio (p, chord):

	"""Widen the random range around each note's accent level."""

	section = p.section.name
	width = SPREAD[section]
	for index, pitch in enumerate(chord.tones(root=60, count=4) * 2):
		centre = 80
		if section == "grouped":
			centre = 100 if index in ACCENTS else 68
		velocity = (centre - width, centre + width) if width else centre
		p.note(pitch, beat=index * 0.5, duration=0.35, velocity=velocity)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
