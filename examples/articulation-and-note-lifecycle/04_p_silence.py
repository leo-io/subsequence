"""Didactic example 04 - p.silence channel-wide note cut-off.

Demonstrates ``PatternBuilder.silence(beat)`` emitting CC 123 (All Notes Off)
and CC 120 (All Sound Off) to cut overlapping notes mid-piece while leaving
the channel immediately playable for fresh attacks.

Renders 16 bars to ``04_p_silence.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
PAD_CHANNEL = 2

composition = subsequence.Composition(bpm=108, key="A", scale="aeolian", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=CHANNEL, beats=4)
def cutoff (p: subsequence.PatternBuilder) -> None:

	"""Start overlapping A2/E3 tones, cut with p.silence(), then re-attack."""

	phase_b = (p.cycle // 4) % 2 == 1
	step = p.cycle % 4

	if step == 0:
		if phase_b:
			p.note(45, beat=0.0, velocity=80, duration=8.0)
			p.note(52, beat=0.5, velocity=72, duration=8.0)
		else:
			p.note_on(45, beat=0.0, velocity=80)
			p.note_on(52, beat=0.5, velocity=72)
	elif step == 1:
		p.silence(beat=2.0 if phase_b else 0.0)
		p.note(60, beat=2.5, velocity=(84, 96), duration=1.0)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def background_pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Continue softly on a separate channel unaffected by channel 1 silence."""

	p.chord(chord, root=60, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
