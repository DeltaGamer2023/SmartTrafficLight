
from dataclasses import dataclass


@dataclass
class Config:

    # ==================================================
    # ROAD GEOMETRY
    # Vehicles travel in the positive X direction.
    # The stop line is positioned at X = 0.
    # ==================================================

    num_lanes: int = 2

    spawn_x: float = -200.0
    road_end_x: float = 60.0

    stop_line_x: float = 0.0
    stop_margin: float = 1.0

    min_gap: float = 2.0
    spawn_gap: float = 10.0


    # ==================================================
    # SIMULATION SETTINGS
    # ==================================================

    dt: float = 0.05


    # ==================================================
    # TRAFFIC LIGHT CYCLE
    # ==================================================

    green_s: float = 30.0
    yellow_s: float = 3.0
    red_s: float = 30.0


    # ==================================================
    # TRAFFIC GENERATION
    # ==================================================

    arrival_rate_per_lane: float = 0.12
    emergency_prob: float = 0.03


    # ==================================================
    # DRIVER BEHAVIOUR
    # ==================================================

    red_run_zone_m: float = 50.0
    red_run_prob: float = 0.5


    # ==================================================
    # EVENT LOGGING
    # ==================================================

    flush_interval_s: float = 60.0


    # ==================================================
    # EMERGENCY VEHICLE DETECTION
    # 14 Hz lightbar transmitter and receiver
    # ==================================================

    pulse_hz: float = 14.0
    pulse_tx_range_m: float = 150.0

    pulse_clear_m: float = 15.0

    rx_window_s: float = 0.6
    rx_min_pulses: int = 5
    rx_tolerance_hz: float = 1.5

    rx_timeout_s: float = 0.25
    preempt_release_s: float = 1.0
