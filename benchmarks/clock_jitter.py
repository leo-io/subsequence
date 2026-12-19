"""MIDI clock jitter benchmark.

Runs the sequencer timing loop for a configurable number of bars and measures
how late each wake of the clock is against its ideal scheduled time.  At 24
PPQN the clock wakes on every pulse; at a finer resolution it wakes only when
something is due, at least ``wake_ppqn`` (24) times a beat, so the samples are
wakes, not pulses.

Usage:
    python benchmarks/clock_jitter.py [--bpm BPM] [--bars N] [--no-spin-wait]
                                      [--device DEVICE_NAME] [--compare]
                                      [--sweep START:STOP:STEP] [--default-loop]
                                      [--ppqn N]

Options:
    --bpm BPM           Tempo in BPM (default: 120)
    --bars N            Number of bars to measure (default: 32)
    --no-spin-wait      Disable hybrid sleep+spin (use pure asyncio.sleep)
    --device NAME       MIDI output device name (default: auto-select)
    --compare           Run both modes and print a side-by-side comparison
    --sweep START:STOP:STEP
                        Measure every tempo in the range (inclusive), one line
                        each.  How late a pulse runs depends on the tempo, so a
                        single tempo can look clean while its neighbours do not.
    --default-loop      Run on asyncio's default event loop instead of the one
                        Composition.play() uses, to compare the two.
    --ppqn N            Internal resolution to run the clock at.  Left out, the
                        sequencer's own default is used, so the script also
                        runs against versions that predate the option.
"""

import argparse
import asyncio
import logging
import statistics
import sys
import time
import typing

# Suppress sequencer logging during benchmark — we want clean output.
logging.basicConfig(level=logging.ERROR)

import subsequence.sequencer

# ---------------------------------------------------------------------------

BEATS_PER_BAR = 4

# What the last run measured besides jitter, for the report.
_LAST_RUN: typing.Dict[str, float] = {}


def _run_benchmark (
	bpm: float,
	bars: int,
	spin_wait: bool,
	device_name: typing.Optional[str],
	default_loop: bool = False,
	ppqn: typing.Optional[int] = None,
) -> typing.List[float]:

	"""Run the sequencer for *bars* bars and return per-wake jitter (seconds)."""

	jitter_log: typing.List[float] = []
	seconds_per_bar = (60.0 / bpm) * BEATS_PER_BAR
	total_seconds = seconds_per_bar * bars
	resolution = {"ppqn": ppqn} if ppqn is not None else {}

	async def _run () -> None:

		seq = subsequence.sequencer.Sequencer(
			output_device_name = device_name,
			initial_bpm = bpm,
			spin_wait = spin_wait,
			_jitter_log = jitter_log,
			**resolution,
		)
		cpu_began = time.process_time()
		await seq.start()

		# Use shield so that the timeout does NOT cancel seq.task — we want
		# the task to exit cleanly when we set running=False below.
		try:
			await asyncio.wait_for(asyncio.shield(seq.task), timeout=total_seconds + 2.0)  # type: ignore[arg-type]
		except asyncio.TimeoutError:
			pass  # Expected — target duration elapsed.

		# Signal the loop to exit at the next pulse, then wait for it.
		seq.running = False
		if seq.task and not seq.task.done():
			try:
				await asyncio.wait_for(seq.task, timeout=2.0)  # type: ignore[arg-type]
			except (asyncio.TimeoutError, asyncio.CancelledError):
				seq.task.cancel()

		_LAST_RUN["cpu_seconds"] = time.process_time() - cpu_began
		_LAST_RUN["pulses"] = seq.pulse_count
		_LAST_RUN["ppqn"] = getattr(seq, "pulses_per_beat", 24)

		if seq.midi_out:
			seq.midi_out.close()
			seq.midi_out = None

	if default_loop:
		asyncio.run(_run())
	else:
		subsequence.sequencer.run(_run())

	return jitter_log


