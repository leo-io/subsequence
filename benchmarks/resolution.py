"""Offline render cost at each internal resolution.

Renders a set of workloads to a .mid file at each resolution and reports, per
workload and resolution, the median of several runs:

- wall time and CPU time of the render
- peak memory allocated during it (tracemalloc, in a run of its own: tracing
  every allocation slows a render several times over, so the timed runs
  are not traced)
- scheduler points: how many pulses the clock actually stopped at (the
  pulse count, on versions that visit every pulse)
- MIDI events recorded, and events per second of CPU

Usage:
    uv run python benchmarks/resolution.py [--ppqn 24,96,480,960,1920] [--runs 3]
                                           [--workload NAME ...] [--json FILE]

Run it from another checkout to compare versions, with that checkout first on
the import path:

    PYTHONPATH=/path/to/other/checkout python benchmarks/resolution.py

A version that predates ``Composition(ppqn=...)`` is measured once, at its own
fixed resolution, and reported as ``native``.
"""

import argparse
import inspect
import json
import logging
import os
import statistics
import sys
import tempfile
import time
import tracemalloc
import typing

logging.disable(logging.WARNING)

import mido

import subsequence
import subsequence.groove


class _NullPort:

	"""A MIDI output that discards everything: the render opens no real port, but play() paths might."""

	def send (self, message: typing.Any) -> None:
		pass

	def close (self) -> None:
		pass

	def panic (self) -> None:
		pass

	def reset (self) -> None:
		pass


mido.get_output_names = lambda: ["Null"]  # type: ignore[assignment]
mido.open_output = lambda *args, **kwargs: _NullPort()  # type: ignore[assignment]


def _composition (resolution: typing.Dict[str, int]) -> subsequence.Composition:

	return subsequence.Composition(output_device="Null", bpm=120, key="C", seed=3, record=True, **resolution)


def sparse (resolution: typing.Dict[str, int]) -> typing.Tuple[subsequence.Composition, int]:

	"""One note a bar on one channel."""

	composition = _composition(resolution)

	@composition.pattern(channel=1, beats=4)
	def pulse (p: typing.Any) -> None:
		p.note(60, beat=0, duration=1)

	return composition, 64


def dense (resolution: typing.Dict[str, int]) -> typing.Tuple[subsequence.Composition, int]:

	"""Eight channels of sixteenths, swung and humanised, plus a strummed chord part."""

	composition = _composition(resolution)
	composition.harmony(style="aeolian_minor", cycle_beats=4)

	for channel in range(1, 9):

		def part (p: typing.Any, channel: int = channel) -> None:
			p.hit_steps(36 + channel, range(16), velocity=(60, 100), probability=0.85)
			p.swing(57)
			p.randomize(timing=0.02, velocity=0.1)

		part.__name__ = f"part{channel}"
		composition.pattern(channel=channel, beats=4)(part)

	@composition.pattern(channel=9, beats=4)
	def chords (p: typing.Any, chord: typing.Any) -> None:
		p.strum(chord, root=60, spacing=0.03, beat=0)
		p.arpeggio(chord.tones(root=72, count=6), spacing=1 / 6)

	return composition, 32


def automation (resolution: typing.Dict[str, int]) -> typing.Tuple[subsequence.Composition, int]:

	"""Four controller sweeps and a pitch bend ramp running all the time."""

	composition = _composition(resolution)

	for index in range(4):

		def sweep (p: typing.Any, index: int = index) -> None:
			p.note(48 + index, beat=0, duration=4)
			p.cc_ramp(70 + index, 0, 127, beat_start=0, beat_end=4, shape="ease_in_out")
			p.pitch_bend_ramp(-0.5, 0.5, beat_start=0, beat_end=4)

		sweep.__name__ = f"sweep{index}"
		composition.pattern(channel=index + 1, beats=4)(sweep)

	return composition, 32


def rebuilds (resolution: typing.Dict[str, int]) -> typing.Tuple[subsequence.Composition, int]:

	"""Sixteen quarter-beat parts, so something rebuilds on every sixteenth."""

	composition = _composition(resolution)

	for index in range(16):

		def blip (p: typing.Any, index: int = index) -> None:
			if p.rng.random() < 0.5:
				p.note(60 + index, beat=0, duration=0.1)

		blip.__name__ = f"blip{index}"
		composition.pattern(channel=(index % 8) + 1, beats=0.25, reschedule_lookahead=0.25)(blip)

	return composition, 16


