"""Didactic example 01 - Progression.borrow modal interchange from the parallel mode.

Focuses on ``Progression.borrow(slot)`` (Partial support) and its explicit
edge-case behaviour:

- ``slot``: A 1-based ``int`` or ``List[int]`` selecting which key-relative
  chord spans toggle their borrowed flag.
- Parallel borrowing rules:
  - Borrows strictly between parallel major (``ionian``) and parallel minor
    (``aeolian``) sharing the same tonic and differing in the third.
  - Borrowed degrees take the parallel mode's own diatonic quality regardless
    of written numeral case, so ``vi`` in C major resolves to the parallel
    minor's sixth (``G#``/``Ab`` major), not a minor triad.
- Explicit edge cases verified at import time:
  - Concrete chord (e.g. ``"Cm"``): raises ``ValueError``.
  - Accidental numeral (e.g. ``"bVII"``): logs a warning and stays unchanged.
  - Secondary numeral (e.g. ``"V/V"``): logs a warning and stays unchanged.

Renders 16 bars to ``01_borrow.mid``.
"""

import logging
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

# 1. Baseline relative C-major progression: I - IV - vi - V
baseline = subsequence.progression(["I", "IV", "vi", "V"], beats = 4)

# 2. Single-slot borrow: slot 2 (IV -> iv, F minor in C major)
single_borrow = baseline.borrow(2)

# 3. Multi-slot borrow: slots 2 and 3 (IV -> iv Fm, vi -> bVI G#/Ab major)
multi_borrow = baseline.borrow([2, 3])

# Resolve all three against C ionian to verify exact chord roots and qualities.
base_chords = baseline.resolve("C", "ionian")
single_chords = single_borrow.resolve("C", "ionian")
multi_chords = multi_borrow.resolve("C", "ionian")

assert [c.name() for c in base_chords.chords] == ["C", "F", "Am", "G"], [
	c.name() for c in base_chords.chords
]
assert [c.name() for c in single_chords.chords] == ["C", "Fm", "Am", "G"], [
	c.name() for c in single_chords.chords
]
assert [c.name() for c in multi_chords.chords] == ["C", "Fm", "G#", "G"], [
	c.name() for c in multi_chords.chords
]

# Edge case 1: concrete chord raises ValueError.
concrete = subsequence.progression(["C", "F", "Am", "G"], beats = 4)
try:
	concrete.borrow(1)
	raise AssertionError("Expected ValueError when borrowing a concrete chord")
except ValueError:
	pass


class _WarningCapture (logging.Handler):

	"""Capture warning records emitted during borrow() edge-case checks."""

	def __init__ (self) -> None:

		"""Initialise an empty message buffer."""

		super().__init__(level = logging.WARNING)
		self.messages: list[str] = []

	def emit (self, record: logging.LogRecord) -> None:

		"""Append the formatted warning message."""

		self.messages.append(record.getMessage())


handler = _WarningCapture()
prog_logger = logging.getLogger("subsequence.progressions")
prog_logger.addHandler(handler)

try:
	# Edge case 2: accidental numeral warns and stays unchanged.
	accidental = subsequence.progression(["I", "bVII", "IV", "V"], beats = 4)
	accidental_after = accidental.borrow(2)
	assert [c.name() for c in accidental_after.resolve("C", "ionian").chords] == [
		c.name() for c in accidental.resolve("C", "ionian").chords
	]
	assert any("chromatic degree" in msg for msg in handler.messages)

	handler.messages.clear()

	# Edge case 3: secondary numeral warns and stays unchanged.
	secondary = subsequence.progression(["I", "V/V", "V", "I"], beats = 4)
	secondary_after = secondary.borrow(2)
	assert [c.name() for c in secondary_after.resolve("C", "ionian").chords] == [
		c.name() for c in secondary.resolve("C", "ionian").chords
	]
	assert any("secondary numeral" in msg for msg in handler.messages)
finally:
	prog_logger.removeHandler(handler)

composition = subsequence.Composition(bpm = 112, key = "C", scale = "ionian", seed = 42)

composition.form([
	subsequence.Section("baseline", bars = 4, energy = 0.45),
	subsequence.Section("borrow_iv", bars = 4, energy = 0.55),
	subsequence.Section("borrow_iv_vi", bars = 4, energy = 0.65),
	subsequence.Section("return_baseline", bars = 4, energy = 0.50),
])

composition.section_chords("baseline", baseline)
composition.section_chords("borrow_iv", single_borrow)
composition.section_chords("borrow_iv_vi", multi_borrow)
composition.section_chords("return_baseline", baseline)


@composition.pattern(channel = CHORD_CHANNEL, beats = 4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice each active chord as a sustained four-note block."""

	p.chord(chord, root = 60, duration = 3.5, velocity = 78)


@composition.pattern(channel = BASS_CHANNEL, beats = 4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar on the active chord's root in octave 2."""

	root = chord.root_midi(36)
	p.note(root, beat = 0.0, duration = 1.75, velocity = 92)
	p.note(root, beat = 2.0, duration = 1.5, velocity = 84)


if __name__ == "__main__":

	composition.render(bars = 16, filename = OUTPUT_MIDI, split_channels = False)
