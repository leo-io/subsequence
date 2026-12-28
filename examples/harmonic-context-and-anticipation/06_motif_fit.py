"""Didactic example 06 - p.motif harmonic fitting (fit, fit_weights, root).

Focuses exclusively on the harmonic fitting parameters of
``PatternBuilder.motif()``:

- ``fit`` (``Optional[float] = None``, ``0.0..1.0``): Probability that
  eligible resolved ``Degree``/``int`` melodic pitches landing on positions
  with metric weight ``>= 0.5`` snap to the nearest chord tone. Default
  ``None`` defers to each event's own ``event.fit`` (``0.7`` on
  ``Motif.generate()``, ``None`` on hand-written motifs).
- ``fit_weights`` (``Optional[List[float]] = None``): Custom per-step metric
  weight vector overriding ``su.build_metric_weights(time_signature, grid)``.
- ``root`` (``int = 60``): Register anchor for scale-degree resolution.

Replays one degree-based motif containing non-chord tones on both strong and
weak beats over a fixed progression and seed across four 4-bar phases:

- Bars 1-4: ``fit=0.0`` (exact written degrees, no snapping).
- Bars 5-8: ``fit=0.5`` (probabilistic snapping on strong positions).
- Bars 9-12: ``fit=1.0`` (deterministic snap on default strong weights).
- Bars 13-16: ``fit=1.0`` with shifted ``fit_weights`` boosting beats 2 and 4
  so only those shifted positions have weight ``>= 0.5`` and snap.

Renders 16 bars to ``06_motif_fit.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(
	progression=[1, 6, 4, 5],
	cycle_beats=4,
)

# Degree motif with non-chord tones (degrees 2, 4, 7 over C major) on strong
# and weak quarter-note beats.
test_motif = subsequence.motif(
	[
		subsequence.Degree(2),
		subsequence.Degree(4),
		subsequence.Degree(7),
		subsequence.Degree(2),
	],
	beats=[0.0, 1.0, 2.0, 3.0],
	durations=0.9,
	velocities=[86, 82, 88, 80],
	length=4.0,
)

# Shifted 8-step (eighth-note) metric weights: beats 2 & 4 (indices 2, 6) are
# >= 0.5 while beats 1 & 3 (indices 0, 4) are below 0.5.
SHIFTED_WEIGHTS = [0.2, 0.1, 0.9, 0.1, 0.2, 0.1, 0.8, 0.1]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def fitted_motif (p: subsequence.PatternBuilder) -> None:

	"""Replay the motif across fit=0.0, 0.5, 1.0, and shifted fit_weights."""

	phase = p.cycle // 4

	if phase == 0:
		p.motif(test_motif, beat=0.0, root=60, fit=0.0)
	elif phase == 1:
		p.motif(test_motif, beat=0.0, root=60, fit=0.5)
	elif phase == 2:
		p.motif(test_motif, beat=0.0, root=60, fit=1.0)
	else:
		p.motif(test_motif, beat=0.0, root=60, fit=1.0, fit_weights=SHIFTED_WEIGHTS)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chord_bed (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice the active chord as a sustained pad."""

	p.chord(chord.tones(root=48, count=3), beat=0.0, duration=3.8, velocity=56)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