def groove (resolution: typing.Dict[str, int]) -> typing.Tuple[subsequence.Composition, int]:

	"""A grooved bass line with legato and a tempo ramp."""

	composition = _composition(resolution)
	composition.harmony(style="aeolian_minor", cycle_beats=4)

	@composition.pattern(channel=2, beats=4)
	def bass (p: typing.Any, chord: typing.Any) -> None:
		root = chord.root_note(36)
		p.sequence(steps=range(0, 16, 2), pitches=[root, root + 12, root + 7, root], grid=16)
		p.groove(subsequence.groove.Groove(grid=0.25, offsets=[0.0, 0.013, -0.007, 0.021]))
		p.legato(0.9)

	composition.target_bpm(140, bars=16)

	return composition, 32


def long (resolution: typing.Dict[str, int]) -> typing.Tuple[subsequence.Composition, int]:

	"""The dense workload for 256 bars."""

	composition, _ = dense(resolution)

	return composition, 256


WORKLOADS: typing.Dict[str, typing.Callable[[typing.Dict[str, int]], typing.Tuple[subsequence.Composition, int]]] = {
	"sparse": sparse,
	"dense": dense,
	"automation": automation,
	"rebuilds": rebuilds,
	"groove": groove,
	"long": long,
}


def _accepts_ppqn () -> bool:

	return "ppqn" in inspect.signature(subsequence.Composition.__init__).parameters


def _peak_mib (build: typing.Callable[[typing.Dict[str, int]], typing.Tuple[subsequence.Composition, int]], resolution: typing.Dict[str, int]) -> float:

	"""Peak memory allocated by one render, traced on its own."""

	composition, bars = build(resolution)

	with tempfile.TemporaryDirectory() as folder:
		tracemalloc.start()
		composition.render(bars=bars, filename=os.path.join(folder, "bench.mid"))
		_, peak = tracemalloc.get_traced_memory()
		tracemalloc.stop()

	return peak / (1024 * 1024)


def _measure (build: typing.Callable[[typing.Dict[str, int]], typing.Tuple[subsequence.Composition, int]], resolution: typing.Dict[str, int]) -> typing.Dict[str, float]:

	composition, bars = build(resolution)

	with tempfile.TemporaryDirectory() as folder:

		wall = time.perf_counter()
		cpu = time.process_time()

		composition.render(bars=bars, filename=os.path.join(folder, "bench.mid"))

		cpu = time.process_time() - cpu
		wall = time.perf_counter() - wall

	sequencer = composition._sequencer
	events = len(sequencer.recorded_events)
	points = getattr(sequencer, "_points_played", sequencer.pulse_count)

	return {
		"bars": bars,
		"wall_s": wall,
		"cpu_s": cpu,
		"points": points,
		"pulses": sequencer.pulse_count,
		"events": events,
		"events_per_cpu_s": events / cpu if cpu > 0 else 0.0,
	}


def main () -> None:

	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	parser.add_argument("--ppqn", type=str, default="24,96,480,960,1920", help="Comma-separated resolutions")
	parser.add_argument("--runs", type=int, default=3, help="Runs per measurement; the median is reported")
	parser.add_argument("--workload", nargs="*", default=list(WORKLOADS), choices=list(WORKLOADS))
	parser.add_argument("--json", type=str, default=None, help="Also write the results to this JSON file")
	args = parser.parse_args()

	if _accepts_ppqn():
		resolutions: typing.List[typing.Tuple[str, typing.Dict[str, int]]] = [(value, {"ppqn": int(value)}) for value in args.ppqn.split(",")]
	else:
		resolutions = [("native", {})]

	print(f"subsequence from {os.path.dirname(subsequence.__file__)}")
	print(f"Python {sys.version.split()[0]}, median of {args.runs} runs\n")
	print(f"{'workload':<11} {'ppqn':>6} {'bars':>5} {'wall s':>8} {'cpu s':>8} {'peak MiB':>9} {'points':>8} {'pulses':>9} {'events':>7} {'ev/cpu s':>9}")

	results = []

	for name in args.workload:
		for label, resolution in resolutions:

			runs = [_measure(WORKLOADS[name], resolution) for _ in range(args.runs)]
			row = {key: statistics.median(run[key] for run in runs) for key in runs[0]}
			row["peak_mib"] = _peak_mib(WORKLOADS[name], resolution)
			row_out = {"workload": name, "ppqn": label, **row}
			results.append(row_out)

			print(
				f"{name:<11} {label:>6} {int(row['bars']):>5} {row['wall_s']:>8.3f} {row['cpu_s']:>8.3f} "
				f"{row['peak_mib']:>9.2f} {int(row['points']):>8} {int(row['pulses']):>9} {int(row['events']):>7} "
				f"{row['events_per_cpu_s']:>9.0f}"
			)

	if args.json:
		with open(args.json, "w") as handle:
			json.dump(results, handle, indent=1)


if __name__ == "__main__":
	main()
