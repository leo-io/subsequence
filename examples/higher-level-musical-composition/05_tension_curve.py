"""Higher-level musical composition example 05 - tension curve governance.

Support: **Custom**. Subsequence supplies conductor signals
(``composition.conductor``), ``Progression.generate``, ``composition.energy``,
and ``MelodicState`` scoring dials; the tension-to-parameter mapping policy
below is explicitly user-authored.

Mapping formulas (tension ``t`` in ``[0.0, 1.0]``):

- ``chord_weight(t) = 0.90 - 0.65 * t`` (consonant pull at low ``t``, freer at peak)
- ``register_high(t) = int(round(69 + 15 * t))`` (expands ceiling from A4 to C6)
- ``rest_probability(t) = max(0.0, 0.35 * (1.0 - t))`` (sparser at low ``t``)
- ``density(t) = 1.0 if t < 0.35 else (0.5 if t < 0.7 else 0.25)`` (beat spacing)

Renders 16 bars to ``05_tension_curve.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
LEAD_CHANNEL = 2

SEED = 5
composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=SEED)

# Define macro tension trajectory (0.1 -> 1.0 -> 0.2) over 16 bars (64 beats).
composition.conductor.line("tension_rise", start_val=0.1, end_val=1.0, duration_beats=32.0, start_beat=0.0)
composition.conductor.line("tension_fall", start_val=1.0, end_val=0.2, duration_beats=32.0, start_beat=32.0)

composition.form([
	subsequence.Section("opening", bars=4, energy=0.2),
	subsequence.Section("build", bars=4, energy=0.6),
	subsequence.Section("peak", bars=4, energy=1.0),
	subsequence.Section("release", bars=4, energy=0.25),
])
composition.energy({"opening": 0.2, "build": 0.6, "peak": 1.0, "release": 0.25})

# Harmonic constraints keyed to tension phase: open/dominant-heavy at peak,
# authentic closure at release.
opening_prog = subsequence.Progression.generate(
	style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED, end="I",
)
build_prog = subsequence.Progression.generate(
	style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 1, end="V",
)
peak_prog = subsequence.Progression.generate(
	style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 2, end="V",
	dominant_7th=0.85,
)
release_prog = subsequence.Progression.generate(
	style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 3, cadence="strong",
)

SECTION_PROGS = {
	"opening": opening_prog,
	"build": build_prog,
	"peak": peak_prog,
	"release": release_prog,
}
for name, prog in SECTION_PROGS.items():
	composition.section_chords(name, prog)

lead_state = subsequence.MelodicState(key="C", mode="major", low=60, high=72, nir_strength=0.7)


def _chord_weight (tension: float) -> float:

	"""Linear mapping: high consonant pull at low tension, lower at peak."""

	return 0.90 - 0.65 * tension


def _register_high (tension: float) -> int:

	"""Expand melodic ceiling from A4 (69) to C6 (84) as tension rises."""

	return int(round(69 + 15 * tension))


def _rest_prob (tension: float) -> float:

	"""Fewer rests at peak tension, more breathing room when calm."""

	return max(0.0, 0.35 * (1.0 - tension))


def _spacing (tension: float) -> float:

	"""Threshold mapping from tension to rhythmic spacing in beats."""

	if tension < 0.35:
		return 1.0
	if tension < 0.7:
		return 0.5
	return 0.25


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def harmony_bed (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the active section's generated progression."""

	sec = p.section.name if p.section is not None else "opening"
	prog = SECTION_PROGS[sec]
	span, _, _ = prog.span_at((p.bar % 4) * 4.0)
	t = p.signal("tension_rise") if p.bar < 8 else p.signal("tension_fall")
	vel = int(round(60 + 28 * t))
	for tone in span.tones(root=48, count=4):
		p.note(tone, beat=0.0, velocity=vel, duration=3.6)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def tension_melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Map conductor tension signal onto MelodicState dials and density."""

	t = p.signal("tension_rise") if p.bar < 8 else p.signal("tension_fall")
	sec = p.section.name if p.section is not None else "opening"
	prog = SECTION_PROGS[sec]
	span, _, _ = prog.span_at((p.bar % 4) * 4.0)

	lead_state.chord_weight = _chord_weight(t)
	lead_state.high = _register_high(t)
	lead_state.rest_probability = _rest_prob(t)
	lead_state.set_pool(subsequence.scale_notes("C", "major", low=60, high=lead_state.high))

	p.melody(
		state=lead_state,
		spacing=_spacing(t),
		velocity=(int(64 + 24 * t), int(78 + 32 * t)),
		duration=_spacing(t) * 0.85,
		chord_tones=span.tones(root=60, count=4),
		seed=100 + p.bar,
	)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
