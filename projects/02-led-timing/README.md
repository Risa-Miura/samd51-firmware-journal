# 02 · LED timing with an oscilloscope

**Status:** Delay timing measured (week 2). Clock-on-a-pin, timer output, and Atmel-ICE stepping not done yet.

**Study date:** Week 2 (Dec 2026)

How accurate are the Arduino core's software delays on the Grand Central M4? I toggled D13 (PB01) once per delay and measured the high time on an Analog Discovery 2 for delays from 1 µs to 100 ms. I repeated the 10 µs case with `digitalWrite()` to see what the Arduino layer costs.

<img src="images/delay-error.png" alt="Delay error falls from 12% at 1 µs to under 0.1% from 10 ms" width="640">

*Mean error per row with its min–max spread. The dashed line is what a fixed 139 ns overhead alone would give. Where the min equals the requested delay (0% error), the whisker runs off the bottom of the log axis.*

## Key takeaways

1. **Short delays carry a fixed overhead of about 0.13 µs.** At 1, 10, and 100 µs the high time is 124–160 ns longer than requested, about the same as the OUTTGL "no delay" floor (139 ns). That fixed extra is 12% of 1 µs but 0.16% of 100 µs, which is why the error curve follows the dashed line.
2. **Long delays drift by a small percentage instead.** At 1, 10, and 100 ms the extra time grows with the delay (1.1 µs, 6 µs, 40 µs), staying at about 0.04–0.11%. This looks like a rate difference between the board's clock and the AD2's timebase rather than code overhead. Measuring a clock directly (next steps) should confirm which.
3. **Occasional pulses run about 0.4–0.5 µs long.** Every µs row's max sits that far above its min. My hypothesis is that an interrupt (the Arduino core's 1 ms timer tick) sometimes lands mid-pulse: real jitter, not a measurement mistake.
4. **`digitalWrite()` costs about 0.27 µs more than a register write.** At 10 µs the high time is 10.398 µs vs 10.128 µs with `OUTTGL`. The floors differ more: 425 ns vs 139 ns. The two sketches don't have exactly the same shape (one toggle per loop vs HIGH then LOW), so treat this as approximate.
5. **Period ≈ 2 × high time in every row**, so the high and low halves match.

## Setup

| Item | Detail |
| --- | --- |
| Board | Adafruit Grand Central M4 (ATSAMD51P20A), Arduino core, CPU at 120 MHz |
| Pin measured | D13 = PB01 (red LED `L`) |
| Instrument | Digilent Analog Discovery 2 with flywires, WaveForms software |
| Wiring | AD2 GND → board GND (connected first); scope 1+ → D13; 1− → GND |
| Scope settings | Channel 1: range 1 V/div, offset 0 V. Trigger: edge, rising, 1.6 V, Normal mode |
| Measurements | WaveForms Measurements panel: PosWidth (high time) and Period, with statistics on (mean, min, max) over 10–20 acquisitions |

I picked each time base so 2–5 periods filled the screen (time/div ≈ period ÷ 4). WaveForms switches from Run to Scan mode at 100 ms/div and slower, so I measured `delay(100)` instead of `delay(500)`.

Before probing the board, I checked the AD2 against itself: Wavegen W1 (square, 1 kHz, 1.65 V amplitude, 1.65 V offset, so 0–3.3 V) into scope channel 1 read 1 kHz.

## Code

- [`src/delay_test/delay_test.ino`](src/delay_test/delay_test.ino): toggles D13 with `OUTTGL` once per delay. I changed only the delay line per row (`delayMicroseconds(1/10/100)`, `delay(1/10/100)`, or no delay).
- [`src/digitalwrite_test/digitalwrite_test.ino`](src/digitalwrite_test/digitalwrite_test.ino): the same 10 µs test with `digitalWrite()` HIGH/LOW.

## Results

| Method | Requested | High time mean | High time min | High time max | Period mean | Error (%) |
| --- | --- | --- | --- | --- | --- | --- |
| `OUTTGL`, no delay | 0 | 139.21 ns | 138.71 ns | 139.90 ns | 283.54 ns | n/a (baseline) |
| `delayMicroseconds` | 1 µs | 1.1236 µs | 1.1151 µs | 1.5315 µs | 2.2525 µs | +12.36 |
| `delayMicroseconds` | 10 µs | 10.128 µs | 10.081 µs | 10.540 µs | 20.262 µs | +1.28 |
| `delayMicroseconds` | 100 µs | 100.16 µs | 100.07 µs | 100.57 µs | 200.33 µs | +0.16 |
| `delay` | 1 ms | 1.0011 ms | 1.0003 ms | 1.0020 ms | 2.0022 ms | +0.11 |
| `delay` | 10 ms | 10.006 ms | 10.001 ms | 10.009 ms | 20.011 ms | +0.06 |
| `delay` | 100 ms | 100.04 ms | 100.00 ms | 100.07 ms | 200.14 ms | +0.04 |
| `digitalWrite` + `delayMicroseconds` | 10 µs | 10.398 µs | 10.351 µs | 11.391 µs | 20.937 µs | +3.98 |
| `digitalWrite`, no delay | 0 | 425.07 ns | 422.69 ns | 1.4171 µs | 934.83 ns | n/a (baseline) |

Error = (mean high time − requested) ÷ requested × 100. The no-delay rows have no error because there is nothing to divide by; they are the baseline the other rows sit on.

- Summary data: [`data/delay-measurements.csv`](data/delay-measurements.csv)
- Raw WaveForms captures (one acquisition each, 8192 samples): [`data/raw/`](data/raw/)
- Graph: `python scripts/plot_delays.py` (needs `pandas` and `matplotlib`) redraws [`images/delay-error.png`](images/delay-error.png)

