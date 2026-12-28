"""Didactic example 06 - Progression.replace localised substitution.

Demonstrates ``Progression.replace(slot, chord)`` on a mixed-duration
progression built with ``with_rhythm([4, 2, 2, 4])``:

- ``slot``: 1-based span index to replace.
- ``chord``: Replacement chord symbol (e.g. ``"Eb"``) or relative
  degree/Roman numeral (e.g. ``"V7"`` or ``5``).

Each replacement preserves the original span's ``beats`` duration and returns a
new immutable ``Progression`` without mutating the source progression.

Renders 16 bars to ``06_progression_replace.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

original = subsequence.progression(["I", "vi", "IV", "V"], beats=4.0).with_rhythm([4, 2, 2, 4])
assert [span.beats for span in original.spans] == [4, 2, 2, 4]

# Replace slot 2 (1-based) with concrete "Eb", and slot 4 with relative "V7".
replaced_once = original.replace(2, "Eb")
replaced_twice = replaced_once.replace(4, "V7")

# Duration is preserved on every span.
assert [span.beats for span in replaced_twice.spans] == [4, 2, 2, 4]
assert replaced_twice.length == original.length

# Original progression remains unchanged (immutable).
assert original.spans[1].chord != replaced_twice.spans[1].chord
assert original.spans[3].chord != replaced_twice.spans[3].chord

resolved_orig = original.resolve("C", "ionian")
resolved_sub = replaced_twice.resolve("C", "ionian")
assert resolved_sub.spans[1].chord.root_pc == 3 and resolved_sub.spans[1].chord.quality == "major"
assert resolved_sub.spans[3].chord.name() == "G7"

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.harmony(progression=resolved_sub, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play voiced chords following the substituted progression."""

	p.chord(chord.tones(root=60, count=4), velocity=80, duration=3.5)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play root bass notes highlighting the Eb and G7 substitutions."""

	p.note(chord.tones(root=36, count=1)[0], beat=0.0, velocity=92, duration=3.2)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
