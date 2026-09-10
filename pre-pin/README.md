# `pre-pin/` — the superseded pins' side of the re-pins (rc1 `1c0dfa23d`, rc2 `874c196fe`, rc3 `323d066e6`)

Everything else in this bundle is pinned to UHD commit `0d7ed3b1a` (tag `v4.11.0.0`,
tagged 2026-09-08 — the final 4.11 release): `uhd/` is a byte-for-byte snapshot of that
commit, every `path:line` citation in `notes/` is valid only there, and `rebuild/`'s FPGA
half was built from `323d066e6`, the immediate predecessor, whose FPGA tree the final
leaves byte-identical (none of its nine commits touches `fpga/`). The notes have moved
pin three times: from `1c0dfa23d` (tag `v4.11.0.0-rc1`, 2026-08-18, the commit they were
first written against) to `874c196fe` (tag `v4.11.0.0-rc2`, 2026-08-26) on 2026-08-28,
from `874c196fe` to `323d066e6` (tag `v4.11.0.0-rc3`, tagged 2026-09-03) on 2026-09-05,
and from `323d066e6` to `0d7ed3b1a` on 2026-09-09. This directory holds what those three
moves would otherwise have lost: the rc1, rc2 and rc3 versions of every snapshot file the
following move changed, so the notes can still cite the code as it stood at any
superseded pin — the defects a later tag fixed, the wiring it rewired, the IP cores it
removed, the one file rc2 deleted that has no public copy anywhere else, and the one B310
documentation change (the multi-device sync-cable paragraph) the final tag added.

## Citation convention

| Form in the notes | Means | Resolves to |
|---|---|---|
| `path:line` (unchanged) | the pinned tree, commit `0d7ed3b1a` | `uhd/path` |
| `323d066e6:path:line` | the same repository path **as it was at commit `323d066e6`** (rc3, the pin from 2026-09-05 to 2026-09-09) | `pre-pin/uhd-323d066e6/path` |
| `874c196fe:path:line` | the same repository path **as it was at commit `874c196fe`** (rc2, the pin from 2026-08-28 to 2026-09-05) | `pre-pin/uhd-874c196fe/path` |
| `1c0dfa23d:path:line` | the same repository path **as it was at commit `1c0dfa23d`** (rc1) | `pre-pin/uhd-1c0dfa23d/path` |
| `pre-pin/<file>:line` | a file in this directory that is not an upstream source file (a commit list, this README) | `pre-pin/<file>` |
| `replay-rc2.rpt:line`, `fifo-rc2.rpt:line` | the build reports of the rc2 image package (`uhd-05443d3`) | `shipped/b3xx_b310_fpga_default-g05443d3/…` |
| `replay-rc1.rpt:line`, `fifo-rc1.rpt:line` | the build reports of the rc1 image package (`uhd-c20e60a`) | `shipped/b3xx_b310_fpga_default-gc20e60a/…` |

A claim cited `323d066e6:…`, `874c196fe:…` or `1c0dfa23d:…` is a statement about a
superseded pin and is dated in the sentence; where a later tag changed the fact, the note
states the current (`v4.11.0.0`) fact first and keeps the older one as history. The report
short forms above are unchanged by the third re-pin: `replay.rpt` / `fifo.rpt` still mean
the `uhd-881f19d` package, because that is both the rc3 package and the package the final
release ships (`uhd/images/manifest.txt:64-65` is unchanged from rc3 to the final).

## Contents

