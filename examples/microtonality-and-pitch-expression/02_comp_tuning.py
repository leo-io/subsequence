"""Didactic example 02 - Global comp.tuning and pattern-local p.apply_tuning.

Compares composition-wide microtonal tuning against a pattern-local override
using multi-channel rotation for polyphonic pitch bends:

- ``comp.tuning(source=None, *, cents=None, ratios=None, equal=None,
  bend_range=2.0, channels=None, reference_note=60, exclude_drums=True)``:
  Applies 19-TET (``equal=19``) globally with ``exclude_drums=True`` so the
  drum pattern on channel 10 keeps its fixed GM drum pitches unaffected.
  Exactly one of ``source``, ``cents``, ``ratios``, or ``equal`` must be given.
- ``p.apply_tuning(tuning, bend_range=2.0, channels=None, reference_note=60)``:
  Overrides the tuning locally on a polyphonic chord pattern using a 5-limit
  Just Intonation tuning, ``bend_range=12.0``, ``channels=[1, 2, 3]``, and
  ``reference_note=62``. Because standard MIDI pitch bend is per-channel,
  simultaneous overlapping chord notes require distinct MIDI channels in the
  rotation pool so each voice carries its own independent pitch bend (no MPE
  needed). The synthesiser's pitch-bend range must match ``bend_range``.

Renders 16 bars to ``02_comp_tuning.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 4
DRUM_CHANNEL = 10

ji_tuning = subsequence.Tuning.from_ratios(
	[9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8, 2 / 1],
	description="5-limit JI major",
)

composition = subsequence.Composition(bpm=104, key="D", scale="major", seed=17)

# Global 19-TET tuning; drum patterns (drum_note_map) stay excluded.
composition.tuning(equal=19, bend_range=2.0, reference_note=60, exclude_drums=True)

DRUM_MAP = {"kick": 36, "snare": 38, "hat": 42}


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def drums (p: subsequence.PatternBuilder) -> None:

	"""Standard GM drum groove unaffected by comp.tuning(exclude_drums=True)."""

	p.sequence(steps=[0, 8], pitches=36, velocity=100, durations=0.25)
	p.sequence(steps=[4, 12], pitches=38, velocity=92, durations=0.25)
	p.sequence(steps=[0, 2, 4, 6, 8, 10, 12, 14], pitches=42, velocity=70, durations=0.125)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def global_19tet_lead (p: subsequence.PatternBuilder) -> None:

	"""Monophonic lead retuned automatically by the global 19-TET tuning."""

	p.sequence(steps=[0, 4, 8, 12], pitches=[60, 63, 66, 70], velocity=86, durations=0.85)


@composition.pattern(channel=1, beats=4)
def local_ji_poly_chords (p: subsequence.PatternBuilder) -> None:

	"""Polyphonic chord pattern using a local JI override with channel rotation."""

	# Three overlapping notes rotate across channels [1, 2, 3] for independent bends.
	chords = [
		[62, 64, 66],
		[63, 65, 67],
		[65, 67, 69],
		[62, 64, 68],
	]
	active = chords[p.cycle % len(chords)]
	for pitch in active:
		p.note(pitch=pitch, beat=0.0, duration=3.5, velocity=74)

	p.apply_tuning(
		ji_tuning,
		bend_range=12.0,
		channels=[1, 2, 3],
		reference_note=62,
	)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
