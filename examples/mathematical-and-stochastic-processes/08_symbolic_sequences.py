"""Didactic example 08 - symbolic headless sequence generators.

Demonstrates ``branch_sequence()``, ``lsystem_expand()``, and
``self_avoiding_walk()`` decoupled from ``PatternBuilder`` and mapped onto
sixteenth-note bars over C-minor harmony and bass.

Renders 16 bars to ``08_symbolic_sequences.mid``.
"""

import pathlib
import random
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 31
BASE_PITCHES = subsequence.scale_notes("C", "minor", low=60, high=72)
METRIC_WEIGHTS = su.build_metric_weights(grid=16)

BRANCH_CLEAN = su.branch_sequence(BASE_PITCHES, depth=2, path=1, mutation=0.0)
BRANCH_MUTATED = su.branch_sequence(BASE_PITCHES, depth=2, path=1, mutation=0.3, rng=random.Random(SEED))
RULES: typing.Dict[str, typing.Union[str, typing.List[typing.Tuple[str, float]]]] = {"A": "AB", "B": "CA", "C": "BC"}
LSYS_G2 = su.lsystem_expand("A", RULES, generations=2)
LSYS_G4 = su.lsystem_expand("A", RULES, generations=4, max_length=32)
SYM_TO_PITCH = {"A": 60, "B": 63, "C": 67}

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("branch", bars=4),
	subsequence.Section("lsystem", bars=4),
	subsequence.Section("saw_fresh", bars=4),
	subsequence.Section("saw_memory", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def symbolic_part (p):

	"""Rotate through branch, L-system, and self-avoiding walk generators."""

	sec = p.section.name if p.section is not None else "branch"
	if sec == "branch":
		pitches = BRANCH_CLEAN if p.cycle % 2 == 0 else BRANCH_MUTATED
	elif sec == "lsystem":
		symbols = LSYS_G2 if p.cycle % 2 == 0 else LSYS_G4
		pitches = [SYM_TO_PITCH.get(ch, 60) for ch in symbols]
	elif sec == "saw_fresh":
		pitches = su.self_avoiding_walk(16, 60, 72, p.rng, start=64, heard=None)
	else:
		heard: typing.List[int] = p.memory.get("heard", [])
		start = heard[-1] if heard else 64
		pitches = su.self_avoiding_walk(16, 60, 72, p.rng, start=start, heard=heard)
		p.memory["heard"] = (heard + pitches)[-12:]

	for i in range(16):
		vel = round(60 + 34 * METRIC_WEIGHTS[i % len(METRIC_WEIGHTS)])
		p.note(pitch=pitches[i % len(pitches)], beat=i * 0.25, velocity=vel, duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain gentle C-minor harmony behind the symbolic generators."""

	p.strum(chord, root=48, count=4, spacing=0.06, direction="high_to_low", velocity=(44, 56), legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.arpeggio(chord, root=36, count=3, spacing=1.0, duration=0.65, velocity=(78, 90), direction="low_to_high")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
