import random
import time
from dataclasses import dataclass
from datetime import datetime, timedelta

from .config import Config
from .controller import EmergencyReceiver, TrafficLightController
from .logger import EventLogger
from .vehicle import LightState, Vehicle, VehicleKind, random_plate


@dataclass
class Stats:
    spawned: int = 0
    emergency_spawned: int = 0
    crossings: int = 0
    violations: int = 0

    # Drivers who entered the 50 m zone on RED
    red_zone_decisions: int = 0

    # Drivers who entered the zone and chose to run
    red_run_decisions: int = 0


class Simulation:

    def __init__(self, cfg: Config = None, out_dir="output", seed=None):
        self.cfg = cfg or Config()
        self.rng = random.Random(seed)

        self.light = TrafficLightController(self.cfg)
        self.receiver = EmergencyReceiver(self.cfg)
        self.logger = EventLogger(out_dir)

        self.stats = Stats()

        # Front vehicle first
        self.lanes = [[] for _ in range(self.cfg.num_lanes)]

        self.step_i = 0
        self.clock_start = datetime.now()

        self._next_flush = self.cfg.flush_interval_s
        self._next_id = 1

    @property
    def t(self):
        return self.step_i * self.cfg.dt

    # ==================================================
    # VEHICLE MANAGER
    # ==================================================

    def _spawn(self):
        c = self.cfg

        for lane_idx, lane in enumerate(self.lanes):

            if self.rng.random() >= c.arrival_rate_per_lane * c.dt:
                continue

            last = lane[-1] if lane else None

            if last is not None and last.rear - c.spawn_x < c.spawn_gap:
                continue  # No room right now

            kind = (
                VehicleKind.EMERGENCY
                if self.rng.random() < c.emergency_prob
                else VehicleKind.NORMAL
            )

            v0 = 12.0 if last is None else min(12.0, last.v)

            veh = Vehicle(
                f"V{self._next_id:05d}",
                random_plate(self.rng),
                lane_idx,
                kind,
                c.spawn_x,
                v0,
                self.rng
            )

            self._next_id += 1
            self.stats.spawned += 1

            if veh.is_emergency:
                self.stats.emergency_spawned += 1

            lane.append(veh)

    # ==================================================
    # 14 Hz LIGHTBAR TRANSMITTER -> RECEIVER
    # ==================================================

    def _emit_pulses(self):
        c, t = self.cfg, self.t

        for lane in self.lanes:
            for v in lane:

                if not v.is_emergency or (v.crossed and v.x > c.pulse_clear_m):
                    continue

                if v.x < -c.pulse_tx_range_m:
                    continue

                if v.next_pulse is None:
                    v.next_pulse = t

                while v.next_pulse <= t:
                    self.receiver.on_pulse(
                        v.next_pulse + self.rng.gauss(0, 0.0005)
                    )

                    v.next_pulse += 1.0 / c.pulse_hz

    # ==================================================
    # EVENT LOGGING
    # ==================================================

    def _record_crossing(self, v: Vehicle):
        light = self.light.state

        violation = (
            light == LightState.RED
            and not v.is_emergency
        )

        ts = self.clock_start + timedelta(seconds=self.t)

        self.logger.log_crossing({
            "timestamp": ts.isoformat(
                sep=" ",
                timespec="milliseconds"
            ),
            "vehicle_id": v.id,
            "license_plate": v.plate,
            "lane": v.lane + 1,
            "vehicle_type": v.kind.value,
            "speed_kmh": round(v.v * 3.6, 1),
            "light_state": light.value,
            "violation": violation,
        })

        self.stats.crossings += 1

        if violation:
            self.stats.violations += 1

    # ==================================================
    # MAIN SIMULATION STEP
    # ==================================================

    def step(self):
        c = self.cfg

        self._spawn()
        self._emit_pulses()

        self.light.update(
            self.t,
            c.dt,
            self.receiver.detected(self.t)
        )

        for lane in self.lanes:
            leader = None

            for v in lane:
                if v.step(
                    c.dt,
                    self.light.state,
                    leader,
                    c,
                    self.rng,
                    self.stats
                ):
                    self._record_crossing(v)

                leader = v

            lane[:] = [
                v for v in lane
                if v.rear <= c.road_end_x
            ]

        self.step_i += 1

        if self.t >= self._next_flush:
            n, bad = self.logger.flush()

            self._next_flush += c.flush_interval_s

            print(
                f"[{self.t:7.1f}s] FLUSH: "
                f"{n} crossings processed, "
                f"{bad} violations saved to violations.csv, "
                f"crossings.csv cleared"
            )

    # ==================================================
    # TRAFFIC MONITORING
    # ==================================================

    def queue_lengths(self):
        return [
            sum(
                1 for v in lane
                if v.x < 0 and v.v < 0.5
            )
            for lane in self.lanes
        ]

    # ==================================================
    # SIMULATION EXECUTION
    # ==================================================

    def run(self, duration_s, speed=0.0, status_every_s=10.0):
        """
        speed = 0 -> as fast as possible
        speed = 1 -> real time
        speed = 5 -> 5x real time
        """

        steps = int(duration_s / self.cfg.dt)
        status_steps = int(status_every_s / self.cfg.dt)

        for _ in range(steps):
            self.step()

            if self.step_i % status_steps == 0:
                mode = (
                    " (EMERGENCY PREEMPT)"
                    if self.light.preempting
                    else ""
                )

                print(
                    f"[{self.t:7.1f}s] "
                    f"light={self.light.state.value:<6}{mode} "
                    f"queues={self.queue_lengths()} "
                    f"crossings={self.stats.crossings} "
                    f"violations={self.stats.violations}"
                )

            if speed > 0:
                time.sleep(self.cfg.dt / speed)

        n, bad = self.logger.flush()

        print(
            f"[{self.t:7.1f}s] FINAL FLUSH: "
            f"{n} crossings, {bad} violations saved"
        )

        return self.stats
