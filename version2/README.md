
## Version 2 - Two-Lane Traffic Simulation

## 1. Project Overview

Smart Traffic Light System is a Python-based traffic simulation designed to model vehicle movement, traffic light control, driver behaviour, and emergency vehicle prioritisation.

Version 2 introduces a road with **two regular traffic lanes controlled by a single traffic light**. Vehicles travel along both lanes towards the same stop line, where they must respond to the current traffic signal.

The simulation includes normal vehicles and emergency vehicles, each with different movement characteristics and behaviour.

The main objectives are:

- Simulate vehicle generation and movement across two traffic lanes.
- Implement a traffic light cycle consisting of GREEN, YELLOW, and RED states.
- Model driver decisions when approaching a red traffic light.
- Detect approaching emergency vehicles using a simulated 14 Hz lightbar signal.
- Give emergency vehicles priority through traffic light pre-emption.
- Record vehicle crossings and red-light violations in CSV files.
- Collect statistical information about the simulation.

---

## 2. System Architecture

The project is divided into six Python files, each responsible for a specific part of the simulation.

```text
SmartTrafficLight/
│
├── main.py
│
├── smart_traffic/
│   ├── __init__.py
│   ├── config.py
│   ├── controller.py
│   ├── logger.py
│   ├── simulation.py
│   └── vehicle.py
│
└── output/
    ├── crossings.csv
    └── violations.csv
```

### File descriptions

| File | Responsibility |
|---|---|
| `main.py` | Application entry point. Handles command-line arguments, initializes the configuration, and starts the simulation. |
| `config.py` | Contains the simulation configuration, including road geometry, traffic light timings, vehicle generation, driver behaviour, and emergency detection parameters. |
| `vehicle.py` | Defines vehicle types, traffic light states, vehicle attributes, driver decisions, movement physics, and license plate generation. |
| `controller.py` | Implements the traffic light controller and emergency signal receiver. |
| `logger.py` | Records vehicle crossings and transfers red-light violations into a permanent CSV file. |
| `simulation.py` | Integrates all components and manages vehicle generation, movement, emergency detection, traffic control, logging, and simulation statistics. |

---

## 3. Road Configuration

Version 2 uses two regular traffic lanes.

Both lanes share one physical traffic light and one stop line. Vehicles travel in the positive X direction.

### Road geometry

| Parameter | Value | Description |
|---|---:|---|
| Number of lanes | 2 | Two regular traffic lanes |
| Spawn position | -200 m | Initial vehicle position |
| Stop line | 0 m | Position where vehicles must stop |
| Road end | 60 m | End of the simulated road |
| Stop margin | 1 m | Normal stopping margin before the stop line |
| Minimum gap | 2 m | Desired spacing between queued vehicles |
| Spawn gap | 10 m | Minimum free space required for vehicle generation |

The front bumper of each vehicle determines its position. The rear bumper is calculated using the vehicle's length.

Each lane maintains its own vehicle queue, with the leading vehicle processed first.

This allows the simulation to manage vehicle spacing and prevent overlapping between vehicles in the same lane.

---

## 4. Traffic Light Controller

The traffic light follows a repeating three-state cycle.

| State | Duration |
|---|---:|
| GREEN | 30 seconds |
| YELLOW | 3 seconds |
| RED | 30 seconds |

The normal sequence is:

```text
GREEN → YELLOW → RED → GREEN
```

The controller manages the current state and maintains a timer to determine when transitions occur.

### Emergency pre-emption

When an emergency signal is detected, the controller can interrupt the normal traffic light cycle.

The pre-emption behaviour is:

- GREEN: The green signal is maintained.
- YELLOW: The yellow phase is allowed to finish before switching to green.
- RED: The signal switches to green.
- Signal lost: The controller waits for the configured release period before returning to the normal cycle.

After emergency pre-emption ends, the controller resumes with a fresh green phase.

---

## 5. Vehicle Management and Driver Behaviour

The `vehicle.py` module defines the vehicle model.

