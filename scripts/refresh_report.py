"""Distinguish critical market-data failures from unavailable optional sources."""
import json
from pathlib import Path

CORE = {"holders", "trades"}
OPTIONAL = {"burns", "zeroBurns", "rates", "pools", "identity", "badges", "domains",
            "fragmentNumbers", "serviceRegistry", "tradeHistory", "vesting", "staking"}


def classify(snapshot):
    errors = set(snapshot.get("errors", []))
    # Never turn a missing core section or an unknown failure into a success.
    errors.update(key for key in CORE if not snapshot.get(key, {}).get("asOf"))
    for key in CORE:
        as_of = snapshot.get(key, {}).get("asOf")
        if as_of and snapshot.get("updated", 0) - as_of > 7200:
            errors.add(key)
    return sorted(errors - OPTIONAL), sorted(errors & OPTIONAL)


def main():
    snapshot = json.loads(Path("data/snapshot.json").read_text())
    critical, optional = classify(snapshot)
    if optional:
        print("::warning::Optional sources unavailable; verified prior data retained where available: " + ", ".join(optional))
    if critical:
        print("::error::Critical sources unavailable or stale: " + ", ".join(critical))
    else:
        print("Core sources verified; optional source status recorded in snapshot.json.")
    return int(bool(critical))


if __name__ == "__main__":
    raise SystemExit(main())
