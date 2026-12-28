"""Didactic example 10 - p.motif placement options and control ramps.

Focuses exclusively on ``PatternBuilder.motif()`` parameters:

- ``m``: Immutable ``Motif`` carrying both note events and a CC74 ramp.
- ``beat`` and ``span``: Starting offset and onset truncation window (drops
  events with ``event.beat >= span`` relative to motif start).
- ``root``: Register anchor for scale-degree resolution (``48`` vs ``72``).
- ``velocity``: Optional override applied to every event when not ``None``.
- ``fit`` and ``fit_weights``: Chord-tone snapping probability (``0.0`` vs
  ``1.0``) with custom per-step metric weights.
- ``resolution``: Control-ramp message density (``1`` vs ``8``).

Renders 16 bars to ``10_p_motif.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

# Build one motif carrying both degrees and an embedded CC74 ramp.
base_motif = subsequence.Motif.from_events(
	events=[
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.Degree(1), velocity=100, duration=0.5),
		subsequence.MotifEvent(beat=1.0, pitch=subsequence.Degree(2), velocity=82, duration=0.5),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.Degree(4), velocity=94, duration=0.5),
		subsequence.MotifEvent(beat=3.0, pitch=subsequence.Degree(6), velocity=88, duration=0.5),
	],
	length=4.0,
	controls=(
		subsequence.ControlEvent(
			beat=0.0,
			signal=subsequence.motifs.CC(74),
			start=20,
			end=116,
			span=4.0,
			shape="linear",
		),
	),
)

CUSTOM_WEIGHTS = [1.0, 0.25, 0.85, 0.25, 0.9, 0.25, 0.75, 0.25]


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def motif_placement (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Cycle through beat/span, root, velocity, fit/fit_weights, and resolution."""

	_ = chord
	phase = p.cycle % 8

	if phase == 0:
		# beat=0.0, span=2.0 drops events at beat >= 2.0.
		p.motif(base_motif, beat=0.0, span=2.0, root=60)
	elif phase == 1:
		# beat=1.0, span=2.0 shifts start and truncates at motif-local beat 2.0.
		p.motif(base_motif, beat=1.0, span=2.0, root=60)
	elif phase == 2:
		p.motif(base_motif, root=48)
	elif phase == 3:
		p.motif(base_motif, root=72)
	elif phase == 4:
		p.motif(base_motif, root=60, velocity=None)
	elif phase == 5:
		p.motif(base_motif, root=60, velocity=84)
	elif phase == 6:
		p.motif(base_motif, root=60, fit=0.0, fit_weights=CUSTOM_WEIGHTS, resolution=1)
	else:
		p.motif(base_motif, root=60, fit=1.0, fit_weights=CUSTOM_WEIGHTS, resolution=8)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
