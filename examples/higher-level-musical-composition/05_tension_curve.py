"""Higher-level musical composition example 05 - tension curve governance.

Demonstrates conductor tension lines (``tension_rise``, ``tension_fall``)
mapping smoothly onto ``MelodicState`` dials, upper register ceiling, rest
probability, rhythmic spacing, and dynamics across four generated sections.

Renders 16 bars to ``05_tension_curve.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
LEAD_CHANNEL = 2
BASS_CHANNEL = 3

SEED = 5
composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=SEED)
composition.conductor.line("tension_rise", start_val=0.1, end_val=1.0, duration_beats=32.0, start_beat=0.0)
composition.conductor.line("tension_fall", start_val=1.0, end_val=0.2, duration_beats=32.0, start_beat=32.0)

composition.form([
	subsequence.Section("opening", bars=4, energy=0.2),
	subsequence.Section("build", bars=4, energy=0.6),
	subsequence.Section("peak", bars=4, energy=1.0),
	subsequence.Section("release", bars=4, energy=0.25),
])
composition.energy({"opening": 0.2, "build": 0.6, "peak": 1.0, "release": 0.25})

SECTION_PROGS = {
	"opening": subsequence.Progression.generate(style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED, end="I"),
	"build": subsequence.Progression.generate(style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 1, end="V"),
	"peak": subsequence.Progression.generate(style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 2, end="V", dominant_7th=0.85),
	"release": subsequence.Progression.generate(style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 3, cadence="strong"),
}
for name, prog in SECTION_PROGS.items():
	composition.section_chords(name, prog)

LEAD_STATE = subsequence.MelodicState(key="C", mode="major", low=60, high=72, nir_strength=0.7)


def _tension (p: subsequence.PatternBuilder) -> float:

	"""Read the active tension line for the current bar."""

	return p.signal("tension_rise") if p.bar < 8 else p.signal("tension_fall")


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def harmony_bed (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Swell voice-led chords with the active tension curve."""

	t = _tension(p)
	vel = round(54 + 28 * t)
	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=0.9)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def tension_melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Map conductor tension onto MelodicState dials, ceiling, rests and density."""

	t = _tension(p)
	spacing = 1.0 if t < 0.35 else (0.5 if t < 0.7 else 0.25)
	LEAD_STATE.chord_weight = 0.90 - 0.65 * t
	LEAD_STATE.high = round(69 + 15 * t)
	LEAD_STATE.rest_probability = max(0.0, 0.35 * (1.0 - t))
	LEAD_STATE.set_pool(subsequence.scale_notes("C", "major", low=60, high=LEAD_STATE.high))

	p.melody(
		state=LEAD_STATE,
		spacing=spacing,
		velocity=(round(62 + 24 * t), round(76 + 32 * t)),
		duration=spacing * 0.85,
		chord_tones=chord.tones(root=60, count=4),
	)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each tension phase with chord.bass_note()."""

	t = _tension(p)
	vel = round(74 + 22 * t)
	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.1, velocity=(vel - 5, vel + 5))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
