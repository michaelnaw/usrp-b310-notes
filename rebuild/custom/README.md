# `rebuild/custom/` — five custom RFNoC images built and simulated on the 2026.1 port

Evidence for note 04 §9.5. First built and simulated 2026-08-22/23 against
`v4.11.0.0-rc1`; rebuilt and re-simulated 2026-08-27/28 on `v4.11.0.0-rc2` (`874c196fe`);
rebuilt and re-simulated again 2026-09-05/06 on `323d066e6` (v4.11.0.0-rc3), and every
report and figure below is from that third run; the final release `0d7ed3b1a` (v4.11.0.0, tagged 2026-09-08) changes nothing under `fpga/` — none of its nine commits touches it (`pre-pin/commits-323d066e6-to-0d7ed3b1a.txt`) — so this rc3 run remains the evidence, unregenerated. Everything here was produced on the port
branch described in `../README.md` with Vivado 2026.1 BASIC; the tree's own
`rfnoc_image_builder` was built from the sources. Nothing was run on hardware.

| File | What it is |
|---|---|
| `b310_{min,dsp,dram,oot,stress}_rfnoc_image_core.yml` | The five image-core descriptions. `min`: radio only, `ENABLE_DRAM: False`. `dsp`: stock base + fft (1k) + siggen + moving_avg. `dram`: 4-channel replay (`NUM_DRAM_CHANS: 4`). `oot`: stock base + the out-of-tree `gain16` block via `-I`. `stress`: replay ×2 + fft (4k) + siggen + moving_avg + 2× gain16, 6 stream endpoints. |
| `usrp_b310_fpga_<image>.rpt` | The `build.rpt` of each image (utilization + timing summary), identical in structure to the shipped reports. All five say "All user specified timing constraints are met." |
| `xsim_basic_instance_cap.txt` | The three lines of `simulate.log` in which XSim refuses to run `rfnoc_block_fft_all_tb` under the BASIC licence tier (306,667 instances > 50,000). |
| `gain16.yml`, `rfnoc_block_gain16.sv`, `rfnoc_block_gain16_tb.sv` | The out-of-tree block: descriptor (note the `fpga_includes:` stanza), RTL (ctrlport gain register + I/Q multipliers), and its 5-test XSim testbench. Scaffolded with `rfnoc_modtool create` / `add`. |
| `tb/b310_image_core_tb.sv`, `tb/Makefile`, `tb/gen_expect.py` | The image-core testbench: instantiates the image builder's generated `rfnoc_image_core.sv` and drives it over the PCIe CHDR port as the UHD host would (management discovery, crossbar routes, stream-endpoint configuration, control packets to the core kernel and the blocks, host-style flush-and-reset, output-stream start, a radio RX acquisition). No equivalent exists in the UHD tree. |

Results (tool time on a 16-thread / 16 GB machine, `-j 2`; the five builds ran back to
back from 2026-09-05 23:43 to 2026-09-06 01:37, all `rc 0`, 0 errors):

| Image | Build | WNS / WHS (ns) | LUT | BRAM | DSP | Image-core simulation |
|---|---|---|---|---|---|---|
| `min` | 12.9 min | +0.203 / +0.048 | 33.17 % | 62.13 % | 16 | 9/9 tests, RX samples verified |
| `dsp` | 23.3 min | +0.118 / +0.011 | 56.58 % | 79.89 % | 236 | not run (needs the fft/cordic IP in the harness Makefile) |
| `dram` | 27.1 min | +0.185 / +0.018 | 63.55 % | 94.49 % | 192 | 9/9 |
| `oot` | 18.8 min | +0.159 / +0.046 | 48.11 % | 70.22 % | 196 | 9/9 |
| `stress` | 32.0 min | +0.194 / +0.048 | 70.72 % | 96.29 % | 252 | not run |

**`stress` met timing at `BUILD_SEED=0` again**, as it did on rc2, so this directory holds
no seed-retry report and no seed-0 timing report: the failing one below belonged to the
rc1 run and is not part of this evidence set. On the rc1 tree the same image failed seed 0
at WNS −0.859 ns — 480 failing endpoints, all inside the encrypted host-interface
netlist's PCIe PIPE clock — and needed `BUILD_SEED=1`, the retry CI itself relies on
(`repeat_fpga_build.py --num 2`). The image has been ≈2 points of the device smaller since
rc2 (72.88 % LUT on rc1, 70.76 % on rc2, 70.72 % here — the tree-wide FIFO shrink the
stock images show), and its +0.194 ns is the widest setup slack of the three runs
(rc1 at seed 1 +0.137, rc2 at seed 0 +0.115); at this utilization a one-shot build remains
a coin toss rather than a guarantee.

Block testbenches (`make xsim` per block, run 2026-09-06 06:43–06:59 with no build
running): moving_avg 10/10, siggen 11/11, duc 2/2, ddc 2/2, replay 16/16, radio 129/129,
gain16 5/5 — every run `PASSED`, `failed=0`, and identical counts to the rc2 and rc1 runs.
`rfnoc_block_fft_all_tb` again did not run: given the machine to itself it reached the
licence check and was refused by the BASIC-tier instance cap, 306,667 instances against a
maximum of 50,000 — the same figure as on rc2 (`xsim_basic_instance_cap.txt`). One of the
testbenches that passed here, the radio block's, is among the seven entries upstream added
to `fpga/usrp3/tools/utils/testbenches.excludes` at rc2 — six of them under "exclude
testbenches with Vivado Simulator kernel fatal errors" — and it nevertheless ran clean,
129/129. The image-core testbench (tier 5) ran last, 2026-09-06 06:58–07:04, and passes
9/9 on `min` (35 s), `oot` (145 s) and `dram` (168 s).
