"""Didactic example 03 - register_chord_quality: custom interval collections.

Demonstrates ``subsequence.register_chord_quality(name, intervals, suffix)``
by registering two non-built-in qualities at module level:

- ``lydian_triad`` (``[0, 6, 7]``, suffix ``"lyd"``)
- ``quartal`` (``[0, 5, 10]``, suffix ``"q4"``)

Once registered, ``parse_chord("Dlyd")`` and ``parse_chord("Gq4")`` resolve
directly to those qualities. Reusing built-in names/suffixes or passing
non-ascending intervals raises ``ValueError``.

Renders 16 bars to ``03_register_chord_quality.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

subsequence.register_chord_quality("lydian_triad", [0, 6, 7], suffix="lyd")
subsequence.register_chord_quality("quartal", [0, 5, 10], suffix="q4")

D_LYD = subsequence.parse_chord("Dlyd")
G_Q4 = subsequence.parse_chord("Gq4")

PROGRESSION = subsequence.Progression((
	subsequence.ChordSpan(D_LYD, 8.0),
	subsequence.ChordSpan(G_Q4, 8.0),
	subsequence.ChordSpan(D_LYD, 4.0),
	subsequence.ChordSpan(G_Q4, 4.0),
	subsequence.ChordSpan(D_LYD, 4.0),
	subsequence.ChordSpan(G_Q4, 4.0),
))

composition = subsequence.Composition(bpm=88, key="D", scale="lydian", seed=3)
composition.harmony(progression=PROGRESSION, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def custom_chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Contrast the lydian triad and quartal stack with open strummed voicings."""

	inversion = p.cycle % 2 if p.cycle >= 8 else 0
	p.strum(chord, root=60, inversion=inversion, velocity=(66, 84), spacing=0.05, direction="low_to_high", legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold a low pedal root below each custom chord."""

	p.note(chord.bass_note(50, octave_offset=-1), beat=0.0, velocity=(84, 94), duration=3.4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def overtones (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Arpeggiate the custom intervals in a bright upper register."""

	direction = "forward_and_back" if p.cycle % 2 == 0 else "reverse"
	p.arpeggio(chord, root=74, count=3, beat=1.5, span=2.0, spacing=0.5, velocity=(56, 74), direction=direction)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
