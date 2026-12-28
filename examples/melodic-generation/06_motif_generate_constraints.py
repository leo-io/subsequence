"""Didactic example 06 - Motif.generate structural constraints and cadences.

Focuses exclusively on ``Motif.generate()`` constraint parameters and how
placement ``fit`` interacts with constrained notes:

- ``pins``: Dictionary ``{position: spec}`` fixing notes at 1-based onset
  positions (and ``-1`` for the final onset). Demonstrates integer scale steps,
  ``Degree(step, octave=, chroma=)`` specifications, and raw MIDI note pins
  when ``scale`` is an explicit MIDI pitch pool.
- ``end_on``: Sugar for ``pins={-1: ...}`` fixing the closing degree in the
  motif's own scale (e.g. step ``4`` is the fifth in ``"minor_pentatonic"``).
- ``cadence``: Melodic-only sugar for ``end_on=`` reading the closing melodic
  degree from ``cadence_formula(name).close_degree``:
  - ``"open"`` closes on the dominant pitch's degree in ``scale`` (degree 5 in
    7-note minor).
  - ``"strong"``, ``"soft"``, and ``"fakeout"`` all close melodically on tonic
    degree ``1``. ``Motif.generate(cadence=...)`` does **not** generate or
    alter chord progressions; harmonic authentic (V-i), plagal (iv-i), or
    deceptive (V-VI) motion must come from the composition's harmony.
- ``max_pitches``: Restricts the candidate pool to the ``N`` most central
  pitches before walking (pins remain exact even if outside that cap).
- Invalid constraints raise ``ValueError``: ``cadence`` conflicts with
  ``end_on``, and ``end_on`` conflicts with a final-position pin. Neither
  ``end_on`` nor ``cadence`` applies to an explicit MIDI pool; pin its final
  MIDI pitch instead. Pin positions must fall within the rhythm, and
  ``max_pitches`` must be at least 1.
- **Placement ``fit`` interaction**: ``Motif.generate()`` stamps every emitted
  event - **including pinned, ``end_on``, and ``cadence`` notes** - with
  ``fit=0.7``. Under active harmony, ``p.motif`` / ``p.phrase`` with default
  ``fit=None`` (or ``fit > 0``) probabilistically snaps strong-beat notes
  (metric weight ``>= 0.5``) to the nearest chord tone, which can move a pinned
  degree when the chord lacks that pitch class. Pass ``fit=0.0`` to preserve
  every pinned and generated scale degree verbatim.

Renders 16 bars to ``06_motif_generate_constraints.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CADENCE_PHRASE_CHANNEL = 1
PINNED_HOOK_CHANNEL = 2
MIDI_PIN_BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="D", scale="minor", seed=24)

# Bind an explicit 4-bar chord progression matching the four cadence names so the
# harmonic arrivals (iv-V open, V-i strong, V-VI fakeout, iv-i soft) align with
# Motif.generate(cadence=...)'s melodic close degrees (5, 1, 1, 1).
cadence_harmony = subsequence.progression(
	["iv", "V", "V", "i", "V", "VI", "iv", "i"] * 4,
	beats=2,
)
composition.harmony(cycle_beats=2)
composition.form([subsequence.Section("study", bars=16)])
composition.section_chords("study", cadence_harmony)

SHARED_RHYTHM = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]

# 1. All four cadence= options: "open" sets end_on=5; "strong", "fakeout", and "soft"
#    all set the melodic close to degree 1 (verified below).
bar_open = subsequence.Motif.generate(
	rhythm=SHARED_RHYTHM,
	scale="minor",
	pins={1: 1, 4: 3},
	cadence="open",
	seed=101,
)

bar_strong = subsequence.Motif.generate(
	rhythm=SHARED_RHYTHM,
	scale="minor",
	pins={1: subsequence.Degree(5)},
	cadence="strong",
	seed=102,
)

bar_fakeout = subsequence.Motif.generate(
	rhythm=SHARED_RHYTHM,
	scale="minor",
	pins={1: 3, 4: subsequence.Degree(4, chroma=1)},
	cadence="fakeout",
	seed=103,
)

bar_soft = subsequence.Motif.generate(
	rhythm=SHARED_RHYTHM,
	scale="minor",
	pins={1: 4},
	cadence="soft",
	seed=104,
)

assert isinstance(bar_open.events[-1].pitch, subsequence.Degree) and bar_open.events[-1].pitch.step == 5
for tonic_closed in (bar_strong, bar_fakeout, bar_soft):
	assert isinstance(tonic_closed.events[-1].pitch, subsequence.Degree) and tonic_closed.events[-1].pitch.step == 1

cadence_period = bar_open + bar_strong + bar_fakeout + bar_soft

# 2. max_pitches=3 tight hook vs max_pitches=6 open answer, using end_on= in minor_pentatonic
#    (where degree 4 is the fifth A, and degree 1 is the tonic D).
tight_hook_open = subsequence.Motif.generate(
	rhythm=[0.0, 0.75, 1.5, 2.25, 3.0, 3.5],
	scale="minor_pentatonic",
	max_pitches=3,
	end_on=4,
	velocities=(78, 100),
	durations=0.35,
	seed=201,
)

wider_hook_home = subsequence.Motif.generate(
	rhythm=[0.0, 0.75, 1.5, 2.25, 3.0, 3.5],
	scale="minor_pentatonic",
	max_pitches=6,
	pins={1: subsequence.Degree(5, octave=0)},
	end_on=subsequence.Degree(1, octave=0),
	velocities=(78, 100),
	durations=0.35,
	seed=202,
)

hook_pair = tight_hook_open + wider_hook_home

# 3. Explicit MIDI pitch pool: pins must specify exact MIDI note numbers (including -1).
pinned_midi_bass = subsequence.Motif.generate(
	rhythm=[0.0, 1.0, 2.0, 2.5, 3.0],
	scale=[38, 41, 43, 45, 48, 50],
	max_pitches=4,
	pins={1: 38, 3: 45, -1: 41},
	velocities=88,
	durations=0.45,
	seed=303,
)


@composition.pattern(channel=CADENCE_PHRASE_CHANNEL, beats=4)
def cadence_lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Bars 1-8 use fit=0.0 (exact pins/cadences); bars 9-16 use default fit (0.7 chord snap)."""

	_ = chord
	# Bars 1-8: fit=0.0 guarantees pinned and cadential degrees never snap to chord tones.
	# Bars 9-16: fit=None uses each generated note's fit=0.7, allowing strong-beat notes
	# (including pins on beats 0.0, 1.5->offbeat exempt, and 3.0) to snap to the active chord.
	active_fit = 0.0 if p.cycle < 8 else None
	p.phrase(cadence_period, root=62, fit=active_fit)


@composition.pattern(channel=PINNED_HOOK_CHANNEL, beats=4)
def constrained_hook (p: subsequence.PatternBuilder) -> None:

	"""Resolve the hook in D minor pentatonic with fit=0.0 to keep exact pins."""

	# Generated degrees resolve against the builder's scale at placement. Use the
	# motif's own scale here: pentatonic degree 4 is A, the fifth of D. The other
	# patterns keep the composition's D minor scale in their own builders.
	p.scale = "minor_pentatonic"
	p.phrase(hook_pair, root=74, fit=0.0)


@composition.pattern(channel=MIDI_PIN_BASS_CHANNEL, beats=4)
def midi_pinned_bass (p: subsequence.PatternBuilder) -> None:

	"""Place the explicit-MIDI-pool motif with fit=0.0 so raw MIDI pins never snap."""

	p.motif(pinned_midi_bass, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
