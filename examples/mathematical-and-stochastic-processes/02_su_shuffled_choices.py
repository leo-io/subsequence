"""Didactic example 02 - su.shuffled_choices urn-style selection.

Demonstrates ``subsequence.sequence_utils.shuffled_choices(pool, n, rng)``
drawing subset, exact-permutation, and multi-pass sequences without immediate
repeats across reshuffle boundaries.

Renders 16 bars to ``02_su_shuffled_choices.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 17
PITCH_POOL = [60, 63, 65, 67, 70]

composition = subsequence.Composition(bpm=112, key="C", scale="minor_pentatonic", seed=SEED)
composition.form([
	subsequence.Section("subset", bars=4),
	subsequence.Section("permutation", bars=4),
	subsequence.Section("multi_pass", bars=8),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def urn_melody (p: subsequence.PatternBuilder) -> None:

	"""Draw subset (n=3), permutation (n=5), and multi-pass (n=16) urn lines."""

	sec = p.section.name if p.section is not None else "subset"
	if sec == "subset":
		for i, pitch in enumerate(su.shuffled_choices(PITCH_POOL, 3, p.rng)):
			p.note(pitch=pitch, beat=i * 1.0, velocity=(74, 90), duration=0.8)
	elif sec == "permutation":
		for i, pitch in enumerate(su.shuffled_choices(PITCH_POOL, 5, p.rng)):
			p.note(pitch=pitch, beat=i * 0.75, velocity=(74, 92), duration=0.6)
	else:
		seq = su.shuffled_choices(PITCH_POOL, 16, p.rng)
		for i, pitch in enumerate(seq):
			vel = (86, 100) if i in (0, 5, 10, 15) else (64, 78)
			p.note(pitch=pitch, beat=i * 0.25, velocity=vel, duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony beneath the urn-selected melody."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
