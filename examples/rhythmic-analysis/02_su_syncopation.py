"""Didactic example 02 - su.syncopation metric-weight displacement scoring.

Focuses on ``subsequence.sequence_utils.syncopation()`` and its parameters:

- ``onsets``: 0-based onset indices (reduced modulo ``grid`` and de-duplicated).
- ``grid``: Pulses in the cycle (here ``16`` sixteenth-note steps per bar).
- ``time_signature``: Default ``(4, 4)`` used to build metric weights when
  ``weights`` is ``None``.
- ``weights``: Optional explicit per-pulse weight list of length ``grid``.

Formula: mean of ``(max_weight - weight_at_onset)`` across deduplicated onsets
modulo ``grid``. Because beat 1 carries ``1.0``, beat 3 carries ``0.75``, and
beats 2 and 4 carry ``0.5``, even the on-beat four-on-the-floor pattern
``[0, 4, 8, 12]`` scores ``(0 + 0.5 + 0.25 + 0.5) / 4 == 0.3125`` - not ``0.0``.
Shifting those four hits one sixteenth later to ``[1, 5, 9, 13]`` raises the
score to ``0.875``.

Also compares inferred ``(4, 4)`` weights against explicit
``weights=su.build_metric_weights((4, 4), 16)`` and a custom reggae backbeat
weight vector accenting beats 2 and 4 (steps ``4`` and ``12``).

Renders 8 bars to ``02_su_syncopation.mid`` (``split_channels=False``).
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ON_BEAT_CHANNEL = 1
DISPLACED_CHANNEL = 2
BACKBEAT_CHANNEL = 3

GRID = 16
on_beat = [0, 4, 8, 12]
displaced = [1, 5, 9, 13]

default_weights = su.build_metric_weights((4, 4), GRID)
reggae_weights = [
	0.5 if i in (0, 8) else 1.0 if i in (4, 12) else 0.125
	for i in range(GRID)
]

score_on_beat = su.syncopation(on_beat, GRID)
score_displaced = su.syncopation(displaced, GRID)
score_on_beat_explicit = su.syncopation(on_beat, GRID, weights=default_weights)
score_on_beat_reggae = su.syncopation(on_beat, GRID, weights=reggae_weights)
score_displaced_reggae = su.syncopation(displaced, GRID, weights=reggae_weights)

assert score_on_beat == 0.3125
assert score_displaced == 0.875
assert score_on_beat_explicit == score_on_beat
assert score_on_beat_reggae == 0.25  # (0.5 + 0.0 + 0.5 + 0.0) / 4
assert score_displaced_reggae == 0.875

print(f"on_beat   {on_beat}   (4/4 inferred): {score_on_beat}")
print(f"on_beat   {on_beat}   (4/4 explicit): {score_on_beat_explicit}")
print(f"displaced {displaced} (4/4 inferred): {score_displaced}")
print(f"on_beat   {on_beat}   (reggae)      : {score_on_beat_reggae}")
print(f"displaced {displaced} (reggae)      : {score_displaced_reggae}")

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=42)


@composition.pattern(channel=ON_BEAT_CHANNEL, beats=4)
def on_beat_part (p: subsequence.PatternBuilder) -> None:

	"""Play on-beat [0, 4, 8, 12] in bars 1-4."""

	if p.cycle < 4:
		for step in on_beat:
			p.note(pitch=36, beat=step * 0.25, velocity=100, duration=0.2)


@composition.pattern(channel=DISPLACED_CHANNEL, beats=4)
def displaced_part (p: subsequence.PatternBuilder) -> None:

	"""Play displaced [1, 5, 9, 13] in bars 5-8."""

	if p.cycle >= 4:
		for step in displaced:
			p.note(pitch=38, beat=step * 0.25, velocity=96, duration=0.2)


@composition.pattern(channel=BACKBEAT_CHANNEL, beats=4)
def pulse_reference (p: subsequence.PatternBuilder) -> None:

	"""Provide a quiet quarter-note click so displacement is clearly heard."""

	for step in on_beat:
		p.note(pitch=42, beat=step * 0.25, velocity=56, duration=0.1)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
