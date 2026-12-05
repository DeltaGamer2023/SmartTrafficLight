
import csv
from pathlib import Path


class TrafficLogger:

    def __init__(self):

        # Create the data directory if it doesn't exist
        self.data_dir = Path(__file__).parent / "data"
        self.data_dir.mkdir(exist_ok=True)

        # Define CSV file locations
        self.temporary_file = self.data_dir / "traffic_temporary.csv"
        self.violations_file = self.data_dir / "traffic_violations.csv"

        # Define CSV columns
        self.fieldnames = [
            "license_plate",
            "timestamp",
            "light_state",
            "stopped",
            "violation"
        ]

        # Initialize CSV files
        self.initialize_files()

    def initialize_files(self):

        # Create temporary CSV if necessary
        if not self.temporary_file.exists():
            self.create_csv(self.temporary_file)

        # Create permanent violations CSV if necessary
        if not self.violations_file.exists():
            self.create_csv(self.violations_file)

    def create_csv(self, file_path):

        with open(file_path, "w", newline="") as file:

            writer = csv.DictWriter(
                file,
                fieldnames=self.fieldnames
            )

            writer.writeheader()

    def log_vehicle(self, vehicle):

        # Prepare vehicle information
        record = {
            "license_plate": vehicle.license_plate,
            "timestamp": vehicle.arrival_time.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "light_state": vehicle.light_state,
            "stopped": vehicle.stopped,
            "violation": vehicle.violation
        }

        # Append record to temporary CSV
        with open(self.temporary_file, "a", newline="") as file:

            writer = csv.DictWriter(
                file,
                fieldnames=self.fieldnames
            )

            writer.writerow(record)

        print(f"Vehicle {vehicle.license_plate} logged successfully.")

    def process_records(self):

        # Read all temporary records
        with open(self.temporary_file, "r", newline="") as file:

            reader = csv.DictReader(file)
            records = list(reader)

        violations = [
            record for record in records
            if record["violation"].lower() == "true"
        ]

        # Transfer violations to permanent CSV
        if violations:

            with open(self.violations_file, "a", newline="") as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=self.fieldnames
                )

                writer.writerows(violations)

        # Clear temporary CSV but preserve its header
        self.create_csv(self.temporary_file)

        print("\n========== CSV PROCESSING ==========")
        print(f"Records processed: {len(records)}")
        print(f"Violations transferred: {len(violations)}")
        print(f"Records discarded: {len(records) - len(violations)}")
        print("Temporary CSV cleared.")
        print("====================================\n")
