"""Generate a fully synthetic 20-round season for five hypothetical players."""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "implementation"))
from bounce_back import FIELDS


def fixture():
    # Each round has two bogey opportunities; A converts 2, B/C 1, D 0.
    # E plays 19 rounds and must not receive a metric or rating.
    for player, wins, count in [("A", 2, 20), ("B", 1, 20), ("C", 1, 20),
                                ("D", 0, 20), ("E", 2, 19)]:
        for i in range(count):
            start = 10 if i % 2 else 1
            scores = {1: 5, 2: 3 if wins >= 1 else 4, 4: 6,
                      5: 3 if wins >= 2 else 4, 18: 5}
            for position in range(1, 19):
                yield dict(tour="PGA", season="2026", event_id=f"F{i//4+1}",
                           player_id=player, round_number=i%4+1,
                           round_date=str(date(2026, 1, 1)+timedelta(days=i)),
                           play_order=position, hole_number=(start+position-2)%18+1,
                           par=4, strokes=scores.get(position, 4), round_status="complete")


if __name__ == "__main__":
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(fixture())
