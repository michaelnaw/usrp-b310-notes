# `pre-pin/` — the superseded pins' side of the re-pins (rc1 `1c0dfa23d`, rc2 `874c196fe`)

Everything else in this bundle is pinned to UHD commit `323d066e6` (tag `v4.11.0.0-rc3`,
tagged 2026-09-03): `uhd/` is a byte-for-byte snapshot of that commit, every `path:line`
citation in `notes/` is valid only there, and `rebuild/` was built from it (regenerated on
2026-09-05). The notes have moved pin twice: from `1c0dfa23d` (tag `v4.11.0.0-rc1`,
2026-08-16, the commit they were first written against) to `874c196fe` (tag
`v4.11.0.0-rc2`, 2026-08-26) on 2026-08-28, and from `874c196fe` to `323d066e6` on
2026-09-05. This directory holds what those two moves would otherwise have lost: the rc1
and rc2 versions of every snapshot file the following move changed, so the notes can still
cite the code as it stood at either superseded pin — the defects a later tag fixed, the
wiring it rewired, the IP cores it removed, and the one file rc2 deleted that has no public
copy anywhere else.

## Citation convention

| Form in the notes | Means | Resolves to |
|---|---|---|
| `path:line` (unchanged) | the pinned tree, commit `323d066e6` | `uhd/path` |
| `874c196fe:path:line` | the same repository path **as it was at commit `874c196fe`** (rc2, the pin from 2026-08-28 to 2026-09-05) | `pre-pin/uhd-874c196fe/path` |
| `1c0dfa23d:path:line` | the same repository path **as it was at commit `1c0dfa23d`** (rc1) | `pre-pin/uhd-1c0dfa23d/path` |
| `pre-pin/<file>:line` | a file in this directory that is not an upstream source file (a commit list, this README) | `pre-pin/<file>` |
| `replay-rc2.rpt:line`, `fifo-rc2.rpt:line` | the build reports of the rc2 image package (`uhd-05443d3`) | `shipped/b3xx_b310_fpga_default-g05443d3/…` |
| `replay-rc1.rpt:line`, `fifo-rc1.rpt:line` | the build reports of the rc1 image package (`uhd-c20e60a`) | `shipped/b3xx_b310_fpga_default-gc20e60a/…` |

A claim cited `874c196fe:…` or `1c0dfa23d:…` is a statement about a superseded pin and is
dated in the sentence; where a later tag changed the fact, the note states the current
(rc3) fact first and keeps the older one as history.

## Contents

