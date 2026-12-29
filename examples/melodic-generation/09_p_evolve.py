"""Didactic example 09 - p.evolve gradually mutating melodic loops.

Demonstrates ``PatternBuilder.evolve()`` keeping a persistent ``p.data`` loop
that mutates gradually over cycles:

- Lead: 8-step loop seeded from ``LEAD_POOL[:8]`` gradually discovering upper
  reserve pitches.
- Bass: 3-note cell wrapped across 8 steps with ``drift`` ramping from ``0.0``
  to ``1.0``.
- Arp: a chromatic loop snaps to Dorian. Zero drift in the second half
  holds the evolved figure in place.

Renders 16 bars to ``09_p_evolve.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

composition = subsequence.Composition(bpm=122, key="C", scale="dorian", seed=64)

LEAD_POOL = [60, 62, 63, 67, 65, 63, 62, 60, 70, 72, 74, 75, 77, 79]
BASS_CELL = [36, 43, 48]
CHROMATIC_POOL = list(range(60, 76))


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def gradual_lead (p: subsequence.PatternBuilder) -> None:

	"""Slowly mutate an 8-step hook into upper pool pitches."""

	p.evolve(pitches=LEAD_POOL, length=8, drift=0.18, velocity=(70, 102), duration=0.38, spacing=0.5)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def ramping_drift_bass (p: subsequence.PatternBuilder) -> None:

	"""Lock the bass cell for 4 bars, then gradually ramp drift up to 1.0."""

	drift = 0.0 if p.cycle < 4 else min(1.0, (p.cycle - 3) * 0.09)
	p.evolve(pitches=BASS_CELL, length=8, drift=drift, velocity=(80, 96), duration=0.42, spacing=0.5)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def chromatic_snapped_arp (p: subsequence.PatternBuilder) -> None:

	"""Freeze the current pitch order at bar nine while dynamics keep moving."""

	drift = 0.25 if p.cycle < 8 else 0.0
	p.evolve(pitches=CHROMATIC_POOL, drift=drift, velocity=(58, 84), duration=0.16, spacing=0.25)
	p.snap_to_scale("C", "dorian")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
