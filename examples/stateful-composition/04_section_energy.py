"""Didactic example 04 - p.section and p.energy arrangement adaptation.

Demonstrates ``PatternBuilder.section`` and ``PatternBuilder.energy`` adapting
register, note density, and dynamics between a calm ``"low"`` section
(``energy=0.25``) and a dense ``"high"`` section (``energy=0.95``).

Renders 16 bars to ``04_section_energy.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=42)
composition.form([
	subsequence.Section("low", bars=8, energy=0.25),
	subsequence.Section("high", bars=8, energy=0.95),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def adaptive_lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Switch register by section name and scale density from p.energy."""

	base_root = 57 if (p.section is not None and p.section.name == "low") else 72
	count = max(1, round(p.energy * 8))
	spacing = 4.0 / count
	tones = chord.tones(root=base_root, count=count)
	base_vel = round(58 + p.energy * 38)

	for i, pitch in enumerate(tones):
		p.note(pitch, beat=i * spacing, duration=spacing * 0.8, velocity=(base_vel - 6, base_vel + 6))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Scale chord warmth directly from p.energy."""

	vel = round(46 + 24 * p.energy)
	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
