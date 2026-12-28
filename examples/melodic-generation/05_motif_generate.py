"""Didactic example 05 - Motif.generate reusable rhythm-first motifs.

Focuses exclusively on ``Motif.generate()`` parameters, ``MelodicState``
interactions, and late scale-degree resolution at placement:

- ``rhythm`` and ``length``: Explicit ascending onset list or onsets borrowed
  from another ``Motif`` (``Motif.preset(...)``), over default 4-beat or
  explicit ``length=8.0`` spans.
- ``scale`` and late resolution:
  1. Named scale (``"minor_pentatonic"``): Counts ``Degree(1..5)`` in that
     scale. At placement, ``Degree`` values resolve against the active section
     or composition scale - playing exact pentatonic intervals under a
     ``"minor_pentatonic"`` section, and mapping step-for-step onto degrees
     ``1..5`` of natural minor under a ``"minor"`` section.
  2. Interval mask ``0..12`` (``[0, 3, 7, 10]``): Filters candidates while
     spelling ``Degree`` values against the nearest diatonic reference
     (``"minor"`` or ``"ionian"``).
  3. Explicit MIDI pool (every note ``> 12``, e.g. ``[36, 39, 43, 46, 48, 51]``):
     Emits absolute MIDI ``int`` values unaffected by placement key or scale.
- ``state`` interactions when a ``MelodicState`` is supplied:
  - Cloned internally so ``state.history`` is never mutated.
  - Candidate pool is **rebuilt** from ``scale=`` on ``state.key`` (ignoring
    ``state``'s own register/pool), shifting ``state.history`` by whole octaves
    if needed to lie beside the rebuilt pool.
  - ``rest_probability`` is forced to ``0.0`` on the clone (every onset in
    ``rhythm`` receives a note; rests come solely from rhythmic gaps).
  - ``state``'s own scoring dials and ``factors`` govern the walk, overriding
    standalone ``nir_strength`` / ``pitch_diversity`` / ``tessitura_strength``
    arguments on ``Motif.generate()``.
- ``velocities``, ``durations``, ``seed``, ``rng``, and value transforms
  (``vary``, ``transpose``, ``reverse``, ``slice``).

Renders 16 bars to ``05_motif_generate.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_MOTIF_CHANNEL = 1
MASK_MOTIF_CHANNEL = 2
ABSOLUTE_POOL_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="C", scale="minor_pentatonic", seed=12)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.35)

# Two 8-bar sections demonstrate how named-scale Degrees resolve at placement:
# Bars 1-8 resolve Degrees 1..5 in C minor_pentatonic (exact pentatonic pitches);
# Bars 9-16 resolve the exact same Degrees 1..5 step-for-step in 7-note C minor.
composition.form([
	subsequence.Section("pentatonic_scale", bars=8, scale="minor_pentatonic"),
	subsequence.Section("aeolian_scale", bars=8, scale="minor"),
])

# State with low register (36..48) and 60% rests to demonstrate Motif.generate(state=...) rules:
# 1) pool is rebuilt from scale="minor_pentatonic" near C4 (history [48, 55] shifts up an octave),
# 2) rest_probability=0.6 is forced to 0.0 on the clone so all 6 onsets emit notes,
# 3) seed_state's own dials (nir=0.85, diversity=0.3, tessitura=0.7) override standalone kwargs.
seed_state = subsequence.MelodicState(
	key="C",
	mode="dorian",
	low=36,
	high=48,
	nir_strength=0.85,
	rest_probability=0.6,
	pitch_diversity=0.3,
	tessitura_strength=0.7,
)
seed_state.record(48)
seed_state.record(55)

LEAD_ONSETS = [0.0, 0.75, 1.5, 2.0, 2.5, 3.25]

lead_call = subsequence.Motif.generate(
	rhythm=LEAD_ONSETS,
	length=4.0,
	scale="minor_pentatonic",
	state=seed_state,
	# Ignored because state= is provided; Verify below against an explicit no-rest clone.
	nir_strength=0.0,
	pitch_diversity=1.0,
	tessitura_strength=0.0,
	velocities=[102, 76, 88, 96, 74, 90],
	durations=[0.6, 0.5, 0.35, 0.4, 0.5, 0.65],
	seed=17,
)

# Verify state non-mutation, rest suppression, and state-dial precedence.
assert seed_state.history == [48, 55]
assert len(lead_call.events) == len(LEAD_ONSETS)
matching_dials_call = subsequence.Motif.generate(
	rhythm=LEAD_ONSETS,
	length=4.0,
	scale="minor_pentatonic",
	state=seed_state,
	nir_strength=0.85,
	pitch_diversity=0.3,
	tessitura_strength=0.7,
	velocities=[102, 76, 88, 96, 74, 90],
	durations=[0.6, 0.5, 0.35, 0.4, 0.5, 0.65],
	seed=17,
)
assert lead_call == matching_dials_call

lead_phrase = (
	lead_call
	+ lead_call.vary(notes=2, position="end", seed=5)
	+ lead_call.transpose(steps=2)
	+ lead_call.reverse()
)

# 2. Borrowed rhythm from another Motif, 8-beat length, interval-mask scale, velocity tuple.
borrowed_skeleton = subsequence.Motif.preset("son_clave_3_2", length=8.0)
chord_mask_motif = subsequence.Motif.generate(
	rhythm=borrowed_skeleton,
	length=8.0,
	scale=[0, 3, 7, 10],
	velocities=(70, 95),
	durations=0.75,
	rng=random.Random(29),
)

# 3. Explicit MIDI pitch pool (all values > 12 -> absolute MIDI int events).
bass_pool_motif = subsequence.Motif.generate(
	rhythm=[0.0, 1.5, 2.0, 3.0, 3.5],
	length=4.0,
	scale=[36, 39, 43, 46, 48, 51],
	velocities=88,
	durations=[1.2, 0.4, 0.8, 0.4, 0.4],
	seed=41,
)


@composition.pattern(channel=LEAD_MOTIF_CHANNEL, beats=4)
def lead_part (p: subsequence.PatternBuilder) -> None:

	"""Place lead_phrase with fit=0.0 so section scale resolution is heard unaltered."""

	p.phrase(lead_phrase, root=60, fit=0.0)


@composition.pattern(channel=MASK_MOTIF_CHANNEL, beats=4)
def mask_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Slice each 4-beat half of the 8-beat interval-mask motif with harmonic fit."""

	_ = chord
	window = chord_mask_motif.slice(0.0, 4.0) if p.cycle % 2 == 0 else chord_mask_motif.slice(4.0, 8.0)
	p.motif(window, root=72, fit=0.7)


@composition.pattern(channel=ABSOLUTE_POOL_CHANNEL, beats=4)
def bass_pool_part (p: subsequence.PatternBuilder) -> None:

	"""Place the absolute-MIDI pool motif (unaffected by section scale changes)."""

	variant = bass_pool_motif if p.cycle % 4 < 3 else bass_pool_motif.transpose(semitones=5)
	p.motif(variant, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
