"""Didactic example 05 - p.harmony.until_change duration capping.

Demonstrates ``p.harmony.until_change`` returning the beats remaining until the
next harmonic boundary (or ``None`` when unknown). Sustained bass and chord
gates cap themselves to ``until_change`` so notes never bleed across a chord
change.

Renders 16 bars to ``05_until_change.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BASS_CHANNEL = 1
CHORD_CHANNEL = 2
ARP_CHANNEL = 3

composition = subsequence.Composition(bpm=104, key="C", scale="major", seed=42)
composition.harmony(progression=subsequence.progression([1, 4, 6, 5], beats=2))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def capped_bass (p: subsequence.PatternBuilder) -> None:

	"""Cap sustained bass notes with p.harmony.until_change."""

	remaining = p.harmony.until_change
	gate = min(4.0, remaining) if remaining is not None else 2.0

	first = p.harmony.chord
	second = p.harmony.chord_at(2.0)
	if first is not None:
		p.note(first.bass_note(48, octave_offset=-1), beat=0.0, duration=gate - 0.1, velocity=(84, 96))
	if second is not None:
		p.note(second.bass_note(48, octave_offset=-1), beat=2.0, duration=gate - 0.1, velocity=(78, 90))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def capped_pad (p: subsequence.PatternBuilder) -> None:

	"""Cap sustained voicings cleanly at the next harmonic boundary."""

	remaining = p.harmony.until_change
	gate = min(4.0, remaining) if remaining is not None else 2.0

	for beat in (0.0, 2.0):
		active = p.harmony.chord_at(beat)
		if active is not None:
			p.strum(active, root=60, count=4, beat=beat, spacing=0.03, direction="low_to_high", duration=gate - 0.1, velocity=(58, 72))


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def boundary_arp (p: subsequence.PatternBuilder) -> None:

	"""Fill the second half of the bar with a short chord-tone arpeggio."""

	second = p.harmony.chord_at(2.0)
	if second is not None and p.cycle % 2 == 1:
		p.arpeggio(second, root=72, count=3, beat=2.0, span=1.5, spacing=0.5, velocity=(52, 68), direction="low_to_high")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
