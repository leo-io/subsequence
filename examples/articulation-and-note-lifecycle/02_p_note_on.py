"""Didactic example 02 - p.note_on and p.note_off raw note lifecycle.

Demonstrates ``PatternBuilder.note_on(pitch, beat, velocity)`` and
``PatternBuilder.note_off(pitch, beat)`` across both intra-cycle gates (bars
1-8) and cross-cycle 10-beat sustains (bars 9-16) over C-major harmony.

Renders 16 bars to ``02_p_note_on.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
PAD_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="C", scale="ionian", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=CHANNEL, beats=4)
def lifecycle (p: subsequence.PatternBuilder) -> None:

	"""Switch from intra-cycle eighth-note gate to cross-cycle sustain."""

	if p.cycle < 8:
		p.note_on(60, beat=0.0, velocity=(84, 96))
		p.note_off(60, beat=0.5)
	else:
		step = (p.cycle - 8) % 4
		if step == 0:
			p.note_on(60, beat=0.0, velocity=(84, 96))
		elif step == 2:
			p.note_off(60, beat=2.0)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-major harmony beneath the raw note lifecycle."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
