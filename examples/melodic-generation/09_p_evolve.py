"""Didactic example 09 - p.evolve gradually mutating melodic loops.

Focuses exclusively on ``PatternBuilder.evolve()`` parameters, persistent
buffer semantics, and scale snapping:

- ``pitches``: Initial seed and replacement pool. On ``p.cycle == 0`` the
  internal ``p.data`` buffer is initialised from the first ``length`` values
  (wrapping if ``len(pitches) < length``); subsequent mutations draw
  replacements from the entire ``pitches`` sequence.
- ``length``:
  - ``None``: Buffer length defaults to ``len(pitches)`` (16 sixteenth notes).
  - Shorter than ``len(pitches)``: Seeds cycle 0 from ``pitches[:length]``
    while keeping upper pool notes in reserve for gradual mutation discovery.
  - Longer than ``len(pitches)``: Wraps a 3-note bass cell across ``length=8``.
- ``drift`` (0.0 to 1.0): Per-step mutation probability on ``p.cycle > 0``
  (``0.0`` locked loop, ``0.18`` gradual mutation, ramped drift up to ``1.0``).
- ``seed`` and ``rng`` vs buffer persistence:
  - ``seed=`` or ``rng=`` only controls that cycle's mutation rolls and
    velocity draws on top of the **existing** ``p.data`` buffer; it does NOT
    reset the evolved buffer back to ``pitches``.
  - The buffer re-seeds automatically only when ``p.cycle == 0`` (or if its
    ``_evolve_<pattern>_*`` entry is removed from ``p.data``, paired with
    ``drift=0.0`` on that cycle to replay the unmutated initial seed).
- ``spacing``, ``velocity`` (int and tuple), ``duration``, and
  ``p.snap_to_scale()`` to quantise chromatic mutations into key.

Renders 16 bars to ``09_p_evolve.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

EVOLVING_LEAD_CHANNEL = 1
WRAPPED_BASS_CHANNEL = 2
CHROMATIC_SNAP_CHANNEL = 3

composition = subsequence.Composition(bpm=122, key="C", scale="dorian", seed=64)

# First 8 notes form cycle 0's hook; upper notes (70..79) only enter via drift.
LEAD_POOL = [60, 62, 63, 67, 65, 63, 62, 60, 70, 72, 74, 75, 77, 79]

# 3-note bass cell wrapped across length=8 steps ([36, 43, 48, 36, 43, 48, 36, 43]).
BASS_CELL = [36, 43, 48]

# 16 chromatic pitches so length=None fills all 16 sixteenth-note slots of a 4-beat bar.
CHROMATIC_POOL = list(range(60, 76))
snap_rng = random.Random(205)


@composition.pattern(channel=EVOLVING_LEAD_CHANNEL, beats=4)
def gradual_lead (p: subsequence.PatternBuilder) -> None:

	"""8-step eighth-note loop seeded from LEAD_POOL[:8], slowly discovering high notes."""

	p.evolve(
		pitches=LEAD_POOL,
		length=8,
		drift=0.18,
		velocity=(72, 104),
		duration=0.38,
		spacing=0.5,
	)


@composition.pattern(channel=WRAPPED_BASS_CHANNEL, beats=4)
def ramping_drift_bass (p: subsequence.PatternBuilder) -> None:

	"""Wrap the 3-note BASS_CELL across 8 steps; lock for 4 bars, then ramp drift to 1.0."""

	# Bars 1-4 stay locked to the wrapped 3-note cell (drift=0.0); bars 5-16 ramp to 1.0.
	active_drift = 0.0 if p.cycle < 4 else min(1.0, (p.cycle - 3) * 0.09)

	p.evolve(
		pitches=BASS_CELL,
		length=8,
		drift=active_drift,
		velocity=90,
		duration=0.42,
		spacing=0.5,
	)


@composition.pattern(channel=CHROMATIC_SNAP_CHANNEL, beats=4)
def chromatic_snapped_arp (p: subsequence.PatternBuilder) -> None:

	"""Contrast per-call seed= (continues buffer) with explicit p.data buffer re-seeding."""

	if p.cycle == 4:
		# Bar 5 (p.cycle == 4): seed=99 fixes this bar's mutation and velocity rolls,
		# but mutates the EXISTING evolved buffer rather than resetting it.
		p.evolve(
			pitches=CHROMATIC_POOL,
			length=None,
			drift=0.25,
			velocity=(60, 86),
			duration=0.16,
			spacing=0.25,
			seed=99,
		)

	elif p.cycle == 8:
		# Bar 9 (p.cycle == 8): true mid-piece reset requires clearing this pattern's
		# _evolve_* buffer from p.data and setting drift=0.0 for the reset bar so the
		# initial seed plays unmutated (as on p.cycle == 0).
		for key in [k for k in p.data if k.startswith("_evolve_chromatic_snapped_arp_")]:
			del p.data[key]

		p.evolve(
			pitches=CHROMATIC_POOL,
			length=None,
			drift=0.0,
			velocity=(60, 86),
			duration=0.16,
			spacing=0.25,
			rng=snap_rng,
		)

	else:
		p.evolve(
			pitches=CHROMATIC_POOL,
			length=None,
			drift=0.25,
			velocity=(60, 86),
			duration=0.16,
			spacing=0.25,
			rng=snap_rng,
		)

	p.snap_to_scale("C", "dorian")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