Two vehicle categories are implemented:

- Normal vehicles
- Emergency vehicles

Vehicles have individual attributes, including:

- Vehicle ID
- License plate
- Lane
- Position
- Velocity
- Length
- Maximum speed
- Acceleration
- Braking capabilities
- Driver decision
- Crossing status

### Vehicle physics

Vehicles move towards the stop line using a simplified acceleration and braking model.

Normal and emergency vehicles have different physical parameters.

| Parameter | Normal vehicle | Emergency vehicle |
|---|---:|---:|
| Length | 4.5 m | 6.0 m |
| Maximum speed | Random, 11.5-15 m/s | 22 m/s |
| Acceleration | 2.5 m/s² | 3.5 m/s² |
| Comfortable braking | 3.5 m/s² | 4.5 m/s² |
| Maximum braking | 7.0 m/s² | 8.0 m/s² |

Vehicle movement also considers the distance to the leading vehicle and the minimum required spacing.

### Driver behaviour

Normal drivers evaluate the traffic light when approaching the intersection.

During the GREEN phase, vehicles can proceed normally.

During YELLOW, drivers evaluate whether they can stop comfortably:

- If stopping is possible, the driver chooses to stop.
- If stopping is no longer comfortable, the driver commits to crossing.

During RED, normal drivers entering the configured 50-metre detection zone make a decision.

The probability of running the red light is 50%.

Therefore:

- 50% probability of stopping.
- 50% probability of running the red light.

Each driver makes this decision only once during the relevant red-light approach.

Emergency vehicles do not participate in the red-light gambling mechanism.

---

## 6. Emergency Vehicle Detection

Version 2 introduces a simulated emergency vehicle detection system based on a 14 Hz lightbar transmitter and roadside receiver.

The emergency vehicle periodically emits pulses while within transmission range.

### Detection parameters

| Parameter | Value | Description |
|---|---:|---|
| Pulse frequency | 14 Hz | Emergency lightbar signal frequency |
| Transmission range | 150 m | Maximum signal transmission distance |
| Pulse clear distance | 15 m | Transmission stops after passing this distance beyond the stop line |
| Receiver window | 0.6 s | Time window used to evaluate received pulses |
| Minimum pulses | 5 | Minimum number of pulses required |
| Frequency tolerance | ±1.5 Hz | Accepted deviation from the target frequency |
| Receiver timeout | 0.25 s | Maximum time without a pulse before the signal is considered inactive |
| Pre-emption release | 1.0 s | Time the signal must remain absent before priority is released |

### Detection process

1. An emergency vehicle enters the transmitter's detection range.
2. The vehicle begins emitting simulated 14 Hz pulses.
3. The roadside receiver collects the incoming pulses.
4. The receiver evaluates the pulse count, time interval, and calculated frequency.
5. If the received signal satisfies the configured conditions, emergency detection is confirmed.
6. The traffic light controller activates emergency pre-emption.

This mechanism simulates the communication between an emergency vehicle's lightbar and a roadside receiver. It does not represent a validated real-world emergency detection system.

---

## 7. Traffic Generation

Vehicles are generated independently for each lane.

The simulation uses a configurable arrival rate expressed as vehicles per second per lane.

Default arrival rate:

`0.12 vehicles/second/lane`

Vehicle generation is probabilistic and depends on the simulation timestep.

Each generated vehicle receives:

- A unique vehicle ID.
- A randomly generated Romanian-style license plate.
- A randomly assigned vehicle category.
- An initial position.
- An initial velocity.

Emergency vehicle generation is controlled by a configurable probability of 3%.

If insufficient space is available behind the last vehicle in a lane, vehicle generation is skipped for that lane during the current step.

---

## 8. Event Logging

The `logger.py` module manages the CSV files generated by the simulation.

Two CSV files are used.

### crossings.csv

This file temporarily stores every vehicle crossing event.

Recorded fields:

