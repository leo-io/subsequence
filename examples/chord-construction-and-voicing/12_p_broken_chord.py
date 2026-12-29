"""Didactic example 12 - p.broken_chord: explicit tone-index patterns.

Demonstrates ``PatternBuilder.broken_chord()`` with explicit 0-based tone
order lists, comparing ascending ``[0, 1, 2, 3]`` against an Alberti-style
figure ``[0, 2, 1, 2]`` across inversions and spacings.

Paired with a bass pulse and sparse upper melody so the broken-chord
accompaniment functions inside a complete musical texture.

Renders 16 bars to ``12_p_broken_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BROKEN_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

PROG = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)
ORDERS = [[0, 1, 2, 3], [0, 2, 1, 2]]
LEAD_STATE = subsequence.MelodicState(key="C", mode="ionian", low=67, high=84, chord_weight=0.65)

composition = subsequence.Composition(bpm=104, key="C", scale="ionian", seed=12)
composition.form([
	subsequence.Section("ascending", bars=4),
	subsequence.Section("alberti", bars=4),
	subsequence.Section("inverted", bars=4),
	subsequence.Section("finale", bars=4),
], loop=True)
composition.harmony(progression=PROG, cycle_beats=4)


@composition.pattern(channel=BROKEN_CHANNEL, beats=4)
def broken_chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate ascending and Alberti broken-chord cells across sections."""

	name = p.section.name if p.section is not None else "ascending"
	order = ORDERS[0] if name in ("ascending", "inverted") else ORDERS[1]
	inversion = 1 if name in ("inverted", "finale") else 0
	spacing = 0.25 if p.cycle % 2 == 0 else 0.5

	p.broken_chord(
		chord,
		root=60,
		order=order,
		spacing=spacing,
		velocity=(68, 86),
		inversion=inversion,
		beat=0.0,
		span=3.5,
	)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Support the accompaniment figure with a steady bass root."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(84, 94), duration=2.6)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Float a gentle chord-aware melody over the second half."""

	if p.cycle >= 4:
		p.melody(LEAD_STATE, spacing=1.0, velocity=(60, 78), duration=0.8, chord_tones=chord.tones(root=72))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
