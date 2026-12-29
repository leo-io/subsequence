"""Didactic example 04 - p.harmony.next_chord_at shifted lookahead.

Demonstrates ``p.harmony.next_chord_at(beat)`` querying the chord that follows
the one sounding at *beat*. With changes every 2 beats, querying ``0.5`` and
``2.5`` previews both upcoming harmonies inside a single 4-beat bar.

Renders 16 bars to ``04_next_chord_at.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LOOKAHEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(progression=subsequence.progression([1, 6, 4, 5], beats=2))


@composition.pattern(channel=LOOKAHEAD_CHANNEL, beats=4)
def shifted_lookahead (p: subsequence.PatternBuilder) -> None:

	"""Preview upcoming chord tones 0.5 beats before beats 2.0 and 4.0."""

	next_from_first = p.harmony.next_chord_at(0.5)
	next_from_second = p.harmony.next_chord_at(2.5)

	if next_from_first is not None:
		p.note(next_from_first.tones(root=69, count=3)[p.cycle % 3], beat=1.5, duration=0.42, velocity=(70, 86))
	if next_from_second is not None:
		p.note(next_from_second.tones(root=72, count=3)[(p.cycle + 1) % 3], beat=3.5, duration=0.42, velocity=(76, 92))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def chord_bed (p: subsequence.PatternBuilder) -> None:

	"""Voice both sounding chords inside the bar as warm context."""

	for beat in (0.0, 2.0):
		active = p.harmony.chord_at(beat)
		if active is not None:
			p.strum(active, root=55, count=4, beat=beat, spacing=0.03, direction="low_to_high", duration=1.85, velocity=(54, 68))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Anchor beats 0.0 and 2.0 with chord.bass_note()."""

	for beat in (0.0, 2.0):
		active = p.harmony.chord_at(beat)
		if active is not None:
			p.note(active.bass_note(48, octave_offset=-1), beat=beat, duration=1.75, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
