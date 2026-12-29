"""Didactic example 08 - p.self_avoiding_walk step-wise non-repeating lines.

Demonstrates ``PatternBuilder.self_avoiding_walk()`` continuing seamlessly
across bar boundaries on both a fixed E-aeolian ladder and a dynamic
chord-derived pitch pool.

Paired with subtle voice-led harmony and bass.

Renders 16 bars to ``08_p_self_avoiding_walk.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SCALE_WALK_CHANNEL = 1
CHORD_WALK_CHANNEL = 2
PAD_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="E", scale="aeolian", seed=77)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.35)

LEAD_LADDER = subsequence.scale_notes("E", "aeolian", low=64, high=79)


@composition.pattern(channel=SCALE_WALK_CHANNEL, beats=4)
def continuous_scale_walk (p: subsequence.PatternBuilder) -> None:

	"""Walk a fixed scale ladder while shifting spacing, velocity and gate."""

	phase = p.cycle % 4
	if phase < 2:
		p.self_avoiding_walk(pitches=LEAD_LADDER, spacing=0.25, velocity=(62, 98), duration=0.16)
	elif phase == 2:
		p.self_avoiding_walk(pitches=LEAD_LADDER, spacing=0.5, velocity=(74, 90), duration=0.42)
	else:
		p.self_avoiding_walk(pitches=LEAD_LADDER, spacing=1.0, velocity=(78, 94), duration=0.82)


@composition.pattern(channel=CHORD_WALK_CHANNEL, beats=4)
def dynamic_chord_walk (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Walk a chord-derived pool that adapts on every bar boundary."""

	pool = sorted(set(chord.tones(root=48, count=6)))
	p.self_avoiding_walk(pitches=pool, spacing=0.5, velocity=(68, 90), duration=0.4)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Whisper quiet E-aeolian chords beneath both walks."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
