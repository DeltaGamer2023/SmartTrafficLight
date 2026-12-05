
import time
import random

from traffic_light import TrafficLight
from vehicle import Vehicle
from traffic_logger import TrafficLogger

# ---------------------------------------
# CONFIGURATION
# ---------------------------------------

VEHICLE_INTERVAL_MIN = 2
VEHICLE_INTERVAL_MAX = 5

# CSV processing interval
LOG_PROCESSING_INTERVAL = 60

# ---------------------------------------
# INITIALIZATION
# ---------------------------------------

traffic_light = TrafficLight()
logger = TrafficLogger()

# Time when the current traffic light state began
state_start_time = time.monotonic()

# Store the vehicles generated during simulation
vehicles = []

# Count the number of violations
total_violations = 0

# Initialize CSV processing timer
last_processing_time = time.monotonic()

# ---------------------------------------
# GET CURRENT STATE DURATION
# ---------------------------------------

def get_state_duration():

    if traffic_light.state == "RED":
        return traffic_light.red_duration

    elif traffic_light.state == "GREEN":
        return traffic_light.green_duration

    elif traffic_light.state == "YELLOW":
        return traffic_light.yellow_duration


# ---------------------------------------
# TRAFFIC LIGHT CONTROLLER
# ---------------------------------------

def update_traffic_light():

    global state_start_time

    elapsed_time = time.monotonic() - state_start_time

    if elapsed_time >= get_state_duration():

        traffic_light.change_state()

        state_start_time = time.monotonic()

        print("\n=============================")
        print(f"TRAFFIC LIGHT: {traffic_light.state}")
        print("=============================\n")


# ---------------------------------------
# VEHICLE GENERATOR
# ---------------------------------------

def generate_vehicle():
    global total_violations

    car = Vehicle(traffic_light)

    vehicles.append(car)

    print("\nNew vehicle detected!")

    car.check_traffic_light()

    car.display_info()

    # Save vehicle information
    logger.log_vehicle(car)

    if car.violation:
        total_violations += 1
        print("WARNING: RED LIGHT VIOLATION DETECTED!")

    print(f"Total violations: {total_violations}")

# ---------------------------------------
# MAIN SIMULATION LOOP
# ---------------------------------------

def main():

    print("SMART TRAFFIC LIGHT SIMULATION")
    print("Press CTRL+C to stop.\n")

    print(f"Initial traffic light: {traffic_light.state}")

    next_vehicle_time = time.monotonic()
    global last_processing_time

    try:

        while True:

            # Get current time
            current_time = time.monotonic()

            # Update traffic light state
            update_traffic_light()

            # Generate vehicles periodically
            if current_time >= next_vehicle_time:
                generate_vehicle()

                next_vehicle_time = (
                        current_time +
                        random.uniform(
                            VEHICLE_INTERVAL_MIN,
                            VEHICLE_INTERVAL_MAX
                        )
                )

            # Process CSV records every 60 seconds
            if current_time - last_processing_time >= LOG_PROCESSING_INTERVAL:
                print("\n60 SECONDS ELAPSED: PROCESSING RECORDS")

                logger.process_records()

                last_processing_time = current_time

            # Avoid excessive CPU usage
            time.sleep(0.1)

    except KeyboardInterrupt:

        print("\nSimulation stopped.")

        print(f"Total vehicles generated: {len(vehicles)}")


# ---------------------------------------
# PROGRAM ENTRY POINT
# ---------------------------------------

if __name__ == "__main__":
    main()
