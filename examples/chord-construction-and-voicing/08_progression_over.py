"""Didactic example 08 - Progression.over: slash chords and pedal bass.

Focuses exclusively on ``Progression.over(bass, only=None)``:

- ``bass``: A pitch class ``int`` (``0..11``), a note name (``"C"``, ``"E"``),
  the key-relative string ``"tonic"``, or ``None`` to remove an existing bass.
  Note names resolve immediately to a pitch class (key-independent), whereas
  ``"tonic"`` stays relative until the progression is resolved in a key.
- ``only``: Optional list of 1-based slot numbers limiting the slash bass to
  specific chords (slash chords rather than a full pedal).
- Passing a list of basses (or a bool) raises ``TypeError`` - chain separate
  ``.over(..., only=[slot])`` calls instead.

Assertions verify:

- Note-name pedal resolves immediately to its pitch class regardless of key.
- ``"tonic"`` resolves to C (0) in C major and F (5) in F major.
- Selective ``.over("E", only=[1, 3])`` assigns bass only to slots 1 and 3.
- ``.over(None)`` clears the bass cleanly.
- Passing a list of basses raises ``TypeError``.
- The source progression remains immutable.

Renders 16 bars to ``08_progression_over.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
ROOT = 60

BASE = subsequence.progression([1, 6, 4, 5], beats=4)

# 1. Fixed note-name pedal (resolves immediately to pc 0 = C).
PEDAL_C = BASE.over("C")

# 2. Key-relative tonic pedal (remains relative until resolution).
PEDAL_TONIC = BASE.over("tonic")

# 3. Selective slash chords on 1-based slots 1 and 3.
SLASH_E = BASE.over("E", only=[1, 3])

# 4. Removing the bass with None.
CLEARED = PEDAL_C.over(None)

# Note-name pedal is key-independent.
assert all(span.bass == 0 for span in PEDAL_C.spans)
assert PEDAL_C.resolve(key="C").spans[0].bass == 0
assert PEDAL_C.resolve(key="F").spans[0].bass == 0

# "tonic" stays relative until resolution.
assert all(span.bass == "tonic" for span in PEDAL_TONIC.spans)
assert PEDAL_TONIC.resolve(key="C").spans[0].bass == 0
assert PEDAL_TONIC.resolve(key="F").spans[0].bass == 5

# Selective slash chords assign bass only to 1-based slots 1 and 3.
assert [span.bass for span in SLASH_E.spans] == [4, None, 4, None]

# Clearing the bass restores None on every span.
assert all(span.bass is None for span in CLEARED.spans)

# Passing a list of basses raises TypeError.
try:
	BASE.over(["C", "A", "F", "G"])
except TypeError:
	pass
else:
	raise AssertionError("Expected TypeError for list bass")

# Source progression remains immutable.
assert all(span.bass is None for span in BASE.spans)

# Realised bass note vs chord root in C major for selective slash chords.
slash_chords = SLASH_E.resolve(key="C").spans
assert slash_chords[0].bass == 4 and slash_chords[0].chord.root_pc == 0
assert slash_chords[1].bass is None

PLAN = [PEDAL_C, PEDAL_TONIC, SLASH_E, CLEARED]

composition = subsequence.Composition(bpm=96, key="C", scale="ionian", seed=8)
composition.form([
	subsequence.Section("pedal_c", bars=4, key="C"),
	subsequence.Section("pedal_tonic_f", bars=4, key="F"),
	subsequence.Section("slash_e", bars=4, key="C"),
	subsequence.Section("cleared", bars=4, key="C"),
])


@composition.pattern(channel=CHORD_CHANNEL, bars=4)
def over_demo (p: subsequence.PatternBuilder) -> None:

	"""Play one over() variation per 4-bar section."""

	variant = PLAN[p.cycle % len(PLAN)]

	for chord, start, length in p.progression(variant, harmonic_rhythm=4):
		p.chord(chord, root=ROOT, velocity=82, duration=length - 0.25, beat=start)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
