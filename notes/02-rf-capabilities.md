# USRP B310 — RF Capabilities & Specs

*Independent research — not affiliated with, endorsed by or reviewed by Ettus Research, National Instruments, Emerson, Analog Devices or AMD; reconstructed from public sources only, without hardware. Status, licence and corrections: the bundle [README](../README.md) and [NOTICE.md](../NOTICE.md) §6.*

This document catalogs the RF-facing specifications and behavior of the USRP B310 as they are actually implemented in the UHD 4.11 source tree at the pinned commit `874c196fe` (`v4.11.0.0-rc2`, 2026-08-26) and the B310 FPGA image sources, cross-referenced against publicly available specs for the underlying Analog Devices ADRV9032 RFIC. The B310 is a 2×2 (2 RX + 2 TX) software-defined radio built around a single ADRV9032 transceiver bridged to a Xilinx Kintex-7 FPGA over JESD204B; UHD exposes it as one RFNoC radio block with two channels, a fixed choice of two master clock rates, manual-gain-only control, and a B310-specific "blackout frequency avoidance" mechanism that steers local-oscillator tuning away from frequencies that break the RFIC's internal TX calibration. Data below is marked **STATED** (literal in code/docs, cited `path:line`), **INFERRED** (derived from stated facts), or **ESTIMATED**/web-sourced (cited by URL); the ADRV9032R data sheet and UG-2278 were obtained and read on 2026-08-23, so the ADI-side figures below are now STATED with page citations; the handful of specs ADI still does not publish are flagged at the end of that section.

## Spec sheet (one page)

