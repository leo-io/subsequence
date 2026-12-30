"""Didactic example 03 - composition.form_freeze non-destructive graph capture.

Demonstrates ``Composition.form_freeze(sections=4)`` capturing a deterministic
section sequence from a weighted graph form without advancing the live graph
RNG state. Use the captured section lengths to set the render duration.

Run: ``uv run python examples/form-and-macro-structure/03_comp_form_freeze.py``
Inputs: none.
Expected output: displays the frozen plan and renders 16 bars to ``03_comp_form_freeze.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

GRAPH = {
	"intro": (4, [("verse", 1)]),
	"verse": (4, [("chorus", 3), ("bridge", 1)]),
	"chorus": (4, [("verse", 2), ("bridge", 1)]),
	"bridge": (4, [("chorus", 1)]),
}

MOTIF = subsequence.Motif.generate(
	rhythm=subsequence.Motif.euclidean(5, 8, pitch=1, length=4.0).onsets(),
	scale="minor",
	contour="arch",
	durations=0.55,
	seed=99,
)

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=99)
composition.form(GRAPH, start="intro")

FROZEN_FORM = composition.form_freeze(sections=4)

SECTION_PROGRESSIONS = {}
for idx, sec in enumerate(FROZEN_FORM.sections):
	if sec.name not in SECTION_PROGRESSIONS:
		cadence = "strong" if sec.name == "chorus" else "open"
		prog = subsequence.Progression.generate(
			style="aeolian_minor",
			bars=sec.bars,
			cadence=cadence,
			seed=99 + idx,
		)
		SECTION_PROGRESSIONS[sec.name] = prog
		composition.section_chords(sec.name, prog)
for idx, (name, (bars, _)) in enumerate(GRAPH.items()):
	if name not in SECTION_PROGRESSIONS:
		prog = subsequence.Progression.generate(style="aeolian_minor", bars=bars, cadence="open", seed=150 + idx)
		SECTION_PROGRESSIONS[name] = prog
		composition.section_chords(name, prog)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p):

	"""Play the five-note Euclidean motif over the current section."""

	p.motif(MOTIF, root=60, velocity=(70, 88), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain warm A-minor chords for each section."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(52, 68), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar and anticipate the next chord with an approach note."""

	root = chord.bass_note(48, octave_offset=-1)
	p.note(root, beat=0.0, duration=2.4, velocity=(80, 92))
	next_chord = p.harmony.next_chord if p.harmony is not None and p.harmony.next_chord is not None else chord
	next_root = next_chord.bass_note(48, octave_offset=-1)
	approach = next_root - 1 if next_root >= root else next_root + 1
	p.note(approach, beat=3.5, duration=0.45, velocity=(70, 82))


if __name__ == "__main__":

	print(FROZEN_FORM.describe())
	composition.render(bars=FROZEN_FORM.bars, filename=OUTPUT_MIDI, split_channels=False)
