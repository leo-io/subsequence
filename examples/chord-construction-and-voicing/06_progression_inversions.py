"""Didactic example 06 - Progression.inversions: fixed and cycling inversions.

Demonstrates ``Progression.inversions(spec)`` with fixed integers and cycling
lists (lists shorter than the progression wrap around):

- ``inversions(0)``: Root position.
- ``inversions(1)``: First inversion (third in the bass).
- ``inversions([0, 1, 2])``: Cycling list wrapping slot 4 back to root position.
- ``inversions(2)``: Second inversion (fifth in the bass).

Each section plays its inversion variant over a low bass line so the shifting
bass tones are immediately audible.

Renders 16 bars to ``06_progression_inversions.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

BASE = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)

composition = subsequence.Composition(bpm=88, key="C", scale="ionian", seed=6)
composition.form([
	subsequence.Section("root_pos", bars=4),
	subsequence.Section("first_inv", bars=4),
	subsequence.Section("cycling_inv", bars=4),
	subsequence.Section("second_inv", bars=4),
], loop=True)
composition.harmony(cycle_beats=4)
composition.section_chords("root_pos", BASE.inversions(0))
composition.section_chords("first_inv", BASE.inversions(1))
composition.section_chords("cycling_inv", BASE.inversions([0, 1, 2]))
composition.section_chords("second_inv", BASE.inversions(2))


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def inverted_chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the bound progression chord with dynamic velocity and release."""

	section_name = p.section.name if p.section is not None else "root_pos"
	inv_map = {"root_pos": 0, "first_inv": 1, "cycling_inv": p.cycle % 3, "second_inv": 2}
	inv = inv_map[section_name]
	p.chord(chord, root=60, inversion=inv, velocity=(68, 86), legato=0.86)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def inverted_bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sound the lowest tone of the chosen inversion an octave below."""

	section_name = p.section.name if p.section is not None else "root_pos"
	inv_map = {"root_pos": 0, "first_inv": 1, "cycling_inv": p.cycle % 3, "second_inv": 2}
	lowest = min(chord.tones(root=48, inversion=inv_map[section_name]))
	p.note(lowest, beat=0.0, velocity=(86, 98), duration=3.1)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def counter_arp (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Weave a light broken figure above the inverted voicing."""

	if p.rng.random() < 0.8:
		p.arpeggio(chord, root=72, count=4, beat=1.0, span=2.5, spacing=0.5, velocity=(54, 70), direction="forward")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
