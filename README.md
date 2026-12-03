# SAMD51 Firmware Journal

Notes and firmware experiments for learning ARM Cortex-M4F microcontroller programming on the Adafruit Grand Central M4 (ATSAMD51P20A), following Microchip University's [Getting Started with Writing Code for Microchip Arm Cortex MCUs](https://mu.microchip.com/getting-started-with-writing-code-for-the-microchip-arm-cortex-microcontrollers). Preparation for firmware work on the wireless Miniscope Zero in UCLA's Aharoni Lab.

<img src="images/blink-grand-central.gif" alt="Register-level blink running on the Grand Central M4" width="420">

## Contents

| Document | Topics | Status |
|----------|--------|--------|
| [Lesson 01: Microcontroller basics](lessons/01-microcontroller-basics.md) | Clock domains, device headers, `SYNCBUSY`, DFLL, GPIO registers, NVIC, timer counters | Complete |
| [01 · LED blink](projects/01-led-blink/README.md) | Arduino calls and direct `PORT` register writes (`OUTTGL`) | Runs on hardware |
| [02 · LED timing with an oscilloscope](projects/02-led-timing/README.md) | Delay accuracy from 1 µs to 100 ms on an Analog Discovery 2, `digitalWrite` vs `OUTTGL`, the board's clock tree | Delays measured |

## Requirements

- **Hardware.** Adafruit Grand Central M4 Express (ATSAMD51P20A, Cortex-M4F, 120 MHz, 1 MB Flash, 256 KB SRAM) and a USB data cable. Digilent Analog Discovery 2 for measurements.
- **Software.** Arduino IDE 2.x or Arduino CLI with the Adafruit SAMD Boards core. Digilent WaveForms. Python with `pandas` and `matplotlib` for graphs.

## Project structure

- `lessons/` — Microchip University notes, one file per lesson
- `projects/01-led-blink/` — LED blink Arduino sketch and setup guide
- `projects/02-led-timing/` — delay-timing sketches, oscilloscope data, and the plotting script
- `images/` — README media

## Next

- Measure a clock and a timer output directly on a pin
- Step through the blink with an Atmel-ICE (SWD)
- Lesson 02

## References

- [Adafruit Grand Central M4 guide](https://learn.adafruit.com/adafruit-grand-central)
- [SAM D5x/E5x family datasheet](https://www.microchip.com/content/dam/mchp/documents/MCU32/ProductDocuments/DataSheets/SAM-D5x-E5x-Family-Data-Sheet-DS60001507.pdf)
