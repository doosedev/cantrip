# Cantrip ECAD

## What is this?
This README will cover architectural and design decisions made in the development of Cantrip, to better inform its development and use.

## File Structure
| File | Description |
| --- | --- |
| [cantrip.kicad_pro](cantrip.kicad_pro) | KiCad Project File |
| [cantrip.kicad_pcb](cantrip.kicad_pcb) | KiCad PCB Layout File |
| [cantrip.kicad_sch](cantrip.kicad_sch) | Root KiCad Schematic Sheet (hierarchical top-level sheet) |
| [conn.kicad_sch](conn.kicad_sch) | Connectors Schematic Sheet (all input/output) |
| [power.kicad_sch](power.kicad_sch) | Power Schematic Sheet (regulators, monitors, and switches) |
| [main.kicad_sch](main.kicad_sch) | Main Compute Schematic Sheet (`STM32F412VGHx` microcontroller) |
| [sensors.kicad_sch](sensors.kicad_sch) | Sensors Schematic Sheet (IMU & barometer) |
| [pyros.kicad_sch](pyros.kicad_sch) | Pyro Circuits Schematic Sheet (channels & continuity) |
| [templates/main_template.kicad_wks](templates/main_template.kicad_wks) | Custom KiCad drawing sheet / title block template |