| Field | Description |
|---|---|
| timestamp | Date and time of the crossing |
| vehicle_id | Unique vehicle identifier |
| license_plate | Vehicle registration |
| lane | Lane used by the vehicle |
| vehicle_type | Normal or emergency |
| speed_kmh | Vehicle speed at crossing |
| light_state | Traffic light state at crossing |
| violation | Whether a red-light violation occurred |

### violations.csv

This file permanently stores recorded red-light violations.

### Logging procedure

Every 60 simulated seconds, the logger:

1. Reads the records from `crossings.csv`.
2. Identifies events marked as red-light violations.
3. Appends those events to `violations.csv`.
4. Clears `crossings.csv`, retaining its header.

At the end of the simulation, a final flush processes the remaining crossing records.

---

## 9. Simulation Statistics

The `Stats` dataclass in `simulation.py` collects information throughout the simulation.

The following statistics are maintained:

| Statistic | Description |
|---|---|
| Spawned | Total number of generated vehicles |
| Emergency spawned | Number of generated emergency vehicles |
| Crossings | Total number of recorded crossing events |
| Violations | Total number of recorded red-light violations |
| Red zone decisions | Number of normal drivers making a decision inside the red-light detection zone |
| Red run decisions | Number of drivers choosing to run the red light |

At the end of execution, `main.py` displays a summary containing these statistics.

---

## 10. Execution

The project can be executed from the project root directory.

### Basic execution

```bash
python main.py
```

By default, the simulation runs for 600 simulated seconds as fast as possible.

### Available command-line arguments

| Argument | Default | Description |
|---|---|---|
| `--duration` | 600 | Simulation duration in seconds |
| `--speed` | 0 | Simulation execution speed |
| `--seed` | None | Random seed for reproducible runs |
| `--out` | output | Output directory for CSV files |
| `--rate` | None | Custom vehicle arrival rate per lane |

### Execution examples

Run for 600 simulated seconds:

```bash
python main.py --duration 600
```

Run in real time:

```bash
python main.py --duration 600 --speed 1
```

Run at five times real time:

```bash
python main.py --duration 600 --speed 5
```

Use a fixed random seed:

```bash
python main.py --duration 600 --seed 42
```

Increase traffic density:

```bash
python main.py --duration 600 --rate 0.20
```

Specify a different output directory:

```bash
python main.py --duration 600 --out results
```

---

## 11. Technical Implementation

The project uses the following Python modules and programming concepts:

- `dataclasses` for structured configuration and simulation statistics.
- `enum` for traffic light states and vehicle categories.
- `random` for probabilistic vehicle generation and driver behaviour.
- `math` for vehicle movement and braking calculations.
- `collections.deque` for storing received emergency signal pulses.
- `csv` for event logging.
- `datetime` for generating event timestamps.
- `argparse` for command-line configuration.
- `pathlib` for filesystem and output directory management.

The simulation uses a discrete timestep of 0.05 seconds.

This means that each simulation step represents 50 milliseconds of simulated time.

---

## 12. Limitations

Version 2 is a simplified software simulation rather than a complete real-world traffic control system.

Its limitations include:

- Vehicle movement uses simplified physics rather than a complete microscopic traffic model.
- Emergency signal transmission is simulated in software.
- Traffic light pre-emption does not implement a complete real-world intersection safety protocol.
- The two lanes share one traffic light and do not represent opposing traffic directions.
- Vehicle generation uses probabilistic arrival rates rather than real traffic measurements.
- The model does not include pedestrians, cyclists, or turning movements.

These limitations define the scope of the current simulation and provide opportunities for future development.

---

## 13. Version 2 Summary

Version 2 establishes the main simulation architecture and integrates vehicle management, traffic light control, emergency detection, driver behaviour, and event logging.

The system operates with two regular traffic lanes controlled by a single traffic light. Normal vehicles follow traffic signals and probabilistic driver behaviour, while emergency vehicles can trigger priority through a simulated 14 Hz signal detection mechanism.

The modular structure separates configuration, vehicle physics, traffic control, logging, and simulation management, making the project easier to maintain, test, and extend in future versions.

