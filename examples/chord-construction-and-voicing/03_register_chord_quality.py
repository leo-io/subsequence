"""Didactic example 03 - register_chord_quality: custom interval collections.

Focuses exclusively on ``subsequence.register_chord_quality(name, intervals, suffix)``:

- ``name``: Unique quality name used as ``Chord(root_pc, quality=name)``. Reusing
  a built-in name raises ``ValueError``, so the names here (``lydian_triad`` and
  ``quartal``) do not shadow anything.
- ``intervals``: Semitone offsets from the root. They must start with ``0``,
  ascend strictly and stay within ``0..24``.
- ``suffix``: Optional chord-name suffix. Once registered, ``parse_chord("D" + suffix)``
  resolves to the custom quality and ``Chord.name()`` prints it. A suffix must not
  start with a note letter, accidental or digit, and must not reuse a built-in suffix.

Registration is global, so both qualities are registered once at module level
before any parsing or construction. The assertions verify that:

- ``parse_chord("Dlyd")`` equals ``Chord(2, "lydian_triad")`` with intervals ``[0, 6, 7]``.
- ``parse_chord("Gq4")`` equals ``Chord(7, "quartal")`` with intervals ``[0, 5, 10]``.
- ``.tones()`` emits exactly the declared offsets above the realised root.
- Invalid registrations (built-in name, built-in suffix, non-ascending intervals)
  raise ``ValueError``.

The four 4-bar passes of the render are D lydian triad, G quartal stack, both
chords alternating bar by bar, and both again as a three-note ``count`` cycle.

Renders 16 bars to ``03_register_chord_quality.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
ROOT = 60

subsequence.register_chord_quality("lydian_triad", [0, 6, 7], suffix="lyd")
subsequence.register_chord_quality("quartal", [0, 5, 10], suffix="q4")

LYDIAN = subsequence.Chord(2, "lydian_triad")
QUARTAL = subsequence.Chord(7, "quartal")

# parse_chord resolves the registered suffixes to the same Chord values.
assert subsequence.parse_chord("Dlyd") == LYDIAN
assert subsequence.parse_chord("Gq4") == QUARTAL
assert LYDIAN.intervals() == [0, 6, 7]
assert QUARTAL.intervals() == [0, 5, 10]
assert LYDIAN.name() == "Dlyd"
assert QUARTAL.name() == "Gq4"

# tones() emits exactly the declared offsets from the realised root.
lydian_root = LYDIAN.root_note(ROOT)
assert lydian_root == 62
assert LYDIAN.tones(root=ROOT) == [lydian_root + offset for offset in (0, 6, 7)]
quartal_root = QUARTAL.root_note(ROOT)
assert QUARTAL.tones(root=ROOT) == [quartal_root + offset for offset in (0, 5, 10)]

# Built-in qualities and suffixes are protected; malformed intervals are refused.
for bad_args in (
	("major", [0, 4, 7], None),
	("my_triad", [0, 4, 7], "m"),
	("my_triad", [0, 7, 4], None),
	("my_triad", [3, 7], None),
):
	try:
		subsequence.register_chord_quality(bad_args[0], bad_args[1], suffix=bad_args[2])
	except ValueError:
		pass
	else:
		raise AssertionError(bad_args)

composition = subsequence.Composition(bpm=88, key="D", scale="lydian", seed=3)


@composition.pattern(channel=CHORD_CHANNEL, bars=4)
def custom (p: subsequence.PatternBuilder) -> None:

	"""Place the registered chords bar by bar, one comparison per 4-bar pass."""

	phase = p.cycle % 4

	for bar in range(4):

		if phase == 0:
			chord, count = LYDIAN, None
		elif phase == 1:
			chord, count = QUARTAL, None
		elif phase == 2:
			chord, count = (LYDIAN if bar % 2 == 0 else QUARTAL), None
		else:
			chord, count = (LYDIAN if bar % 2 == 0 else QUARTAL), 3

		p.chord(chord, root=ROOT, velocity=82, duration=3.5, count=count, beat=bar * 4.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
