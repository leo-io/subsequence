"""Example 06 - p.stretch augmentation and diminution.

Showcases ``PatternBuilder.stretch(factor)`` scaling onset times and note
durations relative to the bar window, contrasting normal time (``1.0``),
diminution (``0.5``), and augmentation (``2.0``) across four sections -
framed by voice-led major harmony and bass.

Renders 16 bars to ``06_p_stretch.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ONSETS = [0.0, 1.0, 2.0, 3.0, 3.5]
SEED = 42

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=SEED)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)
composition.form([
	subsequence.Section("prime", bars=4, energy=0.55),
	subsequence.Section("diminution", bars=4, energy=0.80),
	subsequence.Section("unity", bars=4, energy=0.65),
	subsequence.Section("augmentation", bars=4, energy=0.45),
], loop=True)


@composition.pattern(channel=2, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords providing steady harmonic time beneath the stretch."""

	energy = p.section.energy if p.section else 0.6
	low = int(48 + energy * 12)
	p.chord(chord, root=48, beat=0.0, duration=3.8, velocity=(low, low + 12), inversion=p.cycle % 2)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Steady pedal bass rooting each chord."""

	p.note(chord.bass_note(48), beat=0.0, duration=3.4, velocity=(74, 88))


@composition.pattern(channel=1, beats=4)
def stretched_lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Apply diminution (0.5), unity (1.0), and augmentation (2.0)."""

	tones = chord.tones(root=60)
	for i, onset in enumerate(ONSETS):
		pitch = tones[i % len(tones)] + (12 if i == len(ONSETS) - 1 else 0)
		p.note(pitch, beat=onset, velocity=(78, 96), duration=0.45)

	name = p.section.name if p.section else "prime"
	if name == "diminution":
		p.stretch(0.5)
	elif name == "unity":
		p.stretch(1.0)
	elif name == "augmentation":
		p.stretch(2.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
