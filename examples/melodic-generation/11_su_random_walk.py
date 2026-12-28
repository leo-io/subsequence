"""Didactic example 11 - su.random_walk bounded stochastic pitch & velocity movement.

Focuses exclusively on ``subsequence.sequence_utils.random_walk()`` and every
one of its parameters and musical mappings:

- ``n``: Number of generated integers (16 sixteenth notes or 8 eighth notes).
- ``low`` and ``high``: Inclusive clamping bounds ``[low, high]``.
- ``step``: Maximum integer delta ``[-step, +step]`` per transition (``step=1``
  smooth stepwise scale walk vs ``step=3`` wider leaps vs ``step=10`` dynamic
  velocity swell).
- ``rng``: Random stream (both ``p.rng`` and an explicit ``random.Random``).
- ``start``:
  - ``None``: Starts at the range midpoint ``(low + high) // 2``.
  - Explicit ``int``: Continues seamlessly from the previous bar's final index
    stored in ``p.data`` so no discontinuity occurs across bar lines.
- Demonstrates both **mapped pitch space** (walking indices into ``scale_notes``)
  and **direct numerical space** (raw MIDI pitch walk + ``p.snap_to_scale()`` and
  bounded velocity walk).

Renders 16 bars to ``11_su_random_walk.mid``.
"""

import pathlib
import random

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MAPPED_SCALE_CHANNEL = 1
RAW_MIDI_WALK_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="F", scale="lydian", seed=49)

# 15-note F lydian ladder (F3 to F5) for index-mapped pitch walks.
LYDIAN_LADDER = subsequence.scale_notes("F", "lydian", low=53, high=77)
bass_walk_rng = random.Random(512)


@composition.pattern(channel=MAPPED_SCALE_CHANNEL, beats=4)
def mapped_scale_index_walk (p: subsequence.PatternBuilder) -> None:

	"""Walk scale indices and velocities with su.random_walk(), carrying start across bars."""

	# Carry the previous bar's last index via p.data; None on cycle 0 uses midpoint.
	prev_index = p.data.get("lead_last_index", None)

	# Alternate smooth stepwise motion (step=1) and wider skips (step=3) every 4 bars.
	max_index_step = 1 if (p.cycle // 4) % 2 == 0 else 3

	indices = su.random_walk(
		n=16,
		low=0,
		high=len(LYDIAN_LADDER) - 1,
		step=max_index_step,
		rng=p.rng,
		start=prev_index,
	)
	p.data["lead_last_index"] = indices[-1]

	pitches = [LYDIAN_LADDER[i] for i in indices]

	# Second random_walk in direct numerical space (55..108) for organic velocity phrasing,
	# starting at midpoint (start=None on cycle 0) and continuing across bars.
	prev_vel = p.data.get("lead_last_vel", None)
	velocities = su.random_walk(
		n=16,
		low=55,
		high=108,
		step=10,
		rng=p.rng,
		start=prev_vel,
	)
	p.data["lead_last_vel"] = velocities[-1]

	p.sequence(steps=range(16), pitches=pitches, velocities=velocities, durations=0.2)


@composition.pattern(channel=RAW_MIDI_WALK_CHANNEL, beats=4)
def direct_numerical_midi_walk (p: subsequence.PatternBuilder) -> None:

	"""Walk raw chromatic MIDI numbers [41, 57] with explicit rng, then snap to F lydian."""

	# Reset to start=None (midpoint 49) every 4 bars; carry final pitch in between.
	start_pitch = None if p.cycle % 4 == 0 else p.data.get("bass_last_pitch", None)

	raw_pitches = su.random_walk(
		n=8,
		low=41,
		high=57,
		step=2,
		rng=bass_walk_rng,
		start=start_pitch,
	)
	p.data["bass_last_pitch"] = raw_pitches[-1]

	p.sequence(
		steps=[0, 2, 4, 6, 8, 10, 12, 14],
		pitches=raw_pitches,
		velocities=86,
		durations=0.45,
	)
	p.snap_to_scale("F", "lydian")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
