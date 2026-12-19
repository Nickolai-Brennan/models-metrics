"""GolfDB+ Bounce-Back Rate v1.0.0. Standard library only."""
import argparse
import csv
import json
from collections import defaultdict, Counter
from datetime import date
from fractions import Fraction

MIN_ROUNDS = 20
MIN_RATING_OPPORTUNITIES = 20

FIELDS = ("tour", "season", "event_id", "player_id", "round_number",
          "round_date", "play_order", "hole_number", "par", "strokes", "round_status")


def parse_int(value):
    """Reject fractional values and booleans rather than silently truncating."""
    if type(value) is int:
        return value
    if isinstance(value, str) and value.isascii() and value.isdecimal():
        return int(value)
    raise ValueError("Expected an integer score or identifier")


def calculate(rows, season, as_of, tour="PGA"):
    """Compute a single as-of snapshot; source must supply official finalized scores."""
    cutoff = date.fromisoformat(as_of)
    rounds = defaultdict(dict)
    meta = {}
    for row in rows:
        if any(k not in row or row[k] is None for k in FIELDS):
            raise ValueError("Missing required column")
        if row["tour"] != tour or parse_int(row["season"]) != season:
            continue
        completed_date = date.fromisoformat(row["round_date"])
        if completed_date > cutoff:
            continue
        event, player = row["event_id"].strip(), row["player_id"].strip()
        rn, seq, hole = (parse_int(row[k]) for k in ("round_number", "play_order", "hole_number"))
        par, strokes = parse_int(row["par"]), parse_int(row["strokes"])
        status = row["round_status"]
        if not event or not player or rn < 1 or not 1 <= seq <= 18 or not 1 <= hole <= 18:
            raise ValueError("Invalid identifier or position")
        if not 3 <= par <= 6 or strokes < 1 or status not in {"complete", "incomplete"}:
            raise ValueError("Invalid par, strokes or round status")
        key = (event, player, rn)
        signature = (completed_date, status)
        if key in meta and meta[key] != signature:
            raise ValueError("Conflicting round metadata")
        meta[key] = signature
        if seq in rounds[key]:
            raise ValueError("Duplicate player-round play_order")
        rounds[key][seq] = (hole, strokes - par)

    stats = defaultdict(lambda: {"completed_rounds": 0, "excluded_rounds": 0,
                                 "opportunities": 0, "successes": 0})
    for key, values in rounds.items():
        s = stats[key[1]]
        # Incomplete rounds cannot contribute, even when there are some valid pairs.
        if len(values) != 18 or meta[key][1] != "complete":
            s["excluded_rounds"] += 1
            continue
        ordered = [values[i] for i in range(1, 19)]
        holes = [h for h, _ in ordered]
        if len(set(holes)) != 18 or any(b != a % 18 + 1 for a, b in zip(holes, holes[1:])):
            raise ValueError("Invalid physical hole sequence; use actual playing order")
        s["completed_rounds"] += 1
        for (_, previous), (_, current) in zip(ordered, ordered[1:]):
            if previous > 0:
                s["opportunities"] += 1
                s["successes"] += current < 0

    # Keep ratios exact for comparisons and tie handling.
    eligible = {}
    for player, s in stats.items():
        if s["completed_rounds"] >= MIN_ROUNDS and s["opportunities"]:
            ratio = Fraction(s["successes"], s["opportunities"])
            s["bounce_back_pct"] = float(100 * ratio)
            if s["opportunities"] >= MIN_RATING_OPPORTUNITIES:
                eligible[player] = ratio
        else:
            s["bounce_back_pct"] = None
        s["bounce_back_rating"] = None

    # Average tied positions on an endpoint-normalized cohort rank. O(P log P).
    counts = Counter(eligible.values())
    n, lower, ratings = len(eligible), 0, {}
    if n >= 2:
        for rate, count in sorted(counts.items()):
            ratings[rate] = float(Fraction(100 * (2 * lower + count - 1), 2 * (n - 1)))
            lower += count
        for player, rate in eligible.items():
            stats[player]["bounce_back_rating"] = ratings[rate]

    return {"metric_version": "1.0.0", "tour": tour, "season": season, "as_of": as_of,
            "rating_cohort_size": n,
            "players": [{"player_id": p, **stats[p]} for p in sorted(stats)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--season", type=int, required=True)
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--tour", default="PGA")
    args = parser.parse_args()
    try:
        with open(args.csv_file, newline="", encoding="utf-8") as handle:
            result = calculate(csv.DictReader(handle), args.season, args.as_of, args.tour)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"Input error: {error}\n")


if __name__ == "__main__":
    main()
