"""Didactic example 05 - Phrase.replace immutable segment substitution.

Demonstrates ``Phrase.replace(position, motif)`` substituting 1-based segments
with either equal-length or expanded motifs without mutating the source phrase.

Renders 16 bars to ``05_phrase_replace.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ORIGINAL_CHANNEL = 1
REPLACED_CHANNEL = 2
BASS_CHANNEL = 3

SEED_CELL = subsequence.Motif.generate(
	rhythm=[0.0, 1.0, 2.0, 3.0],
	length=4.0,
	scale="major",
	contour="ascending",
	pins={1: 1},
	seed=42,
)
ORIGINAL = subsequence.Phrase.develop(SEED_CELL, bars=4, plan=["a", "b", "c", "d"], seed=42)
REP_POS1 = ORIGINAL.replace(1, subsequence.Motif.generate(rhythm=[0.0, 1.0, 2.0, 3.0], length=4.0, scale="major", contour="descending", pins={1: 8}, seed=43))
REP_POS2 = ORIGINAL.replace(2, subsequence.Motif.generate(rhythm=[0.0, 1.0, 2.0, 3.0, 4.0, 5.0], length=6.0, scale="major", contour="arch", pins={1: 1}, seed=44))

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("equal_swap", bars=8),
	subsequence.Section("expanded_swap", bars=8),
], loop=True)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=ORIGINAL_CHANNEL, beats=4)
def original_part (p):

	"""Play the original 16-beat phrase."""

	p.phrase(ORIGINAL, root=60, velocity=(68, 84), fit=0.0)


@composition.pattern(channel=REPLACED_CHANNEL, beats=4)
def replaced_part (p):

	"""Alternate equal-length and 6-beat expanded segment replacements."""

	in_exp = p.section is not None and p.section.name == "expanded_swap"
	p.phrase(REP_POS2 if in_exp else REP_POS1, root=72, velocity=(60, 78), fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.euclidean(chord.bass_note(48, octave_offset=-1), pulses=3, velocity=(80, 92), duration=0.45)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
