# `rebuild/` — the B310 images rebuilt with Vivado 2026.1 (free BASIC tier)

This directory is the bundle's own evidence that the two stock B310 FPGA images can be
built 2026-09-05/06 from `323d066e6` (v4.11.0.0-rc3) with **AMD Vivado 2026.1 under the free
BASIC licence** — the first Vivado release whose free tier covers the XC7K325T
(UG973 2026.1, "Device Availability by Subscription Tier": Kintex-7 *All*) — instead of
the pinned, paid-licence `2021.1_AR76780`. First done 2026-08-22 against
`v4.11.0.0-rc1` (`1c0dfa23d`); redone in full 2026-08-27/28 when the bundle was re-pinned
to `v4.11.0.0-rc2` (`874c196fe`); redone again 2026-09-05/06 on the second re-pin, to
`v4.11.0.0-rc3`, whose FPGA tree is byte-identical to the released `0d7ed3b1a` (v4.11.0.0, tagged 2026-09-08): none of the final's nine commits touches `fpga/` (`pre-pin/commits-323d066e6-to-0d7ed3b1a.txt`), so everything under `fpga/` in this directory is still that third run's; the host half (`host/`, below) was rerun again on `0d7ed3b1a` on 2026-09-09. The port branch
rebased onto `323d066e6` on the second re-pin and onto `0d7ed3b1a` on 2026-09-09, both times with no conflict and no new edit — neither rc3 nor the final touches any of its nine
files — so the patch is the same nine files, the same 29 insertions and 10 deletions, and
byte-identical to the rc2 one down to its `index` blob hashes. All three runs used the
same 16-thread / 16 GB Ubuntu 24.04 machine. No hardware was involved: the success
criterion is "closes timing and matches the shipped build reports". Apart from the profile decoder and its report under `shipped/`, it is the only material
in the bundle produced by running a tool rather than reading a file; the notes cite it as `rebuild/<file>:line`.

