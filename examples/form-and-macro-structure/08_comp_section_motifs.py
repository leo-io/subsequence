"""Didactic example 08 - comp.section_motifs per-section thematic bindings.

Demonstrates ``Composition.section_motifs(section_name, value, part=None)``
binding default and named parts (``"lead"``, ``"bass"``) in ``"verse"`` and
replacing ``"lead"`` with a two-bar ``Phrase`` in ``"chorus"``.

Renders 16 bars to ``08_comp_section_motifs.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2
DEFAULT_CHANNEL = 3

VERSE_DEFAULT = subsequence.Motif.generate(
	rhythm=[0, 2], velocities=68, durations=0.8, seed=1,
)

VERSE_LEAD = subsequence.Motif.generate(
	rhythm=[0, 1, 2, 3], contour="arch",
	velocities=(78, 88), durations=0.5, seed=2,
)

VERSE_BASS = subsequence.Motif.generate(
	rhythm=[0, 2], pins={1: 1},
	velocities=(84, 92), durations=1.5, seed=3,
)

CHORUS_LEAD = VERSE_LEAD.transpose(steps=2) + VERSE_LEAD.transpose(steps=3)

composition = subsequence.Composition(bpm=120, key="C", scale="ionian", seed=66)
composition.form([
	subsequence.Section("verse", 8),
	subsequence.Section("chorus", 8),
], at_end="stop")
composition.section_chords("verse", ["I", "vi", "IV", "V"])
composition.section_chords("chorus", ["IV", "V", "I", "vi"])
composition.section_motifs("verse", VERSE_DEFAULT)
composition.section_motifs("verse", VERSE_LEAD, part="lead")
composition.section_motifs("verse", VERSE_BASS, part="bass")
composition.section_motifs("chorus", CHORUS_LEAD, part="lead")


composition.phrase_part(channel=LEAD_CHANNEL, part="lead", root=60, fit=0.0)
composition.phrase_part(channel=BASS_CHANNEL, part="bass", root=36, fit=1.0)
composition.phrase_part(channel=DEFAULT_CHANNEL, root=72, fit=0.5)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
