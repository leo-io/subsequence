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

ORIGINAL = subsequence.Phrase([
	subsequence.motif([1, 2, 3, 5], length=4.0),
	subsequence.motif([5, 4, 3, 2], length=4.0),
	subsequence.motif([3, 5, 6, 5], length=4.0),
	subsequence.motif([4, 3, 2, 1], length=4.0),
])
REP_POS1 = ORIGINAL.replace(1, subsequence.motif([8, 7, 5, 3], length=4.0))
REP_POS2 = ORIGINAL.replace(2, subsequence.motif([1, 3, 5, 6, 5, 3], length=6.0))

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("equal_swap", bars=8),
	subsequence.Section("expanded_swap", bars=8),
], loop=True)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=ORIGINAL_CHANNEL, beats=4)
def original_part (p: subsequence.PatternBuilder) -> None:

	"""Play the original 16-beat phrase."""

	p.phrase(ORIGINAL, root=60, velocity=(68, 84), fit=0.0)


@composition.pattern(channel=REPLACED_CHANNEL, beats=4)
def replaced_part (p: subsequence.PatternBuilder) -> None:

	"""Alternate equal-length and 6-beat expanded segment replacements."""

	in_exp = p.section is not None and p.section.name == "expanded_swap"
	p.phrase(REP_POS2 if in_exp else REP_POS1, root=72, velocity=(60, 78), fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
