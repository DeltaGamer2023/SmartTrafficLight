# Smart Traffic Light Simulation
## Version 1: Basic Traffic Monitoring System

### 1. Project Overview

Smart Traffic Light Simulation is a Python-based project designed to simulate a traffic intersection and monitor vehicle behavior in relation to traffic light signals.

The system generates virtual vehicles with randomly assigned license plates, simulates basic driver behavior, monitors traffic light states, and records potential red-light violations.

Vehicle events are temporarily stored in CSV files. Every 60 seconds, the system processes these records, transfers detected violations into a permanent log, and deletes compliant vehicle records from temporary storage.

Version 1 establishes the foundation for a more advanced traffic monitoring system, with future possibilities including vehicle movement simulation, queue management, computer vision, and license plate recognition.

### 2. Project Objectives

The main objectives of Version 1 are:

- Simulate a traffic light with three states: RED, YELLOW, and GREEN.
- Generate virtual vehicles with randomly assigned license plates.
- Establish communication between vehicles and the traffic light controller.
- Simulate different driver behaviors.
- Detect potential red-light violations.
- Store vehicle information in CSV files.
- Automatically process temporary records every 60 seconds.

### 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Object-Oriented Programming | Structure and organization |
| `random` | Generate license plates and simulate driver behavior |
| `datetime` | Record vehicle timestamps |
| `time` | Manage traffic light timing and processing intervals |
| `csv` | Store and process vehicle records |
| `pathlib` | Manage project directories and file paths |

No external Python libraries are required for Phase 1.

### 4. Project Architecture

The project consists of four main Python modules.

```text
SmartTrafficLight/
│
├── main.py
├── traffic_light.py
├── vehicle.py
├── traffic_logger.py
│
└── data/
    ├── traffic_temporary.csv
    └── traffic_violations.csv
```

**main.py**

Acts as the central controller of the simulation.

Responsibilities:
- Initializes the traffic light and logging system.
- Generates vehicles at random intervals.
- Updates traffic light states.
- Coordinates vehicle interactions.
- Triggers CSV processing every 60 seconds.

**traffic_light.py**

Implements the traffic light controller.

The traffic light operates using three states:

| State | Duration |
|---|---:|
| GREEN | 30 seconds |
| YELLOW | 3 seconds |
| RED | 30 seconds |

The sequence repeats continuously.

The module also provides a method for retrieving the current traffic light state.

**vehicle.py**

Implements the virtual vehicle class.

Each vehicle receives:
- A randomly generated license plate.
- An arrival timestamp.
- A reference to the traffic light controller.
- A stopped status.
- A violation status.
- The traffic light state observed during its check.

Driver behavior is simulated probabilistically. When encountering a red light, a vehicle has an 85% probability of stopping and a 15% probability of ignoring the signal.

**traffic_logger.py**

Handles vehicle data storage and CSV processing.

Its responsibilities include:
- Initializing CSV files.
- Recording vehicle information.
- Reading temporary records.
- Filtering potential traffic violations.
- Transferring violations into permanent storage.
- Clearing temporary records after processing.

### 5. System Operation

The simulation follows this general workflow:

1. The traffic light controller initializes in the RED state.
2. The main application starts generating vehicles at random intervals.
3. Each vehicle receives a randomly generated license plate.
4. The vehicle communicates with the traffic light controller and retrieves its current state.
5. Driver behavior is simulated.
6. Vehicle information is recorded in the temporary CSV file.
7. Every 60 seconds, the logging system processes the accumulated records.
8. Records marked as violations are transferred into the permanent CSV file.
9. Compliant records are discarded.
10. The temporary CSV is cleared, and the simulation continues.

### 6. CSV Data Management

The system uses two CSV files.

**traffic_temporary.csv**

Stores all generated vehicle records before periodic processing.

Example:

| license_plate | light_state | stopped | violation |
|---|---|---|---|
| CJ45ABC | RED | True | False |
| SM23XYZ | RED | False | True |
| CJ67DEF | GREEN | False | False |

**traffic_violations.csv**

Stores records identified as red-light violations.

Example:

| license_plate | light_state | stopped | violation |
|---|---|---|---|
| SM23XYZ | RED | False | True |

The permanent violation log is append-only during normal operation, meaning previously recorded violations are preserved when new records are transferred.

### 7. Periodic Record Processing

The system uses Python's `time.monotonic()` function to measure elapsed time.

A processing interval of 60 seconds is configured in `main.py`.

Once the interval expires, the main application calls:

```python
logger.process_records()
```

The logging system then:

- Reads all temporary records.
- Identifies records marked as violations.
- Appends those records to the permanent violation log.
- Clears the temporary CSV while preserving its header.

The simulation continues running after each processing cycle.

### 8. Installation and Execution

**Requirements**

- Python 3.10 or newer recommended.
- PyCharm or another Python IDE.
- No external dependencies.

**Step 1: Clone the repository**

```bash
git clone <repository-url>
```

**Step 2: Navigate to the project directory**

```bash
cd SmartTrafficLight
```

**Step 3: Run the simulation**

```bash
python main.py
```

The simulation will continue running until manually interrupted using `CTRL+C`.

### 9. Current Limitations

Version 1 is a software simulation rather than a real traffic monitoring installation.

Current limitations include:

- No physical camera or image recognition.
- License plates are randomly generated.
- Vehicle movement and physical distance are not yet simulated.
- Driver behavior is probabilistic.
- Red-light violations are based on the simplified traffic light interaction model, rather than actual stop-line crossing detection.
- Vehicle queues and collision prevention are not yet implemented.

Consequently, the current violation records represent simulated events, not verified real-world traffic violations.

### 10. Future Development: Version 2

The next development phase will focus on introducing more realistic vehicle movement and detection logic.

Planned improvements:

1. **Vehicle Movement Simulation:** Introduce vehicle positions, speeds, and movement along a virtual road.
2. **Queue Management:** Prevent vehicles from overlapping or passing through one another. Only the front vehicle will be eligible to proceed or ignore a red light.
3. **Stop-Line Detection:** Detect the exact moment a vehicle crosses the intersection's stop line.
4. **Improved Violation Detection:** Determine violations using the traffic light state at the actual crossing event.
5. **Braking and Stopping Behavior:** Simulate vehicles slowing down and waiting for green signals.
6. **Statistics:** Calculate traffic volume, violation counts, and driver compliance rates.

Future versions may also incorporate Pygame for graphical traffic visualization and OpenCV for computer vision-based vehicle detection.

---
