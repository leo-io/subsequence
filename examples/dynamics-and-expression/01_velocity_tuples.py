"""Didactic example 01 - Velocity tuples and uniform per-event ranges.

Compares constant integer velocity against inclusive uniform ``(low, high)``
velocity tuples on identical pitches and onsets under fixed seeds:

- ``velocity=84``: Constant MIDI velocity on every onset.
- ``velocity=(78, 90)``: Narrow uniform integer range drawn independently per
  onset for subtle dynamic breathing.
- ``velocity=(36, 122)``: Broad uniform integer range producing wide dynamic
  contrast across identical rhythmic attacks.
- ``seed`` vs advancing ``p.rng``: Re-running two cycles with the same local
  ``seed`` produces verbatim identical velocity sequences, whereas letting
  ``p.rng`` advance draws a fresh sequence on each cycle.

Renders 16 bars to ``01_velocity_tuples.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_CONSTANT = 1
CH_NARROW = 2
CH_BROAD = 3

PITCHES = [60, 64, 67, 72] * 2
STEPS = [0, 2, 4, 6, 8, 10, 12, 14]
REPLAY_SEED = 101

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)

captured_constant: list[int] = []
captured_narrow: list[int] = []
captured_broad: list[int] = []
replay_runs: list[list[int]] = []
advancing_runs: list[list[int]] = []


def _extract_velocities (p: subsequence.PatternBuilder) -> list[int]:

	"""Return velocities from ``p`` ordered by step pulse."""

	velocities: list[int] = []

	for pulse in sorted(p._pattern.steps.keys()):
		for note in p._pattern.steps[pulse].notes:
			velocities.append(note.velocity)

	return velocities


@composition.pattern(channel=CH_CONSTANT, beats=4)
def constant_velocity (p: subsequence.PatternBuilder) -> None:

	"""Place identical hits at a fixed integer velocity of 84."""

	p.sequence(steps=STEPS, pitches=PITCHES, durations=0.35, velocities=84)
	velocities = _extract_velocities(p)
	assert all(v == 84 for v in velocities), f"Expected all 84, got {velocities}"
	captured_constant.extend(velocities)


@composition.pattern(channel=CH_NARROW, beats=4)
def narrow_tuple_velocity (p: subsequence.PatternBuilder) -> None:

	"""Compare a fixed local seed replay against advancing ``p.rng`` on (78, 90)."""

	if p.cycle < 2:
		p.rng.seed(REPLAY_SEED)

	p.sequence(steps=STEPS, pitches=PITCHES, durations=0.35, velocities=(78, 90))
	velocities = _extract_velocities(p)
	assert all(78 <= v <= 90 for v in velocities), f"Out of narrow bounds: {velocities}"
	captured_narrow.extend(velocities)

	if p.cycle < 2:
		replay_runs.append(velocities)
	elif p.cycle < 4:
		advancing_runs.append(velocities)


@composition.pattern(channel=CH_BROAD, beats=4)
def broad_tuple_velocity (p: subsequence.PatternBuilder) -> None:

	"""Place identical hits drawing from the wide inclusive range (36, 122)."""

	p.sequence(steps=STEPS, pitches=PITCHES, durations=0.35, velocities=(36, 122))
	velocities = _extract_velocities(p)
	assert all(36 <= v <= 122 for v in velocities), f"Out of broad bounds: {velocities}"
	captured_broad.extend(velocities)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert len(replay_runs) == 2
	assert replay_runs[0] == replay_runs[1], (
		f"Fixed-seed replay mismatch: {replay_runs[0]} != {replay_runs[1]}"
	)
	assert len(advancing_runs) == 2
	assert advancing_runs[0] != advancing_runs[1], (
		"Expected advancing p.rng to produce distinct velocity sequences"
	)
	assert len(set(captured_broad)) > 1, "Broad tuple should vary across onsets"
