# `pre-pin/` — the old pin's side of the re-pin (UHD `v4.11.0.0-rc1`, `1c0dfa23d`)

Everything else in this bundle is pinned to UHD commit `874c196fe` (tag `v4.11.0.0-rc2`,
2026-08-26): `uhd/` is a byte-for-byte snapshot of that commit, every `path:line` citation
in `notes/` is valid only there, and `rebuild/` was built from it. The notes were first
written against the previous release candidate, `1c0dfa23d` (tag `v4.11.0.0-rc1`,
2026-08-16), and re-pinned on 2026-08-28. This directory holds what that move would
otherwise have lost: the rc1 version of every snapshot file rc2 changed, so the notes can
still cite the code as it was — the defects rc2 fixed, the wiring rc2 rewired, the IP cores
rc2 removed, and the one file rc2 deleted that has no public copy anywhere else.

## Citation convention

| Form in the notes | Means | Resolves to |
|---|---|---|
| `path:line` (unchanged) | the pinned tree, commit `874c196fe` | `uhd/path` |
| `1c0dfa23d:path:line` | the same repository path **as it was at commit `1c0dfa23d`** (rc1) | `pre-pin/uhd-1c0dfa23d/path` |
| `pre-pin/<file>:line` | a file in this directory that is not an upstream source file (the commit list, this README) | `pre-pin/<file>` |
| `replay-rc1.rpt:line`, `fifo-rc1.rpt:line` | the build reports of the rc1 image package (`uhd-c20e60a`) | `shipped/b3xx_b310_fpga_default-gc20e60a/…` |

A claim cited `1c0dfa23d:…` is a statement about rc1 and is dated in the sentence; where
rc2 changed the fact, the note states the rc2 fact first and keeps the rc1 one as history.

## Contents

| Path | What it is | Provenance |
|---|---|---|
| `uhd-1c0dfa23d/<path>` — 38 files | the rc1 version of **every** file under `uhd/` that differs between `1c0dfa23d` and `874c196fe`: 31 files rc2 modified and 7 it deleted. The rule is mechanical (`git diff --name-status 1c0dfa23d..874c196fe` restricted to the snapshot), so the pair `uhd/<path>` / `uhd-1c0dfa23d/<path>` is the complete rc1→rc2 delta of the bundled tree | `git show 1c0dfa23d:<path>` |
| `uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src/nib310rio.h` | the ioctl ABI of the `nib310rio` kernel driver — deleted from the tree by rc2 (`3716dd088`, "b300: depend on installed nib310rio.h"), which from then on expects it from the unpublished `nib310rio-dev` package. From rc2 on it exists only in upstream's git history (the public `v4.11.0.0-rc1` tag) and here | as above |
| `uhd-1c0dfa23d/fpga/usrp3/top/b300/ip/fifo_{4k,short}_2clk/…` and the X300 pair | the two Xilinx FIFO cores rc2 removed from every device (`7537a2a90`) once `axi_fifo_2clk.v` lost its legacy branch (`04bb66663`); note 04 §7.3 | as above |
| `commits-1c0dfa23d-to-874c196fe.txt` | the 54 commits between the two pins with their file lists | `git log 1c0dfa23d..874c196fe` |

The rc1 image package's build reports stay under `shipped/b3xx_b310_fpga_default-gc20e60a/`
(they are shipped-package evidence, not source) and are cited with the `-rc1` short forms
above; the rc1 Vivado 2026.1 rebuild was superseded by the rc2 one in `rebuild/` and is not
kept.

Everything under `uhd-1c0dfa23d/` is an unmodified copy of the named git object; the
licence is the UHD tree's, per directory, exactly as for `uhd/` (see `MANIFEST.md`,
"Licensing"). All files here are hashed in `MANIFEST.md`.

## What is deliberately not here

The rest of the rc1 tree — every snapshot file rc2 did not touch is byte-identical at both
commits, so `uhd/<path>` already *is* its rc1 version. The pin moved because rc2 is the
first release candidate with public B310 documentation, product photographs and a rebuilt
image (note 07 §9); keeping the notes on rc1 would have meant describing a tree the
project had already superseded.
