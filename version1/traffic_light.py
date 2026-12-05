
import time


class TrafficLight:

    def __init__(self):
        # Initial state is assumed red
        self.state = "RED"

        # Duration of each traffic light state in seconds
        self.green_duration = 30
        self.yellow_duration = 3
        self.red_duration = 30

    def change_state(self):

        # This logic allows the color to change in a RED -> GREEN -> YELLOW -> RED cycle

        if self.state == "RED":
            self.state = "GREEN"

        elif self.state == "GREEN":
            self.state = "YELLOW"

        elif self.state == "YELLOW":
            self.state = "RED"

        return self.state

    def get_state(self):
        return self.state