| Parameter | Value | Status | Source |
|---|---|---|---|
| RFIC | Analog Devices ADRV9032 (family ADRV903x, NI codename "Palma" in comments — ADI's own is "Palau", note 01 §16b) | STATED | [`host/lib/usrp/b300/b300_clock_ctrl.cpp:799`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.cpp#L799); [`host/lib/include/uhdlib/usrp/common/adrv9032_ctrl.hpp`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_ctrl.hpp) |
| ADI driver / API version | 2.12.1.4 (vendored driver at [`host/lib/usrp/common/adrv903x_driver/`](../uhd/host/lib/usrp/common/adrv903x_driver/); only version pin in the tree for the RFIC driver) | STATED | commit `83553e2dd` subject: "common: Add ADRV903x code from API version 2.12.1.4" |
| Channels | 2 RX + 2 TX, full duplex, single radio slot "A" | STATED | [`host/include/uhd/rfnoc/core/b310_bsp.yml:12`](../uhd/host/include/uhd/rfnoc/core/b310_bsp.yml#L12); [`host/lib/usrp/b300/b300_radio_control.hpp:106-110`](../uhd/host/lib/usrp/b300/b300_radio_control.hpp#L106-L110) |
| Tunable frequency range (incl. NCO shift) | 350 MHz – 7.225 GHz, 1 kHz step | STATED | [`host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp:49`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp#L49) |
| RFLO (analog PLL) range | 450 MHz – 7.125 GHz, 1 kHz step | STATED | [`adrv9032_manager.hpp:50`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp#L50) |
| Digital NCO shift range | 0 – 100 MHz (hardcoded; TODO to query manager) | STATED | [`host/lib/usrp/b300/b300_radio_control.cpp:413-415,499-501`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L413-L415) |
| RX gain range | 0.0 – 36.0 dB, 0.5 dB step, single stage `"all"` | STATED | [`host/lib/usrp/b300/b300_radio_control.hpp:22`](../uhd/host/lib/usrp/b300/b300_radio_control.hpp#L22) |
| TX gain range | 0.0 – 41.5 dB, 0.05 dB step (attenuation-based) | STATED | [`b300_radio_control.hpp:21`](../uhd/host/lib/usrp/b300/b300_radio_control.hpp#L21) |
| RX AGC | Present in low-level driver, **not exposed**, untested | STATED | [`host/lib/usrp/common/adrv9032_ctrl.cpp:745-767`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L745-L767) |
| Analog bandwidth (RX & TX) | Hardcoded 100 MHz (no live query API) | STATED | [`b300_radio_control.cpp:353-382`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L353-L382) |
| Master clock rate | 122.88 MHz (default) or 125 MHz only; fixed at open, no runtime change | STATED | [`host/lib/usrp/b300/b300_regs.hpp:14`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L14); [`b300_clock_ctrl.cpp:159-171`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.cpp#L159-L171) |
| Antennas | RX: `TX/RX0`, `RX1`; TX: `TX/RX0` only | STATED | [`b300_radio_control.cpp:211-229,725-728,802-811`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L211-L229) |
| LOs | `RFLO` (sources `LO0`/`LO1`, selectable per channel/direction), `NCO` (fixed) | STATED | [`b300_radio_control.cpp:387-406,478-492`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L387-L406) |
| Clock/time sources | internal, external, gpsdo, sync, sync_gpsdo (constrained combinations) | STATED | [`host/lib/usrp/b300/b300_mb_controller.cpp:238-240,287-290,421-426`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L238-L240) |
| GPS lock time | Up to 600 s (vs 30 s on other Ettus devices) | STATED | [`host/examples/sync_to_gps.cpp`](../uhd/host/examples/sync_to_gps.cpp) (commit `e0f685a4a`) |
| GPIO | 1 bank `FP0`, 10 pins, per-pin source = channel 0 or 1 | STATED | [`host/lib/usrp/b300/b300_mb_controller.hpp:22-25`](../uhd/host/lib/usrp/b300/b300_mb_controller.hpp#L22-L25) |
| JESD204B lanes | 2 TX + 2 RX GTX lanes, framer0/deframer0 only | STATED | [`fpga/usrp3/top/b300/constraints/b310.xdc:192-211`](../uhd/fpga/usrp3/top/b300/constraints/b310.xdc#L192-L211); [`b300_radio_control.cpp:1016-1030`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L1016-L1030) |
| RFNoC image cores | `usrp_b310_fpga_fifo`, `usrp_b310_fpga_replay`, both `chdr_width` 128 | STATED | [`fpga/usrp3/top/b300/b310_fifo_rfnoc_image_core.yml`](../uhd/fpga/usrp3/top/b300/b310_fifo_rfnoc_image_core.yml); [`b310_replay_rfnoc_image_core.yml`](../uhd/fpga/usrp3/top/b300/b310_replay_rfnoc_image_core.yml) |
| Host link | PCIe Gen2 x4, or Thunderbolt (PID-differentiated variant) | STATED | [`host/lib/usrp/b300/b300_regs.hpp:21-25`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L21-L25); [`host/include/uhd/rfnoc/core/b310_bsp.yml:15,27`](../uhd/host/include/uhd/rfnoc/core/b310_bsp.yml#L15) |
| ADRV9032 datasheet BW | 200 MHz Tx large-signal / 450 MHz Tx synthesis / 200 MHz Rx | **STATED** (ADI data sheet Rev. A p. 1, 4, 7) | see Sources; the B310 profile configures 100 MHz |
| ADRV9032 JESD interface | JESD204B **and** JESD204C, eight serializer + eight deserializer lanes, up to 16.5 Gbps, Subclass 1 compliant (chip capability; B310 uses only 2+2) | **STATED** (ADI data sheet Rev. A p. 1, 19, 160) | see Sources; note 01 §16 |

## Frequency range and tuning architecture

| Range object | Value | Source |
|---|---|---|
| `adrv9032_freq_range` — overall host-facing tunable range | `(350e6, 7.225e9, 1e3)` | [`host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp:49`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp#L49) |
| `adrv9032_lo_freq_range` — RFLO PLL range | `(450e6, 7.125e9, 1e3)` | [`adrv9032_manager.hpp:50`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp#L50) |
| `get_tx/rx_frequency_range()` | returns `adrv9032_freq_range` for all channels, both directions | [`host/lib/usrp/b300/b300_radio_control.cpp:307-315`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L307-L315) |

The 100 MHz beyond the RFLO range at each edge (350–450 MHz and 7.125–7.225 GHz), between the RFLO's 450 MHz floor / 7.125 GHz ceiling and the overall 350 MHz / 7.225 GHz limits, is closed by the digital NCO: `b300_desired_channel_frequency_expert::resolve()` pins the RFLO to its range boundary and pushes the remainder onto the NCO (INFERRED architecture, STATED clamp values — [`host/lib/usrp/b300/b300_experts.cpp:20-48`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L20-L48)).

```mermaid
graph LR
  A["Desired channel freq<br/>350 MHz - 7.225 GHz"] --> B{"RFLO in range<br/>450 MHz - 7.125 GHz?"}
  B -->|yes, and not blackout| C["RFLO = desired freq<br/>NCO = 0"]
  B -->|no - near band edge| D["RFLO = clamped to range edge<br/>NCO = residual (up to ±100 MHz)"]
  C --> E{"RFLO within 1 MHz<br/>of a blackout frequency?"}
  D --> E
  E -->|yes| F["Walk RFLO ±1 kHz steps<br/>until clear (avoid_blackout_frequencies)"]
  E -->|no| G["Program RFLO0/LO1 + NCO"]
  F --> G
```

**How the split is actually computed.** The split is resolved by the expert graph, one expert per step, not by a single function. `b300_desired_channel_frequency_expert::resolve()` clips the request into `adrv9032_freq_range` and quantises it to the 1 kHz step, then takes one of three branches ([`b300_experts.cpp:22-48`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L22-L48)):

| Case | RFLO | NCO |
|---|---|---|
| `freq > 7.125 GHz` | pinned to `adrv9032_lo_freq_range.stop()` = 7.125 GHz — or **7.124 GHz** at exactly 125 MHz MCR, because the range edge itself falls in a blackout window | `freq − RFLO`, up to +100 MHz (+101 MHz at 125 MHz MCR) |
| `freq < 450 MHz` | pinned to `adrv9032_lo_freq_range.start()` = 450 MHz — or **451 MHz** at 125 MHz MCR | `freq − RFLO`, down to −100 MHz (−101 MHz at 125 MHz MCR) |
| in range | `avoid_blackout_frequencies()` — the requested frequency itself, unless it sits inside a ±1 MHz blackout window, in which case the nearest allowed point on the 1 kHz grid (next sub-section) | `freq − RFLO`, at most ±1 MHz |

([`b300_experts.cpp:14-15,23-32,33-42,43-48`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L14-L15).) `b300_nco_programming_expert::resolve()` then programs `+nco` on TX and `−nco` on RX, since the two paths shift in opposite senses relative to the LO ([`b300_experts.cpp:82-91`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L82-L91)), and `b300_coerced_channel_frequency_expert::resolve()` reports `RFLO + NCO` for both ([`b300_experts.cpp:132-135`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L132-L135)).

Two consequences of the edge branches, both **INFERRED**. At 125 MHz master clock rate the pin points move 1 MHz inwards, so reaching the extreme 350 MHz or 7.225 GHz asks the NCO for **101 MHz** of shift — 1 MHz beyond the 0–100 MHz range the driver publishes for the NCO ([`b300_radio_control.cpp:413-415`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L413-L415)) — and nothing on the path clips it: `adrv9032_manager::set_lo_freq()` clips an `"RFLO"` request into the LO range but passes an `"NCO"` request straight through ([`host/lib/usrp/common/adrv9032_manager.cpp:159-193`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L159-L193)). Everywhere else the NCO carries at most the ±1 MHz that blackout avoidance can push onto it, so the band edges are the only place its range is under pressure at all.

**A second, unreachable implementation of the same split.** `adrv9032_manager::set_frequency()` ([`host/lib/usrp/common/adrv9032_manager.cpp:43-138`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L43-L138), declared at [`host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp:67-70`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp#L67-L70)) does the whole job in one function — clip, three-way branch, program RFLO then NCO — and carries the direction-sign comment word for word identically to the expert's ([`adrv9032_manager.cpp:51-54`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L51-L54) against [`b300_experts.cpp:84-87`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L84-L87)). **It has no caller anywhere in the tree**; the declaration and the definition are the only two occurrences of the name. **INFERRED**: it is the original single-call tuner, superseded when the expert graph and blackout avoidance arrived, and left behind. The differences are exactly the ones that matter: it never consults `rflo_frequency_allowed()`, so its in-range branch would program the RFLO onto whatever was asked for, blackout frequencies included ([`adrv9032_manager.cpp:91-93`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L91-L93)); it has no 125 MHz band-edge case; and it interleaves its own 8 ms `ADRV9032_CMD_SLEEP_TIME` waits between the LO and the NCO write when the command is timed ([`adrv9032_manager.cpp:63-65,79-81,96-98,105-107`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L63-L65)). It also carries a defect that would surface the moment it were wired up: its timed-tuning return path adds the NCO shift to the *requested* frequency rather than to the RFLO, so at the band edges it over-reports by the shift on TX and returns the bare RFLO on RX — disagreeing with `get_frequency()` on the same object, which adds the shift to the LO read back from the chip ([`adrv9032_manager.cpp:117-121`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L117-L121) against `:140-147`). Two more were fixed on the way to the pin, by `9291d7e18` (2026-08-26). Until rc1 the in-range branch cleared the **other direction's** NCO — a TX tune whose TX NCO was already zero fell through to the `else if` and zeroed the RX NCO instead ([`1c0dfa23d:host/lib/usrp/common/adrv9032_manager.cpp:90-105`](../pre-pin/uhd-1c0dfa23d/host/lib/usrp/common/adrv9032_manager.cpp#L90-L105)) — and the NCO state was a single `_tx_nco_freq`/`_rx_nco_freq` pair shared by both channels ([`1c0dfa23d:host/lib/usrp/common/adrv9032_manager.cpp:418-419`](../pre-pin/uhd-1c0dfa23d/host/lib/usrp/common/adrv9032_manager.cpp#L418-L419)); at the pin the branch is nested per direction ([`adrv9032_manager.cpp:94-112`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L94-L112)) and the state is a `std::array<double, ADRV9032_NUM_CHANNELS>` pair ([`adrv9032_manager.cpp:427-428`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L427-L428)). Neither ever had an observable effect: on the live path the NCO state is read only when the frequency property is first created, when both NCOs are zero ([`b300_radio_control.cpp:738,818`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L738)).


### RFLO "blackout frequency" avoidance (B310-specific)

The ADRV9032's TX quadrature-error-correction (QEC) tracking calibration cannot operate correctly if the RFLO lands at certain frequencies tied to internal clock harmonics. UHD implements dedicated logic to detect and steer around these ([`host/lib/usrp/b300/b300_experts.hpp:23-54`](../uhd/host/lib/usrp/b300/b300_experts.hpp#L23-L54), unit-tested in [`host/tests/b310_blackout_avoidance_test.cpp`](../uhd/host/tests/b310_blackout_avoidance_test.cpp)):

- **Blackout frequency formula**: for `m ∈ {2, 4, 6, 8, 10, 12}`, blackout frequencies are integer multiples of `sampling_rate / (2·m)`, where `sampling_rate = master_clock_rate × 12 × (2/5)`. The ×12 factor is because "the Tx DAC sampling rate is 12 times the master clock rate"; the ×2/5 factor derives an undocumented "LBADC" (loopback ADC) rate per ADI guidance. ([`b300_experts.hpp:29-46`](../uhd/host/lib/usrp/b300/b300_experts.hpp#L29-L46)) **Confirmed 2026-08-23 against UG-2278 Rev. B p. 116** ("Tx QEC Tracking Calibration Frequency Planning"), which states the rule verbatim: *"Let fS be the Tx DAC sampling rate. The Tx LO frequency fLO must satisfy |fLO − i·fS/(2m)| > 1 MHz for all integers i and for m = 2, 4, 6, 8, 10, 12"*, and calls the points "blackout" frequencies in ADI's own quotes. The `m` set, the 1 MHz clearance and the nearest-multiple rounding all match the code exactly. **The one thing the UG does not support is the rate**: ADI's worked example uses fS = the Tx DAC sampling rate (2949.12 MHz), while UHD substitutes the ×2/5 "LBADC" rate — as the code itself says, *"This is not documented in the user guide, but in meeting with ADI we were advised…"*. So the mechanism is ADI-documented and the exact grid the B310 avoids is not. (https://www.analog.com/media/en/technical-documentation/user-guides/adrv903x-ug-2278.pdf p. 116, downloaded 2026-08-23.)
- **Exclusion zone**: `MINIMUM_DISTANCE_FROM_BLACKOUT_FREQ = 1e6` (1 MHz), strict `<` comparison — a frequency exactly 1 MHz away is allowed. ([`b300_experts.hpp:23-27`](../uhd/host/lib/usrp/b300/b300_experts.hpp#L23-L27), confirmed by unit test boundary cases 751/749 MHz allowed vs. 750.5/749.5 MHz blocked)
- **Avoidance search**: `avoid_blackout_frequencies()` walks outward from the desired frequency in `BLACKOUT_SEARCH_STEP_SIZE = 1e3` (1 kHz) steps, checking up then down, bounded by the LO range and `MAX_BLACKOUT_AVOIDANCE = 1e6` (1 MHz) budget; throws `uhd::runtime_error` if no allowed frequency is found. ([`b300_experts.hpp:56-87`](../uhd/host/lib/usrp/b300/b300_experts.hpp#L56-L87))
- **125 MHz MCR edge case**: at exactly 125 MHz master clock rate, the RFLO range boundaries themselves fall inside a blackout zone, so `resolve()` special-cases this MCR and clamps to `MIN_BLACKOUT_FREQ_125M = 451e6` / `MAX_BLACKOUT_FREQ_125M = 7.124e9` instead of the nominal LO range edges. ([`b300_experts.cpp:14-15,24-41`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L14-L15))
- **Manual RFLO tuning**: if a user directly sets an RFLO frequency (bypassing channel-frequency tuning) that lands in a blackout window, the code only logs a warning — it does not coerce or block the value. ([`b300_experts.cpp:55-66`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L55-L66))
- **LO coupling warning**: if LO0 and LO1 are tuned within 50 MHz of each other, a coupling-risk warning is logged. ([`b300_experts.cpp:72-78`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L72-L78))

Unit tests confirm blackout multiples at 125 MHz MCR (e.g., 750, 562.5, 1125 MHz), the strict-`<` 1 MHz boundary, and correct nearest-allowed-frequency search (e.g. 750 MHz → 751 MHz, 562.5 MHz → 563.5 MHz). ([`host/tests/b310_blackout_avoidance_test.cpp:1-121`](../uhd/host/tests/b310_blackout_avoidance_test.cpp#L1-L121)) The suite was **built and run** for this note set (2026-08-28, in the host build of note 03 §8; the test and the `b300_experts.hpp` predicate it exercises are byte-identical at both release candidates, and the earlier run of 2026-08-23 gave the same counts): **10 test cases out of 10 passed, 18 assertions out of 18 passed** ([`rebuild/host/ctest-b310-verbose.txt:25-27`](../rebuild/host/ctest-b310-verbose.txt#L25-L27)), in under a millisecond and with no hardware — the only test in UHD's 100-test suite whose name mentions the B310, and the whole suite passes too ([`rebuild/host/build-summary.txt:80-85`](../rebuild/host/build-summary.txt#L80-L85)). One caveat for anyone reading the test alongside the driver: the test file's own explanatory comments ([`b310_blackout_avoidance_test.cpp:20-24`](../uhd/host/tests/b310_blackout_avoidance_test.cpp#L20-L24)) derive the blackout grid from the raw **Tx DAC** rate (1500 MHz at 125 MHz MCR) rather than the LBADC rate the production code actually uses (`master_clock_rate × 12 × 2/5` = 600 MHz, [`b300_experts.hpp:41`](../uhd/host/lib/usrp/b300/b300_experts.hpp#L41)), and consequently mis-attribute which `m` blocks which frequency — 562.5 MHz is blocked by `m=8` on the 37.5 MHz grid, not by "`m=4` → multiples of 187.5 MHz" as the comment at [`b310_blackout_avoidance_test.cpp:38-39`](../uhd/host/tests/b310_blackout_avoidance_test.cpp#L38-L39) says. The assertions are unaffected, because the chosen frequencies happen to lie on both grid families; the description above, not the test's comments, matches the code.


**How much of the tuning range this actually costs.** INFERRED from the formula: because `sampling_rate/4`, `/8` and `/12` (`m` = 2, 4, 6) are integer sub-multiples of `sampling_rate/24`, those three `m` values block nothing that `m=12` does not, so the blackout centres reduce to the union of just three progressions — multiples of `sampling_rate/16`, `/20` and `/24`. STATED numerically from an exhaustive 1 kHz sweep of the RFLO range driven by the driver's own predicate; the sweep's output is [`rebuild/host/blackout_coverage.txt:1-6`](../rebuild/host/blackout_coverage.txt#L1-L6) (the sweep script itself is not bundled — `rebuild/host/blackout_check.py` reproduces only the per-frequency `m`-value attribution and the grid tables):

| MCR | LBADC sampling rate | centres at multiples of | closest two centres | share of 450 MHz – 7.125 GHz blocked | longest contiguous blocked run |
|---|---|---|---|---|---|
| 125 MHz | 600 MHz | 37.5 / 30 / 25 MHz | 5 MHz apart | 15.99 % | 1.999 MHz ([`rebuild/host/blackout_coverage.txt:1-3`](../rebuild/host/blackout_coverage.txt#L1-L3)) |
| 122.88 MHz | 589.824 MHz | 36.864 / 29.4912 / 24.576 MHz | 4.9152 MHz apart | 16.26 % | 2.000 MHz ([`rebuild/host/blackout_coverage.txt:4-6`](../rebuild/host/blackout_coverage.txt#L4-L6)) |

This is why `MAX_BLACKOUT_AVOIDANCE = 1e6` is enough and `avoid_blackout_frequencies()` never in practice throws: centres are at least 4.9 MHz apart, so their ±1 MHz guard windows never merge, so no blocked run exceeds ~2 MHz, so from anywhere inside one an allowed frequency is at most 1 MHz away. It also sets the scale of the residual the NCO has to absorb — at most 1 MHz, against the NCO's 100 MHz range.

This is arguably the single most B310-specific piece of RF logic in UHD: it exists because a general-purpose tuning algorithm would silently degrade TX EVM/spurious performance at specific frequencies without any user-visible symptom other than failed calibration, so the driver actively "dodges" these frequencies rather than exposing them as a user-facing restriction.

## Bandwidth

Both RX and TX analog bandwidth are **hardcoded to 100 MHz** — `get_{rx,tx}_bandwidth()` and `get_{rx,tx}_bandwidth_range()` all return a fixed-point range `meta_range_t(100e6, 100e6)`, with an identical TODO comment on all four getters: "there doesn't appear to be a direct bandwidth query function available in the Palma API" (AZDO 3023560). ([`host/lib/usrp/b300/b300_radio_control.cpp:353-382`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L353-L382))

This is a known limitation, not a hardware ceiling — see the "Open questions" section and the ADRV9032 web-sourced 200 MHz primary bandwidth spec below for the disconnect between what UHD reports and what the chip may support.

The RFIC profile, however, is configured for exactly this figure: the ADI profile-generator input in the tree sets `rx_band0_output_signal_BW_in_kHz: 100000` and `tx_band0_input_signal_BW_in_kHz: 100000` for both master clock rates ([`host/lib/usrp/common/adrv903x_driver/images/122_88MHzPalmaSettings.json:102,150`](../uhd/host/lib/usrp/common/adrv903x_driver/images/122_88MHzPalmaSettings.json#L102); identical in `host/lib/usrp/common/adrv903x_driver/images/125MHzPalmaSettings.json`), and the shipped `ADRV9032_PROFILE_*.bin` binaries decode to the same values (note 01 §3). So 100 MHz is the profile's configured signal bandwidth, not a UHD placeholder; a wider bandwidth would need a different profile, not just a different query API.

## Master clock rate / sample rate

| MCR | Status | Evidence |
|---|---|---|
| 122.88 MHz (default) | STATED | `B300_DEFAULT_MASTER_CLOCK_RATE = 122.88e6` ([`host/lib/usrp/b300/b300_regs.hpp:14`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L14)); profile `ADRV9032_PROFILE_122_88.bin` |
| 125 MHz | STATED | profile `ADRV9032_PROFILE_125.bin`; `VCXO_125MHz` enum ([`host/lib/usrp/b300/b300_clock_ctrl.hpp:18`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.hpp#L18)) |

- `config_lmk04832()` **throws** for any MCR other than these two values. ([`host/lib/usrp/b300/b300_clock_ctrl.cpp:159-171`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.cpp#L159-L171))
- No runtime rate change is permitted: `b300_impl::setup_mb` installs a tick-rate coercer that logs "Cannot update master clock rate! B310 does not allow changing the clock rate during runtime." and returns the unchanged value. ([`host/lib/usrp/b300/b300_impl.cpp:358-371`](../uhd/host/lib/usrp/b300/b300_impl.cpp#L358-L371))
- `b300_radio_control_impl::set_rate()`: the code comment reads "B300 does not support runtime rate changes", but the `RFNOC_LOG_WARNING` actually logged is "Requesting invalid sampling rate from device: ... MHz. Actual rate is: ... MHz."; either way the existing rate is returned unchanged. ([`host/lib/usrp/b300/b300_radio_control.cpp:191-200`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L191-L200))
- Max per-channel sample rate = the selected MCR (122.88 or 125 Msps); lower rates are achieved via the RFNoC DUC (TX)/DDC (RX) blocks downstream of the radio block, not via any B310-specific decimation logic. (INFERRED from [`fpga/usrp3/top/b300/yaml_include/b310_radio_base.yml:31-45`](../uhd/fpga/usrp3/top/b300/yaml_include/b310_radio_base.yml#L31-L45))
- Internal-only rates: Tx DAC sample rate = MCR × 12; an internal "LBADC" rate = DAC rate × 2/5, used only in the blackout-avoidance math above, not user-facing. ([`host/lib/usrp/b300/b300_experts.hpp:35-41`](../uhd/host/lib/usrp/b300/b300_experts.hpp#L35-L41))

## Channels, duplex, and antennas

- `NUM_PORTS_PER_RADIO: 2` (BSP) ⇒ 2 RX + 2 TX channels on a single radio block named slot `"A"`. ([`host/include/uhd/rfnoc/core/b310_bsp.yml:12`](../uhd/host/include/uhd/rfnoc/core/b310_bsp.yml#L12); [`host/lib/usrp/b300/b300_radio_control.hpp:106-110`](../uhd/host/lib/usrp/b300/b300_radio_control.hpp#L106-L110))
- Frontend indices `"0"`/`"1"` map directly to channels 0/1. ([`b300_radio_control.cpp:164-186`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L164-L186))
- Full-duplex support is explicit at the ATR (Automatic TX/RX) register level: distinct `ATR_REG_IDLE`, `ATR_REG_RX_ONLY`, `ATR_REG_TX_ONLY`, `ATR_REG_FULL_DUPLEX` states are programmed independently per channel. ([`b300_radio_control.cpp:76-83`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L76-L83))
- RX antenna options: `{"TX/RX0", "RX1"}`; legacy aliases `"TX/RX"` → `"TX/RX0"`, `"RX2"` → `"RX1"` are accepted and silently coerced. Default RX antenna at construction is `"RX1"`. ([`b300_radio_control.cpp:211-229,725-728,25`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L211-L229))
- TX antenna is fixed to a single option `"TX/RX0"` (alias `"TX/RX"` accepted); `set_tx_antenna` only validates the value — actual RF-path switching is done via `set_rx_antenna`'s ATR write, since TX and RX0 share the same physical port. ([`b300_radio_control.cpp:202-209,802-811`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L202-L209))

## Gain stages

| Direction | Range | Step | Property-tree name |
|---|---|---|---|
| RX | 0.0 – 36.0 dB | 0.5 dB | `"all"` (single stage) |
| TX | 0.0 – 41.5 dB | 0.05 dB | `"all"` (single stage) |

Sources: [`host/lib/usrp/b300/b300_radio_control.hpp:21-22`](../uhd/host/lib/usrp/b300/b300_radio_control.hpp#L21-L22); property-tree usage at [`b300_radio_control.cpp:250,258,767-776,847-856`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L250). Only one gain stage per direction is exposed to the host API — no separately named PGA/LNA stages.

Underlying implementation ([`host/lib/usrp/common/adrv9032_ctrl.cpp`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp)):
- **TX**: internally gain is implemented as attenuation. `MAX_TX_ATTENUATION = 41.5` dB, with an explicit code comment: "User Guide says max attenuation is 41.95 dB, but no signal is seen programming that level, so setting max attenuation to 41.5 instead" ([`adrv9032_ctrl.cpp:85-88`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L85-L88)). Conversion: `txAttenuation_mdB = (MAX_TX_ATTENUATION - gain) * 1000` ([`adrv9032_ctrl.cpp:687-695`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L687-L695)). **Confirmed 2026-08-23**: UG-2278 Rev. B p. 95 reads *"The default table provides a range of 0 dB to 41.95 dB of attenuation, with a step size of 0.05 dB, resulting in 840 available attenuation settings. The step size resolution of 0.05 dB cannot be modified."* So UHD's 41.5 dB cap is a deliberate 0.45 dB haircut off ADI's documented default table, not a transcription error — and the datasheet's separate "Power Control Range 32 dB" (p. 4) is the *analog* attenuator alone, the 41.95 dB figure being the analog+digital lookup table.
- **RX**: gain index computed as `gainIndex = (gain * 2) + 183` — i.e., only raw gain-table indices 183–255 (of a 256-entry table) are used, spanning roughly 0–36 dB. In-code comment flags this as provisional: "Current gain table only uses indexes 183 to 255 to go from 0 to 35 dB, it currently doesn't have clean increments... We will want to finalize the gain table with the hardware team." (AZDO 3263363, [`adrv9032_ctrl.cpp:711-722`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L711-L722)) — note the discrepancy between the comment's "35 dB" and the host-exposed 36.0 dB max.
- Gain table file: [`ADRV9032_RX_GAIN_TABLE.csv`](../uhd/host/lib/usrp/common/adrv903x_driver/images/ADRV9032_RX_GAIN_TABLE.csv), 256 entries (index 0–255; columns FE Control Word, Ext Control, Phase Offset, Digital Gain); indices 0–182 are unused/zero. ([`host/lib/usrp/common/adrv903x_driver/images/ADRV9032_RX_GAIN_TABLE.csv`](../uhd/host/lib/usrp/common/adrv903x_driver/images/ADRV9032_RX_GAIN_TABLE.csv))
- **RX AGC**: `set_rx_agc`/`get_rx_agc` exist in the low-level driver (toggling `ADI_ADRV903X_AGC` vs. `ADI_ADRV903X_MGC`) but the code comment states this is "currently untested as it is not used by any devices" ([`adrv9032_ctrl.cpp:745-767`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L745-L767)). **AGC is not surfaced** through `adrv9032_manager` or `b300_radio_control_impl` — the B310 host API is manual-gain-control (MGC) only. The devtest harness says the same thing from the other end: `multi_usrp_test.py`'s per-product API skip list drops `set_rx_agc` for the B310 with the comment "AGC not yet implemented" — pointedly different from the neighbouring x410 entry's "No AGC on ZBX" ([`host/tests/devtest/multi_usrp_test.py:777-789,790-800`](../uhd/host/tests/devtest/multi_usrp_test.py#L777-L789)) — and `b300_radio_control_impl` overrides none of the AGC entry points, so a caller reaching `set_rx_agc()` gets the RFNoC base class's `uhd::not_implemented_error("set_rx_agc() is not supported on this radio!")` ([`host/lib/rfnoc/radio_control_impl.cpp:554-556`](../uhd/host/lib/rfnoc/radio_control_impl.cpp#L554-L556)).
- **Power calibration**: `_init_power_cal_managers()` builds a per-channel power calibration manager keyed `"B3XX-CAL-TX"`/`"B3XX-CAL-RX"`, filename pattern `b3xx_pwr_ch<N>_tx/rx_<antenna>`, re-applying a target power level via `update_power()` on every retune. Requires an EEPROM `"serial"` key; otherwise the feature is skipped with a warning. ([`b300_radio_control.cpp:874-939,876-882`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L874-L939))
  - **Precision note / possible defect**: `set_rx_antenna(ant, chan)` programs the RF-path ATR register and the LED ATR register correctly per-channel, but the driver's cached antenna-name state is a single, non-per-channel `std::string _rx_ant` that gets unconditionally overwritten on every call regardless of `chan` ([`b300_radio_control.hpp:219`](../uhd/host/lib/usrp/b300/b300_radio_control.hpp#L219), assigned at `b300_radio_control.cpp:218/223`). Since the RX power-cal filename is derived from `get_rx_antenna(chan)` ([`b300_radio_control.cpp:924-930`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L924-L930)), a mixed configuration — e.g. ch0 on `TX/RX0`, ch1 on `RX1` — will have both channels report the same antenna, so one channel's power-cal manager resolves the wrong `b3xx_pwr_ch<N>_rx_<antenna>` table. This looks like an unintended defect rather than documented behavior and is worth verifying against hardware. Separately, the LED coupling: selecting `TX/RX0` for RX sets the RX-only LED ATR to `SR_TXRX_GREEN` (bit 0) rather than `SR_RX_GREEN` (bit 4), so the front-panel LED indicates which physical port RX is actually using ([`b300_radio_control.hpp:46-48`](../uhd/host/lib/usrp/b300/b300_radio_control.hpp#L46-L48), [`b300_radio_control.cpp:216-225`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L216-L225)).

## LO architecture

- Two physical RFLO synthesizers, `"LO0"` and `"LO1"`, each independently assignable as the RFLO source for any of the four mixer paths (`rx0`, `rx1`, `tx0`, `tx1`). ([`host/lib/usrp/b300/b300_experts.hpp:173-220`](../uhd/host/lib/usrp/b300/b300_experts.hpp#L173-L220))
- `get_rx/tx_lo_names()` → `{"RFLO", "NCO"}`. ([`b300_radio_control.cpp:387-390,473-476`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L387-L390))
- `get_rx/tx_lo_sources("RFLO", ...)` → `{"LO0", "LO1"}`; for `"NCO"` → `{"NCO"}` only (not independently selectable). The shorthand name `"all"` also returns the RFLO source options. ([`b300_radio_control.cpp:392-406,478-492,399-402`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L392-L406))
- RFLO frequency range: 450 MHz – 7.125 GHz (`adrv9032_lo_freq_range`). NCO frequency range: hardcoded `freq_range_t(0, 100e6)`, with an open TODO to query the manager class instead (AZDO 3375444). ([`b300_radio_control.cpp:408-419,413-415,499-501`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L408-L419))
- Tuning math: the NCO is programmed as the remainder after the RFLO snaps to the nearest allowed frequency; the NCO shift direction is negated between RX and TX since the two paths shift in opposite senses relative to the LO. ([`b300_experts.cpp:82-91`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L82-L91))
- Programming an RFLO is deduplicated per synthesiser: one `b300_rflo_programming_expert` per physical LO walks `rx0`/`rx1`/`tx0`/`tx1`, writes the PLL through the first path whose source names it — "we only need to program it once" — and only refreshes the coerced readback for the rest ([`b300_experts.cpp:93-130`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L93-L130)). Two channels sharing a synthesiser therefore cost one PLL write per retune.
- `set_lo_freq()` clips an `"RFLO"` request into `adrv9032_lo_freq_range`, but does not clip an `"NCO"` request at all — the NCO's 0–100 MHz range is published by `b300_radio_control` and enforced nowhere ([`host/lib/usrp/common/adrv9032_manager.cpp:159-193`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L159-L193)).
- All RFIC access is serialised on one mutex, held for the whole of every public `adrv9032_manager` method ([`adrv9032_manager.cpp:426,48`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L426)), so an LO write on one channel cannot interleave with a gain write on the other.

## Calibrations (init & tracking)

`adrv9032_manager::make()` accepts `init_cals`/`tracking_cals` block-args strings (default `"DEFAULT"`). ([`b300_radio_control.cpp:118-119`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L118-L119))

| Category | Members | Notes |
|---|---|---|
| Init cals | `RX_DC_OFFSET, ADC_RX, ADC_ORX, ADC_TXLB, TXDAC, TXBBF, TXLB_FILTER, TXLB_PATH_DLY, TX_ATTEN_CAL, HRM, TXQEC, TXLOL` | run once at init; `"OFF"` = none. [`adrv9032_ctrl.cpp:861-884`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L861-L884) |
| Tracking cals | `RX_QEC, RX_ADC, RXSPUR, TX_QEC, TX_LB_ADC` | continuous; [`adrv9032_ctrl.cpp:886-908`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L886-L908) |
| `"DEFAULT"` tracking set | `RX_QEC \| RX_ADC \| RXSPUR \| TX_LB_ADC` | **`TX_QEC` is excluded from default** — only included via `"ALL"` |
| `"ALL"` | all five tracking cals | |

`RX_DC_OFFSET` (DC-offset correction) runs only as an init cal (not present in the tracking-cal map), so it is not continuously re-applied during operation. `TXLOL` = TX LO-leakage init cal; `TXQEC`/`RX_QEC` = TX/RX IQ-imbalance (Quadrature Error Correction).

**Where the host API stops.** DC-offset and IQ-imbalance correction exist on this device only as the cals above — `RX_DC_OFFSET` as an init cal, `TXQEC`/`RX_QEC` as the quadrature-error cals — and there is no host-side manual override for either. `b300_radio_control_impl` implements none of `set_rx_dc_offset`, `set_tx_dc_offset`, `set_rx_iq_balance`, `set_tx_iq_balance`, so all four fall through to the RFNoC base class, which throws `uhd::not_implemented_error` ([`host/lib/rfnoc/radio_control_impl.cpp:957-1005`](../uhd/host/lib/rfnoc/radio_control_impl.cpp#L957-L1005)). The devtest harness states the same three gaps as product facts, in a per-product API skip list whose `B310` entry drops `set_rx_dc_offset`, `set_tx_dc_offset`, `set_rx_agc`, `set_rx_iq_balance` and `set_tx_iq_balance` under the comments "No DC offset on B310", "AGC not yet implemented" and "No IQ imbalance on B310" ([`host/tests/devtest/multi_usrp_test.py:777-789`](../uhd/host/tests/devtest/multi_usrp_test.py#L777-L789)) — the clearest in-tree statement of which host-facing RF APIs this device does not have. **INFERRED**: an API gap, not a silicon one; the corrections themselves run inside the ADRV9032, and the AGC wording ("not yet implemented", against the neighbouring x410 entry's "No AGC on ZBX") says the same about the gain-control mode.

## Profiles

Each of the two supported MCRs has its own ADI-generated binary profile blob loaded into the RFIC at `open()` time (STATED, [`host/lib/usrp/common/adrv9032_ctrl.cpp:121-132`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L121-L132); images manifest `b3xx_b310_fw_default`):

| MCR | Profile | Stream image |
|---|---|---|
| 122.88 MHz | `ADRV9032_PROFILE_122_88.bin` | `ADRV9032_STREAM_122_88.bin` |
| 125 MHz | `ADRV9032_PROFILE_125.bin` | `ADRV9032_STREAM_125.bin` |

Also loaded: `ADRV9032_FW.bin` (RFIC internal CPU firmware) and `ADRV9032_RX_GAIN_TABLE.csv` (gain table, above). The profiles are *not* opaque after all: their generator input is the JSON pair `host/lib/usrp/common/adrv903x_driver/images/{122_88MHz,125MHz}PalmaSettings.json` (per `…/images/ReadMe.txt:1-2`), which states the RFIC configuration in clear — 100 MHz signal bandwidth, 122.88/125 MS/s sample rates, ORx enabled at 4× rate, JESD204B L = 2 / M = 4 / F = 4 / S = 1 / K = 32 / Np = 16, subclass 1, part number `ADRV9032BBPZ-2T1` — and the shipped binaries decode to the same values against the driver's `adrv903x_DeviceProfile_t` layout (note 01 §3–§4). The two profiles differ only in the clock/sample-rate fields.

## Timed commands

- `set_command_time()` adds only a mutex lock around the base RFNoC implementation — no B310-specific timing logic beyond that. ([`b300_radio_control.cpp:999-1004`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L999-L1004))
- `_get_timed_command_enabled()` is true whenever the command time is not `ASAP`. ([`b300_radio_control.cpp:941-944`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L941-L944))
- When a timed LO/NCO tune is issued, the driver sleeps `ADRV9032_CMD_SLEEP_TIME = 0.008` s (8 ms) after issuing the command: "needed... to ensure the CPU on the ADRV9032 has time to process subsequent commands... In practice, this value needs to be 4ms, doubling to ensure a buffer." ([`host/lib/include/uhdlib/usrp/common/adrv9032_ctrl.hpp:37-41`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_ctrl.hpp#L37-L41); applied at [`b300_radio_control.cpp:624-626,654-655,671-673,684-686`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L624-L626))

## Clock / time sources

`get_time_sources()` / `get_clock_sources()` both return `{"internal", "external", "gpsdo", "sync", "sync_gpsdo"}`. ([`host/lib/usrp/b300/b300_mb_controller.cpp:238-240,287-290`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L238-L240))

Valid clock+time combinations (`get_sync_sources`, [`b300_mb_controller.cpp:417-430`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L417-L430)):

```
(internal, internal)
(external, internal)
(external, external)
(external, sync)
(external, sync_gpsdo)
(gpsdo, gpsdo)
(sync, sync)
(sync_gpsdo, sync_gpsdo)
```

`(sync, sync)` and `(sync_gpsdo, sync_gpsdo)` are the multi-device-sync entry points — see `03-*` §2/§7 for the multi-device synchronization walkthrough.

- Internal and GPSDO both feed LMK04832 `CLKin0` (or `CLKin2` on board revs other than rev 1); external/sync/sync_gpsdo feed `CLKin1`. ([`b300_mb_controller.cpp:327-348`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L327-L348))
- `system_ref_rate` is only sanity-checked at construction against `EXTERNAL_FREQ_OPTIONS = {10e6, 122.88e6, 125e6}` (`EXTERNAL_FREQ_OPTIONS`, [`host/lib/usrp/b300/b300_clock_ctrl.hpp:22`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.hpp#L22); [`b300_impl.cpp:424-430`](../uhd/host/lib/usrp/b300/b300_impl.cpp#L424-L430)); `set_sync_source()` then overrides it regardless of the requested value — `clock_source=external` always programs **10 MHz**, and `clock_source=sync`/`sync_gpsdo` always programs **the master clock rate** ([`b300_mb_controller.cpp:327-335`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L327-L335)). `set_ext_clk_rate()` additionally rejects anything that is neither 10 MHz nor exactly the MCR ([`b300_clock_ctrl.cpp:696-705`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.cpp#L696-L705)), so e.g. `clock_source=external,system_ref_rate=122.88e6` silently runs at 10 MHz, and a genuine 122.88 MHz external reference is only reachable on a 122.88 MHz-MCR board via `sync`/`sync_gpsdo`. (Note: the `10/25/30.72/122.88/125 MHz` list in the [`b310.sv:1008`](../uhd/fpga/usrp3/top/b300/b310.sv#L1008) FPGA comment describes the input buffer's capability, not any rate UHD can request — 25 and 30.72 MHz are unreachable from the host API, which also makes the 30.72 MHz-derived `set_max_delay 19.11` in [`timing.xdc:158-171`](../uhd/fpga/usrp3/top/b300/constraints/timing.xdc#L158-L171) a worst-case bound rather than an operating point.)
- GPSDO mode uses a GPS-disciplined LMK05318 DPLL feeding the LMK04832 jitter cleaner (see `01-hardware.md`-equivalent hardware doc for the clock-chain detail; not duplicated here).
- The [`sync_to_gps.cpp`](../uhd/host/examples/sync_to_gps.cpp) example special-cases the B310, waiting up to **600 s** for `ref_locked` (vs. 30 s for other Ettus devices), "because B310 takes much longer to lock as we need to wait for the DPLL to lock in order for the oscillator to actually be disciplined by the GPS chip rather than free-running." (diff in commit `e0f685a4a`, [`host/examples/sync_to_gps.cpp`](../uhd/host/examples/sync_to_gps.cpp))
- Known limitation: disabling time-source output is not supported — `UHD_LOG_WARNING("B300", "Disabling time source output is not supported.")`. ([`b300_mb_controller.cpp:451`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L451)) The same is true of clock-source output: `set_clock_source_out(false)` warns identically, "Disabling clock source output is not supported." ([`b300_mb_controller.cpp:441-445`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L441-L445))
- Known limitation: `set_sync_source()` throws (does not merely warn) if the LMK04832 fails to lock within 2000 ms of a clock-source change: `"Reference Clock PLL failed to lock to <src> clock source."` — switching clock sources is a hard-fail operation. ([`b300_mb_controller.cpp:387-390`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L387-L390)) In practice that check is only reachable during device construction — see the next bullet.
- **Known limitation: the clock and time source cannot be changed once the radio exists.** `b300_mb_controller` carries a `bool _radio_initialized` member ([`host/lib/usrp/b300/b300_mb_controller.hpp:127`](../uhd/host/lib/usrp/b300/b300_mb_controller.hpp#L127)) and a `set_radio_initialized()` setter ([`host/lib/usrp/b300/b300_mb_controller.cpp:755-758`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L755-L758)) that `b300_radio_control_impl`'s constructor calls immediately after `power_down_lmk04832_sysref()` ([`host/lib/usrp/b300/b300_radio_control.cpp:161`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L161)); `set_sync_source()` then throws before touching the hardware if the radio is up and either source differs — "Cannot change clock or time source after radio has been initialized. Please set clock and time source via device arguments during initialization." ([`host/lib/usrp/b300/b300_mb_controller.cpp:298-304`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L298-L304)). The code comment states the hardware reason: "If the clocking is changed after the ADRV9032 has been initialized, the signal is completely gone. If we want to support this in the future, we will likely need to reset or reinitialize some pieces of the ADRV9032, such as the JESD and clocking." ([`host/lib/usrp/b300/b300_mb_controller.cpp:295-297`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L295-L297)) — **STATED**, and the strongest in-tree statement on why the clock source, like the master clock rate, is an open-time-only argument: the JESD204B link does not survive a reference-clock change. The guard arrived with `v4.11.0.0-rc2` (commit `bc64ff0ad`, 2026-08-26); until rc1 `set_sync_source()` began straight at the valid-pair lookup with no such test ([`1c0dfa23d:host/lib/usrp/b300/b300_mb_controller.cpp:291-294`](../pre-pin/uhd-1c0dfa23d/host/lib/usrp/b300/b300_mb_controller.cpp#L291-L294)), so the change was attempted and failed, if at all, on the 2000 ms lock check above.

## Sensors

**Per-channel radio sensors** (identical names for RX and TX) — `get_rx/tx_sensor_names`:

| Sensor | Meaning | Source |
|---|---|---|
| `lo_locked` | RFLO PLL lock state (`sensor_value_t("LO", locked, "locked", "unlocked")`) | [`b300_radio_control.cpp:559-599`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L559-L599) |
| `temp_rfic` | Average RFIC die temperature, °C, via `adi_adrv903x_TemperatureGet` | [`adrv9032_ctrl.cpp:829-841`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L829-L841) |

**Motherboard sensors** — `b300_mb_controller::get_sensor_names()`:

`pcie_max_speed, pcie_negotiated_speed, pcie_max_width, pcie_negotiated_width, ref_locked, ref_stable, temp_middle, temp_pcie_connector_edge, temp_front_end, temp_fpga, input_voltage, input_power, input_current, lmk05318_priref_valid, gps_pps_present` — always present; plus, only when the GPS module is initialized: `gps_locked, gps_gpgga, gps_time, gps_gprmc, gps_lmk04832_lock, gps_lmk05318_dpll_freq_lock, gps_lmk05318_dpll_phase_lock`. ([`host/lib/usrp/b300/b300_mb_controller.cpp:455-600,572-600`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L455-L600))

GPS power state is driven by **`time_source`**, not `clock_source`: `set_sync_source()` lazily calls `_b300_gps_ctrl->initialize()` the first time `time_source` becomes `gpsdo` or `sync_gpsdo`, and calls `shutdown()` when it leaves those values — `shutdown()` powers the module off via `GPS_CTRL_REG = 0x0`, dropping both `GPS_RESET_N` and `GPS_ANT_PWR_EN`, i.e. the antenna bias too ([`b300_mb_controller.cpp:376-384`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L376-L384); [`b300_impl.cpp:432-437`](../uhd/host/lib/usrp/b300/b300_impl.cpp#L432-L437); bit definitions at [`b300_regs.hpp:291-292`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L291-L292)). `initialize()` sleeps 1 s after power-on before UBX configuration ([`b300_gps_control.cpp:124-128`](../uhd/host/lib/usrp/b300/b300_gps_control.cpp#L124-L128)). Note an in-code inconsistency: the four "GPS module not initialized" errors thrown when a GPS sensor is read before initialization say `"Set clock_source to gpsdo or sync_gpsdo to initialize."`, but the code actually keys on `time_source` ([`b300_mb_controller.cpp:516-551`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L516-L551)).

- `ref_locked` is a composite: LMK reference lock AND LMK05318 DPLL lock when GPS is initialized. ([`b300_mb_controller.cpp:473-482`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L473-L482))
- Temp sensors are sourced from a TMP468 chip (`temp_middle` = local sensor, `temp_pcie_connector_edge`/`temp_front_end`/`temp_fpga` = remote sensors 1/2/8). ([`b300_mb_controller.cpp:488-506`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L488-L506))
- Power monitor: INA231 at I2C address `0x40`. ([`host/lib/usrp/b300/b300_regs.hpp:151`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L151))
- GPS chip: u-blox, "configure it with the correct setting via UBLOX" ([`host/lib/usrp/b300/b300_gps_control.hpp:36`](../uhd/host/lib/usrp/b300/b300_gps_control.hpp#L36)).

## GPIO

- Single front-panel GPIO bank `"FP0"`, 10 pins (`B300_GPIO_SRC_NUM_PINS = 10`). ([`host/lib/usrp/b300/b300_mb_controller.hpp:22-25`](../uhd/host/lib/usrp/b300/b300_mb_controller.hpp#L22-L25); `get_gpio_banks()` at [`b300_radio_control.cpp:949-952`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L949-L952))
- Each of the 10 pins is independently source-selectable from radio channel 0 (`RF0`) or channel 1 (`RF1`) via a bitmask; default source is channel 0 for all 10 pins. ([`b300_mb_controller.hpp:22-25`](../uhd/host/lib/usrp/b300/b300_mb_controller.hpp#L22-L25))
- Separately, per-channel ATR-controlled register groups exist in the radio block itself: `ATR_LEDS`, `ATR_FP_GPIO`, `ATR_PALMA` (ADRV9032 GPIO control), `ATR_RF_PATH` (antenna/TDR switch), each offset by `ATR_CHAN_REG_OFFSET = 0x10` per channel. ([`host/lib/usrp/b300/b300_radio_control.hpp:37-42`](../uhd/host/lib/usrp/b300/b300_radio_control.hpp#L37-L42))
- LED ATR states: RX-only → `SR_RX_GREEN`; TX-only → `SR_TXRX_RED`; full-duplex → both. ([`b300_radio_control.cpp:61-67`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L61-L67))

## Blackout avoidance

Covered in full under "Frequency range and tuning architecture" above — the blackout condition, the 1 kHz/1 MHz RFLO search, and the NCO compensation that keeps the requested channel frequency exact.

## RFNoC image cores

Both image cores inherit a shared base ([`fpga/usrp3/top/b300/yaml_include/b310_radio_base.yml`](../uhd/fpga/usrp3/top/b300/yaml_include/b310_radio_base.yml)) containing:
- `duc0` (`duc.yml`, `NUM_PORTS: 2`)
- `ddc0` (`ddc.yml`, `NUM_PORTS: 2`)
- `radio0` (`radio.yml`, `NUM_PORTS: 2`, `EN_COMP_GAIN_TX: 1`, `EN_COMP_GAIN_RX: 1`)
- Two stream endpoints `ep0`/`ep1`, each with a 262144-byte ingress buffer.

| Image core | File | `image_core_name` | `chdr_width` | Additional blocks |
|---|---|---|---|---|
| DRAM FIFO | [`b310_fifo_rfnoc_image_core.yml`](../uhd/fpga/usrp3/top/b300/b310_fifo_rfnoc_image_core.yml) | `usrp_b310_fpga_fifo` | 128 | `fifo0` (`axi_ram_fifo.yml`): `NUM_PORTS: 2`, `MEM_DATA_W: 64`, `MEM_ADDR_W: 30`, `MEM_CLK_RATE: 200e6`, `OUT_FIFO_SIZE: 14`; inserted **between** each stream endpoint and DUC, giving each TX channel a large DRAM-backed FIFO ahead of the DUC. Two non-overlapping 512 MiB address ranges (`FIFO_ADDR_BASE`/`MASK`). |
| Replay | [`b310_replay_rfnoc_image_core.yml`](../uhd/fpga/usrp3/top/b300/b310_replay_rfnoc_image_core.yml) | `usrp_b310_fpga_replay` | 128 | `replay0` (`replay.yml`): `NUM_PORTS: 2`, `MEM_DATA_W: 64`, `MEM_ADDR_W: 30`; connects to two **separate** stream endpoints `ep2`/`ep3` (65536-byte buffers) for DRAM record/playback, independent of the live RX0/RX1/TX0/TX1 signal path through `duc0`/`ddc0`/`radio0`. |

Both top-level cores set `device: 'b310'`, `default_target: 'B310'`, and BSP parameters `NUM_PORTS_PER_RADIO: 2, ENABLE_DRAM: True, PCIE_LINK_WIDTH: 4`.

```mermaid
graph LR
  subgraph "usrp_b310_fpga_fifo"
    EP0F[ep0] --> FIFO0[fifo0 in_0]
    FIFO0F[fifo0 out_0] --> DUC0F[duc0]
    DUC0F --> R0F[radio0 ch0]
    R0F --> DDC0F[ddc0]
    DDC0F --> EP0F
    FIFO0F -.axi_ram.-> DRAMF[DRAM 2x512MiB]
  end
```

```mermaid
graph LR
  subgraph "usrp_b310_fpga_replay"
    EP0R[ep0] --> DUC0R[duc0] --> R0R[radio0 ch0] --> DDC0R[ddc0] --> EP0R
    EP2R[ep2] --> REPLAY0[replay0 ch0] --> EP2R
    REPLAY0 -.axi_ram.-> DRAMR[DRAM]
  end
```

Manifest names: `b3xx_b310_fpga_default`, `b3xx_b310_fw_default`. ([`images/manifest.txt:64-65`](../uhd/images/manifest.txt#L64-L65)) The manifest line names neither image core, but the package ships **both** `.bit` files ([`fpga/usrp3/tools/utils/image_package_mapping.py:352-357`](../uhd/fpga/usrp3/tools/utils/image_package_mapping.py#L352-L357)) and the loader defaults to `replay` (see Open questions).

## ADRV9032 datasheet specs (web research) vs. what UHD exposes

**Updated 2026-08-23 — the datasheet was obtained and read.** The ADRV9032R Data Sheet Rev. A (163 pp.) and UG-2278 Rev. B (207 pp.) were downloaded by hand from analog.com (the host is unreachable from this workspace by every automated route) and are cited below by URL + printed page number; they are deliberately not redistributed in this bundle. The figures in the table are therefore **STATED from ADI**, no longer search-snippet grade. Note 01 §16 carries the full confirmed specification table, §16b what UG-2278 settles about the profile, stream image, clock plan and blackout mechanism.

| Spec | ADRV9032(R) datasheet claim (web) | What UHD/B310 exposes | Consistent? |
|---|---|---|---|
| Channels | 2 TX / 2 RX / 2 observation-RX (2T2R2ORx) | 2 TX / 2 RX exposed; observation RX unused (`ADRV_ORXA/B_CTRL` tied `1'b0`, per hardware findings) | Consistent — B310 doesn't wire up ORx |
| Bandwidth | Tx large-signal (instantaneous) 200 MHz max, Tx synthesis 450 MHz max, Rx signal 200 MHz max, ORx 450 MHz max (data sheet p. 1, 4, 7) | Hardcoded 100 MHz (TODO, no query API) | **Resolved**: the chip ceiling is 200 MHz and the loaded profile configures 100 MHz (note 01 §3), so UHD's constant matches the profile, not the silicon — the B310 uses half the ADRV9032's instantaneous bandwidth |
| Digital interface | JESD204B/C, 8 serializer + 8 deserializer lanes, up to 16.5 Gb/s | Only 2 TX + 2 RX GTX lanes used, framer0/deframer0 only | Consistent — B310 uses a fraction of the chip's total JESD capability |
| LO | Two **integrated** RF LO synthesizers: one core fractional-N PLL plus a second RF LO PLL for multiband spacing > 200 MHz or split Tx/Rx planning, out of four on-chip PLLs (data sheet p. 1). The "dual external LO inputs" of the same feature list are an **`ADRV9032RBBPZ-2T1`-only option** — "External LO paths are supported on the ADRV9032RBBPZ-2T1 model" (p. 1); their 3.55–12 GHz input range and powers-of-two divider live in Table 1 (pp. 15–16) | Two RFLO synthesizers `LO0`/`LO1`, independently assignable per channel/direction, plus a per-path NCO; no external-LO source is offered anywhere in the driver ([`host/lib/usrp/b300/b300_radio_control.cpp:387-407`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L387-L407)) | **Consistent — corrected 2026-08-26.** The earlier "dual external LO" reading came from the EngineerZone Q&A and does not apply to the B310's non-`R` `ADRV9032BBPZ-2T1` (note 01 §16) |
| Duplex | TDD + FDD | Full-duplex ATR states present in UHD | Consistent |
| Package | 506-ball ball grid array, thermally enhanced [BGA_ED], option BP-506-1, −40 °C to +110 °C; orderable as `ADRV9032BBPZ-2T1` (tray) or `ADRV9032BBPZRL-2T1` (reel) (data sheet p. 163) | the profile binary names `ADRV9032BBPZ-2T1` (note 01 §3) | Consistent — the B310 uses the non-`R` model, i.e. without the external-LO paths |
| Noise figure | 10.2 dB @ 450 MHz, 11.8 @ 1800, 13.5 @ 3500, 15 dB @ 7100 MHz, 0 dB attenuation (data sheet p. 8) | not exposed | — (first ADI-stated NF for this part in these notes) |
| Tx output power | 5.5 dBm @ 450 MHz falling to 2 dBm @ 7100 MHz, CW at 0 dBFS and 0 dB attenuation (data sheet p. 4) | not exposed | — |
| Power consumption | 4.82 W, TDD, 200 MHz iBW/OBW, "typical use case" (data sheet p. 1) | not exposed | — (chip only; board total unknown) |
| Tuning range (chip-level) | LO tunable range **450 MHz to 7125 MHz**; RF range **350 MHz to 7225 MHz**, footnoted "RF range = LO tuning range ± (large-signal bandwidth/2)" (data sheet p. 1) | 350 MHz – 7.225 GHz (UHD-configured, via profile + NCO) | **Exact match, both numbers.** ADI's footnote also confirms the ±100 MHz NCO extension note 01 §3 had inferred |
| Price | No distributor listing found anywhere (ADI, Mouser, DigiKey, Arrow, Avnet) as of 2026-08-21 | n/a | — |

Web sources for the above: ADRV9032R product page (https://www.analog.com/en/products/adrv9032r.html), ADRV9032R datasheet PDF (https://www.analog.com/media/en/technical-documentation/data-sheets/adrv9032r.pdf), ADI EngineerZone Q&A "What are the key specifications of ADRV9032?" (https://ez.analog.com/rf/wide-band-rf-transceivers/design-support-adrv9032/f/q-a/599541/what-are-the-key-specifications-of-adrv9032).

Still not stated by ADI in either document (both read end to end, 2026-08-23): **process node**, die size, the identity of the two embedded ARM cores (described only as "dual core embedded ARM processors"), **ADC/DAC bit resolution**, **lifecycle/availability status**, and **price** — for the part or for any of the three evaluation boards. DPD/CFR is settled by omission: the ADRV9032R data sheet describes no on-chip DPD or CFR, and the public ADRV904x API's DFE files have no counterpart in the vendored ADRV903x tree (note 01 §16a).

## Known limitations / TODOs (from code comments and code reading)

1. RX/TX bandwidth get/range hardcoded to 100 MHz — no live query from the "Palma API" (AZDO 3023560). ([`b300_radio_control.cpp:355-357`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L355-L357), ×4)
2. NCO frequency range hardcoded to `(0, 100e6)` instead of querying the manager class (AZDO 3375444). ([`b300_radio_control.cpp:414,500`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L414))
3. RX gain-table mapping (`gainIndex = gain*2 + 183`) explicitly marked provisional pending hardware-team finalization (AZDO 3263363). ([`adrv9032_ctrl.cpp:713-721`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L713-L721))
4. `MAX_TX_ATTENUATION` capped at 41.5 dB instead of the User Guide's 41.95 dB "because no signal is seen programming that level." ([`adrv9032_ctrl.cpp:85-88`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L85-L88))
5. RX AGC explicitly marked "currently untested as it is not used by any devices," not surfaced above the low-level driver. ([`adrv9032_ctrl.cpp:746,758`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L746))
6. No runtime master-clock-rate/sample-rate changes; requests are coerced back with only a warning, not an error. ([`b300_impl.cpp:363-370`](../uhd/host/lib/usrp/b300/b300_impl.cpp#L363-L370); [`b300_radio_control.cpp:191-200`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L191-L200))
7. Disabling time-source output is not supported. ([`b300_mb_controller.cpp:451`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L451))
8. JESD204B link init is retried up to 25 times and described in-code as flaky: "We have seen this fail as many as 12 times before passing, give some cushion to that." ([`b300_radio_control.cpp:1006-1093`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L1006-L1093), comment at `:1009-1011`)
9. `adrv9032_manager::set_frequency()` — a complete second implementation of the channel-tuning split, without blackout avoidance and without the 125 MHz band-edge case — has no caller anywhere in the tree ([`host/lib/usrp/common/adrv9032_manager.cpp:43-138`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L43-L138), declared at [`host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp:67-70`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp#L67-L70); those two are the only occurrences of the name), and its timed-tuning path returns `coerced_freq + _tx_nco_freq[chan]` / `+ _rx_nco_freq[chan]` ([`host/lib/usrp/common/adrv9032_manager.cpp:117-121`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L117-L121)), which disagrees with `get_frequency()` ([`host/lib/usrp/common/adrv9032_manager.cpp:140-147`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L140-L147)) at the band edges. **STATED.** Two further defects in the same function were fixed by `9291d7e18` (2026-08-26): until rc1 the NCO state was one `double` pair shared by both channels ([`1c0dfa23d:host/lib/usrp/common/adrv9032_manager.cpp:418-419`](../pre-pin/uhd-1c0dfa23d/host/lib/usrp/common/adrv9032_manager.cpp#L418-L419)) and the in-range branch zeroed the other direction's NCO ([`1c0dfa23d:host/lib/usrp/common/adrv9032_manager.cpp:90-105`](../pre-pin/uhd-1c0dfa23d/host/lib/usrp/common/adrv9032_manager.cpp#L90-L105)); at the pin the state is `std::array<double, ADRV9032_NUM_CHANNELS> _tx_nco_freq{}` / `_rx_nco_freq{}` ([`host/lib/usrp/common/adrv9032_manager.cpp:427-428`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L427-L428)) with `constexpr size_t ADRV9032_NUM_CHANNELS = 2` ([`host/lib/usrp/common/adrv9032_manager.cpp:20`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L20)) and three `UHD_ASSERT_THROW(chan < ADRV9032_NUM_CHANNELS)` guards ([`host/lib/usrp/common/adrv9032_manager.cpp:49,143,157`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L49)), and the branch is nested per direction ([`host/lib/usrp/common/adrv9032_manager.cpp:94-112`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L94-L112)). That the function still has no caller strengthens the "left behind" reading. See "Frequency range and tuning architecture".
10. At 125 MHz master clock rate the band-edge branches ask for up to 101 MHz of NCO shift ([`b300_experts.cpp:24-28,34-38`](../uhd/host/lib/usrp/b300/b300_experts.cpp#L24-L28)), 1 MHz beyond the NCO range the driver itself publishes ([`b300_radio_control.cpp:413-415`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L413-L415)), and nothing clips it on the way to the chip ([`adrv9032_manager.cpp:172-193`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L172-L193)).
11. ~~`adrv9032_manager::set_lo_source()` compares an NCO source against the literal `"NC0"` — digit zero, not letter O — so the only value `get_lo_source()` ever returns for the NCO would be rejected.~~ **Fixed before the pin.** The typo stood at rc1 ([`1c0dfa23d:host/lib/usrp/common/adrv9032_manager.cpp:236`](../pre-pin/uhd-1c0dfa23d/host/lib/usrp/common/adrv9032_manager.cpp#L236)) and was corrected by `e8079eca4` (2026-08-26); the comparison now reads `if (src != "NCO")` ([`host/lib/usrp/common/adrv9032_manager.cpp:245`](../uhd/host/lib/usrp/common/adrv9032_manager.cpp#L245)) — **STATED**. It was unreachable either way, and still is: `b300_radio_control_impl::set_rx_lo_source()`/`set_tx_lo_source()` treat `name == "NCO"` as a no-op and never call down ([`b300_radio_control.cpp:431-433,517-519`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L431-L433)).
12. ~~**The RX AGC channel mask is reversed relative to every other channel mapping in the same file.**~~ **Fixed before the pin** — found by inspection on 2026-08-27 in the tree as it then stood, `v4.11.0.0-rc1`. `adrv9032_ctrl.cpp` maps host channel 0 onto the ADRV9032's `ADI_ADRV903X_RX4` at six sites — RX NCO enable ([`adrv9032_ctrl.cpp:485`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L485)), RX NCO set ([`adrv9032_ctrl.cpp:537`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L537)), RX NCO readback ([`adrv9032_ctrl.cpp:558`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L558)), RX attenuation ([`adrv9032_ctrl.cpp:639`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L639)), manual RX gain set ([`adrv9032_ctrl.cpp:716`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L716)) and RX gain get ([`adrv9032_ctrl.cpp:730`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L730)) — but at rc1 mapped it onto `ADI_ADRV903X_RX0` at exactly two, the AGC pair: `rxGainCtrlModeCfg.rxChannelMask = chan == 0 ? ADI_ADRV903X_RX0 : ADI_ADRV903X_RX4;` in `set_rx_agc()` and the identical expression for `rx_chan` in `get_rx_agc()` ([`1c0dfa23d:host/lib/usrp/common/adrv9032_ctrl.cpp:751,762`](../pre-pin/uhd-1c0dfa23d/host/lib/usrp/common/adrv9032_ctrl.cpp#L751)), so `set_rx_agc(true, 0)` would have put the *other* physical receiver into AGC mode. `b8d34e36b` "adrv9032: correct channel assignment for agc" flips both; at the pin they read `chan == 0 ? ADI_ADRV903X_RX4 : ADI_ADRV903X_RX0` and agree with the other six sites ([`adrv9032_ctrl.cpp:751,762`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L751)) — **STATED**. There never was a user-visible effect, because nothing calls either function (item 5), and item 5 itself is unchanged: the AGC is still not surfaced above the low-level driver, and the "currently untested as it is not used by any devices" comments stand at [`adrv9032_ctrl.cpp:746,758`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L746).

## Open questions

*The canonical, cross-note list is the README's "Consolidated open questions"; this section keeps the note-local detail and marks resolved items in place.*

- ~~ADRV9032 profile internals are opaque binary blobs~~ — resolved: the profile-generator JSON in `adrv903x_driver/images/` (and the decoded binaries) state a 100 MHz signal bandwidth for RX and TX, so UHD's hard-coded 100 MHz *does* match the profile (see "Bandwidth"). The internal decimation/interpolation chain and PFIR coefficients are still not spelled out in the JSON (`pfir_mode 0`, no filter tables). Still not recoverable from either source: `N` (only `Np` is stored), an explicit `L` field (derived from the lane-enable masks), the opaque 128-bit `featureMask`, and the on-chip meaning of the auxiliary-SYSREF dividers.
- ~~Which of `usrp_b310_fpga_fifo` vs. `usrp_b310_fpga_replay` corresponds to the `b3xx_b310_fpga_default` manifest entry~~ — **resolved**: the package ships both ([`fpga/usrp3/tools/utils/image_package_mapping.py:352-357`](../uhd/fpga/usrp3/tools/utils/image_package_mapping.py#L352-L357)), and the image loader chooses between them from the `fpga=` loader arg, whose default is `"replay"` ([`host/lib/usrp/b300/b300_image_loader.cpp:27,743`](../uhd/host/lib/usrp/b300/b300_image_loader.cpp#L27)). Note 05 §5 item 2.
- ~~The `radio.yml`, `axi_ram_fifo.yml`, and `replay.yml` RFNoC block descriptors were not found as text files in this repo snapshot~~ — **resolved 2026-08-26**: they were looked for in the wrong tree. All three are checked in under `host/include/uhd/rfnoc/blocks/`, and the parameter defaults the bullet wanted are literal there — [`host/include/uhd/rfnoc/blocks/radio.yml:12-21`](../uhd/host/include/uhd/rfnoc/blocks/radio.yml#L12-L21) gives `NUM_PORTS: 2`, `ITEM_W: 32`, **`EN_COMP_GAIN_TX: 0`**, **`EN_COMP_GAIN_RX: 0`**, `CTRL_FIFO_SIZE: 512`, with `host/include/uhd/rfnoc/blocks/replay.yml` and `host/include/uhd/rfnoc/blocks/axi_ram_fifo.yml` beside it. Note 04 §8.2 reads the same parameters back out of the generated image cores, so descriptor and generated instantiation agree.
- ~~The exact JESD204B lane rate is not present as an explicit constant in the repo~~ — resolved from the profile JSON and binaries: L = 2, M = 4, F = 4, S = 1, K = 32, Np = 16, subclass 1 → 4.9152 Gb/s/lane at 122.88 MHz, 5.000 Gb/s at 125 MHz (note 01 §4). The host-side constants (`JESD_NUM_QPLLS=1`, `JESD_NUM_CPLLS=2`, 8 ns GTX out-clock) are consistent with it.
- ~~Whether `NUM_PORTS_PER_RADIO` could validly be anything other than 2 is unclear from code alone~~ — **resolved 2026-08-26**: it cannot. The BSP carries a `severity: error` check on `${ (parameters['NUM_PORTS_PER_RADIO'] == 2) }` whose message tells the user to *remove* the parameter rather than change it ([`host/include/uhd/rfnoc/core/b310_bsp.yml:17-22`](../uhd/host/include/uhd/rfnoc/core/b310_bsp.yml#L17-L22)), so the image builder refuses any other value outright — the B310 is architecturally fixed at 2×2, not a general N-channel platform (**STATED** mechanism, **INFERRED** intent).
- ~~ADRV9032 chip-level tuning range, noise figure, power consumption and DPD/CFR support could not be confirmed from public web sources~~ — **resolved 2026-08-23**: all four are in the comparison table above, STATED from the ADRV9032R data sheet with printed page numbers (note 01 §16), DPD/CFR by omission. **Price and availability remain a genuine null** — no distributor lists the part under any of its names (note 06 §4b); the residual specs ADI does not publish anywhere are listed directly under that table.
- ~~ADI's canonical part name is "ADRV9032R"; whether this differs functionally from the "ADRV9032" name used throughout the UHD codebase was not resolved~~ — **resolved 2026-08-23**: "ADRV9032R" is the title of ADI's data sheet and the model name of the external-LO variant `ADRV9032RBBPZ-2T1` (data sheet p. 1); the B310 uses the non-`R` `ADRV9032BBPZ-2T1` (Package row above; note 01 §16).

## Sources

**Code (repo-relative to the bundled [`uhd/`](../uhd/) snapshot, commit `874c196fe` = `v4.11.0.0-rc2`, 2026-08-26):**
- [`host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp)
- [`host/lib/usrp/b300/b300_radio_control.hpp`](../uhd/host/lib/usrp/b300/b300_radio_control.hpp)
- [`host/lib/usrp/b300/b300_radio_control.cpp`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp)
- [`host/lib/usrp/b300/b300_experts.hpp`](../uhd/host/lib/usrp/b300/b300_experts.hpp)
- [`host/lib/usrp/b300/b300_experts.cpp`](../uhd/host/lib/usrp/b300/b300_experts.cpp)
- [`host/lib/usrp/b300/b300_regs.hpp`](../uhd/host/lib/usrp/b300/b300_regs.hpp)
- [`host/lib/usrp/b300/b300_clock_ctrl.hpp`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.hpp)
- [`host/lib/usrp/b300/b300_clock_ctrl.cpp`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.cpp)
- [`host/lib/usrp/b300/b300_impl.cpp`](../uhd/host/lib/usrp/b300/b300_impl.cpp)
- [`host/lib/usrp/b300/b300_mb_controller.cpp`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp)
- [`host/lib/usrp/b300/b300_mb_controller.hpp`](../uhd/host/lib/usrp/b300/b300_mb_controller.hpp)
- [`host/lib/usrp/b300/b300_gps_control.hpp`](../uhd/host/lib/usrp/b300/b300_gps_control.hpp)
- [`host/lib/usrp/b300/b300_image_loader.cpp`](../uhd/host/lib/usrp/b300/b300_image_loader.cpp)
- [`host/lib/usrp/common/adrv9032_ctrl.cpp`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp)
- [`host/lib/include/uhdlib/usrp/common/adrv9032_ctrl.hpp`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_ctrl.hpp)
- [`host/lib/usrp/common/adrv903x_driver/images/ADRV9032_RX_GAIN_TABLE.csv`](../uhd/host/lib/usrp/common/adrv903x_driver/images/ADRV9032_RX_GAIN_TABLE.csv)
- [`host/tests/b310_blackout_avoidance_test.cpp`](../uhd/host/tests/b310_blackout_avoidance_test.cpp)
- [`host/include/uhd/rfnoc/core/b310_bsp.yml`](../uhd/host/include/uhd/rfnoc/core/b310_bsp.yml)
- [`host/examples/sync_to_gps.cpp`](../uhd/host/examples/sync_to_gps.cpp) (diff in commit `e0f685a4a`)
- [`fpga/usrp3/top/b300/yaml_include/b310_radio_base.yml`](../uhd/fpga/usrp3/top/b300/yaml_include/b310_radio_base.yml)
- [`fpga/usrp3/top/b300/b310_fifo_rfnoc_image_core.yml`](../uhd/fpga/usrp3/top/b300/b310_fifo_rfnoc_image_core.yml)
- [`fpga/usrp3/top/b300/b310_replay_rfnoc_image_core.yml`](../uhd/fpga/usrp3/top/b300/b310_replay_rfnoc_image_core.yml)
- [`fpga/usrp3/top/b300/constraints/b310.xdc`](../uhd/fpga/usrp3/top/b300/constraints/b310.xdc)
- [`images/manifest.txt`](../uhd/images/manifest.txt)
- `host/docs/devices/usrp_b3xx.dox` — the B310 manual page, added for `v4.11.0.0-rc2` by `0e9a62834`: gain ranges, antenna names, tuning range, master clock rates, the `init_cals`/`tracking_cals` tables, blackout avoidance and the shared-LO model, all matching this note's reconstruction

**Superseded code (UHD `v4.11.0.0-rc1`, commit `1c0dfa23d`, 2026-08-16) — what the pinned tree replaced:**
- `1c0dfa23d:host/lib/usrp/common/adrv9032_manager.cpp` — the `"NC0"` typo and the shared, non-per-channel NCO state (items 9 and 11)
- `1c0dfa23d:host/lib/usrp/common/adrv9032_ctrl.cpp` — the reversed AGC channel mask (item 12)
- `1c0dfa23d:host/lib/usrp/b300/b300_mb_controller.cpp` — `set_sync_source()` before the radio-initialized guard ("Clock / time sources")
- The commits that closed those three, all 2026-08-26: `e8079eca4`, `9291d7e18`, `b8d34e36b`, `bc64ff0ad`

**Web:**
- ADRV9032R Datasheet and Product Info — https://www.analog.com/en/products/adrv9032r.html
- Data Sheet – ADRV9032R (PDF) — https://www.analog.com/media/en/technical-documentation/data-sheets/adrv9032r.pdf
- "What are the key specifications of ADRV9032?" — ADI EngineerZone Q&A — https://ez.analog.com/rf/wide-band-rf-transceivers/design-support-adrv9032/f/q-a/599541/what-are-the-key-specifications-of-adrv9032
- ADRV9032R Data Sheet, Rev. A (163 pp.) — https://www.analog.com/media/en/technical-documentation/data-sheets/adrv9032r.pdf (downloaded 2026-08-23, not redistributed)
- UG-2278, ADRV903x System Development User Guide, Rev. B (207 pp.) — https://www.analog.com/media/en/technical-documentation/user-guides/adrv903x-ug-2278.pdf (downloaded 2026-08-23, not redistributed)
- Design Support ADRV9032 — EngineerZone — https://ez.analog.com/rf/wide-band-rf-transceivers/design-support-adrv9032
- ADRV9002 / ADRV9026 / ADRV9029 / ADRV9040 / ADRV9042 / ADRV9044 product pages — https://www.analog.com/en/products/adrv900x-family (individual URLs: adrv9002.html, adrv9026.html, adrv9029.html, adrv9040.html, adrv9042.html, adrv9044.html)
- AD9361 Datasheet and Product Info — https://www.analog.com/en/products/ad9361.html
- ADRV9026BBCZ — DigiKey product page (pricing proxy) — https://www.digikey.com/en/products/detail/analog-devices-inc/ADRV9026BBCZ/10820166
