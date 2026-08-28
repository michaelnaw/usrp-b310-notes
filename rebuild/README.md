# `rebuild/` — the B310 images rebuilt with Vivado 2026.1 (free BASIC tier)

This directory is the bundle's own evidence that the two stock B310 FPGA images can be
built from the pinned UHD tree (`874c196fe`) with **AMD Vivado 2026.1 under the free
BASIC licence** — the first Vivado release whose free tier covers the XC7K325T
(UG973 2026.1, "Device Availability by Subscription Tier": Kintex-7 *All*) — instead of
the pinned, paid-licence `2021.1_AR76780`. First done 2026-08-22 against
`v4.11.0.0-rc1` (`1c0dfa23d`); redone in full 2026-08-27/28 after the bundle was re-pinned
to `v4.11.0.0-rc2`, and everything in this directory is from that second run. The port
branch rebased onto `874c196fe` with no conflict and no new edit: the same nine files, the
same 29 insertions and 10 deletions. Both runs used the same 16-thread / 16 GB
Ubuntu 24.04 machine. No hardware was involved: the success criterion is "closes timing
and matches the shipped build reports". Apart from the profile decoder and its report under `shipped/`, it is the only material
in the bundle produced by running a tool rather than reading a file; the notes cite it as `rebuild/<file>:line`.

