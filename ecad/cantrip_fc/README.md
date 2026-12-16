# Cantrip ECAD

## What is this?
This README will cover architectural and design decisions made in the development of Cantrip, to better inform its development and use.

## File Structure
| File | Description |
| --- | --- |
| [cantrip.kicad_pro](cantrip.kicad_pro) | KiCad Project File |
| [cantrip.kicad_pcb](cantrip.kicad_pcb) | KiCad PCB Layout File |
| [cantrip.kicad_sch](cantrip.kicad_sch) | Root KiCad Schematic Sheet (hierarchical top-level sheet) |
| [arch.kicad_sch](arch.kicad_sch) | Architectural Reference Schematic Sheet |
| [conn.kicad_sch](conn.kicad_sch) | Connectors Schematic Sheet (all input/output) |
| [power.kicad_sch](power.kicad_sch) | Power Schematic Sheet (regulators, monitors, and switches) |
| [power_mon.kicad_sch](power_mon.kicad_sch) | Power Monitor Sub-sheet |
| [power_or.kicad_sch](power_or.kicad_sch) | Diode Power OR Sub-sheet |
| [main.kicad_sch](main.kicad_sch) | Main Compute Schematic Sheet (`STM32F412VGHx` microcontroller) |
| [sensors.kicad_sch](sensors.kicad_sch) | Sensors Schematic Sheet (IMU & barometer) |
| [pyros.kicad_sch](pyros.kicad_sch) | Pyro Circuits Schematic Sheet (channels & continuity) |
| [templates/main_template.kicad_wks](templates/main_template.kicad_wks) | Custom KiCad drawing sheet / title block template |

## Architecture
### High-Level Decisions
Cantrip will:
#### Power
- Accept a 3S lithium polymer battery as its primary power supply
- Regulate the raw battery rail to a 3.3V rail for onboard electronics and GNSS
- Regulate the raw battery rail to a 5V rail for 4 servos and a camera output
- Regulate the raw battery rail to another 5V rail for 4 more servos and a radio output
- Monitor all power rails' voltage/current for health checks and telemetry at a minimum 10Hz
#### State Estimation
- Estimate its orientation using data from a 9-axis IMU (alternatively a 6-axis IMU + 3-axis magnetometer) at a minimum 100Hz
- Utilize idle time on the pad to perform live debiasing and sensor noise estimation when possible
- Estimate its position using data from its IMU, barometer and a GNSS receiver (offboard) at a minimum 20Hz
- Have a dead-reckoning orientation error of less than 1 degree per minute at rest
- Have a dead-reckoning position error of less than 1 meter over one minute at rest
- `TODO: Determine reasonable dynamic dead-reckoning error targets`
#### Control
- Enable the control of vehicle orientation and position in various configurations of control schemes and servo output mappings, at a system bandwidth of a minimum 50Hz
#### Pyrotechnics
- Accept connections from up to four high-current pyrotechnic devices (electronic matches, nichrome wires, etc.) with all-fire currents or expected load currents less than 2 amps
- Limit current to pyrotechnic devices such that brownout is unlikely at nominal battery voltages (9.9-12.6V)
- Measure each pyrotechnic channel for continuity at a minimum 10Hz
- Control firing of each pyrotechnic channel based on estimated flight state and configured deployment rules, evaluated at a minimum 10Hz
- Prevent the simultaneous firing of multiple pyrotechnic channels, with priority-based selection from the configured deployment rules
#### Telemetry & Logging
- Transmit at least the minimum vehicle state required for ground-side preflight checks and in-flight monitoring (configurable) to a connected radio transceiver at a minimum 10Hz
- Store all vehicle and internal state to an onboard soldered memory chip at a minimum 100Hz
- Transfer stored vehicle logs to removable memory (likely microSD) upon landing detection, commanded disarming, or next boot


### Connectors
Most connections to/from Cantrip will be either screw terminals (for power/pyros, as they are high current) or JST locking connectors (such as JST-GH or JST-XH, as they are keyed and locking). 