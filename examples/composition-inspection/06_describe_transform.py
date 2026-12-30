"""Example 06 - inspecting transform metadata with describe_transform().

Looks up the registered ``"thin"`` transform via
``subsequence.describe_transform()``, prints its parameter metadata, and
explains a valid ``strategy`` and ``amount`` setting taken directly from the
returned choices and bounds. Runs purely in the terminal with no MIDI
hardware.

Run: ``uv run python examples/composition-inspection/06_describe_transform.py``
Inputs: none.
Expected output: prints the parameter table for ``thin`` and explains one
valid setting derived from the returned metadata.
"""

import subsequence


def main () -> None:

	"""Inspect the thin transform metadata and explain a valid setting."""

	meta = subsequence.describe_transform("thin")
	print(f"Transform: {meta['name']}")
	print(f"Summary  : {meta['summary']}")
	print("Parameters:")
	for param in meta["parameters"]:
		extra = ""
		if "options" in param:
			values = [opt["value"] for opt in param["options"]]
			extra = f"options={values}"
		elif "min" in param or "max" in param:
			extra = f"range=[{param.get('min')}, {param.get('max')}]"
		default = param.get("default")
		print(f"  - {param['name']:<10s} ({param['kind']}, default={default}): {extra}")

	strategy = next(p for p in meta["parameters"] if p["name"] == "strategy")
	amount = next(p for p in meta["parameters"] if p["name"] == "amount")
	chosen_strategy = next(opt["value"] for opt in strategy["options"] if opt["value"] == "offbeat")
	chosen_amount = amount["min"] + (amount["max"] - amount["min"]) / 4
	print(
		f"\nValid setting from metadata: p.thin(strategy={chosen_strategy!r}, amount={chosen_amount}) - "
		f"removes 25% of offbeat hits while keeping downbeats intact."
	)


if __name__ == "__main__":

	main()