def _print_report (
	jitter: typing.List[float],
	bpm: float,
	bars: int,
	spin_wait: bool,
	label: str = "",
) -> None:

	if not jitter:
		print("No jitter data collected.")
		return

	ms = [j * 1000 for j in jitter]   # convert to milliseconds
	us = [j * 1e6  for j in jitter]   # and microseconds for tight results

	mean_ms   = statistics.mean(ms)
	median_ms = statistics.median(ms)
	stdev_ms  = statistics.stdev(ms) if len(ms) > 1 else 0.0
	p95_ms    = sorted(ms)[int(len(ms) * 0.95)]
	p99_ms    = sorted(ms)[int(len(ms) * 0.99)]
	max_ms    = max(ms)

	# Non-accumulating drift: difference between first and last jitter samples.
	drift_ms  = ms[-1] - ms[0] if len(ms) > 1 else 0.0

	ppqn = int(_LAST_RUN.get("ppqn", 24))
	seconds_per_pulse = 60.0 / bpm / ppqn
	pulse_interval_ms = seconds_per_pulse * 1000
	beats = _LAST_RUN.get("pulses", 0) / ppqn
	missed = sum(1 for value in ms if value > 1.0)

	mode = "spin-wait ON" if spin_wait else "spin-wait OFF"
	header = f"  {label}  " if label else ""

	print(f"\nClock Jitter Benchmark{header}— {bars} bars at {bpm:.0f} BPM ({mode})")
	print(f"{'─' * 62}")
	print(f"  Wakes measured  : {len(ms)}")
	print(f"  Pulse interval  : {pulse_interval_ms:.3f} ms  ({ppqn} PPQN)")
	if beats:
		print(f"  Wakes per beat  : {len(ms) / beats:>8.2f}")
	print(f"  CPU time        : {_LAST_RUN.get('cpu_seconds', 0.0):>8.3f} s")
	print(f"  Late over 1 ms  : {missed:>8d}")
	print(f"{'─' * 62}")
	print(f"  Mean jitter     : {mean_ms:>8.3f} ms")
	print(f"  Median jitter   : {median_ms:>8.3f} ms")
	print(f"  Std deviation   : {stdev_ms:>8.3f} ms")
	print(f"  P95 jitter      : {p95_ms:>8.3f} ms")
	print(f"  P99 jitter      : {p99_ms:>8.3f} ms")
	print(f"  Max jitter      : {max_ms:>8.3f} ms")
	print(f"  Last - first    : {drift_ms:>+8.3f} ms  (lateness does not accumulate)")
	print(f"{'─' * 62}")

	# Qualitative rating.
	if mean_ms < 0.1:
		rating = "Excellent  (sub-100 μs — tight hardware-class timing)"
	elif mean_ms < 0.5:
		rating = "Very good  (sub-500 μs — well below human perception)"
	elif mean_ms < 2.0:
		rating = "Good       (< 2 ms — at or below human perception threshold)"
	elif mean_ms < 5.0:
		rating = "Fair       (2–5 ms — may affect tight sync with hardware)"
	else:
		rating = "Poor       (> 5 ms — noticeable timing issues likely)"

	print(f"  Rating          : {rating}")
	print()


def _run_sweep (
	sweep: str,
	bars: int,
	spin_wait: bool,
	device_name: typing.Optional[str],
	default_loop: bool,
	ppqn: typing.Optional[int] = None,
) -> None:

	"""Measure each tempo in START:STOP:STEP and print one line per tempo."""

	try:
		start, stop, step = (float(part) for part in sweep.split(":"))
	except ValueError:
		sys.exit(f"--sweep wants START:STOP:STEP, e.g. 60:200:5 (got {sweep!r})")

	if step <= 0 or stop < start:
		sys.exit("--sweep needs a positive STEP and STOP at or above START")

	loop_name = "asyncio default loop" if default_loop else "Composition loop"
	mode = "spin-wait ON" if spin_wait else "spin-wait OFF"

	print(f"\nClock jitter sweep — {bars} bars per tempo ({mode}, {loop_name})")
	print(f"{'─' * 62}")
	print(f"  {'BPM':>5}  {'median':>9}  {'p99':>9}  {'max':>9}  {'over 1 ms':>9}")

	bpm = start

	while bpm <= stop + 1e-9:

		ms = sorted(j * 1000 for j in _run_benchmark(bpm, bars, spin_wait, device_name, default_loop, ppqn))

		if not ms:
			print(f"  {bpm:>5.0f}  no jitter data collected")
		else:
			over = sum(1 for value in ms if value > 1.0)
			print(f"  {bpm:>5.0f}  {statistics.median(ms):>6.3f} ms  {ms[int(len(ms) * 0.99)]:>6.3f} ms  {ms[-1]:>6.3f} ms  {over:>9}")

		bpm += step

	print()


def main () -> None:

	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	parser.add_argument("--bpm",          type=float, default=120,  help="Tempo in BPM (default: 120)")
	parser.add_argument("--bars",         type=int,   default=32,   help="Bars to measure (default: 32)")
	parser.add_argument("--no-spin-wait", action="store_true",       help="Disable spin-wait (use pure asyncio.sleep)")
	parser.add_argument("--device",       type=str,   default=None,  help="MIDI output device name")
	parser.add_argument("--compare",      action="store_true",       help="Run both modes and compare")
	parser.add_argument("--sweep",        type=str,   default=None,  help="Measure every tempo in START:STOP:STEP")
	parser.add_argument("--default-loop", action="store_true",       help="Use asyncio's default event loop")
	parser.add_argument("--ppqn",         type=int,   default=None,  help="Internal resolution (default: the sequencer's)")
	args = parser.parse_args()

	if args.sweep:
		_run_sweep(args.sweep, args.bars, not args.no_spin_wait, args.device, args.default_loop, args.ppqn)

	elif args.compare:
		print("\nRunning with spin-wait ON ...")
		spin_jitter = _run_benchmark(args.bpm, args.bars, spin_wait=True, device_name=args.device, default_loop=args.default_loop, ppqn=args.ppqn)
		_print_report(spin_jitter, args.bpm, args.bars, spin_wait=True, label="[spin-wait ON]")

		print("Running with spin-wait OFF ...")
		pure_jitter = _run_benchmark(args.bpm, args.bars, spin_wait=False, device_name=args.device, default_loop=args.default_loop, ppqn=args.ppqn)
		_print_report(pure_jitter, args.bpm, args.bars, spin_wait=False, label="[spin-wait OFF]")

	else:
		spin = not args.no_spin_wait
		jitter = _run_benchmark(args.bpm, args.bars, spin_wait=spin, device_name=args.device, default_loop=args.default_loop, ppqn=args.ppqn)
		_print_report(jitter, args.bpm, args.bars, spin_wait=spin)


if __name__ == "__main__":
	main()
