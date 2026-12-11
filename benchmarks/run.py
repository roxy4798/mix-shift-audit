"""Compare directional conclusions on a fully enumerated two-stratum design."""

import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from run import audit


def cohort(first, rates):
    return [
        {"stratum": k, "events": int(n * r), "trials": n}
        for k, n, r in zip(("A", "B"), (first, 100 - first), rates)
    ]


def main():
    rates = [Fraction(i, 5) for i in range(5)]
    cases = baseline = correct = 0
    for first, second, ra, rb, step in itertools.product(
        [10, 50, 90], [10, 50, 90], rates, rates, [0, Fraction(1, 5)]
    ):
        a, b = cohort(first, (ra, rb)), cohort(second, (ra + step, rb + step))
        result = audit({"before": a, "after": b})
        difference = Fraction(result["pooled"]["change"])
        cases += 1
        baseline += (difference > 0) - (difference < 0) == int(step > 0)
        correct += Fraction(result["common"]["within_change"]) == step
    print(
        json.dumps(
            {
                "cases": cases,
                "pooled_direction_correct": baseline,
                "exact_within_change_correct": correct,
            }
        )
    )
    return int(correct != cases)


if __name__ == "__main__":
    raise SystemExit(main())
