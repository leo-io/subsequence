"""Didactic example 03 - p.harmony.next_chord lookahead anticipation.

Demonstrates ``p.harmony.next_chord`` paired with ``p.harmony.until_change``
to anticipate the upcoming chord ``0.5`` beats before the boundary, then land
cleanly as the harmony changes.

Renders 16 bars to ``03_next_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(progression=subsequence.progression([1, 6, 4, 5], beats=2))


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def anticipate_next (p: subsequence.PatternBuilder) -> None:

	"""Anticipate the upcoming chord root/third 0.5 beats before the change."""

	current = p.harmony.chord
	upcoming = p.harmony.next_chord
	remaining = p.harmony.until_change

	if current is not None:
		p.note(current.tones(root=64, count=3)[0], beat=0.0, duration=1.35, velocity=(74, 88))

	if upcoming is not None and remaining is not None and remaining <= 4.0:
		target = upcoming.tones(root=67, count=3)[p.cycle % 2]
		p.note(target, beat=max(0.0, remaining - 0.5), duration=0.45, velocity=(68, 82))
		p.note(target, beat=remaining, duration=1.65, velocity=(82, 96))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def chord_bed (p: subsequence.PatternBuilder) -> None:

	"""Voice both current and upcoming chords across the bar."""

	current = p.harmony.chord
	upcoming = p.harmony.next_chord
	if current is not None:
		p.strum(current, root=55, count=4, beat=0.0, spacing=0.03, direction="low_to_high", duration=1.85, velocity=(54, 68))
	if upcoming is not None:
		p.strum(upcoming, root=55, count=4, beat=2.0, spacing=0.03, direction="low_to_high", duration=1.85, velocity=(56, 70))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Outline both chord roots in the bass register."""

	current = p.harmony.chord
	upcoming = p.harmony.next_chord
	if current is not None:
		p.note(current.bass_note(48, octave_offset=-1), beat=0.0, duration=1.75, velocity=(82, 92))
	if upcoming is not None:
		p.note(upcoming.bass_note(48, octave_offset=-1), beat=2.0, duration=1.75, velocity=(78, 88))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
