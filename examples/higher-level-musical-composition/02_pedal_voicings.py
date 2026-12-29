"""Higher-level musical composition example 02 - pedal voicings and upper structures.

Demonstrates ``Progression.over("tonic")``, ``borrow(3)``, ``extend(7, 9, only=[1, 4])``,
``spread("close" | "open" | "wide")``, and layering an upper-structure
``PitchSet`` above a sustained C2 tonic pedal.

Renders 16 bars to ``02_pedal_voicings.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
PEDAL_CHANNEL = 2
UPPER_CHANNEL = 3

composition = subsequence.Composition(bpm=96, key="C", scale="major", seed=2)

DECORATED = (
	subsequence.progression(["I", "vi", "IV", "V"], beats=4.0)
	.over("tonic")
	.borrow(3)
	.extend(7, 9, only=[1, 4])
)
SPREADS = {
	"close_voicing": DECORATED.spread("close").resolve("C", "major"),
	"open_voicing": DECORATED.spread("open").resolve("C", "major"),
	"wide_voicing": DECORATED.spread("wide").resolve("C", "major"),
	"upper_structure": DECORATED.spread("wide").resolve("C", "major"),
}
UPPER_STRUCTURE = subsequence.PitchSet([62, 66, 71, 76])

composition.form([
	subsequence.Section("close_voicing", bars=4, energy=0.4),
	subsequence.Section("open_voicing", bars=4, energy=0.55),
	subsequence.Section("wide_voicing", bars=4, energy=0.7),
	subsequence.Section("upper_structure", bars=4, energy=0.8),
])
for name, prog in SPREADS.items():
	composition.section_chords(name, prog)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chords_part (p: subsequence.PatternBuilder) -> None:

	"""Strum the active section's spread voicing with energy-scaled warmth."""

	sec = p.section.name if p.section is not None else "close_voicing"
	span, _, _ = SPREADS[sec].span_at((p.bar % 4) * 4.0)
	vel = round(58 + 26 * p.energy)
	p.strum(span.tones(root=60, count=4), velocity=(vel - 6, vel + 6), spacing=0.05, direction="low_to_high", legato=0.9)


@composition.pattern(channel=PEDAL_CHANNEL, beats=4)
def pedal_bass (p: subsequence.PatternBuilder) -> None:

	"""Hold the C2 tonic pedal underneath the evolving upper structures."""

	p.note(36, beat=0.0, velocity=(80, 92), duration=3.7)


@composition.pattern(channel=UPPER_CHANNEL, beats=4)
def upper_layer (p: subsequence.PatternBuilder) -> None:

	"""Bloom the PitchSet upper structure during the final section."""

	if p.section is not None and p.section.name == "upper_structure":
		p.strum(UPPER_STRUCTURE, root=60, spacing=0.05, direction="low_to_high", velocity=(62, 78), legato=0.9)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
