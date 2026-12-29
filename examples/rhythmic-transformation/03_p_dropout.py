"""Example 03 - p.dropout uniform probabilistic removal.

Showcases ``PatternBuilder.dropout()`` uniformly removing occupied pulse
positions regardless of metric strength across four sections - progressing
from dense 16th-note hats through light, moderate, and heavy dropout, framed
by voice-led harmony and bass.

Renders 16 bars to ``03_p_dropout.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"closed_hat": 42}
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Ebmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("full", bars=4, energy=0.50),
	subsequence.Section("light", bars=4, energy=0.68),
	subsequence.Section("half", bars=4, energy=0.80),
	subsequence.Section("sparse", bars=4, energy=0.40),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained voice-led chords providing continuity across dropouts."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.7, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Warm bass root anchoring each bar."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.8, velocity=(82, 96))
	p.note(root, beat=2.0, duration=1.4, velocity=(74, 88))


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def dropout_hats (p: subsequence.PatternBuilder) -> None:

	"""Uniformly thin 16th-note closed hats with p.dropout."""

	p.hit_steps("closed_hat", list(range(16)), velocity=(72, 90), duration=0.125, grid=16)

	name = p.section.name if p.section else "full"
	probs = {"full": 0.0, "light": 0.25, "half": 0.50, "sparse": 0.80}
	p.dropout(probability=probs[name])


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
