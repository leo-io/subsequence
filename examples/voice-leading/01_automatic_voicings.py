"""Didactic example 01 - automatic voicings with voice_leading=True.

Demonstrates ``voice_leading=True`` on both ``@composition.pattern`` and
``composition.layer`` compared directly against unvoiced root-position chords
on the same ``Cmaj7 - Am7 - Dm7 - G7`` progression.

When ``voice_leading=True``, Subsequence's internal voice-leading state picks
the inversion and octave placement that minimises movement from the previous
chord (ignoring any explicit ``inversion`` argument on ``p.chord()``).

Renders 16 bars to ``01_automatic_voicings.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PROGRESSION = subsequence.progression(["Cmaj7", "Am7", "Dm7", "G7"], beats=4)

composition = subsequence.Composition(bpm=96, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("pattern_pair", bars=8),
	subsequence.Section("layer_pair", bars=8),
], loop=True)
composition.harmony(progression=PROGRESSION, cycle_beats=4)


@composition.pattern(channel=1, beats=4, voice_leading=False)
def root_position_pattern (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""First 8 bars: root-position chords without automatic voice leading."""

	if p.section is not None and p.section.name == "pattern_pair":
		p.strum(chord, root=60, count=4, spacing=0.03, direction="low_to_high", velocity=(64, 78), legato=0.88)


@composition.pattern(channel=2, beats=4, voice_leading=True)
def smooth_pattern (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""First 8 bars: same progression with voice_leading=True."""

	if p.section is not None and p.section.name == "pattern_pair":
		p.chord(chord, root=60, count=4, velocity=(68, 86), legato=0.92)


def _layer_smooth (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Second 8 bars: layer voice with automatic voice leading enabled."""

	if p.section is not None and p.section.name == "layer_pair":
		p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(68, 86), legato=0.92)


composition.layer(_layer_smooth, channel=3, beats=4, voice_leading=True)


@composition.pattern(channel=4, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Provide a clear low anchor under both voiced and unvoiced comparisons."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(84, 96), duration=3.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
