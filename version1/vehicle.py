
import random
from datetime import datetime

from traffic_light import TrafficLight


class Vehicle:

    def __init__(self, traffic_light):

        self.light_state = None
        self.traffic_light = traffic_light

        # Generate a random Romanian-style license plate
        county = random.choice(["CJ", "SM", "BH", "B"])

        # Generate a random number
        numbers = random.randint(10, 99)

        # Select three random letters
        letters = "".join(
            random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=3)
        )

        # Combine them to form a licence plate
        self.license_plate = f"{county}{numbers}{letters}"

        # Record the time when the vehicle is created
        self.arrival_time = datetime.now()

        # Assume the vehicle is in motion and violates no law
        self.stopped = False
        self.violation = False

    def check_traffic_light(self):

        # Get the actual traffic light state
        current_state = self.traffic_light.get_state()

        # Ensure the current state is remembered
        self.light_state = current_state

        print(f"Traffic light is currently: {current_state}")

        # Simulate driver behavior
        if current_state == "RED":

            # 85% chance of stopping
            if random.random() < 0.85:

                self.stopped = True
                self.violation = False

            else:

                self.stopped = False
                self.violation = True

        elif current_state == "YELLOW":

            self.stopped = False
            self.violation = False

        elif current_state == "GREEN":

            self.stopped = False
            self.violation = False

    def display_info(self):

        print("-----------------------------")
        print(f"License plate: {self.license_plate}")
        print(f"Arrival time: {self.arrival_time}")
        print(f"Stopped: {self.stopped}")
        print(f"Violation: {self.violation}")
        print("-----------------------------")
