"""Example 02 - p.thin metric-position note removal.

Showcases ``PatternBuilder.thin()`` removing closed hi-hat notes according to
metric priority while leaving kick anchors untouched. Compares ``"strength"``,
``"offbeat"``, ``"sixteenths"``, ``"e_and_a"``, and a custom priority list
across four sections - framed by voice-led harmony and bass.

Renders 16 bars to ``02_p_thin.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "snare": 38, "closed_hat": 42}
CUSTOM_PRIORITIES = [0.0, 1.0, 0.5, 1.0] * 4
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Bb7", "Abmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("strength", bars=4, energy=0.55),
	subsequence.Section("offbeat", bars=4, energy=0.68),
	subsequence.Section("e_and_a", bars=4, energy=0.80),
	subsequence.Section("custom", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords riding over the thinned hi-hat pulse."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Four-beat bass pulse matching the kick drum."""

	root = chord.bass_note(48)
	p.repeat(root, spacing=1.0, duration=0.45, velocity=(78, 92))


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def thin_drums (p: subsequence.PatternBuilder) -> None:

	"""Thin a 16-step hi-hat layer using named and custom strategies."""

	p.hit_steps("kick", [0, 4, 8, 12], velocity=(96, 108), duration=0.25, grid=16)
	p.hit_steps("closed_hat", list(range(16)), velocity=(64, 80), duration=0.125, grid=16)

	name = p.section.name if p.section else "strength"

	if name == "strength":
		amount = 0.0 if p.cycle % 4 == 0 else 0.6
		p.thin(pitch="closed_hat", strategy="strength", amount=amount, grid=16)

	elif name == "offbeat":
		p.thin(pitch="closed_hat", strategy="offbeat", amount=0.65, grid=16)

	elif name == "e_and_a":
		p.thin(pitch="closed_hat", strategy="e_and_a", amount=0.75, grid=16)

	else:
		p.thin(pitch="closed_hat", strategy=CUSTOM_PRIORITIES, amount=0.7, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
