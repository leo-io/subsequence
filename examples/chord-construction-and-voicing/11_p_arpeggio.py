"""Didactic example 11 - p.arpeggio: traversal directions and spans.

Demonstrates ``PatternBuilder.arpeggio()`` across its seven traversal
directions (``"forward"``, ``"reverse"``, ``"forward_and_back"``,
``"low_to_high"``, ``"high_to_low"``, ``"low_to_high_and_back"``, and
``"random"``), varying ``spacing``, ``span``, ``inversion`` and ``count``.

Random traversal uses ``p.rng`` so repeated renders remain deterministic
while evolving across cycles. Paired with sustained bass and warm chords.

Renders 16 bars to ``11_p_arpeggio.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ARP_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

DIRECTIONS = [
	"forward",
	"reverse",
	"forward_and_back",
	"low_to_high",
	"high_to_low",
	"low_to_high_and_back",
	"random",
]
PROG = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=11)
composition.harmony(progression=PROG, cycle_beats=4)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def arpeggios (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Cycle through arpeggio directions, spacings, inversions and tone counts."""

	direction = DIRECTIONS[p.cycle % len(DIRECTIONS)]
	inv = p.cycle % 3 if p.cycle >= 8 else 0
	count = 5 if p.cycle >= 12 else 4
	spacing = 0.25 if p.cycle % 2 == 0 else 0.5

	p.arpeggio(
		chord,
		root=60,
		count=count,
		inversion=inv,
		velocity=(70, 92),
		beat=0.0,
		span=3.5,
		spacing=spacing,
		direction=direction,
	)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def soft_pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Whisper quiet sustained chords beneath the moving arpeggio."""

	p.chord(chord, root=48, count=3, velocity=(48, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(84, 94), duration=2.8)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
