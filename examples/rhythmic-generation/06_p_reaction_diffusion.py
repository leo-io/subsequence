"""Didactic example 06 - p.reaction_diffusion 1D Gray-Scott rhythm simulation.

Focuses on ``PatternBuilder.reaction_diffusion()`` on a ring of ``p.grid``
cells:

- ``pitch``: Drum MIDI note (kick ``36``, snare ``38``, hi-hat ``42``).
- ``threshold``: Strict threshold on final V-concentration (comparing
  ``0.25`` vs ``0.55``).
- ``velocity``: Fixed ``int`` velocity (default ``80``).
- ``duration``: Gate length in beats (default ``0.1``).
- ``feed_rate``: Gray-Scott feed rate (``0.04`` vs ``0.08``).
- ``kill_rate``: Gray-Scott kill rate (``0.055`` vs ``0.061``).
- ``steps``: Number of simulation steps (``200`` vs ``1000`` vs ``1500``).
- ``no_overlap``: Default ``False``.
- ``probability``: Default ``1.0``.
- ``seed`` and ``rng``: Fixed seed for deterministic initial conditions.

Renders 16 bars to ``06_p_reaction_diffusion.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
GRID = 16
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)


def _rd_steps (threshold: float = 0.5, feed_rate: float = 0.08, kill_rate: float = 0.061, steps: int = 1000) -> list[int]:

	"""Return step indices emitted by reaction_diffusion for verification."""

	pat = subsequence.pattern.Pattern(channel=9, length=4)
	probe = subsequence.PatternBuilder(pat, cycle=0, default_grid=GRID, rng=random.Random(SEED))
	probe.reaction_diffusion(KICK, threshold=threshold, velocity=80, duration=0.1, feed_rate=feed_rate, kill_rate=kill_rate, steps=steps, seed=SEED)
	return [int(round((pulse / pat.pulses_per_beat) * GRID / 4.0)) for pulse in sorted(pat.steps)]


_low_t = _rd_steps(threshold=0.25)
_high_t = _rd_steps(threshold=0.55)
assert len(_low_t) >= len(_high_t)


@composition.pattern(channel=10, beats=4)
def reaction_diffusion_study (p: subsequence.PatternBuilder) -> None:

	"""Isolate feed_rate, kill_rate, threshold, and steps across 4-bar phases."""

	phase = p.cycle % 4

	if phase == 0:
		# Lower feed_rate=0.04 vs default 0.08 at fixed steps=1000.
		p.reaction_diffusion(KICK, threshold=0.35, velocity=98, duration=0.1, feed_rate=0.04, kill_rate=0.061, steps=1000, seed=SEED)
		p.reaction_diffusion(HAT, threshold=0.25, velocity=70, duration=0.08, feed_rate=0.08, kill_rate=0.061, steps=1000, seed=SEED)

	elif phase == 1:
		# Lower kill_rate=0.055 vs default 0.061 at fixed feed_rate=0.08, steps=1000.
		p.reaction_diffusion(KICK, threshold=0.35, velocity=98, duration=0.1, feed_rate=0.08, kill_rate=0.055, steps=1000, seed=SEED)
		p.reaction_diffusion(SNARE, threshold=0.45, velocity=86, duration=0.1, feed_rate=0.08, kill_rate=0.061, steps=1000, seed=SEED)

	elif phase == 2:
		# Threshold comparison: 0.25 (denser) vs 0.55 (sparser) on identical parameters.
		p.reaction_diffusion(KICK, threshold=0.25, velocity=96, duration=0.1, feed_rate=0.08, kill_rate=0.061, steps=1000, seed=SEED)
		p.reaction_diffusion(SNARE, threshold=0.55, velocity=88, duration=0.1, feed_rate=0.08, kill_rate=0.061, steps=1000, seed=SEED)

	else:
		# Steps comparison: early transient (200) vs settled pattern (1500).
		p.reaction_diffusion(KICK, threshold=0.35, velocity=98, duration=0.1, feed_rate=0.08, kill_rate=0.061, steps=200, seed=SEED)
		p.reaction_diffusion(HAT, threshold=0.35, velocity=72, duration=0.08, feed_rate=0.08, kill_rate=0.061, steps=1500, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
