"""Didactic example 02 - p.lsystem string-rewriting pitch generation.

Demonstrates ``PatternBuilder.lsystem()`` expanding deterministic and
stochastic rewriting rules across four sections varying ``generations``,
``rules``, ``offset``, and ``spacing`` (auto-fit vs fixed).

Paired with warm C-minor harmony and bass.

Renders 16 bars to ``02_p_lsystem.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 31

AXIOM = "A"
PITCH_MAP: typing.Dict[str, typing.Union[int, str]] = {"A": 60, "B": 67}
DET_RULES: typing.Dict[str, typing.Union[str, typing.List[typing.Tuple[str, float]]]] = {"A": "AB", "B": "A"}
ALT_RULES: typing.Dict[str, typing.Union[str, typing.List[typing.Tuple[str, float]]]] = {"A": "BA", "B": "A"}
STOCH_RULES: typing.Dict[str, typing.Union[str, typing.List[typing.Tuple[str, float]]]] = {"A": [("AB", 3.0), ("BA", 1.0)], "B": "A"}

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("depth_growth", bars=4),
	subsequence.Section("stochastic_rules", bars=4),
	subsequence.Section("offset_rotation", bars=4),
	subsequence.Section("fixed_window", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Cycle L-system depth, rules, offset rotation, and fixed spacing."""

	sec = p.section.name if p.section is not None else "depth_growth"
	if sec == "depth_growth":
		gens = 2 if (p.cycle % 4) < 2 else 4
		p.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=gens, spacing=None, velocity=(70, 90), duration=0.25)
	elif sec == "stochastic_rules":
		rules = ALT_RULES if (p.cycle % 4) < 2 else STOCH_RULES
		p.lsystem(PITCH_MAP, AXIOM, rules, generations=4, spacing=None, velocity=(70, 90), duration=0.25)
	elif sec == "offset_rotation":
		p.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=4, offset=p.cycle * 2, spacing=None, velocity=(70, 90), duration=0.25)
	else:
		if (p.cycle % 4) < 2:
			p.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=6, offset=p.cycle, spacing=None, velocity=(64, 86), duration=0.14)
		else:
			p.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=6, offset=p.cycle * 16, spacing=0.25, velocity=(66, 88), duration=0.18)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony behind the L-system line."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
