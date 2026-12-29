"""Didactic example 03 - p.drone and p.drone_off sustained pedal tones.

Demonstrates ``PatternBuilder.drone(pitch, beat, velocity)`` and
``PatternBuilder.drone_off(pitch)`` anchoring an A-minor composition with
long A2 and E3 pedal tones beneath a gentle upper arpeggio.

Renders 8 bars to ``03_p_drone.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PEDAL_CHANNEL = 1
ARP_CHANNEL = 2

composition = subsequence.Composition(bpm=96, key="A", scale="aeolian", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=PEDAL_CHANNEL, beats=4)
def pedal (p: subsequence.PatternBuilder) -> None:

	"""Hold A2 for four bars, then an E3 fifth drone entering off the beat."""

	if p.cycle == 0:
		p.drone(45, beat=0.0, velocity=82)
	elif p.cycle == 4:
		p.drone_off(45)
		p.drone(52, beat=1.5, velocity=68)
	elif p.cycle == 7:
		p.drone_off(52)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def halo (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Weave soft chord tones above the sustained pedal drone."""

	p.arpeggio(chord, root=69, count=3, beat=0.5, span=3.0, spacing=0.5, velocity=(52, 68), direction="low_to_high_and_back")


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
