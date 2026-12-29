"""Guide exercise A - section-driven tempo transitions across a 24-bar form.

Uses ``composition.on_section()`` and ``composition.target_bpm()`` to
accelerate smoothly from 120 to 126 BPM during the eight-bar ``build`` and
relax back to 120 BPM during the four-bar ``outro``.

Run: ``uv run python examples/global-modulation/05_section_tempo.py``
Inputs: none.
Expected output: renders 24 bars to ``05_section_tempo.mid`` and prints the
rendered MIDI tempo map.
"""

import pathlib
import typing

import mido

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)
composition.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)
composition.form(
	sections=[
		subsequence.Section("intro", bars=4),
		subsequence.Section("build", bars=8),
		subsequence.Section("drop", bars=8),
		subsequence.Section("outro", bars=4),
	],
)


def handle_section (section: typing.Optional[subsequence.Section]) -> None:

	"""Ramp tempo up across the build and return to baseline in the outro."""

	if section is None:
		return

	if section.name == "build":
		composition.target_bpm(126, bars=8, shape="linear")
	elif section.name == "outro":
		composition.target_bpm(120, bars=4, shape="linear")


composition.on_section(handle_section)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def drums (p: subsequence.PatternBuilder) -> None:

	"""Provide a clear pulse so the tempo acceleration and return are audible."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(90, 102), duration=0.2)
	if p.section and p.section.name in ("build", "drop"):
		p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(56, 70), duration=0.1)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain E minor harmony beneath the changing tempo."""

	p.chord(chord, root=64, count=3, velocity=(60, 72), legato=0.95)


if __name__ == "__main__":

	composition.render(bars=24, filename=OUTPUT_MIDI, split_channels=False)
	midi_path = pathlib.Path(OUTPUT_MIDI)
	if midi_path.exists():
		midi = mido.MidiFile(str(midi_path))
		tempos = [
			round(mido.tempo2bpm(msg.tempo), 2)
			for track in midi.tracks
			for msg in track
			if msg.type == "set_tempo"
		]
		print(f"Tempo map ({len(tempos)} changes): {tempos[:8]} ... {tempos[-4:]}")
