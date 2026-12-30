"""Example 05 - inspecting generator metadata with describe_generator().

Looks up the registered ``"euclidean"`` generator via
``subsequence.describe_generator()``, prints its parameters as plain data, and
shows how the returned metadata (required fields, kind, min/max, default)
guides a concrete parameter choice. Runs purely in the terminal with no MIDI
hardware.

Run: ``uv run python examples/composition-inspection/05_describe_generator.py``
Inputs: none.
Expected output: prints the parameter table for ``euclidean`` and explains
one valid parameter choice derived from the metadata.
"""

import subsequence


def main () -> None:

	"""Inspect the euclidean generator metadata and justify a parameter choice."""

	meta = subsequence.describe_generator("euclidean")
	print(f"Generator: {meta['name']}")
	print(f"Summary  : {meta['summary']}")
	print("Parameters:")
	for param in meta["parameters"]:
		req = "required" if param.get("required") else "optional"
		bounds = []
		if "min" in param:
			bounds.append(f"min={param['min']}")
		if "max" in param:
			bounds.append(f"max={param['max']}")
		if "default" in param:
			bounds.append(f"default={param['default']}")
		detail = ", ".join(bounds) if bounds else "no explicit bounds"
		print(f"  - {param['name']:<12s} ({param['kind']}, {req}): {detail}")

	prob = next(p for p in meta["parameters"] if p["name"] == "probability")
	print(
		f"\nParameter choice from metadata: probability={prob['min'] + 0.75 * (prob['max'] - prob['min']):.2f} "
		f"(valid within [{prob['min']}, {prob['max']}], default is {prob['default']})."
	)


if __name__ == "__main__":

	main()
