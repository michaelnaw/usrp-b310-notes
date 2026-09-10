# USRP B310 — Reproducing This Bundle

*Independent research — not affiliated with, endorsed by or reviewed by Ettus Research, National Instruments, Emerson, Analog Devices or AMD; reconstructed from public sources only, without hardware. Status, licence and corrections: the bundle [README](../README.md) and [NOTICE.md](../NOTICE.md) §6.*

**Abstract.** Almost everything in these notes is a reading of the source tree in `uhd/`: it needs no tools and can be checked with a text editor and the line numbers in the citations. A minority of the material was instead produced by *running* something — the two stock FPGA images rebuilt under a free Vivado licence (`rebuild/`), five custom RFNoC images and their simulations (`rebuild/custom/`), the six extra Vivado reports (`rebuild/reports/`), what Vivado will disclose about the encrypted netlists (`rebuild/netlists/`), two builds of the host library on a machine with no NI or Ettus package plus the computed ioctl codes (`rebuild/host/`), and the decode of the ADRV9032 profile binaries (`shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md`). This note is the step-by-step recipe for all of it, in the order the work was done, with every command traced to the file it comes from. Sections 1–5 are the core: a checkout, a nine-file patch, and two bitstreams that meet timing. Sections 6–9 are optional extensions; section 10 checks the bundle itself and needs nothing but `sha256sum` and `git`.