| Path | What it is | Provenance |
|---|---|---|
| `uhd-1c0dfa23d/<path>` — 43 files | the rc1 version of **every** file under `uhd/` that differs between `1c0dfa23d` and `874c196fe`: 31 files rc2 modified and 7 it deleted (the 38 completed 2026-08-28), four more completed 2026-09-05 whose rc1 version had been missing (`.ci/templates/job-uhd-build-src.yml`, `host/docs/02_devices.dox`, `host/docs/driver_usage/transport.dox`, `host/docs/getting_started/gsg_devices.dox` — all four differ between rc1 and rc2, but neither rc3 nor the final touches them, so no later-pin copy is needed for any of them), plus `fpga/usrp3/lib/rfnoc/axi_tag_time_ms.sv` completed 2026-09-09 (it joined the snapshot after the 2026-09-05 snapshot step, so its rc1 and rc2 versions had been missing; `17c011477` fixed a race in it at rc3, so the two differ). The rule is mechanical (`git diff --name-status 1c0dfa23d..874c196fe` restricted to the snapshot), so the pair `uhd/<path>` / `uhd-1c0dfa23d/<path>` is the complete rc1→rc2 delta of the bundled tree wherever a later pin left the file alone, and `uhd-874c196fe/<path>` / `uhd-1c0dfa23d/<path>` fills in the rc1→rc2 step for the 19 files rc3 also touched | `git show 1c0dfa23d:<path>` |
| `uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src/nib310rio.h` | the ioctl ABI of the `nib310rio` kernel driver — deleted from the tree by rc2 (`3716dd088`, "b300: depend on installed nib310rio.h"), which from then on expects it from the unpublished `nib310rio-dev` package. From rc2 on it exists only in upstream's git history (the public `v4.11.0.0-rc1` tag) and here; neither rc3 nor the final restores it | as above |
| `uhd-1c0dfa23d/fpga/usrp3/top/b300/ip/fifo_{4k,short}_2clk/…` and the X300 pair | the two Xilinx FIFO cores rc2 removed from every device (`7537a2a90`) once `axi_fifo_2clk.v` lost its legacy branch (`04bb66663`); note 04 §7.3. rc3 touches the surviving `axi_fifo_2clk.v` again (see below) but does not restore either core; the final touches nothing under `fpga/` | as above |
| `commits-1c0dfa23d-to-874c196fe.txt` | the 54 commits between the two oldest pins with their file lists | `git log 1c0dfa23d..874c196fe` |
| `uhd-874c196fe/<path>` — 20 files | the rc2 version of **every** file under `uhd/` that rc3 changed (0 deleted, 0 added — every hunk is an in-place edit), plus `fpga/usrp3/lib/rfnoc/axi_tag_time_ms.sv` completed 2026-09-09 for the same reason as its rc1 copy above. Grouped by area, with rc3's own change: | `git show 874c196fe:<path>` |
| … `host/docs/devices/usrp_b3xx.dox` | rc3 adds the streaming-validation tables and reworded resource-utilization prose (`b8114103c`, `31ca7a549`, `394768bcf`); the final's own change to this file is separate (see `uhd-323d066e6/` below) | — |
| … `host/docs/devices/usrp_x4xx.dox` | unrelated X4xx locked-FPGA-variant wording (`7d26845c0`, `856a3e7dd`); shares no B310 content, kept only because it is in the snapshot | — |
| … `host/lib/usrp/common/adrv9032_ctrl.cpp` | `e866ff81f` makes TX QEC tracking a default tracking calibration | — |
| … `host/lib/usrp/b300/b300_pcie_link.cpp` | `02f11f970` replaces the acquire-until-empty RX flush loop with a 20 ms quiet-period poll bounded by a 1 s timeout | — |
| … `host/utils/rfnoc_image_builder.py` | `0e680f9cb` adds X420 support; no B310-specific change | — |
| … the FPGA build system: `fpga/usrp3/top/b300/Makefile`, `Makefile.b310.inc`, `build_b310.tcl` | `000cd8e3c` fixes synthesis-only builds, replacing the `SYNTH=1`/`synth` target with a `SYNTH_ONLY` guard and `exit_if_synth_only` | — |
| … three `.yml`: `b310_radio_base.yml`, `b310_replay_rfnoc_image_core.yml`, `b310_fifo_rfnoc_image_core.yml` | `4e3912efd` fixes a comment typo in each; no functional change | — |
| … `fpga/usrp3/lib/fifo/axi_fifo_2clk.v` | `081429caa` disables the XPM FIFO path for Spartan-6 FPGAs (`DEVICE != "MAX10" && DEVICE != "SPARTAN6"`); the B310 (Kintex-7) is unaffected | — |
| … `fpga/usrp3/tools/utils/image_package_mapping.py`, `images/manifest.txt` | `84d6af328`/`323d066e6` — the FPGA packaging config and manifest update that retags the B310 FPGA package from `uhd-05443d3` to `uhd-881f19d`; the final's own change to `images/manifest.txt` is separate (see below) | — |
| … `.ci/fpga/devices/job-build-fpga-b310.yml` | `84d6af328`, same packaging-config update as the manifest | — |
| … `.ci/templates/stages-uhd-pipeline.yml` | `be791eb06` applies a target-name fix for X420 FPGA compiles; no B310 effect | — |
| … `fpga/usrp3/top/b200/b200.v` | `6a8a56afb` adds a `DEVICE` parameter (the same theme as the Spartan-6 FIFO fix, on the B200/B210 top level); B310 is unaffected | — |
| … `CHANGELOG`, `host/cmake/debian/changelog` | `9a3a47bb6` (UHD 4.11 feature summary) and `218975dd2` (X4XX locked-variant note); both files are touched again by the final (see below) | — |
| `commits-874c196fe-to-323d066e6.txt` | the 31 commits between rc2 and rc3 with their file lists | `git log 874c196fe..323d066e6` |
| `uhd-323d066e6/<path>` — 5 files | the rc3 version of **every** file under `uhd/` that the final `0d7ed3b1a` changed (0 deleted, 0 added — every hunk is an in-place edit; the final's move is nine commits / eleven files overall, but only these five land inside the snapshot). Only one of the five is a B310 change: | `git show 323d066e6:<path>` |
| … `host/docs/devices/usrp_b3xx.dox` | **the B310 change**: `4caf56aa0` ("docs: b300: add more complete multi-device sync docs", 2026-09-03) moves the "Multi-Device Synchronization" subsection from the Miscellaneous section (rc3 lines 599-614, `323d066e6:host/docs/devices/usrp_b3xx.dox:599-614`) to directly after the external-reference clocking example (final lines 255-279) and grows it with the SYNC-port / multi-device sync cable paragraph and a new sixth photograph, `host/docs/res/b310_multi_dev_sync.png`; a nearby line (final 303) changes "ensure both devices" to "ensure all devices share an external clock and PPS signal" | — |
| … `host/docs/devices/usrp_x4xx.dox` | `c57e8cb30` ("doc: Extend x4xx loading the fpga image section."), unrelated to the B310 | — |
| … `CHANGELOG` | `72d896bd2` ("CHANGELOG: Correct and update UHD 4.11 features") corrects the 4.11 feature summary (the B310 bullet itself is unchanged) | — |
| … `host/cmake/debian/changelog` | the same commit `72d896bd2`, mirrored into the Debian changelog with a 2026-09-07 date line | — |
| … `images/manifest.txt` | `0d7ed3b1a` itself ("images: Update to final 4.11.0.0 release candidate", sic), the manifest-freeze commit; only the `meta-ettus-v4.11.0.0` SDK/mender/sdimg rows change — both B310 lines (`images/manifest.txt:64-65`) are byte-identical to rc3 | — |
| `commits-323d066e6-to-0d7ed3b1a.txt` | the 9 commits between rc3 and the final release, with their file lists | `git log 323d066e6..0d7ed3b1a` |

The rc1 and rc2 image packages' build reports stay under
`shipped/b3xx_b310_fpga_default-gc20e60a/` and `shipped/b3xx_b310_fpga_default-g05443d3/`
respectively (they are shipped-package evidence, not source) and are cited with the `-rc1`
and `-rc2` short forms above; the rc3 package's reports, `shipped/b3xx_b310_fpga_default-g881f19d/`,
are cited plainly (`replay.rpt`/`fifo.rpt`) because that package is also the one the final
release ships — no new package was published for the third re-pin, so there is nothing to
supersede and no `-rc3` short form exists. The rc1 and rc2 Vivado 2026.1 rebuilds were
superseded by the rc3 one in `rebuild/`, which the final re-pin does not redo on the FPGA
side (its nine commits do not touch `fpga/`); only `rebuild/host/` is rerun on the final.

Everything under `uhd-1c0dfa23d/`, `uhd-874c196fe/` and `uhd-323d066e6/` is an unmodified
copy of the named git object; the licence is the UHD tree's, per directory, exactly as for
`uhd/` (see `MANIFEST.md`, "Licensing"). All files here are hashed in `MANIFEST.md`.

## What is deliberately not here

The rest of the rc1 tree — every snapshot file rc2 did not touch — is byte-identical at
both commits, so `uhd/<path>` already *is* its rc1 version; likewise every snapshot file
rc3 did not touch is byte-identical to its rc2 (and, where unchanged since rc1, rc1)
version, and every snapshot file the final did not touch is byte-identical to its rc3 (and
earlier) version. The pin moved to rc2 because rc2 was the first release candidate with
public B310 documentation, product photographs and a rebuilt image (note 07 §9); it moved
to rc3, the next tagged release candidate, on 2026-09-05, when the B310 FPGA package was
also republished under a new tag (`uhd-881f19d`); it moved to the final, tagged
`v4.11.0.0` on 2026-09-08 and released 2026-09-09, on 2026-09-09, once the tree had a
release tag at all — nine commits past rc3, none touching the B310 image packages, one
touching B310 documentation. Keeping the notes on a superseded pin would have meant
describing a tree the project had already moved past.
