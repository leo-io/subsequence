"""Didactic example 04 - comp.section_cadence standing section closes.

Focuses exclusively on ``Composition.section_cadence(section_name, cadence)``:

- ``section_name``: The form section whose every pass should close with a
  cadence.
- ``cadence``: A cadence name (default ``"strong"``); ``None`` unregisters
  the standing request.

Each entry to the section registers a fresh ``request_cadence`` arriving at
that section's final bar, so the live harmony approaches the close as the
section ends. This applies to **live harmony only**: a section with bound
``section_chords`` is fixed data and ignores the registration.

Layout: a looping two-section form, ``verse`` (4 bars) and ``chorus``
(4 bars), over a live ``functional_major`` walk in C major with fixed seed,
``cycle_beats=4`` and ``dominant_7th=False``. ``section_cadence("verse",
"open")`` hangs every verse on V (IV-V arriving on its bar 4) and
``section_cadence("chorus", "strong")`` lands every chorus home (V-I). The
16 bars repeat the form twice, so each section closes twice.

Registrations are compared with a second build in which the verse request is
cleared with ``section_cadence("verse", None)``: its recorded state shows the
standing request is gone (the section tables differ), while the chorus close
is unchanged.

Spec note: the cadence arrives at the section's last bar - bars 4 and 12 for
the verse, bars 8 and 16 for the chorus - and the assertions read the chord
names recorded during the render.

Renders 16 bars to ``04_section_cadence.mid``.
"""

import pathlib
import tempfile
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

SEED = 88


def build (clear_verse: bool = False) -> typing.Tuple[subsequence.Composition, typing.Dict[int, str]]:

	"""Build the looping verse/chorus piece, optionally clearing the verse request."""

	composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=SEED)
	composition.harmony(style="functional_major", cycle_beats=4, dominant_7th=False, key_pull=0.3)
	composition.form(
		[subsequence.Section("verse", bars=4), subsequence.Section("chorus", bars=4)],
		loop=True,
	)

	composition.section_cadence("verse", "open")
	composition.section_cadence("chorus", "strong")

	if clear_verse:
		composition.section_cadence("verse", None)

	heard: typing.Dict[int, str] = {}

	@composition.pattern(channel=CHORD_CHANNEL, beats=4)
	def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

		"""Hold the live chord and record it against its 1-based bar."""

		heard[p.cycle + 1] = chord.name()
		p.chord(chord, root=48, velocity=76, duration=3.8, count=4)

	@composition.pattern(channel=BASS_CHANNEL, beats=4)
	def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

		"""Play the live chord root through the bar."""

		root = chord.root_note(36)
		p.note(root, beat=0.0, velocity=96, duration=1.5)
		p.note(root, beat=2.0, velocity=84, duration=1.5)

	return composition, heard


composition, heard = build()
cleared, cleared_heard = build(clear_verse=True)

# Registration contract: None removes only the named standing request.
assert composition._section_cadences == {"verse": "open", "chorus": "strong"}
assert cleared._section_cadences == {"chorus": "strong"}


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	with tempfile.TemporaryDirectory() as scratch:
		cleared.render(bars=16, filename=str(pathlib.Path(scratch) / "cleared.mid"), split_channels=False)

	# The pattern also builds one bar of lookahead past the render.
	assert all(bar in heard for bar in range(1, 17))

	# Every verse (bars 4, 12) hangs IV-V; every chorus (bars 8, 16) closes V-I.
	for verse_end in (4, 12):
		assert (heard[verse_end - 1], heard[verse_end]) == ("F", "G"), (verse_end, heard)

	for chorus_end in (8, 16):
		assert (heard[chorus_end - 1], heard[chorus_end]) == ("G", "C"), (chorus_end, heard)
