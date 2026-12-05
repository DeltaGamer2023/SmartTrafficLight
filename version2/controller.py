
from collections import deque

from .vehicle import LightState

class EmergencyReceiver:
    """
    Roadside receiver: recognises a ~14 Hz pulse train
    (period ~71.4 ms).
    """

    def __init__(self, cfg):
        self.cfg = cfg
        self.pulses = deque()

    def on_pulse(self, timestamp):
        self.pulses.append(timestamp)

    def detected(self, t) -> bool:
        c = self.cfg

        while self.pulses and self.pulses[0] < t - c.rx_window_s:
            self.pulses.popleft()

        if len(self.pulses) < c.rx_min_pulses:
            return False

        if t - self.pulses[-1] > c.rx_timeout_s:
            return False

        span = self.pulses[-1] - self.pulses[0]

        if span <= 0:
            return False

        freq = (len(self.pulses) - 1) / span

        return abs(freq - c.pulse_hz) <= c.rx_tolerance_hz


class TrafficLightController:
    """
    Green 30 s -> Yellow 3 s -> Red 30 s,
    with emergency pre-emption.

    Pre-emption:
        - GREEN  -> hold green
        - YELLOW -> let it finish (clearance), then green
        - RED    -> switch to green
        - Signal lost for preempt_release_s
          -> resume the normal cycle (fresh green)
    """

    def __init__(self, cfg):
        self.cfg = cfg
        self.state = LightState.GREEN
        self.timer = 0.0
        self.preempting = False
        self._last_signal_t = -1e9

    def update(self, t, dt, ev_signal: bool):
        c = self.cfg
        self.timer += dt

        if ev_signal:
            self.preempting = True
            self._last_signal_t = t

        if self.preempting:

            if self.state == LightState.RED:
                self._set(LightState.GREEN)

            elif (
                self.state == LightState.YELLOW
                and self.timer >= c.yellow_s
            ):
                self._set(LightState.GREEN)

            elif self.state == LightState.GREEN:
                self.timer = 0.0  # Hold green

            if (
                not ev_signal
                and t - self._last_signal_t >= c.preempt_release_s
            ):
                self.preempting = False
                self._set(LightState.GREEN)

            return

        if (
            self.state == LightState.GREEN
            and self.timer >= c.green_s
        ):
            self._set(LightState.YELLOW)

        elif (
            self.state == LightState.YELLOW
            and self.timer >= c.yellow_s
        ):
            self._set(LightState.RED)

        elif (
            self.state == LightState.RED
            and self.timer >= c.red_s
        ):
            self._set(LightState.GREEN)

    def _set(self, state):
        self.state = state
        self.timer = 0.0