I re-measured the edges in the raw CSVs independently, and they agree with the WaveForms statistics within the scope's time resolution.

## Clock setup on this board

I read the SAMD51 section of the Arduino core's `startup.c` (`SystemInit()`), which runs before `setup()`:

| Generator | Name in code | Source | Divider | Frequency | Used for |
| --- | --- | --- | --- | --- | --- |
| 0 | `MAIN` | DPLL0 | 1 | 120 MHz | CPU (`CPUDIV = 1`) |
| 1 | `48M` | DFLL48M | 1 | 48 MHz | USB, peripherals |
| 2 | `100M` | DPLL1 | 1 | 100 MHz | Fast peripherals |
| 3 | `XOSC32K` | 32.768 kHz crystal | 1 | 32.768 kHz | Slow peripherals |
| 4 | `12M` | DFLL48M | 4 | 12 MHz | DAC |
| 5 | `1M` | DFLL48M | 48 | 1 MHz | Reference for both PLLs |

- **The DPLLs multiply a 1 MHz reference.** `LDR = (F_CPU − 500000) / 1000000` = 119, and the DPLL outputs reference × (LDR + 1) = 120 MHz.
- **The DFLL is trimmed by USB, not the crystal.** `DFLLCTRLB` sets `USBCRM` (USB clock recovery), and the line that would lock it to the crystal is commented out. So the CPU clock's accuracy depends on being plugged into a computer.
- **The CPU parks on a slow clock during setup.** GCLK0 runs from the internal 32 kHz oscillator while the DFLL is reconfigured, then switches to DPLL0.
- **The core turns on the DWT cycle counter** (`DWT->CYCCNT`), a free CPU-cycle stopwatch (≈ 8.3 ns per count).
- Generators 0, 3, and 5 are confirmed by the `SYNCBUSY` waits in the code; 1, 2, and 4 still need checking against their `#define`s.

## Board hardware notes

- **32.768 kHz crystal:** part X4 on schematic sheet 2, wired to PA00/PA01 (XIN32/XOUT32, chip pins 1 and 2), with load capacitors C5 and C7 (22 pF). It sits just off the SAMD51's pin-1 corner.
- **D13 = PB01, confirmed:** schematic sheet 2 shows D13 on chip pin 126 (PB01). This settles the week 1 open question.
- The part labelled 88 on the pinout is the NeoPixel (Arduino pin 88, PC24), not the crystal.

## Things I learned about the scope

- **Voltage is always measured between two points.** Scope channel 1 reads 1+ minus 1−, so 1− and the board both need to share the AD2's ground.
- **Connect ground first and disconnect it last.** Then any difference between the two devices equalizes through the ground path, not through a delicate signal pin.
- **Time base = time per horizontal division** (10 divisions across). Pick it from the expected period.
- **The trigger lines up every redraw** on the same edge, so the wave stands still. Auto mode draws even without a trigger (good for finding a signal); Normal mode only draws on a real edge.
- **An unconnected channel reads noise.** Channel 2 shows small random values when nothing is attached.

## Debugging notes

| Symptom | Cause / fix |
| --- | --- |
| WaveForms didn't detect the AD2 | Restarted WaveForms after plugging in the AD2. The AD2's LED only lights once WaveForms connects. |
| Scope showed "Scan" instead of "Run" | WaveForms rolls the display at 100 ms/div and slower. Measured `delay(100)` at 50 ms/div instead of `delay(500)`. |
| `digitalWrite` captures swing from −1.2 V to 4.3 V (others 0–3.1 V) | Ringing, likely a loose or long ground wire. The means look fine, but the ringing may explain the ~1 µs max outliers in those two rows (see open questions). Re-check GND before the next run. |

## Open questions

- Why do both `digitalWrite` rows have a max about 1 µs too long (11.391 µs at 10 µs, 1.417 µs with no delay), when the `OUTTGL` rows are only 0.4–0.5 µs too long? Those were also the only captures with ringing, so the extra edges may have confused the measurement, or it may be a real interrupt effect. To revisit: re-measure both with a short, firm ground wire. Then repeat with interrupts blocked during the high part (`noInterrupts()` before `digitalWrite(13, HIGH)`, `interrupts()` after `digitalWrite(13, LOW)`).
- Is the 0.04–0.11% long-delay error the board's clock, the AD2's timebase, or `delay()` itself?
- Does the 0.4–0.5 µs jitter disappear with interrupts disabled around the pulse?

## Next

- Route a clock to a pin (generator 6 → `GCLK_IO[6]` on D18 / PB12) and measure it directly, with and without a USB host
- Hold 1 kHz from a timer (TC in match-frequency mode) and compare its jitter with a delay loop
- Step through the delay sketch with the Atmel-ICE and read the GCLK registers live
- Revisit: re-run the two `digitalWrite` rows with a clean ground to explain their ~1 µs outliers

## References

- [Adafruit Grand Central M4: downloads (schematic, fab print)](https://learn.adafruit.com/adafruit-grand-central/downloads)
- [Grand Central M4 pinout](https://learn.adafruit.com/assets/115366)
- [Analog Discovery 2 getting started](https://digilent.com/reference/waveforms3/analogdiscovery2)
- [Analog Discovery 2 specifications](https://reference.digilentinc.com/reference/instrumentation/analog-discovery-2/specifications)
- [SAM D5x/E5x family datasheet](https://www.microchip.com/content/dam/mchp/documents/MCU32/ProductDocuments/DataSheets/SAM-D5x-E5x-Family-Data-Sheet-DS60001507.pdf)
