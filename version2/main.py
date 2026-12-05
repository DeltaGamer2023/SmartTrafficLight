
import argparse

from smart_traffic.config import Config
from smart_traffic.simulation import Simulation


def main():
    parser = argparse.ArgumentParser(
        description="Smart Traffic Light System - Version 2"
    )

    # Simulation settings
    parser.add_argument(
        "--duration",
        type=float,
        default=600,
        help="Simulated seconds (default: 600)"
    )

    parser.add_argument(
        "--speed",
        type=float,
        default=1,
        help="0 = as fast as possible, 1 = real time, 5 = 5x real time"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed (reproducible runs)"
    )

    # Output settings
    parser.add_argument(
        "--out",
        default="output",
        help="Output folder for the CSV files"
    )

    # Traffic generation settings
    parser.add_argument(
        "--rate",
        type=float,
        default=None,
        help="Arrivals per second per lane"
    )

    args = parser.parse_args()

    # Load configuration
    cfg = Config()

    if args.rate is not None:
        cfg.arrival_rate_per_lane = args.rate

    # Initialize and run simulation
    sim = Simulation(
        cfg,
        out_dir=args.out,
        seed=args.seed
    )

    stats = sim.run(
        args.duration,
        speed=args.speed
    )

    # Display simulation summary
    print("\n=== Summary ===")

    print(
        f"Vehicles spawned:         "
        f"{stats.spawned} ({stats.emergency_spawned} emergency)"
    )

    print(f"Crossing events:          {stats.crossings}")
    print(f"Red-light violations:     {stats.violations}")

    print(
        f"Entered 50 m zone on red: "
        f"{stats.red_zone_decisions}, "
        f"chose to run: {stats.red_run_decisions}"
    )


if __name__ == "__main__":
    main()
