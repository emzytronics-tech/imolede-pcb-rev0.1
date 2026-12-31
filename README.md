# Project Imolede PCB - Rev 0.1

Project Imolede is a four-board, four-channel controller design. This portfolio repository contains the KiCad source projects, schematics, BOMs, layout previews, fabrication exports, design-generation scripts, and KiCad check reports. Firmware is not included.

> **Prototype status:** Boards A and C contain 230 V AC circuitry. Have the design, component choices, isolation, enclosure, and test procedure reviewed by a competent electrical professional before fabrication or energization.

## System overview

| Board | Build quantity | Function | Main parts and features |
|---|---:|---|---|
| A - ATS sense/control | 1 | Detects utility mains and drives an external changeover relay coil. It reports `MAIN_OK` to Board D. Load current does not pass through this PCB. | HLK-10M12 supply, mains fuse and MOV, delayed mains-present detector, MOSFET coil driver |
| B - Battery power | 1 | Accepts the 12 V battery supply, provides 3.3 V, and measures battery voltage. | Battery protection, LM2576 3.3 V regulator, ADS1015 and voltage divider |
| C - AC channel | 4 | Independently measures and switches one AC channel. Build four copies. | 10 A fuse, relay, 1 mOhm Kelvin shunt, HLW8032 metering, two PC817 isolation paths |
| D - Controller | 1 | Selects channel measurement signals and controls the four channel relays. | ESP32-S3, CD4052B mux, USB, SPI display connector, buttons |

The design targets 230 V AC, up to 10 A per channel, a 12 V battery, and an external changeover relay rated for at least 40 A. These are design targets, not verified ratings or approvals.

## Board files

Each board directory includes the KiCad PCB and schematic, BOM, layout preview, schematic PDF, and Gerber ZIP. The `gerbers/` subdirectory contains the unpacked fabrication layers and drill file.

| Board | KiCad PCB | Schematic PDF | BOM | Gerber ZIP | Layout preview |
|---|---|---|---|---|---|
| A - ATS sense/control | [PCB](A_ATS/A_ATS.kicad_pcb) | [PDF](A_ATS/A_ATS_schematic.pdf) | [CSV](A_ATS/A_ATS_BOM.csv) | [ZIP](A_ATS/A_ATS_gerbers.zip) | [PNG](A_ATS/A_ATS_layout.png) |
| B - Battery power | [PCB](B_Power/B_Power.kicad_pcb) | [PDF](B_Power/B_Power_schematic.pdf) | [CSV](B_Power/B_Power_BOM.csv) | [ZIP](B_Power/B_Power_gerbers.zip) | [PNG](B_Power/B_Power_layout.png) |
| C - AC channel (make four) | [PCB](C_Channel/C_Channel.kicad_pcb) | [PDF](C_Channel/C_Channel_schematic.pdf) | [CSV](C_Channel/C_Channel_BOM.csv) | [ZIP](C_Channel/C_Channel_gerbers.zip) | [PNG](C_Channel/C_Channel_layout.png) |
| D - Controller | [PCB](D_Controller/D_Controller.kicad_pcb) | [PDF](D_Controller/D_Controller_schematic.pdf) | [CSV](D_Controller/D_Controller_BOM.csv) | [ZIP](D_Controller/D_Controller_gerbers.zip) | [PNG](D_Controller/D_Controller_layout.png) |

The board project files are the rev 0.1 design source. Board A senses mains and drives an **external** changeover relay. Use this README and the current KiCad schematics for the rev 0.1 interfaces.

The [`source/`](source/) directory contains Python design-generation and checking scripts. The scripts refer to an `out/` working directory that is not included here, so they are not a standalone Windows rebuild workflow.

## Layout previews

### Board A - ATS sense/control

![Board A layout](A_ATS/A_ATS_layout.png)

### Board B - Battery power

![Board B layout](B_Power/B_Power_layout.png)

### Board C - AC channel

![Board C layout](C_Channel/C_Channel_layout.png)

### Board D - Controller

![Board D layout](D_Controller/D_Controller_layout.png)

## Board-to-board connections

Use straight-through cable wiring, pin 1 to pin 1, and confirm connector orientation from the board silkscreen and schematic before assembly.

| Source | Destination | Pin order |
|---|---|---|
| B J2 | D J2 | `+12V`, `+3V3`, `GND`, `SDA`, `SCL` |
| A J3 | D J3 | `MAIN_OK`, `GND` |
| C J3 (each of four boards) | D J5, J6, J7, J8 | `+12V`, `+3V3`, `GND`, `CTRL`, `TX`, `PF` |

On Board D, J5 through J8 serve channels 1 through 4 in order. Board C calls its relay-control input `CTRL`; the matching Board D net is `RLY1` through `RLY4`.

## Mains wiring notes

- Board A J1 takes utility mains: pin 1 is line and pin 3 is neutral.
- Board A J2 connects to the external 12 V changeover relay coil.
- The external changeover relay carries the load current. Its common contacts connect to the load, normally open contacts to utility mains, and normally closed contacts to the inverter source. Verify the actual relay terminal numbering and contact ratings against its datasheet.
- Provide appropriately rated overcurrent protection on both utility and inverter inputs. The project notes specify 40 A breakers; verify the protection and wiring against the installation and applicable standards.
- On each Board C, J1 pins 1 and 3 are live in and live out. J2 pins 1 and 3 are neutral in and neutral out. Verify polarity and terminal numbering before connecting anything.
- Never connect an earth-referenced oscilloscope ground or USB cable to the mains-referenced side of Board C.

## Controller interfaces

### ESP32-S3 GPIO map

| Function | GPIO / setting |
|---|---|
| I2C SDA / SCL | 8 / 9; ADS1015 address `0x48` |
| Mux select A / B | 4 / 5; A is the low bit, so `B,A` codes are `00` CH1, `01` CH2, `10` CH3, `11` CH4 |
| UART RX from selected channel | 18; 4800 baud, 8E1 |
| Selected channel PF pulse | 17; active low |
| Utility mains status | 6; high means main present |
| Channel relay controls 1-4 | 10, 11, 12, 13; high means on |
| Scroll / boot | 16 / 0 |
| LCD MOSI / SCK / MISO / CS / DC / RST | 35 / 36 / 37 / 38 / 39 / 40 |

The battery voltage conversion in the project notes is `ADS1015 AIN0 volts x 21`. Confirm the divider, ADC configuration, and calibration against the assembled hardware before using displayed values.

## Fabrication notes

- Target stack-up: two-layer FR4, 1.6 mm thick.
- Copper: 2 oz for Board C; 1 oz for Boards A, B, and D.
- Preserve the two milled slots under the Board C optocouplers. Confirm the slots are present in the fabrication data and accepted by the board house.
- Use insulating hardware on mains-side mounting points where appropriate to the final enclosure and assembly.
- Verify every footprint against the exact part being purchased, especially the HLK modules, relay, fuse holders, inductor, shunt, and optocouplers. Check 1:1 printouts and manufacturer drawings.
- Recheck copper spacing, creepage, clearance, slots, fusing, thermal performance, and connector ratings for the intended environment. A KiCad DRC pass does not certify mains safety or regulatory compliance.