| Path | What it is | Provenance |
|---|---|---|
| `uhd-1c0dfa23d/<path>` — 42 files | the rc1 version of **every** file under `uhd/` that differs between `1c0dfa23d` and `874c196fe`: 31 files rc2 modified and 7 it deleted (the 38 completed 2026-08-28), plus four more completed 2026-09-05 whose rc1 version had been missing — `.ci/templates/job-uhd-build-src.yml`, `host/docs/02_devices.dox`, `host/docs/driver_usage/transport.dox`, `host/docs/getting_started/gsg_devices.dox` (all four differ between rc1 and rc2, but rc3 does not touch them, so no `uhd-874c196fe/` copy is needed for any of them). The rule is mechanical (`git diff --name-status 1c0dfa23d..874c196fe` restricted to the snapshot), so the pair `uhd/<path>` / `uhd-1c0dfa23d/<path>` is the complete rc1→rc2 delta of the bundled tree wherever rc3 left the file alone, and `uhd-874c196fe/<path>` / `uhd-1c0dfa23d/<path>` fills in the rc1→rc2 step for the 19 files rc3 also touched | `git show 1c0dfa23d:<path>` |
| `uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src/nib310rio.h` | the ioctl ABI of the `nib310rio` kernel driver — deleted from the tree by rc2 (`3716dd088`, "b300: depend on installed nib310rio.h"), which from then on expects it from the unpublished `nib310rio-dev` package. From rc2 on it exists only in upstream's git history (the public `v4.11.0.0-rc1` tag) and here; rc3 does not restore it | as above |
| `uhd-1c0dfa23d/fpga/usrp3/top/b300/ip/fifo_{4k,short}_2clk/…` and the X300 pair | the two Xilinx FIFO cores rc2 removed from every device (`7537a2a90`) once `axi_fifo_2clk.v` lost its legacy branch (`04bb66663`); note 04 §7.3. rc3 touches the surviving `axi_fifo_2clk.v` again (see below) but does not restore either core | as above |
| `commits-1c0dfa23d-to-874c196fe.txt` | the 54 commits between the two older pins with their file lists | `git log 1c0dfa23d..874c196fe` |
| `uhd-874c196fe/<path>` — 19 files | the rc2 version of **every** file under `uhd/` that rc3 changed (0 deleted, 0 added — every hunk is an in-place edit). Grouped by area, with rc3's own change: | `git show 874c196fe:<path>` |
| … `host/docs/devices/usrp_b3xx.dox` | rc3 adds the streaming-validation tables and reworded resource-utilization prose (`b8114103c`, `31ca7a549`, `394768bcf`) | — |
| … `host/docs/devices/usrp_x4xx.dox` | unrelated X4xx locked-FPGA-variant wording (`7d26845c0`, `856a3e7dd`); shares no B310 content, kept only because it is in the snapshot | — |
| … `host/lib/usrp/common/adrv9032_ctrl.cpp` | `e866ff81f` makes TX QEC tracking a default tracking calibration | — |
| … `host/lib/usrp/b300/b300_pcie_link.cpp` | `02f11f970` replaces the acquire-until-empty RX flush loop with a 20 ms quiet-period poll bounded by a 1 s timeout | — |
| … `host/utils/rfnoc_image_builder.py` | `0e680f9cb` adds X420 support; no B310-specific change | — |
| … the FPGA build system: `fpga/usrp3/top/b300/Makefile`, `Makefile.b310.inc`, `build_b310.tcl` | `000cd8e3c` fixes synthesis-only builds, replacing the `SYNTH=1`/`synth` target with a `SYNTH_ONLY` guard and `exit_if_synth_only` | — |
| … three `.yml`: `b310_radio_base.yml`, `b310_replay_rfnoc_image_core.yml`, `b310_fifo_rfnoc_image_core.yml` | `4e3912efd` fixes a comment typo in each; no functional change | — |
| … `fpga/usrp3/lib/fifo/axi_fifo_2clk.v` | `081429caa` disables the XPM FIFO path for Spartan-6 FPGAs (`DEVICE != "MAX10" && DEVICE != "SPARTAN6"`); the B310 (Kintex-7) is unaffected | — |
| … `fpga/usrp3/tools/utils/image_package_mapping.py`, `images/manifest.txt` | `84d6af328`/`323d066e6` — the FPGA packaging config and manifest update that retags the B310 FPGA package from `uhd-05443d3` to `uhd-881f19d` | — |
| … `.ci/fpga/devices/job-build-fpga-b310.yml` | `84d6af328`, same packaging-config update as the manifest | — |
| … `.ci/templates/stages-uhd-pipeline.yml` | `be791eb06` applies a target-name fix for X420 FPGA compiles; no B310 effect | — |
| … `fpga/usrp3/top/b200/b200.v` | `6a8a56afb` adds a `DEVICE` parameter (the same theme as the Spartan-6 FIFO fix, on the B200/B210 top level); B310 is unaffected | — |
| … `CHANGELOG`, `host/cmake/debian/changelog` | `9a3a47bb6` (UHD 4.11 feature summary) and `218975dd2` (X4XX locked-variant note) | — |
| `commits-874c196fe-to-323d066e6.txt` | the 31 commits between rc2 and rc3 with their file lists | `git log 874c196fe..323d066e6` |

The rc1 and rc2 image packages' build reports stay under
`shipped/b3xx_b310_fpga_default-gc20e60a/` and `shipped/b3xx_b310_fpga_default-g05443d3/`
respectively (they are shipped-package evidence, not source) and are cited with the `-rc1`
and `-rc2` short forms above; the rc1 and rc2 Vivado 2026.1 rebuilds were superseded by the
rc3 one in `rebuild/` and are not kept.

Everything under `uhd-1c0dfa23d/` and `uhd-874c196fe/` is an unmodified copy of the named
git object; the licence is the UHD tree's, per directory, exactly as for `uhd/` (see
`MANIFEST.md`, "Licensing"). All files here are hashed in `MANIFEST.md`.

## What is deliberately not here

The rest of the rc1 tree — every snapshot file rc2 did not touch — is byte-identical at
both commits, so `uhd/<path>` already *is* its rc1 version; likewise every snapshot file
rc3 did not touch is byte-identical to its rc2 (and, where unchanged since rc1, rc1)
version. The pin moved to rc2 because rc2 was the first release candidate with public
B310 documentation, product photographs and a rebuilt image (note 07 §9); it moved again
to rc3, the next tagged release candidate, on 2026-09-05, when the B310 FPGA package was
also republished under a new tag (`uhd-881f19d`). Keeping the notes on a superseded pin
would have meant describing a tree the project had already moved past.
