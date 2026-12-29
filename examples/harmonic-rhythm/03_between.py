"""Didactic example 03 - between bounded variable harmonic rhythm.

Demonstrates ``subsequence.between(low, high, step=None)`` generating seeded
variable chord durations inside a ``HarmonicRhythm``:

- ``between(2.0, 8.0)``: continuous float durations in ``[2.0, 8.0]``.
- ``between(2.0, 8.0, step=2.0)``: grid-quantised multiples of ``2.0``.

Uses ``p.progression()`` directly so the variable durations drive both chords
and bass cleanly across the 16-bar piece.

Renders 16 bars to ``03_between.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

CONTINUOUS_HR = subsequence.between(2.0, 8.0)
STEPPED_HR = subsequence.between(2.0, 8.0, step=2.0)
SOURCE = ["Cmaj7", "Am7", "Fmaj7", "G7"]

composition = subsequence.Composition(bpm=104, key="C", scale="ionian", seed=30)
composition.form([
	subsequence.Section("stepped", bars=8),
	subsequence.Section("continuous", bars=8),
], loop=True)


@composition.pattern(channel=CHORD_CHANNEL, beats=16, voice_leading=True)
def variable_chords (p: subsequence.PatternBuilder) -> None:

	"""Compare stepped vs continuous between() durations via p.progression()."""

	hr = STEPPED_HR if (p.section is not None and p.section.name == "stepped") else CONTINUOUS_HR
	prog = p.progression(SOURCE, harmonic_rhythm=hr)
	# Each pattern has its own RNG. Share one realisation across the ensemble.
	p.data["progression"] = prog
	for chord, start, length in prog.events():
		p.strum(chord, root=60, count=4, beat=start, spacing=0.04, direction="low_to_high", duration=max(0.25, length - 0.15), velocity=(66, 84))


@composition.pattern(channel=BASS_CHANNEL, beats=16)
def variable_bass (p: subsequence.PatternBuilder) -> None:

	"""Follow the same between() harmonic rhythm with anchored bass roots."""

	prog = p.data["progression"]
	for chord, start, length in prog.events():
		p.note(chord.bass_note(48, octave_offset=-1), beat=start, duration=max(0.25, length - 0.25), velocity=(84, 96))


@composition.pattern(channel=ARP_CHANNEL, beats=16)
def variable_halo (p: subsequence.PatternBuilder) -> None:

	"""Trace upper arpeggios inside longer harmonic spans."""

	prog = p.data["progression"]
	for chord, start, length in prog.events():
		if length >= 3.0:
			p.arpeggio(chord, root=72, count=3, beat=start + 0.5, span=length - 0.75, spacing=0.5, velocity=(52, 68), direction="forward")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
