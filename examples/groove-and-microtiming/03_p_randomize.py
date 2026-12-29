"""Didactic example 03 - p.randomize timing and velocity humanisation.

Demonstrates ``PatternBuilder.randomize(timing, velocity, seed, rng)`` across
four 4-bar sections comparing unhumanised baseline, timing-only,
velocity-only, and combined humanisation paired with C-major harmony.

Renders 16 bars to ``03_p_randomize.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
CHORD_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("baseline", bars=4),
	subsequence.Section("timing_only", bars=4),
	subsequence.Section("velocity_only", bars=4),
	subsequence.Section("combined", bars=4),
], loop=True)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def humanized_hats (p: subsequence.PatternBuilder) -> None:

	"""Compare baseline, timing-only, velocity-only, and combined humanisation."""

	p.hit_steps(42, range(16), velocity=80)
	sec = p.section.name if p.section is not None else "baseline"
	if sec == "timing_only":
		p.randomize(timing=0.04, velocity=0.0)
	elif sec == "velocity_only":
		p.randomize(timing=0.0, velocity=0.35)
	elif sec == "combined":
		p.randomize(timing=0.04, velocity=0.35)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-major harmony with subtle humanisation."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(54, 68), legato=0.9)
	p.randomize(timing=0.02, velocity=0.15)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=2.9, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