| File | What it is |
|---|---|
| `usrp_b310_fpga_replay.rpt`, `usrp_b310_fpga_fifo.rpt` | The `build.rpt` of each image as produced by the unmodified UHD flow (`report_utilization` + `report_timing_summary`, same structure as the shipped `shipped/b3xx_b310_fpga_default-g881f19d/*.rpt`), 645 lines each. Header lines 1–10 record tool build 6511674, date and host; both were written 2026-09-05, at 23:20 and 23:43. |
| `port-vivado-2026.1.patch` | The complete diff against `323d066e6` needed to build (9 files, 11 hunks, 29+/10−, 149 lines; the ninth file's hunk, lines 137-149, is the tree-wide `--CHECK` fix found during the custom-image work of `custom/`). Byte-identical to the rc2 patch, and to the rc1 one apart from the `b310.sv` blob hashes on the `index` line at patch line 31, so the hunk order and every hunk's line range are the ones the notes already cite. |
| `clk_wiz_input_bufg_regression.md` | Research note on the one functional change the port needed (a Clocking Wizard behaviour change), with AMD documentation references. |
| `generated/{replay,fifo}/rfnoc_image_core.sv`, `.vh`, `Makefile.inc`; `generated/synth_params.txt` | The image cores exactly as `rfnoc_image_builder` generated them for the two builds above (the sources synthesised into the bitstreams whose reports are in this directory), plus the `synth_design` command line and parameter bindings extracted from the build logs. Note 04 §8.2 reads the block graph and every instantiation parameter from them. The command line carries `GIT_HASH=32'h0fd2bd2d` (`generated/synth_params.txt:6`): `git-hash.sh` stamps the 7-char HEAD of the *build checkout* — the port branch tip — not the upstream pin, with a leading `0` nibble for a clean tree. |
| `reports/{replay,fifo}/` | The six further reports the stock flow writes on every build, one set per image: `post_imp_drc.rpt` (132 checks, 0 Critical and 0 Error in both), `methodology.rpt` (1,451 checks in `replay`, 1,425 in `fifo`, 5 Critical Warnings each — `TIMING-6`×2 and `TIMING-7`×2 on `ext_ref_clk` against `radio_clk`/`radio_clk_shifted`, `TIMING-14`×1 inside the encrypted host-interface netlist), `post_route_power.rpt` (6.589 W / 6.387 W total on-chip, Confidence Level Low), `clock_util.rpt`, `high_fanout_nets.rpt` and full-depth `post_route_util_hier.rpt`. Note 04 §9.6 mines them. |
| `netlists/` | What Vivado exposes of the three encrypted netlists after `read_edif` + `link_design`: instance→module maps, per-hierarchy and flat utilization reports, the unique module-name list, and a hierarchical utilization report of the whole routed `replay` image (the netlists' in-context cost, regenerated from this rebuild's checkpoint). Module names and resource counts only — no RTL, ports or connectivity; the `.edf` payloads stay excluded. Notes 01 §4/§9, 03 and 04 §5 cite it. See `netlists/README.md`. |
| `host/` | Host-side evidence, rerun 2026-09-09 on the released `0d7ed3b1a` (v4.11.0.0), which the build reports as UHD `4.11.0.0-0-g0d7ed3b1`: **two** builds of the B310 host library on stock Ubuntu 24.04 with no NI or Ettus package — build A without the `nib310rio` header (188 objects, no B310 code at all) and build B with the header rc2 deleted, restored from `pre-pin/` (263 objects, the full stack, `libuhd.so.4.11.0` 12,036,576 bytes) — in `build-summary.txt`; the `b310_blackout_avoidance_test` run (`ctest-b310-verbose.txt`), the computed ioctl request codes of the absent `nib310rio` driver and the Windows `CTL_CODE`s (`ioctl_linux.txt`, `ioctl_windows.txt`, `dmaheap.txt`, with the `.c` generators), and a blackout-frequency density sweep (`blackout_coverage.txt`, `blackout_check.py`). Seven of the nine files are byte-identical to the rc3 run of 2026-09-05, and to the rc2 run before it: none of the sources they mirror changed. Only `build-summary.txt` (new header, new closing section on the rc3->final host delta, everything from its old line 12 on shifted by one) and the test log (per-test microsecond timings) differ, and no measured figure moved with them. Notes 02 and 03 cite it. |

## Result

| | shipped 2021.1 replay | 2026.1 replay | shipped 2021.1 fifo | 2026.1 fifo |
|---|---|---|---|---|
| WNS / TNS (ns) | +0.132 / 0 | **+0.141 / 0** | +0.203 / 0 | **+0.175 / 0** |
| WHS / THS (ns) | +0.011 / 0 | **+0.045 / 0** | +0.012 / 0 | **+0.037 / 0** |
| `check_timing` non-zero checks: pulse_width_clock / no_input_delay / no_output_delay / partial_input_delay (the other 8 of 12 are 0) | 4 / 1 / 5 / 1 | **4 / 1 / 5 / 1** | 4 / 1 / 5 / 1 | **4 / 1 / 5 / 1** |
| Slice LUTs | 114,408 (56.14 %) | 113,197 (55.54 %) | 105,027 (51.53 %) | 104,071 (51.07 %) |
| Slice registers | 176,632 (43.33 %) | 175,727 (43.11 %) | 163,149 (40.03 %) | 162,479 (39.86 %) |
| BRAM tiles / DSP48E1 | 369.5 / 192 | 369.5 / 192 | 392.5 / 192 | 392.5 / 192 |
| GTX / PCIE_2_1 / MMCM / PLL / IOB / BUFG | 6 / 1 / 3 / 3 / 218 / 21 | identical | 6 / 1 / 3 / 3 / 218 / 21 | identical |
| Clocks in the Clock Summary | 62 | 62 | 62 | 62 |
| Timed endpoints, setup / hold | 530,172 / 529,496 | 528,043 / 527,367 | 500,700 / 500,024 | 498,909 / 498,233 |
| Wall-clock, full image | (CI budget 720 min) | 30.6 min | | 22.9 min |

The comparison columns are the rc3 image package `uhd-881f19d`, the one
`uhd_images_downloader` now delivers. Both toolchains list the same 62 clocks with the
same names bar one cosmetic difference — 2026.1 calls the `radio_clk_gen` feedback clock
`clkfbout_radio_clk_gen`, 2021.1 `clkfbout_radio_clk_gen_1` — and the same `check_timing`
residue. The three `create_generated_clock`s on output ports (`adrv_spi_clk_out`,
`clocking_spi_clk_out`, `jtag_cpld_tck_clk_out`; `timing.xdc:455,538,648`) that the
2026.1 rebuild appeared to add in 2026-08-22's comparison are in both builds here: they
entered the tree with `8745af720` (2026-08-10), after the *rc1* image package was cut at
`c20e60a59` (2026-08-07), so their absence from that package was a source difference and
not a tool difference (note 04 §12). Those SPI and JTAG output paths are constrained, and
meet, in both. Across the three rebuilds the `replay` image measures 116,513 LUTs
(57.17 %) on 2026-08-22 from rc1, 113,296 (55.59 %) on 2026-08-27 from rc2 and 113,197
(55.54 %) here: the ≈1.6-point drop is entirely the rc1→rc2 FIFO rework in
`fpga/usrp3/lib` — `04bb66663` (XPM FIFOs on every Xilinx part), `7537a2a90`, `a9ddd67fb` —
and the shipped package moved by the same amount over the same span, 117,501 → 114,401.
rc2→rc3 is flat by comparison, here −99 LUTs and in the shipped package +7
(114,401 → 114,408): rc3 changed nothing under `fpga/usrp3/top/b300` that a full build
sees, and its two functional edits in the DDC/DUC path the B310 images use — `17c011477`
(an `axi_tag_time_ms` race) and `31be5b875` (CIC barrel-shifter rounding) — cost no
measurable area.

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
byte-identical at all three pins, so that result carried over untouched.

Nothing either re-pin changed in the tree needed a port change. rc3 touches none of the
nine files at all; the three build files it does touch are outside the patch, and its one
commit there (`000cd8e3c`, "Fix synthesis-only builds") drops the `synth` make target,
adds `vivado_utils::exit_if_synth_only` to `build_b310.tcl` and gates artefact export on
`SYNTH_ONLY` — none of which a full `bin` build reaches. rc2's two edits that touch the
build directly — dropping the legacy `fifo_{4k,short}_2clk` cores from the B310's
`ip/Makefile.inc` (`7537a2a90`) once `axi_fifo_2clk.v` lost its non-XPM branch
(`04bb66663`), and letting `viv_utils.tcl` call Vivado's built-in `auto_detect_xpm` —
built as they stand, and the port's `b310.sv` hunk does not overlap rc2's own edits to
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
`ref_clk_pll` — closed timing, and both later rebuilds were run with that fix already in
the branch, so neither has a failing first build of its own.

## Reproducing

1. Vivado 2026.1, product Vivado, Kintex-7 device support only (≈21 GB download, 59 GB
   installed); free BASIC node-locked licence from the AMD portal. If the licence file
   also contains an Alveo package, delete those `INCREMENT` stanzas — Vivado picks one
   tier per session and an ALVEO session lists no Kintex-7 parts at all.
2. Apply `port-vivado-2026.1.patch` to a checkout of `0d7ed3b1a` (or of `323d066e6`: the nine files are identical at both). Make
   `$VIVADO_BASE_PATH/2026.1` resolve (2026.1 installs to `<root>/2026.1/Vivado`, the
   stock `setupenv_base.sh` expects `<root>/Vivado/2026.1`; a symlink suffices).
3. Build the tree's own `rfnoc_image_builder` (`cmake … -DENABLE_LIBUHD=OFF
   -DENABLE_PYMOD_UTILS=ON`, as CI does) and run, from `fpga/usrp3/top/b300`:
   `rfnoc_image_builder -y b310_replay_rfnoc_image_core.yml -t B310 -F <path to fpga/> -j 2`.
   `XILINX_LOCAL_USER_DATA=no` avoids a 2026.1 start-up race on
   `~/.Xilinx/Vivado/tclapp` between parallel IP builds; `-j 2` keeps four concurrent IP
   synthesis runs from exhausting 16 GB.
   The host half carries the prerequisite rc2 introduced and neither rc3 nor the release
   touches: the tree no longer ships `nib310rio.h` and configures B300 support only if it
   finds `nib310rio/nib310rio.h`, so a build with `-DENABLE_B300=ON` fails outright without
   the `nib310rio-dev` package — the copy in `pre-pin/` satisfies the check byte for byte
   (`host/build-summary.txt:107-162`, recipe in `notes/00-reproduce.md` §8). None of the
   three host files the release changed reaches this library: `property_tree_python.cpp` and
   `mpmd_image_loader.cpp` are gated off by the recipe's flags and `UHDVersion.cmake` only
   names the version, so the 2026-09-09 rerun reproduced the rc3 run figure for figure.
4. For the complete, step-by-step reproduction of everything in this bundle that was produced by
   running a tool — this build, its comparison with the shipped reports, the custom images, the
   simulations, the host-library build and the profile decode — see `notes/00-reproduce.md`
   (`reports/` and `generated/` are described there too).
