"""Didactic example 07 - Degree late resolution and chromatic alteration.

Focuses exclusively on ``Degree(step, octave=0, chroma=0)``:

- ``step``: 1-based scale degree (valid range capped at
  ``_MAX_PLAUSIBLE_DEGREE = 24``).
- ``octave``: Whole-octave shift relative to ``root`` at placement.
- ``chroma``: Semitone offset applied after diatonic lookup (e.g.
  ``chroma=1`` for raised ``#4``, ``chroma=-1`` for lowered ``b7``).

Places the exact same ``Degree`` motif across two contrasting modes
(``"ionian"`` in bars 1-8 and ``"aeolian"`` in bars 9-16) to demonstrate late
resolution and chromatic alteration semantics.

Renders 16 bars to ``07_degree.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
DRONE_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

# Bars 1-8 resolve in C ionian; bars 9-16 resolve in C aeolian.
composition.form([
	subsequence.Section("ionian_section", bars=8, scale="ionian"),
	subsequence.Section("aeolian_section", bars=8, scale="aeolian"),
])

degree_figure = subsequence.Motif.degrees(
	degrees=[
		subsequence.Degree(1),
		subsequence.Degree(3, octave=1),
		subsequence.Degree(4, chroma=1),
		subsequence.Degree(7, chroma=-1),
	],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[100, 88, 96, 92],
	durations=0.8,
	length=4.0,
)

# Verify Degree field semantics and immutability.
assert degree_figure.events[0].pitch == subsequence.Degree(1, octave=0, chroma=0)
assert degree_figure.events[1].pitch == subsequence.Degree(3, octave=1, chroma=0)
assert degree_figure.events[2].pitch == subsequence.Degree(4, octave=0, chroma=1)
assert degree_figure.events[3].pitch == subsequence.Degree(7, octave=0, chroma=-1)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def degree_lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place the identical Degree motif with fit=0.0 so mode resolution is exact."""

	_ = chord
	p.motif(degree_figure, root=60, fit=0.0)


@composition.pattern(channel=DRONE_CHANNEL, beats=4)
def tonic_drone (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold a quiet tonic drone so modal colour shifts stand out."""

	_ = chord
	drone = subsequence.Motif.notes(notes=[48], beats=[0.0], velocities=60, durations=3.8, length=4.0)
	p.motif(drone)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
