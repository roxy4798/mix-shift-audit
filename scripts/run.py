"""Audit changes in binary outcome rates across two stratified cohorts."""

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_STRATA = 128
MAX_COUNT = 10**12


def object_from_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def parse_period(rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_STRATA:
        raise ValueError("each period requires 1 to 128 strata")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"stratum", "events", "trials"}:
            raise ValueError("each row requires stratum, events and trials")
        key = row["stratum"]
        if not isinstance(key, str) or not key.strip() or len(key) > 120:
            raise ValueError(
                "stratum requires a nonblank label of at most 120 characters"
            )
        if key in result:
            raise ValueError("duplicate stratum within period")
        events, trials = row["events"], row["trials"]
        if type(events) is not int or type(trials) is not int:
            raise ValueError("events and trials must be integers")
        if not 0 <= events <= trials <= MAX_COUNT or trials == 0:
            raise ValueError("require 0 <= events <= trials, with 1 to 10^12 trials")
        result[key] = (events, trials)
    return result


def counts(period, keys):
    return tuple(sum(period[key][i] for key in keys) for i in (0, 1))


def sign(number):
    return int(number > 0) - int(number < 0)


def audit(data):
    if not isinstance(data, dict) or set(data) != {"before", "after"}:
        raise ValueError("input requires two periods named before and after")
    before, after = (parse_period(data[key]) for key in ("before", "after"))
    common = sorted(before.keys() & after.keys())
    totals = [counts(p, p) for p in (before, after)]
    rates = [Fraction(*total) for total in totals]
    delta = rates[1] - rates[0]
    overlap = [counts(p, common) for p in (before, after)]
    result = {
        "pooled": {
            "before": str(rates[0]),
            "after": str(rates[1]),
            "change": str(delta),
        },
        "only_before": sorted(before.keys() - after.keys()),
        "only_after": sorted(after.keys() - before.keys()),
        "coverage": {
            key: str(Fraction(part[1], total[1]))
            for key, part, total in zip(("before", "after"), overlap, totals)
        },
        "common": None,
    }
    if not common:
        return result
    standardized = [Fraction(0), Fraction(0)]
    composition = Fraction(0)
    strata = []
    for key in common:
        a, b = before[key], after[key]
        ra, rb = Fraction(*a), Fraction(*b)
        wa, wb = Fraction(a[1], overlap[0][1]), Fraction(b[1], overlap[1][1])
        reference = (wa + wb) / 2
        standardized[0] += reference * ra
        standardized[1] += reference * rb
        mix = (wb - wa) * (ra + rb) / 2
        composition += mix
        strata.append(
            {
                "stratum": key,
                "reference_weight": str(reference),
                "rate_change": str(rb - ra),
                "within_contribution": str(reference * (rb - ra)),
                "mix_contribution": str(mix),
            }
        )
    within = standardized[1] - standardized[0]
    observed = Fraction(*overlap[1]) - Fraction(*overlap[0])
    # Keep ratios exact while computing. The serialized fractions remain auditable.
    result["common"] = {
        "pooled_change": str(observed),
        "standardized_before": str(standardized[0]),
        "standardized_after": str(standardized[1]),
        "within_change": str(within),
        "mix_change": str(composition),
        "residual": str(observed - within - composition),
        "reversal": sign(observed) * sign(within) == -1,
        "strata": strata,
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON cohort counts")
    args = parser.parse_args()
    try:
        if not args.input.is_file():
            raise ValueError("input must be a regular file")
        with args.input.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("input exceeds 1 MiB")
        result = audit(
            json.loads(raw.decode("utf-8"), object_pairs_hook=object_from_pairs)
        )
        result["input_sha256"] = hashlib.sha256(raw).hexdigest()
        body = json.dumps(result, sort_keys=True, indent=2, allow_nan=False)
    except (ValueError, OSError, RecursionError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    print(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
