"""Didactic example 11 - su.random_walk bounded stochastic pitch & velocity.

Demonstrates ``subsequence.sequence_utils.random_walk()`` in both mapped
scale-index space and direct numerical MIDI/velocity space, carrying ``start``
across bar boundaries via ``p.memory``.

Paired with soft F-lydian harmony.

Renders 16 bars to ``11_su_random_walk.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2
PAD_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="F", scale="lydian", seed=49)
composition.harmony(style="lydian_major", cycle_beats=4, key_pull=0.25)

LYDIAN_LADDER = subsequence.scale_notes("F", "lydian", low=53, high=77)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def mapped_scale_index_walk (p: subsequence.PatternBuilder) -> None:

	"""Walk scale indices and velocities seamlessly across bar lines."""

	max_step = 1 if (p.cycle // 4) % 2 == 0 else 3
	indices = su.random_walk(
		n=16,
		low=0,
		high=len(LYDIAN_LADDER) - 1,
		step=max_step,
		rng=p.rng,
		start=p.memory.get("last_index"),
	)
	p.memory["last_index"] = indices[-1]

	velocities = su.random_walk(
		n=16,
		low=55,
		high=106,
		step=10,
		rng=p.rng,
		start=p.memory.get("last_vel"),
	)
	p.memory["last_vel"] = velocities[-1]

	p.sequence(steps=range(16), pitches=[LYDIAN_LADDER[i] for i in indices], velocities=velocities, durations=0.2)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def direct_numerical_midi_walk (p: subsequence.PatternBuilder) -> None:

	"""Walk raw MIDI numbers [41, 57] and snap into F lydian."""

	start_pitch = None if p.cycle % 4 == 0 else p.memory.get("last_pitch")
	raw = su.random_walk(n=8, low=41, high=57, step=2, rng=p.rng, start=start_pitch)
	p.memory["last_pitch"] = raw[-1]

	p.sequence(steps=[0, 2, 4, 6, 8, 10, 12, 14], pitches=raw, velocities=(76, 90), durations=0.45)
	p.snap_to_scale("F", "lydian")


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Whisper quiet F-lydian harmony behind the twin random walks."""

	p.chord(chord, root=48, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
