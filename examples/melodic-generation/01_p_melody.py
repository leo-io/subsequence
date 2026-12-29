"""Didactic example 01 - p.melody stateful melodic line generation.

Demonstrates ``PatternBuilder.melody()`` with persistent ``MelodicState``
history across four sections varying ``spacing``, ``velocity`` ranges,
``duration``, ``chord_tones``, and seeded determinism.

Paired with voice-led Dorian harmony and a grounded bass line.

Renders 16 bars to ``01_p_melody.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="D", scale="dorian", seed=42)
composition.form([
	subsequence.Section("eighth_walk", bars=4),
	subsequence.Section("sixteenth_flurry", bars=4),
	subsequence.Section("quarter_cantabile", bars=4),
	subsequence.Section("closing_line", bars=4),
], loop=True)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.35)

LEAD_STATE = subsequence.MelodicState(low=60, high=79, chord_weight=0.6)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Vary spacing, velocity, duration, and chord_tones across sections."""

	sec_name = p.section.name if p.section is not None else "eighth_walk"
	active_tones = chord.tones(root=60, count=4)

	if sec_name == "eighth_walk":
		p.melody(state=LEAD_STATE, spacing=0.5, velocity=(70, 92), duration=0.38, chord_tones=active_tones)
	elif sec_name == "sixteenth_flurry":
		p.melody(state=LEAD_STATE, spacing=0.25, velocity=(62, 102), duration=0.16, chord_tones=active_tones)
	elif sec_name == "quarter_cantabile":
		p.melody(state=LEAD_STATE, spacing=1.0, velocity=(76, 94), duration=0.85, chord_tones=None)
	else:
		p.melody(state=LEAD_STATE, spacing=0.5, velocity=(68, 96), duration=0.42, chord_tones=active_tones)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm voice-led Dorian harmony beneath the lead."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(52, 68), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(82, 94))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
