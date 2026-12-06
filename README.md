# Cantrip
*A do-all flight computer for amateur rocketry.*

## What is this?
Cantrip is my fifth or something attempt at making a new flight computer system for amateur rockets with the knowledge I have gained since my last one, [STACY](https://github.com/peregrine-developments/STACY). It is intended to be a jack-of-all-trades autopilot and logging solution for any vehicle I could feasibly build in the years to come, implementing as many nice features as I can without breaking the bank.

### What's in a name?
> Cantrip (/ˈkanˌtrip/), Noun: A magic spell, charm, or mischievous trick.

To some, a model rocket that flies without fins could conceivably be magic. It certainly feels that way when you see it work for the first time. I'm obviously a huge DnD nerd, so the name seemed fitting to me.

## Project Status
Cantrip is currently in the architectural design stage, with work being done to finalize the high-level system targets, which will be followed by refinement of specific hardware/software requirements before design begins.

## Folder Structure
| Path | Description |
| --- | --- |
| `ecad/` | Electronic design work |
| `ecad/cantrip_fc/` | KiCad project for the main flight computer board |
| `ecad/docs/` | Datasheets, app notes, and reference documentation |
| `mcad/` | Mechanical design work *(planned)* |
| `swdev/` | Firmware, ground software, and tooling *(planned)* |

## Safety Disclaimer
Cantrip, and all associated hardware, software, and documentation are experimental and indended for use in amateur rocketry. Safety assurances and liability for all use are assumed by the builder of any vehicle containing Cantrip or derivative works, or using any software for Cantrip or derivative works.

## License
This project uses multiple copyleft licenses to ensure work across all engineering domains can be shared and improved as widely as possible.

**Electronic Designs** - Schematics, board layouts, symbols, footprints, ECAD manufacturing outputs, circuit diagrams, and electronic simulations in this project are licensed under [CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S v2)](licenses/LICENSE-HARDWARE.txt).

**Mechanical Designs** - 3D models, enclosures, `.step`/`.stl`/`.dxf` manufacturing files, assembly guides, and project documentation are licensed under [Creative Commons Attribution-ShareAlike 4.0 International License (CC BY-SA 4.0)](licenses/LICENSE-MECHANICAL.txt).

**Software** - Embedded firmware, desktop applications, scripts, and build configurations are licensed under [GNU General Public License v3.0 (GPL-3.0)](licenses/LICENSE-SOFTWARE.txt).

*(Third-party libraries, vendor footprints, and datasheets included in this repository remain subject to their respective original licenses.)*
