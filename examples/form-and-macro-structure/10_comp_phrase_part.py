"""Didactic example 10 - comp.phrase_part declarative section-motif consumer.

Demonstrates ``Composition.phrase_part()`` consuming a section-bound
``"theme"`` part on two channels with contrasting register, window length,
velocity shaping, and harmonic ``fit``, staying silent during the unbound
``"break"`` section.

Renders 16 bars to ``10_comp_phrase_part.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

UPPER_CHANNEL = 1
LOWER_CHANNEL = 2
CHORD_CHANNEL = 3

BAR1 = subsequence.Motif.generate(
	rhythm=[0, 1, 2, 3], scale="minor", contour="ascending",
	durations=0.5, seed=88,
)
THEME_PHRASE = BAR1 + BAR1.transpose(steps=2)

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=88)
composition.form([
	subsequence.Section("verse", 8, energy=0.55),
	subsequence.Section("break", 4, energy=0.3),
	subsequence.Section("chorus", 4, energy=0.9),
], at_end="stop")
composition.section_chords("verse", subsequence.Progression.generate(style="aeolian_minor", bars=4, seed=88).with_rhythm([4.0]))
composition.section_chords("break", subsequence.Progression.generate(style="aeolian_minor", bars=2, seed=89).with_rhythm([2.0]))
composition.section_chords("chorus", subsequence.Progression.generate(style="aeolian_minor", bars=4, cadence="strong", seed=90).with_rhythm([3.0, 2.0, 1.0, 2.0]))
composition.section_motifs("verse", THEME_PHRASE, part="theme")
composition.section_motifs("chorus", THEME_PHRASE.reverse(), part="theme")

composition.phrase_part(channel=UPPER_CHANNEL, part="theme", root=72, bars=1, velocity=(78, 94), fit=0.0)
composition.phrase_part(channel=LOWER_CHANNEL, part="theme", root=48, bars=2, velocity=(66, 98), fit=1.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain gentle E-minor harmony shaped by p.energy across all sections."""

	vel = round(38 + 26 * p.energy)
	# All chord changes fall on whole beats. Legato follows the next attack.
	previous = None
	for beat in range(int(p.bar_beats)):
		active = p.harmony.chord_at(beat) or chord
		if active != previous:
			p.chord(active, root=48, count=3, beat=beat, velocity=(vel - 6, vel + 6), legato=0.92)
			previous = active


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