| File | What it is |
|---|---|
| `usrp_b310_fpga_replay.rpt`, `usrp_b310_fpga_fifo.rpt` | The `build.rpt` of each image as produced by the unmodified UHD flow (`report_utilization` + `report_timing_summary`, same structure as the shipped `shipped/b3xx_b310_fpga_default-g05443d3/*.rpt`), 645 lines each. Header lines 1–10 record tool build 6511674, date and host; both were written 2026-08-27, at 22:39 and 23:02. |
| `port-vivado-2026.1.patch` | The complete diff against `874c196fe` needed to build (9 files, 11 hunks, 29+/10−; the ninth file's hunk, lines 137-149, is the tree-wide `--CHECK` fix found during the custom-image work of `custom/`). Byte-identical to the rc1 patch apart from the `b310.sv` blob hashes in its `index` line, so the hunk order and every hunk's line range are the ones the notes already cite. |
| `clk_wiz_input_bufg_regression.md` | Research note on the one functional change the port needed (a Clocking Wizard behaviour change), with AMD documentation references. |
| `generated/{replay,fifo}/rfnoc_image_core.sv`, `.vh`, `Makefile.inc`; `generated/synth_params.txt` | The image cores exactly as `rfnoc_image_builder` generated them for the two builds above (the sources synthesised into the bitstreams whose reports are in this directory), plus the `synth_design` command line and parameter bindings extracted from the build logs. Note 04 §8.2 reads the block graph and every instantiation parameter from them. The command line carries `GIT_HASH=32'h0307d457` (`generated/synth_params.txt:6`): `git-hash.sh` stamps the 7-char HEAD of the *build checkout* — the port branch tip — not the upstream pin, with a leading `0` nibble for a clean tree. |
| `netlists/` | What Vivado exposes of the three encrypted netlists after `read_edif` + `link_design`: instance→module maps, per-hierarchy and flat utilization reports, the unique module-name list, and a hierarchical utilization report of the whole routed `replay` image (the netlists' in-context cost, regenerated from this rebuild's checkpoint). Module names and resource counts only — no RTL, ports or connectivity; the `.edf` payloads stay excluded. Notes 01 §4/§9, 03 and 04 §5 cite it. See `netlists/README.md`. |
| `host/` | Host-side evidence, re-run 2026-08-27/28: **two** builds of the B310 host library on stock Ubuntu 24.04 with no NI or Ettus package — build A without the `nib310rio` header (188 objects, no B310 code at all) and build B with the header the pin deleted, restored from `pre-pin/` (263 objects, the full stack) — in `build-summary.txt`; the `b310_blackout_avoidance_test` run (`ctest-b310-verbose.txt`), the computed ioctl request codes of the absent `nib310rio` driver and the Windows `CTL_CODE`s (`ioctl_linux.txt`, `ioctl_windows.txt`, `dmaheap.txt`, with the `.c` generators), and a blackout-frequency density sweep (`blackout_coverage.txt`, `blackout_check.py`). Notes 02 and 03 cite it. |

## Result

| | shipped 2021.1 replay | 2026.1 replay | shipped 2021.1 fifo | 2026.1 fifo |
|---|---|---|---|---|
| WNS / TNS (ns) | +0.123 / 0 | **+0.153 / 0** | +0.202 / 0 | **+0.203 / 0** |
| WHS / THS (ns) | +0.049 / 0 | **+0.010 / 0** | +0.012 / 0 | **+0.041 / 0** |
| `check_timing` non-zero checks: pulse_width_clock / no_input_delay / no_output_delay / partial_input_delay (the other 8 of 12 are 0) | 4 / 1 / 5 / 1 | **4 / 1 / 5 / 1** | 4 / 1 / 5 / 1 | **4 / 1 / 5 / 1** |
| Slice LUTs | 114,401 (56.13 %) | 113,296 (55.59 %) | 105,027 (51.53 %) | 104,064 (51.06 %) |
| Slice registers | 176,725 (43.36 %) | 175,770 (43.12 %) | 163,184 (40.04 %) | 162,377 (39.84 %) |
| BRAM tiles / DSP48E1 | 369.5 / 192 | 369.5 / 192 | 392.5 / 192 | 392.5 / 192 |
| GTX / PCIE_2_1 / MMCM / PLL / IOB / BUFG | 6 / 1 / 3 / 3 / 218 / 21 | identical | 6 / 1 / 3 / 3 / 218 / 21 | identical |
| Clocks in the Clock Summary | 62 | 62 | 62 | 62 |
| Wall-clock, full image | (CI budget 720 min) | 25.7 min | | 22.8 min |

The comparison columns are the rc2 image package `uhd-05443d3`, the one
`uhd_images_downloader` now delivers. Both toolchains list the same 62 clocks with the
same names bar one cosmetic difference — 2026.1 calls the `radio_clk_gen` feedback clock
`clkfbout_radio_clk_gen`, 2021.1 `clkfbout_radio_clk_gen_1` — and the same `check_timing`
residue. The three `create_generated_clock`s on output ports (`adrv_spi_clk_out`,
`clocking_spi_clk_out`, `jtag_cpld_tck_clk_out`; `timing.xdc:455,538,648`) that the
2026.1 rebuild appeared to add in 2026-08-22's comparison are in both builds here: they
entered the tree with `8745af720` (2026-08-10), after the *rc1* image package was cut at
`c20e60a59` (2026-08-07), so their absence from that package was a source difference and
not a tool difference (note 04 §12). Those SPI and JTAG output paths are constrained, and
meet, in both. Utilization fell by ≈1.6 points of the device between the two rebuilds
(replay 116,513 LUTs / 57.17 % on 2026-08-22 → 113,296 / 55.59 % here), tracking the
rc1→rc2 FIFO rework in `fpga/usrp3/lib` — `04bb66663` (XPM FIFOs on every Xilinx part),
`7537a2a90`, `a9ddd67fb`; the shipped package moved by the same amount over the same span,
117,501 → 114,401.

## What the port changed (see the patch)

| File | Change | Kind |
|---|---|---|
| `fpga/usrp3/top/b300/setupenv.sh` | `VIVADO_VER=2026.1`; `VIVADO_VER_FULL` dropped | version gate |
| `fpga/usrp3/top/b300/ip/axi_intercon_{2,4}x64_256_bd/*.tcl` | `scripts_vivado_version 2026.1` | version gate (the BDs regenerate from their Tcl; all VLNVs still exist) |
| `fpga/usrp3/tools/make/viv_preamble.mak` | `grep Vivado` → `grep -i vivado` | version gate nobody audited: 2026.1's `vivado -version` banner is lower-case |
| `fpga/usrp3/tools/scripts/viv_generate_ip.tcl` | `upgrade_ip` before `generate_target` | the flow never upgrades IP; every 2021.1 `.xci` is locked in a newer tool. All 32 cores upgrade to the **same VLNV** (only revisions move; `fir_compiler 7.2` goes from the patched rev 76780 to rev 27, i.e. the AR76780 patch is superseded in-tree) |
| `fpga/usrp3/top/b300/dev_config.json` | `"warning": {"ignore": []}` | port-only: the stock file hides every Vivado warning |
| `fpga/usrp3/top/b300/ip/radio_clk_gen/radio_clk_gen.xci` + `b310.sv` | `PRIM_SOURCE` → `No_buffer`, explicit `IBUFDS devclk_ibufds` | **the one functional change** — see below |

Not needed, contrary to the pre-port audit: converting the x300 `hbdec*.ngc` to EDIF
(2026.1 still reads ISE NGC for 7-series), regenerating the block designs in the old
tool first, or changing any `-directive`. The three encrypted `XlxV18EB` netlists read
and link unchanged (host interface 94,497 cells, JESD 5,235, CPLD 1,048); they are
byte-identical at both pins, so that result carried over untouched.

Nothing rc2 changed in the tree needed a port change either. Its two edits that touch the
build directly — dropping the legacy `fifo_{4k,short}_2clk` cores from the B310's
`ip/Makefile.inc` (`7537a2a90`) once `axi_fifo_2clk.v` lost its non-XPM branch
(`04bb66663`), and letting `viv_utils.tcl` call Vivado's built-in `auto_detect_xpm` —
build as they stand, and the port's `b310.sv` hunk does not overlap rc2's own edits to
that file (`9c3959cdb`, async-input synchronizers).

## The Clocking Wizard regression

The first 2026.1 build — measured on the rc1 rebuild of 2026-08-22, the only build that
ever ran without the fix — met every intra-clock constraint but failed three paths:
`SYSREF_P → cFpgaSysRef_ms_reg` hold −4.540 ns, `sync_rc_out_reg → LMK_SYNC` setup
−5.925 ns, and one −0.136 ns `ce_clk` path. The two big ones are pin-relative I/O
constraints against `radio_clk`, whose insertion delay had grown from ≈1.9 ns to
8.25 ns: Clocking Wizard v6.0 rev 19 emits `IBUFDS → BUFG → PLLE2` for the
`Differential_clock_capable_pin` source, where rev 5/8 (2020.1/2021.1) emitted
`IBUFDS → PLLE2`. With the core's `COMPENSATION = ZHOLD`, a BUFG in front of the PLL
downgrades compensation to BUF_IN ("no delay will be compensated", UG472 Table 3-8;
UG949 "I/O Timing with MMCM ZHOLD/BUF_IN Compensation"). The template change is
Verilog-only, CLKIN1-only and undocumented (details in
`clk_wiz_input_bufg_regression.md`). Restoring the 2021.1 structure — `No_buffer` plus
an explicit `IBUFDS` in `b310.sv`, the pattern the design already uses for
`ref_clk_pll` — closed timing, and the rc2 rebuild was run with that fix already in the
branch, so it has no failing first build of its own.

## Reproducing

1. Vivado 2026.1, product Vivado, Kintex-7 device support only (≈21 GB download, 59 GB
   installed); free BASIC node-locked licence from the AMD portal. If the licence file
   also contains an Alveo package, delete those `INCREMENT` stanzas — Vivado picks one
   tier per session and an ALVEO session lists no Kintex-7 parts at all.
2. Apply `port-vivado-2026.1.patch` to a checkout of `874c196fe`. Make
   `$VIVADO_BASE_PATH/2026.1` resolve (2026.1 installs to `<root>/2026.1/Vivado`, the
   stock `setupenv_base.sh` expects `<root>/Vivado/2026.1`; a symlink suffices).
3. Build the tree's own `rfnoc_image_builder` (`cmake … -DENABLE_LIBUHD=OFF
   -DENABLE_PYMOD_UTILS=ON`, as CI does) and run, from `fpga/usrp3/top/b300`:
   `rfnoc_image_builder -y b310_replay_rfnoc_image_core.yml -t B310 -F <path to fpga/> -j 2`.
   `XILINX_LOCAL_USER_DATA=no` avoids a 2026.1 start-up race on
   `~/.Xilinx/Vivado/tclapp` between parallel IP builds; `-j 2` keeps four concurrent IP
   synthesis runs from exhausting 16 GB.
   The host half has a new prerequisite at this pin: the tree no longer carries
   `nib310rio.h` and configures B300 support only if it finds `nib310rio/nib310rio.h`, so
   a build with `-DENABLE_B300=ON` fails outright without the `nib310rio-dev` package —
   the copy in `pre-pin/` satisfies the check byte for byte
   (`host/build-summary.txt:106-161`, recipe in `notes/00-reproduce.md` §8).
4. For the complete, step-by-step reproduction of everything in this bundle that was produced by
   running a tool — this build, its comparison with the shipped reports, the custom images, the
   simulations, the host-library build and the profile decode — see `notes/00-reproduce.md`
   (`reports/` and `generated/` are described there too).
