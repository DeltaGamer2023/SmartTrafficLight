
import csv
from pathlib import Path


FIELDS = [
    "timestamp",
    "vehicle_id",
    "license_plate",
    "lane",
    "vehicle_type",
    "speed_kmh",
    "light_state",
    "violation"
]


class EventLogger:
    """
    Every crossing -> crossings.csv.

    Every flush:
        - Violations are appended to violations.csv (permanent).
        - crossings.csv is cleared (header only).
    """

    def __init__(self, out_dir):
        self.dir = Path(out_dir)
        self.dir.mkdir(parents=True, exist_ok=True)

        self.crossings = self.dir / "crossings.csv"
        self.violations = self.dir / "violations.csv"

        self._reset_crossings()

        if not self.violations.exists():
            with open(self.violations, "w", newline="") as f:
                csv.DictWriter(f, FIELDS).writeheader()

    def _reset_crossings(self):
        with open(self.crossings, "w", newline="") as f:
            csv.DictWriter(f, FIELDS).writeheader()

    def log_crossing(self, row: dict):
        with open(self.crossings, "a", newline="") as f:
            csv.DictWriter(f, FIELDS).writerow(row)

    def flush(self):
        """Returns (crossings_processed, violations_saved)."""

        with open(self.crossings, newline="") as f:
            rows = list(csv.DictReader(f))

        bad = [
            row for row in rows
            if row["violation"] == "True"
        ]

        if bad:
            with open(self.violations, "a", newline="") as f:
                csv.DictWriter(f, FIELDS).writerows(bad)

        self._reset_crossings()

        return len(rows), len(bad)