**What cannot be reproduced.** No step here touches a B310. **STATED** ([`rebuild/README.md:14-15`](../rebuild/README.md?plain=1#L14-L15)): no hardware was involved in any of this work, and the success criterion for the FPGA half was "closes timing and matches the shipped build reports" — not "the radio transmits". Nothing below verifies functional behaviour of a bitstream, of the ADRV9032 configuration, or of the PCIe link. Two further limits:

- Four kinds of file named in this bundle are deliberately not shipped with it (the three encrypted EDIF netlists, the FPGA bitstreams, the six ADI firmware/profile/gain-table files, and ADI's two PDFs — see `README.md`, "What is deliberately excluded and why", and `MANIFEST.md` for their SHA-256 sums). Only the ADI files are needed by any step here (section 9), and they come from a public download; the encrypted netlists are **in** the upstream UHD repository, so the checkout of section 1 supplies them even though this bundle does not.
- The FPGA half needs an AMD account, a licence file and ~59 GB of disk (section 0). The host half (section 8) and the profile decode (section 9) need neither Vivado nor a licence — but the host half does need one header the pinned tree no longer carries, which this bundle supplies from `pre-pin/`.

**Grades.** Command lines quoted from a cited file are verbatim; everything said *about* them is graded **STATED** (literal in the cited file), **INFERRED** (derived here) or **ESTIMATED** (numeric approximation). Timings are **STATED** for the reference machine and **ESTIMATED** as a prediction for any other.

## 0. What you need

| | Value | Source |
|---|---|---|
| Reference machine | Ubuntu 24.04, 16 threads, 16 GB RAM — the same machine for all three builds: the first of 2026-08-22, the rebuild of 2026-08-27/28, and the rebuild of 2026-09-05/06 that every tool time below comes from | [`rebuild/README.md:13-14`](../rebuild/README.md?plain=1#L13-L14) |
| FPGA tool | AMD Vivado 2026.1, product *Vivado*, Kintex-7 device support only — ≈21 GB download, 59 GB installed | [`rebuild/README.md:112-113`](../rebuild/README.md?plain=1#L112-L113) |
| Exact build used | `Vivado v.2026.1 (lin64) Build 6511674` | [`rebuild/usrp_b310_fpga_replay.rpt:3`](../rebuild/usrp_b310_fpga_replay.rpt#L3) |
| Licence | free **BASIC** node-locked licence from the AMD portal; 2026.1 is the first Vivado whose free tier covers the XC7K325T (UG973 2026.1, "Device Availability by Subscription Tier": Kintex-7 *All*, `https://docs.amd.com/r/en-US/ug973-vivado-release-notes-install-license/Device-Availability-by-Subscription-Tier`) | [`rebuild/README.md:4-6,112-113`](../rebuild/README.md?plain=1#L4-L6) |
| Licence trap | if the licence file also contains an Alveo package, **delete those `INCREMENT` stanzas** — Vivado picks one tier per session and an ALVEO session lists no Kintex-7 parts at all | [`rebuild/README.md:113-115`](../rebuild/README.md?plain=1#L113-L115) |
| Install-path trap | 2026.1 installs to `<root>/2026.1/Vivado`; `setupenv.sh` builds its search path as `$VIVADO_BASE_PATH/$VIVADO_VER` ([`fpga/usrp3/tools/scripts/setupenv_base.sh:193`](../uhd/fpga/usrp3/tools/scripts/setupenv_base.sh#L193)) and prints "Version … not found" otherwise (`:204`). A symlink making `$VIVADO_BASE_PATH/2026.1` resolve suffices | [`rebuild/README.md:116-118`](../rebuild/README.md?plain=1#L116-L118) |
| Memory rule | `-j 2`: four concurrent IP synthesis runs exhaust 16 GB | [`rebuild/README.md:123-124`](../rebuild/README.md?plain=1#L123-L124) |
| Environment | `XILINX_LOCAL_USER_DATA=no` — avoids a 2026.1 start-up race on `~/.Xilinx/Vivado/tclapp` between parallel IP builds | [`rebuild/README.md:122-123`](../rebuild/README.md?plain=1#L122-L123) |
| Python | `numpy`, `mako`, `ruamel.yaml<0.18.0`, `jsonschema` (what CI installs before building the image builder) | [`.ci/fpga/templates/job-build-fpga.yml:95`](../uhd/.ci/fpga/templates/job-build-fpga.yml#L95) |
| Host toolchain (sections 8–9) | cmake 3.28.3, gcc/g++ 13.3.0, Boost 1.83, libusb 1.0.27; Python 3 stdlib only for the profile decoder | [`rebuild/host/build-summary.txt:5-12`](../rebuild/host/build-summary.txt#L5-L12) |
| Host header (section 8) | `nib310rio/nib310rio.h`. The pinned tree does not carry it and refuses a `-DENABLE_B300=ON` configure without it; upstream expects the unpublished `nib310rio-dev` package, and this bundle substitutes `pre-pin/uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src/nib310rio.h` | [`rebuild/host/build-summary.txt:95-105,150-162`](../rebuild/host/build-summary.txt#L95-L105) |

**Wall clock** (**STATED** for the reference machine, **ESTIMATED** elsewhere): IP generation happens once per tree and is folded into the first image; a full stock image takes **30.6 min** (`replay`) / **22.9 min** (`fifo`) ([`rebuild/README.md:41`](../rebuild/README.md?plain=1#L41)), against a CI budget of 720 min per attempt (note 04 §10). The custom images of section 6 run 12.9–32.0 min each ([`rebuild/custom/README.md:23-27`](../rebuild/custom/README.md?plain=1#L23-L27)). The host build of section 8 and the decode of section 9 are minutes and seconds respectively.

**One gate that is not a machine requirement.** The stock flow refuses to run under any Vivado but the pinned one: `setupenv.sh` sets `VIVADO_VER=2021.1` and `VIVADO_VER_FULL=2021.1_AR76780` ([`fpga/usrp3/top/b300/setupenv.sh:3-4`](../uhd/fpga/usrp3/top/b300/setupenv.sh#L3-L4)), and `setupenv_base.sh` greps the `vivado -version` banner for that full string and returns 1 if it is absent ([`fpga/usrp3/tools/scripts/setupenv_base.sh:240-248`](../uhd/fpga/usrp3/tools/scripts/setupenv_base.sh#L240-L248)). Section 2 is what removes that gate and the four others behind it.

## 1. Get the tree at `0d7ed3b1a`

Every line number in these notes is valid at exactly one commit. Same commands as `README.md`, "Verifying this bundle", run from this bundle's root so that `uhd/` beside them is the snapshot:

```bash
git clone https://github.com/EttusResearch/uhd upstream
git -C upstream checkout 0d7ed3b1a
```

**STATED**: that is tag `v4.11.0.0`, tagged 2026-09-08 — the final 4.11 release, not a candidate (note 07 §1). These notes were first written against `1c0dfa23d` (`v4.11.0.0-rc1`, tagged 2026-08-18), re-pinned to `874c196fe` (`v4.11.0.0-rc2`, 2026-08-26) on 2026-08-28, to `323d066e6` (`v4.11.0.0-rc3`, tagged 2026-09-03) on 2026-09-05 and to this commit on 2026-09-09; a sentence that is genuinely about a superseded tree cites `323d066e6:<path>:<line>`, `874c196fe:<path>:<line>` or `1c0dfa23d:<path>:<line>` and resolves in `pre-pin/uhd-323d066e6/` — the rc3 version of the five snapshot files the final changed — in `pre-pin/uhd-874c196fe/`, the rc2 version of the 20 files rc3 changed, or in `pre-pin/uhd-1c0dfa23d/`, the rc1 version of the 43 files rc2 changed. All three directories are checked against the same clone in section 10. To confirm the checkout matches the snapshot shipped here — and, incidentally, that nothing in `uhd/` has been edited:

```bash
diff -r --brief uhd upstream | grep -v '^Only in upstream'
```

The only line printed names this bundle's own `EXCLUDED-NETLISTS.md`, which stands where the three encrypted EDIF netlists were left out (`README.md`, same section). The build of section 4 needs those three `.edf` files; the checkout has them, the snapshot deliberately does not.

## 2. Apply the port patch

`rebuild/port-vivado-2026.1.patch` is the complete diff against `323d066e6`, which is equally a diff against `0d7ed3b1a`: the final changes none of the nine files ([`pre-pin/commits-323d066e6-to-0d7ed3b1a.txt:13-33`](../pre-pin/commits-323d066e6-to-0d7ed3b1a.txt#L13-L33)) — 9 files, 11 hunks, 29 insertions, 10 deletions, 149 lines ([`rebuild/README.md:21`](../rebuild/README.md?plain=1#L21)):

```bash
git -C upstream apply /path/to/rebuild/port-vivado-2026.1.patch
```

The port was written on 2026-08-22 against `1c0dfa23d`, rebased onto `874c196fe` on 2026-08-27, onto `323d066e6` on 2026-09-05 and onto `0d7ed3b1a` on 2026-09-09, every time with no conflict and no new edit: the same nine files, the same counts. Neither rc3 nor the final touches any of the nine, so the patch is byte-identical to the rc2 one, which in turn differed from the rc1 one only in the `b310.sv` blob hashes on its `index` line — every hunk range below is the one it has always been ([`rebuild/README.md:7-13,21`](../rebuild/README.md?plain=1#L7-L13)). Nothing either re-pin changed in the tree needed a port change. rc3's one commit under `top/b300` (`000cd8e3c`, "Fix synthesis-only builds") drops the `synth` make target, adds `vivado_utils::exit_if_synth_only` to `build_b310.tcl` and gates artefact export on `SYNTH_ONLY`, none of which a full `bin` build reaches and none of which is in the patch; rc2's two edits that touch the build directly — dropping the legacy `fifo_{4k,short}_2clk` cores from the B310 `ip/Makefile.inc` and letting `viv_utils.tcl` call Vivado's built-in `auto_detect_xpm` — build as they stand, and rc2's own `b310.sv` edits do not overlap the port's hunk ([`rebuild/README.md:81-90`](../rebuild/README.md?plain=1#L81-L90)). What each hunk does (**STATED** from the patch; the analysis is note 04 §9.4):

| Hunk | File | Change | Why |
|---|---|---|---|
| [`rebuild/port-vivado-2026.1.patch:5-13`](../rebuild/port-vivado-2026.1.patch#L5-L13) | `fpga/usrp3/tools/make/viv_preamble.mak` | `vivado -version \| grep Vivado` → `grep -i vivado` | 2026.1's banner reads `vivado v2026.1 (64-bit)`; the capitalised grep makes every make target die with "Vivado not found in environment" |
| `:18-29` | `fpga/usrp3/tools/scripts/viv_generate_ip.tcl` | add `upgrade_ip [get_ips $ip_name]` before `generate_target` | the flow adds, retargets and generates each `.xci` but never upgrades it, so every 2021.1-written core is locked in a newer tool. All 32 cores upgrade to the same VLNV; only revisions move |
| `:34-63` | `fpga/usrp3/top/b300/b310.sv` | explicit `IBUFDS devclk_ibufds` feeding `radio_clk_gen`'s `clk_in1` instead of the core's own `clk_in1_p/n` | the functional half of the Clocking Wizard fix below |
| `:68-74` | `fpga/usrp3/top/b300/dev_config.json` | `"warning": {"ignore": ["."]}` → `{"ignore": []}` | **port-only**: the stock file hides every Vivado warning. Revert before upstreaming |
| `:79-87`, `:92-100` | `ip/axi_intercon_{2,4}x64_256_bd/*.tcl` | `scripts_vivado_version 2026.1` | the two block designs regenerate from their Tcl; all their VLNVs still exist in 2026.1 |
| `:105-122` | `ip/radio_clk_gen/radio_clk_gen.xci` | `PRIM_SOURCE`: `Differential_clock_capable_pin` → `No_buffer` (both the `MODELPARAM_VALUE` and `PARAM_VALUE` copies) | Clocking Wizard v6.0 rev 19 emits `IBUFDS → BUFG → PLLE2` where rev 5/8 emitted `IBUFDS → PLLE2`; with `COMPENSATION = ZHOLD` the extra BUFG makes `radio_clk`'s insertion delay ≈8.25 ns instead of ≈1.9 ns and breaks the `SYSREF_P` and `LMK_SYNC` I/O paths by 5–6 ns ([`rebuild/README.md:94-103`](../rebuild/README.md?plain=1#L94-L103), measured on the first build of 2026-08-22 — the only one that ever ran without the fix — full analysis in `rebuild/clk_wiz_input_bufg_regression.md`) |
| `:127-136` | `fpga/usrp3/top/b300/setupenv.sh` | `VIVADO_VER=2026.1`, `VIVADO_VER_FULL` dropped | the AR76780 gate of section 0; the check is skipped when the variable is empty ([`fpga/usrp3/tools/scripts/setupenv_base.sh:240-248`](../uhd/fpga/usrp3/tools/scripts/setupenv_base.sh#L240-L248)) |
| `:141-149` | `fpga/usrp3/tools/make/viv_design_builder.mak` | export `VIV_PROJECT` and `VIV_SECURE_KEY` from `CHECK_VIVADO_DESIGN` | **not 2026.1-specific**: `--CHECK` is broken tree-wide at this commit for every device (note 04 §9.5 item 1). Only needed for section 6 |

**INFERRED**, and worth knowing before you go looking: nothing else was needed. Converting the x300 `hbdec*.ngc` netlists to EDIF, regenerating the block designs in the old tool first, and changing any `-directive` in `build_b310.tcl` were all considered and all unnecessary — 2026.1 still reads ISE NGC for 7-series, and the three encrypted `XlxV18EB` netlists read and link unchanged (host interface 94,497 cells, JESD 5,235, CPLD 1,048) ([`rebuild/README.md:75-79`](../rebuild/README.md?plain=1#L75-L79)).

## 3. Build the tree's own image builder

**STATED** ([`host/python/uhd/rfnoc_utils/image_builder.py:41,58`](../uhd/host/python/uhd/rfnoc_utils/image_builder.py#L41)): `rfnoc_image_builder` maps device `"b310"` to source directory `"b300"` and default target `"B310"`. An older distribution-packaged UHD has no such entry, so the builder must come from this tree. The command is CI's ([`.ci/fpga/templates/job-build-fpga.yml:99-106`](../uhd/.ci/fpga/templates/job-build-fpga.yml#L99-L106)), with the install prefix of your choice:

```bash
pip3 install -U numpy mako "ruamel.yaml<0.18.0" jsonschema
cmake -S upstream/host -B build_image_builder \
      -DCMAKE_INSTALL_PREFIX=<prefix> \
      -DUHD_BOOST_REQUIRED=OFF \
      -DENABLE_LIBUHD=OFF -DENABLE_PYMOD_UTILS=ON \
      -DENABLE_DOXYGEN=OFF -DENABLE_MAN_PAGES=OFF -DENABLE_MANUAL=OFF
cmake --build build_image_builder
cmake --install build_image_builder
export PATH=<prefix>/bin:$PATH
```

**STATED** ([`.ci/fpga/templates/job-build-fpga.yml:108-110`](../uhd/.ci/fpga/templates/job-build-fpga.yml#L108-L110)): `rfnoc_image_builder` is not installed into a `bin/` directory by pip, which is why CI puts the prefix's `bin/` on `PATH` by hand. This build produces no `libuhd` — `ENABLE_LIBUHD=OFF` — and is unrelated to the host library of section 8.

## 4. Build the two stock images

The two image cores shipped in the tree are `b310_replay_rfnoc_image_core.yml` and `b310_fifo_rfnoc_image_core.yml`; each names its own output, e.g. `image_core_name: 'usrp_b310_fpga_replay'`, and `default_target: 'B310'` ([`fpga/usrp3/top/b300/b310_replay_rfnoc_image_core.yml:16-18`](../uhd/fpga/usrp3/top/b300/b310_replay_rfnoc_image_core.yml#L16-L18)). The build command is the one used for the reports in `rebuild/` ([`rebuild/README.md:119-124`](../rebuild/README.md?plain=1#L119-L124)), run from the device directory:

```bash
cd upstream/fpga/usrp3/top/b300
XILINX_LOCAL_USER_DATA=no \
rfnoc_image_builder -y b310_replay_rfnoc_image_core.yml -t B310 -F <path to fpga/> -j 2
```

then the same with `b310_fifo_rfnoc_image_core.yml`. What the options do, all **STATED** from the builder's own argument table:

- `-y` names the image-core YAML, `-t` the make target ([`host/utils/rfnoc_image_builder.py:50,156-163`](../uhd/host/utils/rfnoc_image_builder.py#L50));
- `-F` points at the FPGA source tree; it defaults to "the FPGA source tree of the current repo" (`:59-66`), which is what makes a foreign builder pick the wrong tree;
- `-j` is passed through to make (`:182-188`);
- the base directory defaults to the current directory (`:52-58`), so the build directory lands in `top/b300/` — which is required, see section 6.

**Do not call `make` directly.** The Makefile says so in as many words: "For building B310 bitfiles, do not run make directly! Instead, use rfnoc_image_builder" ([`fpga/usrp3/top/b300/Makefile:14-16`](../uhd/fpga/usrp3/top/b300/Makefile#L14-L16)), and `check-variables` aborts without `IMAGE_CORE_NAME`/`BUILD_DIR` (`:94-100`). The builder assembles the full make line and runs it under `bash -c ". ./setupenv.sh && make …"` with the working directory set to `top/b300` ([`host/python/uhd/rfnoc_utils/image_builder.py:271-302`](../uhd/host/python/uhd/rfnoc_utils/image_builder.py#L271-L302)).

**Where the outputs go** (**STATED**, [`fpga/usrp3/top/b300/Makefile:58-66`](../uhd/fpga/usrp3/top/b300/Makefile#L58-L66)): `post_build` copies `$(BUILD_DIR)/b310.{bin,bit}` and `build.rpt` to `$(BUILD_OUTPUT_DIR)/$(IMAGE_CORE_NAME).{bin,bit,rpt}`, i.e. `build/usrp_b310_fpga_replay.{bit,bin,rpt}`; the `.rpt` is documented as "Build report (includes utilization and timing summary)" (`:25`). Intermediates — `build.log`, the generated `rfnoc_image_core.sv`/`.vh`, the Vivado project — stay in `build-usrp_b310_fpga_replay/`, together with the six extra reports of section 7. `make clean` keeps `build-ip`, `make cleanall` drops it too (`:116-125`).

Expected tool time: 30.6 min (`replay`) and 22.9 min (`fifo`) on the reference machine ([`rebuild/README.md:41`](../rebuild/README.md?plain=1#L41)).

## 5. Check the result

The two `.rpt` files you just produced are directly comparable to two pairs already in this bundle: the shipped 2021.1 reports of the image package the pinned tree names, `shipped/b3xx_b310_fpga_default-g881f19d/` — cited below by the short forms `replay.rpt` / `fifo.rpt` — and the 2026.1 rebuild in `rebuild/`, run on 2026-09-05/06 from `323d066e6` (`v4.11.0.0-rc3`) — whose `fpga/` tree the pinned commit reproduces byte for byte, the final release changing nothing there ([`pre-pin/commits-323d066e6-to-0d7ed3b1a.txt:13-33`](../pre-pin/commits-323d066e6-to-0d7ed3b1a.txt#L13-L33)), so those reports are as much this tree's as rc3's. The two packages before it, `shipped/b3xx_b310_fpga_default-g05443d3/` (`replay-rc2.rpt` / `fifo-rc2.rpt`) and `shipped/b3xx_b310_fpga_default-gc20e60a/` (`replay-rc1.rpt` / `fifo-rc1.rpt`), were cut from older trees; they are history rather than the comparand, and point 1 below is what happens if you use the oldest of them by mistake. Both 2026.1 reports end "All user specified timing constraints are met" ([`rebuild/usrp_b310_fpga_replay.rpt:438`](../rebuild/usrp_b310_fpga_replay.rpt#L438), [`rebuild/usrp_b310_fpga_fifo.rpt:438`](../rebuild/usrp_b310_fpga_fifo.rpt#L438)). Those two shipped reports are also inside the official `uhd-images_4.11.0.0.zip` release asset — `usrp_b310_fpga_replay.rpt` 78,386 B / CRC-32 `537d7cfc` and `usrp_b310_fpga_fifo.rpt` 78,374 B / `83e4711d`, the sizes and checksums of the copies bundled here (`https://github.com/EttusResearch/uhd/releases/download/v4.11.0.0/uhd-images_4.11.0.0.zip`, accessed 2026-09-09) — so the comparand can be re-obtained without the `files.ettus.com` cache path. All figures below are **STATED** at the cited lines.

| Quantity | Where in the shipped report | Where in the 2026.1 report | Values (replay) |
|---|---|---|---|
| WNS / TNS / WHS / THS | [`replay.rpt:431`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L431) | [`rebuild/usrp_b310_fpga_replay.rpt:435`](../rebuild/usrp_b310_fpga_replay.rpt#L435) | +0.132 / 0 / +0.011 / 0 → **+0.141 / 0 / +0.045 / 0 ns** |
| Slice LUTs / registers | [`replay.rpt:34,39`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L34) | [`rebuild/usrp_b310_fpga_replay.rpt:35,40`](../rebuild/usrp_b310_fpga_replay.rpt#L35) | 114,408 / 176,632 → 113,197 / 175,727 (−1.1 % / −0.5 %) |
| Block RAM tiles / DSPs | [`replay.rpt:105,120`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L105) | [`rebuild/usrp_b310_fpga_replay.rpt:107,122`](../rebuild/usrp_b310_fpga_replay.rpt#L107) | 369.5 / 192 in both |
| Clock Summary | [`replay.rpt:444-505`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L444-L505) (62 clocks) | [`rebuild/usrp_b310_fpga_replay.rpt:448-509`](../rebuild/usrp_b310_fpga_replay.rpt#L448-L509) (62) | the same 62, one renamed: 2021.1's `clkfbout_radio_clk_gen_1` ([`replay.rpt:448`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L448)) is 2026.1's `clkfbout_radio_clk_gen` ([`rebuild/usrp_b310_fpga_replay.rpt:452`](../rebuild/usrp_b310_fpga_replay.rpt#L452)) |
| `check_timing` table of contents | [`replay.rpt:342-353`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L342-L353) | [`rebuild/usrp_b310_fpga_replay.rpt:346-357`](../rebuild/usrp_b310_fpga_replay.rpt#L346-L357) | identical, 4 / 1 / 5 / 1; see below |
| Same rows for `fifo` | [`fifo.rpt:34,39,431`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_fifo.rpt#L34) | [`rebuild/usrp_b310_fpga_fifo.rpt:35,40,435`](../rebuild/usrp_b310_fpga_fifo.rpt#L35) | 105,027 / 163,149 → 104,071 / 162,479; WNS +0.203 → **+0.175**, WHS +0.012 → **+0.037 ns** |

Three things to expect and not be alarmed by:

1. **The clock lists match — against the right package.** Both builds constrain the same 62 clocks ([`replay.rpt:444-505`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L444-L505), [`rebuild/usrp_b310_fpga_replay.rpt:448-509`](../rebuild/usrp_b310_fpga_replay.rpt#L448-L509)), including the three `create_generated_clock`s on output ports (`adrv_spi_clk_out`, `clocking_spi_clk_out`, `jtag_cpld_tck_clk_out`) declared in `fpga/usrp3/top/b300/constraints/timing.xdc` (§6 of note 04); the one difference is a name, the `radio_clk_gen` MMCM feedback clock ([`rebuild/README.md:44-47`](../rebuild/README.md?plain=1#L44-L47)). Compare against the rc1 package instead and you will count 59 and think 2026.1 invented three clocks: they entered `timing.xdc` with `8745af720` (2026-08-10), after that package was cut at `c20e60a59` (2026-08-07), so their absence there is a source difference and not a tool difference ([`rebuild/README.md:47-52`](../rebuild/README.md?plain=1#L47-L52), worked through commit by commit in note 04 §12).
2. **`check_timing` is not all zeroes in either build, and the two agree exactly.** **STATED**: both list `pulse_width_clock (4)`, `no_input_delay (1)`, `no_output_delay (5)`, `partial_input_delay (1)` and zero for the other eight checks ([`replay.rpt:342-353`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L342-L353), [`rebuild/usrp_b310_fpga_replay.rpt:346-357`](../rebuild/usrp_b310_fpga_replay.rpt#L346-L357)), and the two `fifo` reports do the same ([`fifo.rpt:342-353`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_fifo.rpt#L342-L353), [`rebuild/usrp_b310_fpga_fifo.rpt:346-357`](../rebuild/usrp_b310_fpga_fifo.rpt#L346-L357)). **INFERRED**: the larger residue of the rc1 package — `no_input_delay (5)`, `no_output_delay (15)` ([`replay-rc1.rpt:347-348`](../shipped/b3xx_b310_fpga_default-gc20e60a/usrp_b310_fpga_replay.rpt#L347-L348)) — is the same `8745af720` effect as point 1, unconstrained I/O falling away as those output clocks arrive.
3. **The bitstream will not be byte-identical to the shipped one, and cannot be.** Different tool version, different placement, and the design embeds a commit hash: the synthesis line carries `-verilog_define GIT_HASH=32'h0fd2bd2d` alongside `B310=1`, `ENABLE_DRAM=1`, `DRAM_CH=2`, `G2X4=1` and `BUILD_SEED=0` ([`rebuild/generated/synth_params.txt:6`](../rebuild/generated/synth_params.txt#L6)). **STATED** ([`rebuild/README.md:23`](../rebuild/README.md?plain=1#L23)): `git-hash.sh` stamps the 7-character HEAD of the *build checkout* — here the port branch tip of the 2026-09-05/06 build, `fd2bd2d` — not the upstream pin, with a leading `0` nibble for a clean tree, so your own value will differ again and says nothing about which UHD commit you built. The comparison that means something is the one in the table above. (The shipped images were built at a different commit again, `881f19db7` / package `uhd-881f19d`; note 04 §12 walks the FPGA commits between it and the pinned tree.)

If you want to compare the generated RTL rather than the reports, `rebuild/generated/{replay,fifo}/` holds the `rfnoc_image_core.sv`, `.vh` and `Makefile.inc` exactly as the builder emitted them for these two builds, and `rebuild/generated/synth_params.txt` the `synth_design` command line and every parameter binding (note 04 §8.2 reads the block graph out of them).

## 6. Custom images

`rebuild/custom/` holds five image-core YAMLs that were taken through validation, elaboration, a full build and — for three of them — simulation (note 04 §9.5). To rebuild one, copy the YAML into `fpga/usrp3/top/b300/` and run the section-4 command against it; each YAML names its own output (`image_core_name: 'usrp_b310_fpga_min'`, [`rebuild/custom/b310_min_rfnoc_image_core.yml:10`](../rebuild/custom/b310_min_rfnoc_image_core.yml#L10)). The copy location is not arbitrary: four of the five inherit `yaml_include/b310_radio_base.yml` ([`rebuild/custom/b310_oot_rfnoc_image_core.yml:11-12`](../rebuild/custom/b310_oot_rfnoc_image_core.yml#L11-L12)), which lives in that directory ([`fpga/usrp3/top/b300/b310_replay_rfnoc_image_core.yml:19-20`](../uhd/fpga/usrp3/top/b300/b310_replay_rfnoc_image_core.yml#L19-L20)).

| Image | What it exercises | Expected build | Expected WNS / WHS | Report |
|---|---|---|---|---|
| `min` — radio only, `ENABLE_DRAM: False` | the no-DRAM path | 12.9 min | +0.203 / +0.048 | [`rebuild/custom/usrp_b310_fpga_min.rpt:428`](../rebuild/custom/usrp_b310_fpga_min.rpt#L428) |
| `dsp` — base + `fft` (1k) + `siggen` + `moving_avg` | four SEPs, DSP blocks in the `ce` domain | 23.3 min | +0.118 / +0.011 | [`rebuild/custom/usrp_b310_fpga_dsp.rpt:439`](../rebuild/custom/usrp_b310_fpga_dsp.rpt#L439) |
| `dram` — 4-channel `replay`, `NUM_DRAM_CHANS: 4` | the 4×64 interconnect the stock images never instantiate | 27.1 min | +0.185 / +0.018 | [`rebuild/custom/usrp_b310_fpga_dram.rpt:435`](../rebuild/custom/usrp_b310_fpga_dram.rpt#L435) |
| `oot` — base + out-of-tree `gain16` ×2 | an out-of-tree module via `-I` | 18.8 min | +0.159 / +0.046 | [`rebuild/custom/usrp_b310_fpga_oot.rpt:435`](../rebuild/custom/usrp_b310_fpga_oot.rpt#L435) |
| `stress` — replay ×2 + fft (4k) + siggen + moving_avg + gain16 ×2, 6 SEPs | the utilization ceiling | 32.0 min | +0.194 / +0.048 | [`rebuild/custom/usrp_b310_fpga_stress.rpt:439`](../rebuild/custom/usrp_b310_fpga_stress.rpt#L439) |

Utilization for the same five, each read at lines 35, 107 and 122 of its own report: `min` 33.17 % LUT / 62.13 % BRAM / 16 DSP, `dsp` 56.58 / 79.89 / 236, `dram` 63.55 / 94.49 / 192, `oot` 48.11 / 70.22 / 196, `stress` 70.72 / 96.29 / 252. All five reports say "All user specified timing constraints are met", and the five builds ran back to back on 2026-09-05/06 in under two hours ([`rebuild/custom/README.md:13,18-27`](../rebuild/custom/README.md?plain=1#L13)).

**The `oot` image needs the module rebuilt around the descriptor.** The bundle ships the block itself — `rebuild/custom/gain16.yml`, `rfnoc_block_gain16.sv`, `rfnoc_block_gain16_tb.sv`, scaffolded with `rfnoc_modtool create` / `add` ([`rebuild/custom/README.md:15`](../rebuild/custom/README.md?plain=1#L15)) — but not the surrounding module directory. Recreate it as module `b310test` with the block sources at `fpga/b310test/rfnoc_block_gain16/`, which is where the descriptor's own `fpga_includes:` stanza points ([`rebuild/custom/gain16.yml:49-51`](../rebuild/custom/gain16.yml#L49-L51)), then pass the module root with `-I` ([`host/utils/rfnoc_image_builder.py:97-102`](../uhd/host/utils/rfnoc_image_builder.py#L97-L102)). **That stanza is the trap**: the image builder collects a block's FPGA sources only from `fpga_includes:` (or the legacy `makefile_srcs:`), `rfnoc_modtool add` does not write one, and without it generation succeeds while the generated `Makefile.inc` silently omits the block's RTL — only elaboration or synthesis then fails, with a missing module (note 04 §9.5 item 3, [`host/python/uhd/rfnoc_utils/builder_config.py:1165-1210`](../uhd/host/python/uhd/rfnoc_utils/builder_config.py#L1165-L1210)).

**The seed retry, and why you may still need it.** On the tree as pinned, `stress` met timing at the default seed — WNS +0.194 / WHS +0.048 ns at 70.72 % LUT and 96.29 % BRAM ([`rebuild/custom/usrp_b310_fpga_stress.rpt:439,35,107`](../rebuild/custom/usrp_b310_fpga_stress.rpt#L439)) — so `rebuild/custom/` holds no seed-retry report. That is not a guarantee. Built from `1c0dfa23d` on 2026-08-22 the same image failed seed 0 at WNS −0.859 ns, every one of its 480 failing endpoints inside the encrypted host-interface netlist's PCIe PIPE clock, and passed only at `BUILD_SEED=1`; it has been ≈2 points of the device smaller since rc2 — 72.88 % LUT from rc1, 70.76 % from rc2, 70.72 % here — the same tree-wide FIFO shrink the stock images show, and its +0.194 ns is the widest setup slack the image has had ([`rebuild/custom/README.md:29-38`](../rebuild/custom/README.md?plain=1#L29-L38)). `BUILD_SEED ?= 0` in the device Makefile ([`fpga/usrp3/top/b300/Makefile:33`](../uhd/fpga/usrp3/top/b300/Makefile#L33)) and the builder copies its own environment into the make subprocess ([`host/python/uhd/rfnoc_utils/image_builder.py:301-302`](../uhd/host/python/uhd/rfnoc_utils/image_builder.py#L301-L302)), so **INFERRED**: setting `BUILD_SEED=1` in the environment of the builder invocation is what reaches the build. This is the same mechanism CI uses when it retries a failed build with a new seed rather than debugging placement (note 04 §10). **ESTIMATED**, from the ceiling this exposes: at ~70 % LUT / ~96 % BRAM a one-shot B310 build is a coin toss rather than a certainty.

**Two flow constraints you will hit before any of this builds** (both **STATED**, note 04 §9.5 items 1–2): `--CHECK` (elaboration-only) dies in `viv_utils.tcl` for every device at this commit unless the ninth patch hunk of section 2 is applied; and the build directory must stay directly under `top/b300/`, because [`b310.sv:912`](../uhd/fpga/usrp3/top/b300/b310.sv#L912) and [`core/b310_core.sv:207-209`](../uhd/fpga/usrp3/top/b300/core/b310_core.sv#L207-L209) include `../regmap/…_utils.vh` relative to Vivado's working directory. `rfnoc_image_builder -B <somewhere else>` fails with `cannot open include file '../regmap/core_regs_regmap_utils.vh'`. Useful flags while iterating, all **STATED** from the builder's argument table: `-G` generate-only, which prints the make command it would have run instead of running it ([`host/utils/rfnoc_image_builder.py:117-122`](../uhd/host/utils/rfnoc_image_builder.py#L117-L122), [`host/python/uhd/rfnoc_utils/image_builder.py:287-289`](../uhd/host/python/uhd/rfnoc_utils/image_builder.py#L287-L289)); `--CHECK` (`:173-177`); `-Y` stop after synthesis (`:167-172`); `-P` IP only (`:181`); `-s` save the Vivado project (`:178-180`); `-g` GUI (`:164-166`).

## 7. Simulate

Nothing here needs a bitstream; simulation runs on the RTL, and the block-level testbenches need no port patch.

**Block testbenches.** Each block directory under `fpga/usrp3/lib/rfnoc/blocks/` carries a Makefile whose `xsim` target runs that block's testbench under the Vivado simulator ([`fpga/usrp3/tools/make/viv_simulator.mak:113-114`](../uhd/fpga/usrp3/tools/make/viv_simulator.mak#L113-L114)); run it from the block directory with the FPGA environment sourced. **STATED** ([`rebuild/custom/README.md:40-42`](../rebuild/custom/README.md?plain=1#L40-L42)): under the free BASIC tier every testbench used for the custom-image matrix passes — `moving_avg` 10/10, `siggen` 11/11, `duc` 2/2, `ddc` 2/2, `replay` 16/16, `radio` 129/129, and the out-of-tree `gain16` 5/5 — with exactly one exception. Do not be put off by `fpga/usrp3/tools/utils/testbenches.excludes`: the radio block's testbench is one of the seven entries upstream added to it at `v4.11.0.0-rc2` and the pinned tree still carries, six of them under "exclude testbenches with Vivado Simulator kernel fatal errors", and it nevertheless ran clean here, 129/129 ([`rebuild/custom/README.md:45-49`](../rebuild/custom/README.md?plain=1#L45-L49)).

**The XSim cap.** The FFT block's all-configurations testbench will not run: "The current Vivado Simulator license tier you have, BASIC, does not meet the requirement to run the number of instances in this design. Number of instances in this design, 306667, exceed maximum allowed 50000" ([`rebuild/custom/xsim_basic_instance_cap.txt:1-3`](../rebuild/custom/xsim_basic_instance_cap.txt#L1-L3)). Give it the machine to itself if you want to reach that message at all: run alone on 2026-09-06, with no build in progress, it reached the licence check on its only attempt and was refused there ([`rebuild/custom/README.md:43-45`](../rebuild/custom/README.md?plain=1#L43-L45)). **INFERRED**: this is a licence-tier limit, not a tool defect, and it is the only thing in this bundle a BASIC licence could not do. Whole B310 image cores stay well under the cap.

**The image-core testbench.** `rebuild/custom/tb/` contains a testbench with no equivalent in the UHD tree: it instantiates the *generated* `rfnoc_image_core.sv` of a chosen build directory, attaches a CHDR bus-functional model to the PCIe port, stubs the radio and ties off DRAM, and then drives the sequence a UHD host drives — management discovery, routing-table writes, SEP configuration, control reads of the core kernel and every block, the host-style flush-and-reset, stream start, and a checked RX acquisition ([`rebuild/custom/README.md:16`](../rebuild/custom/README.md?plain=1#L16)). Usage is in its Makefile header ([`rebuild/custom/tb/Makefile:4-6`](../rebuild/custom/tb/Makefile#L4-L6)):

```
make xsim IMAGE=min          # IMAGE selects $(UHD_FPGA_DIR)/usrp3/top/b300/build-<IMAGE>
make xsim IMAGE_DIR=/abs/path/to/build-dir
```

with `UHD_FPGA_DIR` pointing at the `fpga/` directory of a checkout carrying the port patch — the Makefile errors out if it is unset ([`rebuild/custom/tb/Makefile:9-11`](../rebuild/custom/tb/Makefile#L9-L11)) — and the expectations generated first by `gen_expect.py <build-dir> <blocks-yml-dir> [oot-blocks-dir…]`, which reads the generated `rfnoc_image_core.sv` for port numbering and the block descriptors for NOC IDs ([`rebuild/custom/tb/gen_expect.py:2-5`](../rebuild/custom/tb/gen_expect.py#L2-L5)). It simulates against the real part so the IP already built for the bitstream is reused ([`rebuild/custom/tb/Makefile:14-17`](../rebuild/custom/tb/Makefile#L14-L17)). `min`, `oot` and `dram` pass 9/9; `dsp` is not run, because the FFT/CORDIC IP is not in the harness, and nor is `stress`, which carries the same block ([`rebuild/custom/README.md:23-27`](../rebuild/custom/README.md?plain=1#L23-L27)). The three runs together took under six minutes — `min` 35 s, `oot` 145 s, `dram` 168 s — on 2026-09-06, after the build queue had finished ([`rebuild/custom/README.md:49-50`](../rebuild/custom/README.md?plain=1#L49-L50)).

**Its two traps** — both **STATED** from the RTL, both invisible to a real host, and both fatal to a naive testbench (note 04 §9.5):

1. *The crossbar acknowledges a routing-table write before the table is updated.* The insert is queued and the CAM scan takes multiple cycles ([`fpga/usrp3/lib/rfnoc/crossbar/chdr_xb_routing_table.v:100-132`](../uhd/fpga/usrp3/lib/rfnoc/crossbar/chdr_xb_routing_table.v#L100-L132), [`fpga/usrp3/lib/control/map/axis_muxed_kv_map.v:137-160`](../uhd/fpga/usrp3/lib/control/map/axis_muxed_kv_map.v#L137-L160)), so a packet sent to the new EPID immediately after the ack is routed by the stale table to `DEFAULT_PORT`. The testbench waits 2 µs ([`rebuild/custom/tb/b310_image_core_tb.sv:345`](../rebuild/custom/tb/b310_image_core_tb.sv#L345)).
2. *Simulation-only:* the core kernel's backend config bus is X until the kernel's control-domain reset has run, and the blocks' reset edge detectors latch that X permanently — after which no block ever leaves reset. The testbench `force`s the bus to `BEC_DEFAULT_VAL` during reset ([`rebuild/custom/tb/b310_image_core_tb.sv:276-282`](../rebuild/custom/tb/b310_image_core_tb.sv#L276-L282)). FPGA registers power up defined, so hardware is unaffected.

**The six extra reports.** No extra command is needed for these: the stock flow writes them on every build ([`fpga/usrp3/tools/scripts/viv_utils.tcl:313-323,328-338,342-357`](../uhd/fpga/usrp3/tools/scripts/viv_utils.tcl#L313-L323)) — `methodology.rpt` and `high_fanout_nets.rpt` post-synthesis, `clock_util.rpt` post-placement, and `post_imp_drc.rpt`, `post_route_power.rpt`, `post_route_util_hier.rpt` post-route, all into the build directory. Copies from the two 2026.1 builds are in `rebuild/reports/{replay,fifo}/` and are mined in note 04 §9.6; comparing your own against them is the cheapest wide check that a rebuild landed in the same place.

**The encrypted netlists.** `rebuild/netlists/` records what Vivado discloses about the three `XlxV18EB` netlists after `read_edif` + `link_design`: instance→module maps, per-hierarchy and flat utilization, the unique module-name list, and a hierarchical utilization report of the whole routed `replay` image ([`rebuild/netlists/README.md:6-16`](../rebuild/netlists/README.md?plain=1#L6-L16)). **INFERRED**: reproducing those tables needs only the `.edf`/`.vhd` pairs from the section-1 checkout, a `read_edif` + `link_design` for the part, and the `report_utilization` / `get_cells -hierarchical` commands the README names for each file; the exact Tcl is not bundled. **STATED** ([`rebuild/netlists/README.md:18-20`](../rebuild/netlists/README.md?plain=1#L18-L20)): the 2020.1/Zynq mechanics run and the 2026.1/Kintex-7 run give identical LUT, LUTRAM, SRL, FF, RAMB36, RAMB18 and DSP counts for all three netlists, so the substitute part in the first run affects nothing quoted from them. The three `.edf` payloads are byte-identical at all four commits this bundle has pinned, so those four link-run dumps are the original 2026-08-22 runs carried over untouched; only the whole-image report is pin-dependent, and it was regenerated from this rebuild's routed `replay` checkpoint — there the three netlists occupy 32,860, 1,369 and 340 LUTs of the image's 113,197, the host interface alone 29 % ([`rebuild/netlists/README.md:28-36`](../rebuild/netlists/README.md?plain=1#L28-L36)).

## 8. The host library without the NI driver

No Vivado, no licence, no hardware — and one file you have to bring. The pinned tree gates B300 support on a header it does not itself carry: `find_file(NIB310RIO_HEADER NAMES nib310rio/nib310rio.h …)` sets `NIB310RIO_FOUND`, which is a dependency of the component ([`host/lib/CMakeLists.txt:70-87`](../uhd/host/lib/CMakeLists.txt#L70-L87)), and an explicit `-DENABLE_B300=ON` with the header absent is a fatal configure error rather than a silent drop ([`rebuild/host/build-summary.txt:107-121`](../rebuild/host/build-summary.txt#L107-L121), the `FATAL_ERROR` arm of `host/cmake/Modules/UHDComponent.cmake`). Upstream expects the `nib310rio-dev` package to install it at `/usr/include/nib310rio/nib310rio.h` ([`host/docs/devices/b3xx_kernel.dox:36-38`](../uhd/host/docs/devices/b3xx_kernel.dox#L36-L38)) and that package is not public, so this bundle supplies the header the tree dropped at `v4.11.0.0-rc2` — `pre-pin/uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src/nib310rio.h`, which satisfies the check byte for byte ([`rebuild/host/build-summary.txt:150-162`](../rebuild/host/build-summary.txt#L150-L162)). Copy it to `<inc>/nib310rio/nib310rio.h`, then configure out of tree with every other device family off, against the checkout's `host/` directory ([`rebuild/host/build-summary.txt:14-20,23-24`](../rebuild/host/build-summary.txt#L14-L20)):

```bash
cmake -S host -B <build> -DENABLE_B300=ON -DENABLE_TESTS=ON \
      -DENABLE_PYTHON_API=OFF -DENABLE_EXAMPLES=OFF -DENABLE_UTILS=OFF \
      -DENABLE_B200=OFF -DENABLE_B100=OFF -DENABLE_USRP1=OFF -DENABLE_USRP2=OFF \
      -DENABLE_X300=OFF -DENABLE_MPMD=OFF -DENABLE_N300=OFF -DENABLE_N320=OFF \
      -DENABLE_E320=OFF -DENABLE_E300=OFF -DENABLE_X400=OFF \
      -DENABLE_OCTOCLOCK=OFF -DENABLE_DPDK=OFF -DENABLE_SIM=OFF \
      -DCMAKE_INCLUDE_PATH=<inc> -DCMAKE_C_FLAGS=-I<inc> -DCMAKE_CXX_FLAGS=-I<inc>
cmake --build <build> -j 3
```

**Expected result** (**STATED**, [`rebuild/host/build-summary.txt:21,27,32-43`](../rebuild/host/build-summary.txt#L21)): both steps `rc=0`; 263 objects, of which 15 are `lib/usrp/b300/*.cpp`, 8 the vendored inchworm sources, 3 the `adrv9032_*` layer, 48 ADI's C driver and 1 `lib/usrp/cores/spi_core_adrv.cpp`; **zero errors and exactly one warning**, an ignored `fread` return inside ADI's code — nothing in `lib/usrp/b300/` or the inchworm sources warns at all under `-Wall -Wextra -Wsign-compare`. `objdump -p` on the resulting `libuhd.so` shows no NI-related `DT_NEEDED` entry of any kind (`:55-66`); the kernel driver is the only missing piece, and it is not a library ABI (note 03 §3). The version the build reports is `4.11.0.0-0-g0d7ed3b1`, not plain `4.11.0.0` ([`rebuild/host/build-summary.txt:1`](../rebuild/host/build-summary.txt#L1)). The release does set the file-scope default `set(UHD_VERSION_DEVEL FALSE)` ([`host/cmake/Modules/UHDVersion.cmake:29`](../uhd/host/cmake/Modules/UHDVersion.cmake#L29), commit `6fbadafde`), but the branch test further down the same file overrides it from the checked-out branch name — `FALSE` on a `UHD-*` release branch, `TRUE` on `master` and on any other branch ([`host/cmake/Modules/UHDVersion.cmake:61-74`](../uhd/host/cmake/Modules/UHDVersion.cmake#L61-L74)) — and this build was configured from a clone sitting on `master`. **STATED**, measured: the plain `4.11.0.0` form belongs to a release-branch or packaging build, so the suffix is not a sign of a wrong checkout.

**What the header buys you** (**STATED**, [`rebuild/host/build-summary.txt:107-148`](../rebuild/host/build-summary.txt#L107-L148)). Run the command above without the three `<inc>` flags and configure exits `rc=1` with "Dependencies for required component B300 not met". Drop `-DENABLE_B300=ON` as well and the component self-disables through `CMAKE_DEPENDENT_OPTION`: configure and build are both `rc=0`, and 188 objects are compiled instead of 263. The 75 that vanish are exactly the B310 stack — the 15, 8, 3 and 48 above plus `spi_core_adrv.cpp`, which is gated on `ENABLE_B300` too ([`host/lib/usrp/cores/CMakeLists.txt:23-27`](../uhd/host/lib/usrp/cores/CMakeLists.txt#L23-L27)) — the single ADI warning leaves with them, so a B300-less tree compiles warning-free, and `libboost_filesystem.so.1.83.0` drops out of `DT_NEEDED`, which is how one learns it enters `libuhd` only with the B300 sources. **INFERRED**: that 188-object build is what a distribution packaging this tree today produces, and the 75-object difference is what B310 support costs.

**The unit test** ([`rebuild/host/build-summary.txt:81-86`](../rebuild/host/build-summary.txt#L81-L86)):

```bash
ctest -R b310        # 1/1 Passed; the full suite is 100/100
```

**STATED**: 10 test cases, 18 assertions, all passing in under a millisecond ([`rebuild/host/ctest-b310-verbose.txt:25-27`](../rebuild/host/ctest-b310-verbose.txt#L25-L27)). It is the only test in UHD's 100-test suite whose name mentions the B310, and it is registered without an `ENABLE_B300` guard ([`host/tests/CMakeLists.txt:456-466`](../uhd/host/tests/CMakeLists.txt#L456-L466)) over header-only code, so it builds and passes in the B300-disabled tree above as well — measured, not assumed ([`rebuild/host/build-summary.txt:143-148`](../rebuild/host/build-summary.txt#L143-L148)).

**The driver's ioctl ABI, computed rather than guessed.** The numeric request codes of the absent `nib310rio` driver are not written down anywhere in the tree; they follow from the UAPI header and the platform's `_IOC` encoding. That header is the same file the tree dropped at `v4.11.0.0-rc2`, so the two throwaway programs bundled with their build lines in their own headers ([`rebuild/host/ioctl_calc.c:1-3`](../rebuild/host/ioctl_calc.c#L1-L3), [`rebuild/host/dmaheap_calc.c:1-3`](../rebuild/host/dmaheap_calc.c#L1-L3)) compile against the `pre-pin/` copy:

```bash
gcc -I../../pre-pin/uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src -o ioctl_calc ioctl_calc.c && ./ioctl_calc
gcc -I../../pre-pin/uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src -o dmaheap_calc dmaheap_calc.c && ./dmaheap_calc
```

run from `rebuild/host/` against `pre-pin/uhd-1c0dfa23d/`, this bundle's copy of the header the tree dropped at `v4.11.0.0-rc2` and the only public one. Their recorded outputs are [`rebuild/host/ioctl_linux.txt:1-22`](../rebuild/host/ioctl_linux.txt#L1-L22) (magic `0x5D`, the fourteen request codes and their argument sizes — note 03 §3) and [`rebuild/host/dmaheap.txt:1-3`](../rebuild/host/dmaheap.txt#L1-L3) (`DMA_HEAP_IOCTL_ALLOC = 0xC0184800`, 24-byte argument). The Windows codes in [`rebuild/host/ioctl_windows.txt:1`](../rebuild/host/ioctl_windows.txt#L1) are arithmetic on `CTL_CODE`, not a compiled artefact (note 03 §3).

**The blackout-frequency arithmetic.** `python3 blackout_check.py` re-implements the driver's `rflo_frequency_allowed()` and `avoid_blackout_frequencies()` in Python and prints, for each unit-test frequency, which `m` value blocks it and what the nearest allowed frequency is ([`rebuild/host/blackout_check.py:1-3`](../rebuild/host/blackout_check.py#L1-L3)) — the check that showed the unit test's own comments derive their grid from the Tx DAC rate rather than the LBADC rate the code uses (note 02, "RFLO blackout frequency avoidance"). The tuning-range density figures beside it (15.99 % blocked at 125 MHz MCR, 16.26 % at 122.88 MHz, longest blocked run ≈2 MHz) are the recorded output of an exhaustive 1 kHz sweep, [`rebuild/host/blackout_coverage.txt:1-6`](../rebuild/host/blackout_coverage.txt#L1-L6).

## 9. Decode the ADRV9032 profile

The two profile binaries are ADI payloads and are not redistributed here; the decoder and its report are. **STATED** ([`shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md:1-9`](../shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md?plain=1#L1-L9)): fetch `b3xx_b310_fw_default-gc20e60a.zip` from `https://files.ettus.com/binaries/cache/b3xx/uhd-c20e60a/`, check it against the SHA-256 in [`1c0dfa23d:images/manifest.txt:65`](../pre-pin/uhd-1c0dfa23d/images/manifest.txt#L65), and run

```bash
python3 decode_profile.py <profile.bin>
```

from `shipped/b3xx_b310_fw_default-gc20e60a/`. The decoder is stdlib-only and also takes `--all-fields`, `--sizes` (print `sizeof()` of every struct and exit), `--diff` (byte and decoded diff of two profiles) and `--json OUT` ([`shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md:26-27`](../shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md?plain=1#L26-L27)). The pinned tree names a newer firmware package, `b3xx_b310_fw_default-g05443d3.zip` ([`images/manifest.txt:65`](../uhd/images/manifest.txt#L65)); its six members, both profiles among them, are byte-identical to the older package's, so either download reproduces the report ([`shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md:5-9`](../shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md?plain=1#L5-L9)). The report it backs decodes both profiles field by field against the vendored ADI driver headers in the `uhd/` snapshot — unchanged between `1c0dfa23d` and `874c196fe` ([`shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md:10-11`](../shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md?plain=1#L10-L11)) — and cross-checks the result against the in-tree profile-generator JSON; its working files (full dumps, the 152-row cross-check tables, the C `sizeof`/`offsetof` program) are regenerable from the decoder and are deliberately not bundled ([`shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md:26-34`](../shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md?plain=1#L26-L34)).

## 10. Verify the bundle

Three commands, no tools beyond `sha256sum` and `git`, all from `README.md`, "Verifying this bundle". Every file under `uhd/`, `shipped/`, `rebuild/`, `pre-pin/` and `licenses/` is hashed in `MANIFEST.md`; from the bundle root:

```bash
awk '/^```/{f=!f;next} f && NF==2' MANIFEST.md | sed 's/ /  /' | sha256sum -c --quiet
```

Silence and exit status 0 mean every hashed file is byte-for-byte what it was when these notes were written. The bundle's own prose — `README.md`, `MANIFEST.md`, `NOTICE.md`, `CORRECTIONS.md`, the two licences and the notes in `notes/` — is deliberately not hashed. The second command is the upstream diff of section 1, which proves the `uhd/` snapshot is an unmodified copy of `0d7ed3b1a` rather than merely self-consistent. The third does the same for the other side of the three re-pins, the rc3, rc2 and rc1 files kept in `pre-pin/`, against the same clone:

```bash
for pin in 323d066e6 874c196fe 1c0dfa23d; do
  (cd "pre-pin/uhd-$pin" && find . -type f -printf '%P\n') | while read -r f; do
    git -C upstream show "$pin:$f" | cmp -s - "pre-pin/uhd-$pin/$f" || echo "DIFF $pin $f"
  done
done
```

Silence again: each of the 5 files under `pre-pin/uhd-323d066e6/`, the 20 under `pre-pin/uhd-874c196fe/` and the 43 under `pre-pin/uhd-1c0dfa23d/` is an unmodified copy of the same path at that commit, which is what makes a `323d066e6:<path>:<line>`, `874c196fe:<path>:<line>` or `1c0dfa23d:<path>:<line>` citation checkable without a second clone. As of 2026-09-09 the bundle holds 652 files, 635 of them hashed.

## What the reproduction proves, and what it does not

**Proves** (each **STATED** by the evidence cited above):

- The two shipped B310 images can be rebuilt from public source with a **free** toolchain, and close timing — `replay` at WNS +0.141 ns against the shipped +0.132, on 113,197 LUTs against 114,408, a difference of one percent — so the paid `2021.1_AR76780` requirement is not a hard one.
- The port needed exactly **one** functional change (the Clocking Wizard input structure, spanning two of the nine files); everything else is version gates, one added `upgrade_ip` call, one tree-wide `--CHECK` fix and one port-only warning setting. The encrypted netlists, the ISE-era x300 netlists and every implementation directive survive a five-year tool jump unchanged.
- The design has headroom: five substantially different image cores build, including a no-DRAM variant, a 4-channel DRAM variant and an out-of-tree block, up to 70.7 % LUT / 96.3 % BRAM, all five meeting timing at the default seed.
- The generated image core behaves as the host protocol expects in simulation, for topology, control and one data path.
- The host library — including the vendored inchworm client and ADI's driver — builds clean on a stock distribution with no vendor package present, given the one header this bundle carries in `pre-pin/`; and its unit test passes with or without B300 support.

**Does not prove:**

- **Nothing here ran on a B310.** No bitstream produced by this recipe has been loaded into a device; no RF, no PCIe link, no ADRV9032 bring-up, no DRAM traffic against real memory has been exercised. Timing closure is a statement about a static analysis, not about a working radio.
- The image-core simulation stubs the radio and ties off DRAM; the replay path against a DRAM model, the DDC/DUC data paths and the `dsp` image are untested (note 04 §13).
- The Linux kernel driver `nib310rio` and its Windows counterpart do not exist in public source, and the pinned tree no longer carries even the ioctl header; nothing in section 8 exercises the ABI against an implementation — the codes are computed from the `pre-pin/` copy, not observed.
- The 2026.1 `.xci` files rewritten by `upgrade_ip` are in a newer format, and the `dev_config.json` warning change is a debugging aid: the patch is a reproduction vehicle, not an upstream submission ([`rebuild/README.md:72`](../rebuild/README.md?plain=1#L72), note 04 §9.4).
