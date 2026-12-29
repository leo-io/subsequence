"""Didactic example 07 - ControlEvent reusable non-note control gestures.

Demonstrates ``subsequence.ControlEvent`` attaching discrete, ramped, and
probabilistic CC 74 gestures to a ``Motif`` via ``Motif.from_events()``,
framed by C-minor harmony and bass.

Renders 16 bars to ``07_control_event.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

CUTOFF_SIGNAL = subsequence.motifs.CC(74)
CONTROL_MOTIF = subsequence.Motif.from_events(
	[
		subsequence.MotifEvent(beat=0.0, pitch=60, velocity=86, duration=0.8),
		subsequence.MotifEvent(beat=1.0, pitch=63, velocity=80, duration=0.8),
		subsequence.MotifEvent(beat=2.0, pitch=67, velocity=84, duration=0.8),
		subsequence.MotifEvent(beat=3.0, pitch=70, velocity=88, duration=0.8),
	],
	length=4.0,
	controls=[
		subsequence.ControlEvent(beat=0.0, signal=CUTOFF_SIGNAL, start=36.0, end=None, span=0.0, probability=1.0),
		subsequence.ControlEvent(beat=0.5, signal=CUTOFF_SIGNAL, start=36.0, end=120.0, span=2.0, shape="ease_in_out", probability=1.0),
		subsequence.ControlEvent(beat=2.75, signal=CUTOFF_SIGNAL, start=90.0, end=None, span=0.0, probability=0.6),
	],
)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def motif_with_controls (p: subsequence.PatternBuilder) -> None:

	"""Place the Motif carrying discrete, ramped, and probabilistic CC 74."""

	p.motif(CONTROL_MOTIF, fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
