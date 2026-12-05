
import math
import string

from enum import Enum


class LightState(str, Enum):
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    RED = "RED"


class VehicleKind(str, Enum):
    NORMAL = "normal"
    EMERGENCY = "emergency"


_COUNTIES = [
    "CJ", "B", "BV", "TM", "IS",
    "CT", "SB", "BH", "AB", "MS"
]

_LETTERS = [
    c for c in string.ascii_uppercase
    if c not in "IOQ"
]


def random_plate(rng) -> str:
    return (
        f"{rng.choice(_COUNTIES)} "
        f"{rng.randint(1, 99):02d} "
        f"{''.join(rng.choices(_LETTERS, k=3))}"
    )


class Vehicle:
    """
    A vehicle driving towards the stop line (x = 0)
    along one lane.

    x is the position of the FRONT bumper in metres.
    The rear is x - length.

    Driver plan (while the vehicle has not yet crossed the line):

        None  - no decision yet (treated as "stop"
                if the light is not green)

        stop  - will stop at the line

        go    - committed on yellow
                (could not stop comfortably)

        run   - decided to run the red light
    """

    def __init__(self, vid, plate, lane, kind, x, v, rng):
        self.id = vid
        self.plate = plate
        self.lane = lane
        self.kind = kind

        self.x = x
        self.prev_x = x
        self.v = v

        if kind == VehicleKind.EMERGENCY:
            self.length = 6.0
            self.vmax = 22.0

            self.accel = 3.5
            self.comfort_brake = 4.5
            self.max_brake = 8.0

        else:
            self.length = 4.5
            self.vmax = rng.uniform(11.5, 15.0)  # ~41-54 km/h

            self.accel = 2.5
            self.comfort_brake = 3.5
            self.max_brake = 7.0

        self.plan = None
        self.rolled = False
        self.crossed = False

        # Lightbar pulse scheduler (emergency vehicles only)
        self.next_pulse = None

    @property
    def rear(self):
        return self.x - self.length

    @property
    def is_emergency(self):
        return self.kind == VehicleKind.EMERGENCY

    # ==================================================
    # DRIVER BEHAVIOUR
    # ==================================================

    def _update_plan(self, light, d_stop, cfg, rng, stats):

        if light == LightState.GREEN:
            self.plan, self.rolled = None, False
            return

        can_stop = (
            (d_stop - cfg.stop_margin)
            >= self.v ** 2 / (2 * self.comfort_brake)
        )

        if light == LightState.YELLOW:
            if self.plan is None:
                self.plan = "stop" if can_stop else "go"
            return

        # RED
        if self.is_emergency:
            return  # Emergency vehicles never gamble

        if (
            self.plan in (None, "stop")
            and not self.rolled
            and d_stop <= cfg.red_run_zone_m
        ):
            self.rolled = True
            stats.red_zone_decisions += 1

            if rng.random() < cfg.red_run_prob:
                self.plan = "run"
                stats.red_run_decisions += 1
            else:
                self.plan = "stop"

    def _must_stop(self, light):
        return (
            light != LightState.GREEN
            and self.plan in (None, "stop")
        )

    # ==================================================
    # VEHICLE PHYSICS
    # ==================================================

    def step(self, dt, light, leader, cfg, rng, stats) -> bool:
        """
        Advance one time step.

        Returns True on the step the stop line is crossed.
        """

        self.prev_x = self.x

        d_stop = cfg.stop_line_x - self.x
        stopping = False

        if not self.crossed:
            self._update_plan(light, d_stop, cfg, rng, stats)
            stopping = self._must_stop(light)

        target = self.vmax

        if stopping:
            d = max(d_stop - cfg.stop_margin, 0.0)

            target = min(
                target,
                math.sqrt(2 * self.comfort_brake * d)
            )

        if leader is not None:
            gap = max(
                leader.rear - self.x - cfg.min_gap,
                0.0
            )

            target = min(
                target,
                math.sqrt(
                    leader.v ** 2
                    + 2 * self.comfort_brake * gap
                )
            )

        if self.v < target:
            self.v = min(
                target,
                self.v + self.accel * dt
            )
        else:
            self.v = max(
                target,
                self.v - self.max_brake * dt
            )

        new_x = self.x + self.v * dt

        if stopping:
            new_x = min(
                new_x,
                cfg.stop_line_x - 0.3
            )

        if leader is not None:
            # Hard no-overlap guarantee
            new_x = min(
                new_x,
                leader.rear - 0.5
            )

        new_x = max(new_x, self.x)

        self.v = (new_x - self.x) / dt
        self.x = new_x

        if not self.crossed and self.x >= cfg.stop_line_x:
            self.crossed = True
            return True

        return False
