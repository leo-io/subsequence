"""Didactic example 06 - Motif.generate structural constraints and cadences.

Demonstrates ``pins``, ``end_on``, ``cadence``, and ``max_pitches`` on
``Motif.generate()``, alongside a bound D-minor cadential progression and
comparing ``fit=0.0`` (exact pins) against default ``fit=None`` (chord snap).

Renders 16 bars to ``06_motif_generate_constraints.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CADENCE_CHANNEL = 1
HOOK_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="D", scale="minor", seed=24)
composition.harmony(cycle_beats=2)
composition.form([
	subsequence.Section("exact_pins", bars=8),
	subsequence.Section("chord_snapped", bars=8),
], loop=True)

CADENCE_SEQ = subsequence.progression(["iv", "V", "V", "i", "V", "VI", "iv", "i"] * 2, beats=2)
composition.section_chords("exact_pins", CADENCE_SEQ)
composition.section_chords("chord_snapped", CADENCE_SEQ)

RHYTHM = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
CADENCE_PERIOD = (
	subsequence.Motif.generate(rhythm=RHYTHM, scale="minor", pins={1: 1, 4: 3}, cadence="open", seed=101)
	+ subsequence.Motif.generate(rhythm=RHYTHM, scale="minor", pins={1: subsequence.Degree(5)}, cadence="strong", seed=102)
	+ subsequence.Motif.generate(rhythm=RHYTHM, scale="minor", pins={1: 3, 4: subsequence.Degree(4, chroma=1)}, cadence="fakeout", seed=103)
	+ subsequence.Motif.generate(rhythm=RHYTHM, scale="minor", pins={1: 4}, cadence="soft", seed=104)
)
HOOK_PAIR = (
	subsequence.Motif.generate(rhythm=[0.0, 0.75, 1.5, 2.25, 3.0, 3.5], scale="minor_pentatonic", max_pitches=3, end_on=4, velocities=(74, 96), durations=0.35, seed=201)
	+ subsequence.Motif.generate(rhythm=[0.0, 0.75, 1.5, 2.25, 3.0, 3.5], scale="minor_pentatonic", max_pitches=6, pins={1: subsequence.Degree(5)}, end_on=subsequence.Degree(1), velocities=(74, 96), durations=0.35, seed=202)
)
PINNED_BASS = subsequence.Motif.generate(rhythm=[0.0, 1.0, 2.0, 2.5, 3.0], scale=[38, 41, 43, 45, 48, 50], max_pitches=4, pins={1: 38, 3: 45, -1: 41}, velocities=(80, 94), durations=0.45, seed=303)


@composition.pattern(channel=CADENCE_CHANNEL, beats=4)
def cadence_lead (p: subsequence.PatternBuilder) -> None:

	"""Compare fit=0.0 (exact pins) against default fit=None (chord snap)."""

	exact = p.section is not None and p.section.name == "exact_pins"
	p.phrase(CADENCE_PERIOD, root=62, fit=0.0 if exact else None)


@composition.pattern(channel=HOOK_CHANNEL, beats=4)
def constrained_hook (p: subsequence.PatternBuilder) -> None:

	"""Resolve the pentatonic hook with fit=0.0 to preserve end_on pins."""

	p.scale = "minor_pentatonic"
	p.phrase(HOOK_PAIR, root=74, fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def midi_pinned_bass (p: subsequence.PatternBuilder) -> None:

	"""Place the explicit-MIDI-pool pinned bass line."""

	p.motif(PINNED_BASS, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
