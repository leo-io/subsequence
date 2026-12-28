"""Didactic example 01 - p.ratchet note subdivision and roll dynamics.

Focuses exclusively on ``PatternBuilder.ratchet()`` and its parameters:

- ``subdivisions``: Number of evenly-spaced sub-hits replacing each target
  note within its original duration window (default ``2``; compared with ``4``).
- ``pitch``: Drum name or MIDI note number to target (``"snare"`` here, leaving
  kick and hi-hat untouched); ``None`` ratchets all pitches.
- ``probability``: Chance (``0.0`` to ``1.0``) that each target note is
  ratcheted (``1.0`` always vs ``0.5`` seeded).
- ``velocity_start`` and ``velocity_end``: Velocity **multipliers**
  (``0.0`` to ``2.0``) applied to the original note's velocity across the roll
  (crescendo ``0.4 -> 1.3`` vs decrescendo ``1.3 -> 0.4``).
- ``shape``: Easing curve interpolating velocity multipliers across sub-hits
  (``"linear"`` vs ``"exponential"``).
- ``gate``: Fraction of each sub-hit slot kept as sounding duration
  (``0.25`` crisp buzz vs ``0.9`` legato roll).
- ``steps`` and ``grid``: Restrict ratcheting to specific grid steps
  (``steps=[4, 12], grid=16``).
- ``seed`` and ``rng``: Fixed determinism controls for stochastic rolls.

Note: ``ratchet()`` is a post-placement transform; call it after note
placement (and after ``swing()`` / ``groove()``).

Renders 16 bars to ``01_p_ratchet.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "snare": 38, "closed_hat": 42}

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=42)


def _base_groove (p: subsequence.PatternBuilder) -> None:

	"""Place a mixed drum pattern: kick, snare backbeat, and 8th-note hi-hat."""

	p.hit_steps("kick", [0, 8], velocity=100, duration=0.5, grid=16)
	p.hit_steps("snare", [4, 10, 12, 14], velocity=92, duration=0.5, grid=16)
	p.hit_steps("closed_hat", [0, 2, 4, 6, 8, 10, 12, 14], velocity=70, duration=0.25, grid=16)


def _pitch_notes (p: subsequence.PatternBuilder, midi_pitch: int) -> list:

	"""Return (pulse, velocity, duration) tuples for one pitch, sorted by pulse."""

	rows = []
	for pulse, step in sorted(p._pattern.steps.items()):
		for note in step.notes:
			if note.pitch == midi_pitch:
				rows.append((pulse, note.velocity, note.duration))
	return rows


# Verification against the real PatternBuilder.ratchet API.
def _verify_contracts () -> None:

	"""Assert pitch isolation, subdivisions, steps, probability, velocity, and gate."""

	snare_midi = DRUM_MAP["snare"]
	kick_midi = DRUM_MAP["kick"]

	def make_builder () -> subsequence.PatternBuilder:

		b = subsequence.PatternBuilder(
			subsequence.pattern.Pattern(channel=DRUM_CHANNEL, length=4.0),
			cycle=0,
			drum_note_map=DRUM_MAP,
		)
		_base_groove(b)
		return b

	b_sub2 = make_builder().ratchet(subdivisions=2, pitch="snare", gate=0.5)
	b_sub4 = make_builder().ratchet(subdivisions=4, pitch="snare", gate=0.5)
	assert len(_pitch_notes(b_sub2, snare_midi)) == 4 * 2
	assert len(_pitch_notes(b_sub4, snare_midi)) == 4 * 4
	assert len(_pitch_notes(b_sub2, kick_midi)) == 2
	assert len(_pitch_notes(b_sub4, kick_midi)) == 2

	b_steps = make_builder().ratchet(subdivisions=4, pitch="snare", steps=[4, 12], grid=16)
	# Steps 4 and 12 expand (4 each); steps 10 and 14 stay single (1 each).
	assert len(_pitch_notes(b_steps, snare_midi)) == 4 + 1 + 4 + 1

	b_prob_half = make_builder().ratchet(subdivisions=4, pitch="snare", probability=0.5, seed=7)
	b_prob_half_repeat = make_builder().ratchet(subdivisions=4, pitch="snare", probability=0.5, seed=7)
	assert _pitch_notes(b_prob_half, snare_midi) == _pitch_notes(b_prob_half_repeat, snare_midi)

	b_cresc = make_builder().ratchet(
		subdivisions=4, pitch="snare", steps=[4], grid=16,
		velocity_start=0.4, velocity_end=1.3, shape="linear",
	)
	b_decresc = make_builder().ratchet(
		subdivisions=4, pitch="snare", steps=[4], grid=16,
		velocity_start=1.3, velocity_end=0.4, shape="exponential",
	)
	ppb = b_cresc._pattern.pulses_per_beat
	cresc_vels = [v for pulse, v, _ in _pitch_notes(b_cresc, snare_midi) if ppb <= pulse < 2 * ppb]
	decresc_vels = [v for pulse, v, _ in _pitch_notes(b_decresc, snare_midi) if ppb <= pulse < 2 * ppb]
	assert cresc_vels[0] < cresc_vels[-1]
	assert decresc_vels[0] > decresc_vels[-1]

	b_short = make_builder().ratchet(subdivisions=2, pitch="snare", steps=[4], grid=16, gate=0.25)
	b_long = make_builder().ratchet(subdivisions=2, pitch="snare", steps=[4], grid=16, gate=0.9)
	short_dur = _pitch_notes(b_short, snare_midi)[0][2]
	long_dur = _pitch_notes(b_long, snare_midi)[0][2]
	assert short_dur < long_dur


_verify_contracts()

stream_rng = random.Random(101)


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def ratchet_showcase (p: subsequence.PatternBuilder) -> None:

	"""Step through ratchet subdivisions, step mask, probability, shape, and gate."""

	_base_groove(p)
	phase = p.cycle % 8

	if phase == 0:
		p.ratchet(subdivisions=2, pitch="snare", gate=0.5)
	elif phase == 1:
		p.ratchet(subdivisions=4, pitch="snare", gate=0.5)
	elif phase == 2:
		p.ratchet(subdivisions=4, pitch="snare", steps=[4, 12], grid=16, gate=0.5)
	elif phase == 3:
		p.ratchet(subdivisions=4, pitch="snare", probability=0.5, seed=7)
	elif phase == 4:
		p.ratchet(
			subdivisions=4, pitch="snare", steps=[4, 12], grid=16,
			velocity_start=0.4, velocity_end=1.3, shape="linear",
		)
	elif phase == 5:
		p.ratchet(
			subdivisions=4, pitch="snare", steps=[4, 12], grid=16,
			velocity_start=1.3, velocity_end=0.4, shape="exponential",
		)
	elif phase == 6:
		p.ratchet(subdivisions=4, pitch="snare", steps=[4, 12], grid=16, gate=0.25)
	else:
		p.ratchet(subdivisions=4, pitch="snare", steps=[4, 12], grid=16, gate=0.9, rng=stream_rng)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
