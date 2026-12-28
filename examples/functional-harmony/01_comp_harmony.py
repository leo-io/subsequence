"""Didactic example 01 - comp.harmony live graph traversal and binding.

Demonstrates ``Composition.harmony()`` by isolating each parameter against a
fixed baseline (``style="functional_major"``, ``cycle_beats=4``, ``seed=42``)
and contrasting live weighted graph traversal with a bound ``progression=``:

- ``style``: Named built-in chord graph. Verified built-in styles in
  ``subsequence.chord_graphs``: ``aeolian_minor``, ``chromatic_mediant``,
  ``diminished``, ``dorian_minor``, ``functional_major``, ``hooktheory_major``,
  ``lydian_major``, ``mixolydian``, ``phrygian_minor``, ``suspended``,
  ``turnaround_global``, ``whole_tone``.
- ``cycle_beats``: Duration in beats that each chord occupies (``4`` here).
- ``dominant_7th``: Toggles triad vs dominant seventh on V (``False`` vs
  ``True``).
- ``key_pull``: Biases transitions back toward tonic (``0.0`` vs ``0.8``).
- ``nir_strength``: Scales melodic/harmonic expectation continuation weighting
  (``0.0`` vs ``1.0``).
- ``minor_turnaround_weight``: Weights minor-mode turnaround transitions
  (``0.0`` vs ``1.0``).
- ``root_diversity``: Penalises repeated roots (``0.0`` vs ``0.9``).
- ``reschedule_lookahead``: Lookahead window in beats for rescheduling pending
  chord transitions (default ``0.0``).
- ``progression``: Binds predefined ``Progression`` material instead of
  walking a live graph.

Renders 16 bars to ``01_comp_harmony.mid``.
"""

import pathlib

import subsequence
from subsequence import chord_graphs

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

EXPECTED_STYLES = (
	"aeolian_minor",
	"chromatic_mediant",
	"diminished",
	"dorian_minor",
	"functional_major",
	"hooktheory_major",
	"lydian_major",
	"mixolydian",
	"phrygian_minor",
	"suspended",
	"turnaround_global",
	"whole_tone",
)

for _style in EXPECTED_STYLES:
	assert hasattr(chord_graphs, _style), f"Missing built-in style: {_style}"


def _sample_walk (
	*,
	style: str = "functional_major",
	key: str = "C",
	scale: str = "ionian",
	dominant_7th: bool = False,
	key_pull: float = 0.0,
	nir_strength: float = 0.5,
	minor_turnaround_weight: float = 0.0,
	root_diversity: float = 0.4,
	bars: int = 16,
	seed: int = 42,
) -> subsequence.Progression:

	"""Capture a seeded live-harmony walk with one isolated parameter."""

	comp = subsequence.Composition(bpm=112, key=key, scale=scale, seed=seed)
	comp.harmony(
		style=style,
		cycle_beats=4,
		dominant_7th=dominant_7th,
		key_pull=key_pull,
		nir_strength=nir_strength,
		minor_turnaround_weight=minor_turnaround_weight,
		root_diversity=root_diversity,
		reschedule_lookahead=0.0,
	)
	return comp.freeze(bars=bars)


baseline = _sample_walk()
dom7_on = _sample_walk(dominant_7th=True)
high_key_pull = _sample_walk(key_pull=0.8)
low_nir = _sample_walk(nir_strength=0.0)
high_nir = _sample_walk(nir_strength=1.0)
minor_base = _sample_walk(
	style="aeolian_minor",
	key="A",
	scale="aeolian",
	minor_turnaround_weight=0.0,
)
minor_turnaround = _sample_walk(
	style="aeolian_minor",
	key="A",
	scale="aeolian",
	minor_turnaround_weight=1.0,
)
low_diversity = _sample_walk(root_diversity=0.0)
high_diversity = _sample_walk(root_diversity=0.9)

# Verify each isolated knob produces a valid 16-bar progression.
assert len(baseline.spans) == 16
assert len(dom7_on.spans) == 16
assert len(high_key_pull.spans) == 16
assert len(low_nir.spans) == 16
assert len(high_nir.spans) == 16
assert len(minor_base.spans) == 16
assert len(minor_turnaround.spans) == 16
assert len(low_diversity.spans) == 16
assert len(high_diversity.spans) == 16

# Verify bound progression= plays exact material instead of graph traversal.
bound_prog = subsequence.progression(["C", "Am", "F", "G"], beats=4.0)
bound_comp = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
bound_comp.harmony(progression=bound_prog, cycle_beats=4)
assert bound_prog.is_concrete is True
assert len(bound_prog.events()) == 4

# Main rendered composition: live functional_major walk with dominant_7th and moderate key pull.
composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(
	style="functional_major",
	cycle_beats=4,
	dominant_7th=True,
	key_pull=0.8,
	nir_strength=0.5,
	minor_turnaround_weight=0.0,
	root_diversity=0.4,
	reschedule_lookahead=0.0,
)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained voiced triad or dominant seventh following the live walk."""

	p.chord(chord.tones(root=60, count=4), velocity=78, duration=3.6)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Simple root-fifth bass line outlining each harmonic change."""

	root = chord.tones(root=36, count=1)[0]
	p.note(root, beat=0.0, velocity=92, duration=1.8)
	p.note(root + 7, beat=2.0, velocity=80, duration=1.6)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
