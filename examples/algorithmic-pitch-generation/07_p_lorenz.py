"""Didactic example 07 - p.lorenz deterministic strange-attractor trajectories.

Demonstrates ``PatternBuilder.lorenz()`` across four sections: continuous
chaotic trajectory, isolated parameter changes (``dt``, ``sigma``, ``rho``,
``beta``), sensitive dependence on ``x0``, and a custom ``mapping(x, y, z)``
callback over C-minor harmony and bass.

Renders 16 bars to ``07_p_lorenz.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
POOL = [60, 62, 63, 65, 67, 68, 70, 72]

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=88)
composition.form([
	subsequence.Section("continuous", bars=4),
	subsequence.Section("parameters", bars=4),
	subsequence.Section("sensitivity", bars=4),
	subsequence.Section("custom_mapping", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


def _custom_mapping (x: float, y: float, z: float) -> typing.Optional[typing.Tuple[typing.Union[int, str], int, float]]:

	"""Map normalised (x, y, z) coordinates to pitch, velocity, and duration."""

	if z < 0.15:
		return None
	idx = min(int(x * len(POOL)), len(POOL) - 1)
	return (POOL[idx], round(55 + y * 55), 0.08 + z * 0.24)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Explore Lorenz continuation, parameters, sensitivity, and mapping."""

	sec = p.section.name if p.section is not None else "continuous"
	if sec == "continuous":
		p.lorenz(POOL, spacing=0.25, velocity=(60, 106), duration=0.22)
	elif sec == "parameters":
		slot = p.section.bar if p.section is not None else 0
		if slot == 0:
			p.lorenz(POOL, spacing=0.25, velocity=(60, 106), duration=0.22, dt=0.02)
		elif slot == 1:
			p.lorenz(POOL, spacing=0.25, velocity=(60, 106), duration=0.22, sigma=14.0)
		elif slot == 2:
			p.lorenz(POOL, spacing=0.25, velocity=(60, 106), duration=0.22, rho=20.0)
		else:
			p.lorenz(POOL, spacing=0.25, velocity=(60, 106), duration=0.22, beta=4.0)
	elif sec == "sensitivity":
		x0 = 0.1 if (p.section is not None and p.section.bar < 2) else 0.100001
		p.lorenz(POOL, spacing=0.25, velocity=(60, 106), duration=0.22, x0=x0)
	else:
		p.lorenz(POOL, spacing=0.25, mapping=_custom_mapping)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony beneath the Lorenz line."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
