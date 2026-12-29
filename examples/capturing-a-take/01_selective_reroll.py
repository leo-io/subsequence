"""Guide exercise D - selective reroll locking drums while varying melody.

Renders a seeded baseline take (``seed=42``) and a second take where the
drum pattern keeps its own fixed seed (``drums_seed=42``) while the melody
takes a new seed (``melody_seed=99``). Comparing the two MIDI files by
channel confirms that drums are identical while the melody changes.

Run: ``uv run python examples/capturing-a-take/01_selective_reroll.py``
Inputs: none.
Expected output: renders the baseline take to ``01_selective_reroll.mid`` and
prints a per-channel comparison against the rerolled take.
"""

import pathlib

import mido

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
MARKOV_TRANSITIONS = {
	"E": [("G", 3), ("A", 2), ("B", 2), ("D", 1)],
	"G": [("E", 2), ("A", 3), ("B", 2)],
	"A": [("G", 2), ("B", 3), ("E", 1)],
	"B": [("E", 3), ("D", 2), ("G", 1)],
	"D": [("E", 3), ("B", 2), ("G", 1)],
}
MARKOV_PITCHES = {"E": 64, "G": 67, "A": 69, "B": 71, "D": 74}


def _build_take (drums_seed: int, melody_seed: int) -> subsequence.Composition:

	"""Build a composition with independent fixed seeds for drums and melody."""

	comp = subsequence.Composition(bpm=120, key="E", scale="minor", seed=drums_seed)
	comp.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)

	@comp.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
	def drums (p: subsequence.PatternBuilder) -> None:

		"""Locked drum groove reproducible across rerolls."""

		p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(94, 106), duration=0.2, seed=drums_seed)
		p.euclidean("snare_1", 5, velocity=(74, 90), duration=0.14, seed=drums_seed)

	@comp.pattern(channel=1, beats=4)
	def melody (p: subsequence.PatternBuilder) -> None:

		"""Probabilistic melody line rerolled with melody_seed."""

		p.markov(
			MARKOV_TRANSITIONS,
			MARKOV_PITCHES,
			spacing=0.5,
			start="E",
			seed=melody_seed + p.cycle,
			velocity=(70, 96),
			duration=0.35,
		)

	return comp


composition = _build_take(drums_seed=42, melody_seed=42)
reroll_composition = _build_take(drums_seed=42, melody_seed=99)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
	midi_path = pathlib.Path(OUTPUT_MIDI)
	if midi_path.exists():
		reroll_path = midi_path.with_name("01_selective_reroll_take2.mid")
		reroll_composition.render(bars=8, filename=str(reroll_path), split_channels=False)

		def _events_by_channel (path: pathlib.Path, channel: int) -> list:

			midi = mido.MidiFile(str(path))
			out = []
			for track in midi.tracks:
				tick = 0
				for msg in track:
					tick += msg.time
					if msg.type == "note_on" and msg.velocity > 0 and (msg.channel + 1) == channel:
						out.append((tick, msg.note, msg.velocity))
			return out

		drums_same = _events_by_channel(midi_path, 10) == _events_by_channel(reroll_path, 10)
		melody_changed = _events_by_channel(midi_path, 1) != _events_by_channel(reroll_path, 1)
		print(f"Drums identical: {drums_same} | Melody changed: {melody_changed}")
