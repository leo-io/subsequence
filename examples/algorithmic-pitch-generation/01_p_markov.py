"""Didactic example 01 - p.markov first-order probabilistic pitch walk.

Demonstrates ``PatternBuilder.markov(transitions, pitch_map, velocity,
duration, spacing, start, seed, rng)`` over four 4-bar sections contrasting
equal vs skewed transition weights, remapped pitch sets, and halved spacing.

Paired with warm C-minor harmony and bass.

Renders 16 bars to ``01_p_markov.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 21

EQUAL_TRANSITIONS = {"A": [("B", 1), ("A", 1)], "B": [("A", 1), ("B", 1)]}
SKEWED_TRANSITIONS = {"A": [("B", 4), ("A", 1)], "B": [("A", 4), ("B", 1)]}
PITCH_MAP = {"A": 60, "B": 67}
REMAPPED_PITCH_MAP = {"A": 63, "B": 70}

composition = subsequence.Composition(bpm=108, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("equal_weights", bars=4),
	subsequence.Section("skewed_weights", bars=4),
	subsequence.Section("remapped_pitches", bars=4),
	subsequence.Section("double_density", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Walk the Markov chain across four evolving sections."""

	sec = p.section.name if p.section is not None else "equal_weights"
	transitions = EQUAL_TRANSITIONS if sec == "equal_weights" else SKEWED_TRANSITIONS
	pitches = REMAPPED_PITCH_MAP if sec in ("remapped_pitches", "double_density") else PITCH_MAP
	fast = sec == "double_density"
	spacing = 0.25 if fast else 0.5
	p.markov(
		transitions, pitches, spacing=spacing, duration=0.8 * spacing,
		velocity=(68, 90) if fast else (74, 92), start=None if fast else "A",
	)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony behind the Markov line."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
