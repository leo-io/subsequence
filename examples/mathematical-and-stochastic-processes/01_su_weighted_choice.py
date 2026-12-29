"""Didactic example 01 - su.weighted_choice probability-weighted selection.

Demonstrates ``subsequence.sequence_utils.weighted_choice(options, rng)``
comparing equal, skewed, and degenerate weight tables mapped onto rhythmic
durations over warm C-minor harmony and bass.

Renders 16 bars to ``01_su_weighted_choice.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 42

SKEWED = [(1.0, 5), (0.5, 3), (0.25, 1)]
OPTIONS = {
	"equal": [(1.0, 1), (0.5, 1), (0.25, 1)],
	"skewed": SKEWED,
	"degenerate": [(1.0, 0), (0.5, 1), (0.25, 0)],
	"recap": SKEWED,
}
VELOCITIES = {1.0: (82, 96), 0.5: (70, 84), 0.25: (58, 72)}

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("equal", bars=4),
	subsequence.Section("skewed", bars=4),
	subsequence.Section("degenerate", bars=4),
	subsequence.Section("recap", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def weighted_rhythm (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Draw note durations via su.weighted_choice() against active chord tones."""

	sec = p.section.name if p.section is not None else "equal"
	options = OPTIONS[sec]
	tones = chord.tones(root=60, count=5)
	beat = 0.0
	idx = 0

	while beat < 4.0:
		value = su.weighted_choice(options, p.rng)
		dur = min(value, 4.0 - beat)
		vel = VELOCITIES[value]
		p.note(pitch=tones[idx % len(tones)], beat=beat, velocity=vel, duration=dur * 0.88)
		beat += dur
		idx += 1


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony behind the weighted rhythms."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
