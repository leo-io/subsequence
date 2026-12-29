"""Example 15 - su.morse_code textual rhythmic durations.

Showcases ``subsequence.sequence_utils.morse_code()`` turning text into
cell-padded rhythmic duration lists, contrasting default, short-dash, and
long-dash timings for ``"ET"`` and a spaced phrase ``"A B"`` - mapped to live
chord tones and paired with voice-led harmony and bass.

Renders 16 bars to ``15_su_morse_code.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DOT = 0.25
SEED = 42

MORSE_PATTERNS = {
	"default": subsequence.sequence_utils.morse_code("ET", dot=DOT, dash=0.75, symbol_gap=0.25, letter_gap=0.75, word_gap=1.75),
	"short_dash": subsequence.sequence_utils.morse_code("ET", dot=DOT, dash=0.5, symbol_gap=0.25, letter_gap=0.75, word_gap=1.75),
	"long_dash": subsequence.sequence_utils.morse_code("ET", dot=DOT, dash=1.0, symbol_gap=0.25, letter_gap=0.75, word_gap=1.75),
	"words": subsequence.sequence_utils.morse_code("A B", dot=DOT, dash=0.75, symbol_gap=0.25, letter_gap=0.75, word_gap=1.75),
}

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Ebmaj7", "G7"], cycle_beats=4)
composition.form([
	subsequence.Section("default", bars=4, energy=0.50),
	subsequence.Section("short_dash", bars=4, energy=0.65),
	subsequence.Section("long_dash", bars=4, energy=0.78),
	subsequence.Section("words", bars=4, energy=0.88),
], loop=True)


@composition.pattern(channel=2, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained voice-led chords under the Morse melodic signal."""

	energy = p.section.energy if p.section else 0.6
	low = int(48 + energy * 12)
	p.chord(chord, root=48, beat=0.0, duration=3.8, velocity=(low, low + 12), inversion=p.cycle % 2)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Low harmonic pedal grounding each bar."""

	p.note(chord.bass_note(48), beat=0.0, duration=3.5, velocity=(74, 88))


@composition.pattern(channel=1, beats=4)
def morse_melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Map cell-padded Morse durations onto cycling chord tones."""

	name = p.section.name if p.section else "default"
	cells = MORSE_PATTERNS[name]
	tones = chord.tones(root=60)
	note_index = 0

	for i, dur in enumerate(cells):
		beat = i * DOT
		if beat >= 4.0:
			break
		if dur > 0.0:
			pitch = tones[note_index % len(tones)]
			p.note(pitch, beat=beat, velocity=(82, 100), duration=dur)
			note_index += 1


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
