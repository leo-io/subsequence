"""Didactic example 04 - comp.section_cadence standing section closes.

Demonstrates ``Composition.section_cadence(section_name, cadence)`` registering
a standing cadence close that fires automatically at the end of every pass
through a form section during live harmony:

- ``verse`` closes ``"open"`` (IV-V) on bars 4 and 12.
- ``chorus`` closes ``"strong"`` (V-I) on bars 8 and 16.

Passing ``cadence=None`` unregisters a standing request.

Renders 16 bars to ``04_section_cadence.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=88)
composition.harmony(style="functional_major", cycle_beats=4, dominant_7th=True, key_pull=0.3)
composition.form(
	[subsequence.Section("verse", bars=4), subsequence.Section("chorus", bars=4)],
	loop=True,
)
composition.section_cadence("verse", "open")
composition.section_cadence("chorus", "strong")

LEAD_STATE = subsequence.MelodicState(key="C", mode="major", low=67, high=84, chord_weight=0.8)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Shift texture between verse and chorus as standing cadences arrive."""

	in_chorus = p.section is not None and p.section.name == "chorus"
	vel = (72, 88) if in_chorus else (62, 76)
	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=vel, legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each live chord change with chord.bass_note()."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(86, 98), duration=1.6)
	p.note(chord.root_note(48), beat=2.0, velocity=(70, 82), duration=1.4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Bring the melody forward during each chorus section."""

	if p.section is not None and p.section.name == "chorus":
		p.melody(LEAD_STATE, spacing=1.0, velocity=(64, 84), duration=0.8, chord_tones=chord.tones(root=72))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
