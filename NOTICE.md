# NOTICE — what is in this bundle and under what terms

This bundle is a mix of four kinds of material, and each keeps its own licence. Nothing here is
relicensed. Every count below was measured over this bundle on 2026-08-28 (after the re-pin to
`874c196fe`) with `grep -rl 'SPDX-License-Identifier: <id>' uhd/` and `find`, re-measured on
2026-09-05 after the re-pin to `323d066e6`, and re-measured again on 2026-09-09 after the re-pin
to `0d7ed3b1a` (tag `v4.11.0.0`, the final 4.11 release); every file except this bundle's own
prose is listed with its SHA-256 in `MANIFEST.md`.

| Where | Files | What it is |
|---|---:|---|
| `uhd/` | 489 | Verbatim excerpt of the upstream UHD source tree at `0d7ed3b1a` (tag `v4.11.0.0`, tagged 2026-09-08) — third-party, several licences |
| `pre-pin/` | 72 | 43 files as they were at the rc1 pin `1c0dfa23d`, 20 as they were at the rc2 pin `874c196fe`, 5 as they were at the rc3 pin `323d066e6` (same licences, path for path), three commit lists and a README |
| `shipped/` | 9 | 7 build reports extracted from public image packages (the rc3 B310 package, which is also the package the final release ships, the rc2 and rc1 B310 packages, and the B210 package) + this bundle's decoder and decode report |
| `rebuild/` | 63 | 14 upstream-derived (upstream headers kept) + 49 this bundle's own build/simulation evidence — the FPGA-side files are still the 2026-09-05/06 run on `323d066e6` (byte-identical evidence for the final, whose nine commits touch nothing under `fpga/`); `rebuild/host/` is being rerun on the final as of 2026-09-09 |
| `licenses/` | 2 | The FSF texts of LGPL-2.1 and GPL-2.0, which govern 27 files under `uhd/` and `pre-pin/` (§1) and which upstream does not ship — added 2026-08-28 |
| `notes/` (9), `README.md`, `MANIFEST.md`, `NOTICE.md`, `CORRECTIONS.md`, `LICENSE`, `LICENSE.MIT`, `CITATION.cff`, `.gitattributes`, and `uhd/fpga/usrp3/top/b300/netlists/EXCLUDED-NETLISTS.md` (this bundle's own file, placed under `uhd/` where the netlists would be) | 18 | This bundle's own writing, its licence texts and its repository metadata |

---

## 1. Upstream UHD sources — `uhd/`

Every file under `uhd/` is an unmodified copy of `https://github.com/EttusResearch/uhd` at commit
`0d7ed3b1a4e301032b0c6b04799d7631c5098528` (`0d7ed3b1a`, tag `v4.11.0.0`, tagged 2026-09-08 —
the final 4.11 release), included so that the `path:line` citations in `notes/` can be checked
without a network. Paths mirror the upstream repository exactly. The 43 files under
`pre-pin/uhd-1c0dfa23d/` are the same kind of copy of the first superseded pin, commit
`1c0dfa23d82cfab0638d56bd606ec34769203a81` (`1c0dfa23d`, tag `v4.11.0.0-rc1`, 2026-08-18), kept for
the `1c0dfa23d:path:line` citations; the 20 files under `pre-pin/uhd-874c196fe/` are the same kind
of copy of the second superseded pin, commit `874c196fecd5e8b8c1b0550b5ed4b62f72424b8b`
(`874c196fe`, tag `v4.11.0.0-rc2`, tagged 2026-08-26), kept for the `874c196fe:path:line`
citations; and the 5 files under `pre-pin/uhd-323d066e6/` are the same kind of copy of the third
superseded pin, commit `323d066e648fc6818221c39c854937f372b42fc2` (`323d066e6`, tag
`v4.11.0.0-rc3`, tagged 2026-09-03), kept for the `323d066e6:path:line` citations; the same
licences apply to all three, path for path, with one exception noted in the table below.
Re-measured 2026-08-28, reconfirmed unchanged on 2026-09-05 (the 19 files rc3 touched are
in-place content edits, none to a licence header), and re-measured again on 2026-09-09: 391 of
the 489 files under `uhd/` carry an SPDX tag (the new sixth photograph is untagged, like the
other five); the rest are governed by the licence text of the directory they sit in.

| Component | Files | Licence | Licence text, in this bundle |
|---|---:|---|---|
| UHD host library, tools, examples, tests, docs, CI | 105 SPDX-tagged (89 under `host/` — incl. `host/cmake/Modules/UHDVersion.cmake`, added 2026-09-10 — 9 under `fpga/usrp3/`, 5 under `mpm/`, 2 under `.ci/`), plus 42 untagged files under the same licence — including the 10 `host/docs/**/*.dox` pages and the 6 product photographs `host/docs/res/b310_*.png` (the sixth, `b310_multi_dev_sync.png`, added at the final `v4.11.0.0`; images carry no SPDX tag; they take `host/LICENSE` like everything else under `host/`) | **GPL-3.0-or-later** — Copyright Ettus Research, a National Instruments / Emerson brand | `uhd/LICENSE.md`, `uhd/host/LICENSE` |
| UHD FPGA sources under `fpga/usrp3/` | 82 (47 SPDX-tagged LGPL-3.0-or-later, 9 SPDX-tagged GPL-3.0-or-later, 26 untagged under the directory licence, the licence file, and this bundle's own `netlists/EXCLUDED-NETLISTS.md`); 11 further LGPL-tagged files sit under `.ci/` and `host/` | **LGPL-3.0-or-later** (except the 9 GPL-3.0-or-later files) — Copyright Ettus Research | `uhd/fpga/usrp3/LICENSE.md` — the statement that everything Ettus wrote under `usrp3/` is LGPLv3, plus the full LGPLv3 text |
| Vendored ADI ADRV903x driver, `uhd/host/lib/usrp/common/adrv903x_driver/` | 227 (220 SPDX Apache-2.0, 17 of those also Copyright 2026 Ettus Research; 1 Ettus `CMakeLists.txt` GPL-3.0-or-later, Copyright 2025 Ettus Research; 6 untagged) | **Apache-2.0** — Copyright 2015/2019/2020/2021/2022 – 2025 Analog Devices Inc.; 17 files also Copyright 2026 Ettus Research | `uhd/host/lib/usrp/common/adrv903x_driver/LICENSE.txt` (full Apache-2.0 text) |
| National Instruments `inchworm` / `libnifpga-usrp`, `uhd/host/lib/usrp/b300/inchworm/` | 25 of 30 | **LGPL-2.1-or-later** — Copyright (c) 2013 / 2014 / 2016 / 2020 National Instruments | `licenses/LGPL-2.1.txt` — the FSF text, added 2026-08-28 (also https://www.gnu.org/licenses/old-licenses/lgpl-2.1.txt); the header text in each file is the licence grant; `uhd/host/cmake/debian/copyright` carries no stanza for these files |
| … the same tree's Windows and ioctl files | 4 of 30 | **GPL-3.0-or-later** (SPDX) | `uhd/LICENSE.md`, `uhd/host/LICENSE` |
| Linux UAPI header `…/libnifpga-usrp/src/linux/dma-heap.h` | 1 of 30 | **GPL-2.0 WITH Linux-syscall-note** — Copyright (c) 2011 Google Inc., (c) 2019 Linaro Ltd. | in-file SPDX identifier; `licenses/GPL-2.0.txt` (https://www.gnu.org/licenses/old-licenses/gpl-2.0.txt) |
| … the tree's other Linux UAPI header, `nib310rio.h` | 0 under `uhd/` (rc2 removed it from the tree; gone from `uhd/` with the 2026-08-28 re-pin); 1 under `pre-pin/uhd-1c0dfa23d/…/nib310rio.h` | **GPL-2.0+ WITH Linux-syscall-note** — no in-file copyright line | in-file SPDX identifier; `licenses/GPL-2.0.txt` |

`uhd/host/cmake/debian/copyright` is upstream's own per-path copyright file, included for reference.
ADI's `LICENSE.txt` (line 206) refers to a `NOTICE` file for additional OSS components; upstream UHD ships
no such file anywhere in the tree (checked at `874c196fe`), so there was no Apache-2.0 §4(d) NOTICE to
propagate — the per-file ADI copyright headers are reproduced verbatim.
A scan of the vendored ADI tree for restrictive notices (`Confidential`, `All rights reserved`,
`proprietary`, `Non-Disclosure`, `NDA`) returned nothing beyond the Apache-2.0 grant.

## 2. Build-tool output — `shipped/*.rpt`

`shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_{replay,fifo}.rpt` (the package built for
rc3 and shipped unchanged by the release — the images of the pinned tree),
`shipped/b3xx_b310_fpga_default-g05443d3/usrp_b310_fpga_{replay,fifo}.rpt` (the rc2 package),
`shipped/b3xx_b310_fpga_default-gc20e60a/usrp_b310_fpga_{replay,fifo}.rpt` (the rc1 package) — all six
AMD/Xilinx Vivado `report_utilization` + `report_timing_summary` — and
`shipped/b2xx_b210_fpga_default-gc37b318/usrp_b210_fpga.rpt` (Xilinx ISE map summary) were extracted
verbatim from the FPGA image packages Ettus Research publishes at `files.ettus.com`. Package URLs,
sizes, dates and SHA-256 sums — of the zips and of every member — are in `MANIFEST.md`.

Those packages contain **no licence, readme or other text file**: `unzip -l` lists 4, 4, 6, 4, 7 (six
files plus the directory entry) and 2 members — bitstreams, ADI binaries, one CSV, and these reports.
The only copyright line inside them is the tool's own banner on line 1 of the six Vivado reports
("Copyright 1986-2021 Xilinx, Inc. All Rights Reserved."), which covers Vivado, not the utilization
and timing numbers Vivado printed about an LGPL/GPL-licensed design. The ISE report carries no banner
at all. They are included as measurements, in full, unedited.

The reports under `rebuild/` are the same kind of output, produced locally with AMD Vivado 2026.1
(banner "Copyright 1986-2022 Xilinx, Inc. … Copyright 2022-2026 Advanced Micro Devices, Inc."). Their
header lines have had the build machine's host name and the absolute build path replaced by `<HOST>`
and `<WS>`; the report bodies are verbatim and line numbering is unchanged, so every citation into
them still resolves.

## 3. Upstream-derived files under `rebuild/`

14 of the 63 files in `rebuild/` (regenerated on `874c196fe`, 2026-08-28) derive from upstream and keep their upstream headers:

* `rebuild/generated/{replay,fifo}/{rfnoc_image_core.sv, rfnoc_image_core.vh, Makefile.inc}` — RFNoC
  image-builder output, **LGPL-3.0-or-later**, Copyright 2026 Ettus Research.
* `rebuild/custom/b310_{min,dram,dsp,oot,stress}_rfnoc_image_core.yml` — image-core descriptions
  derived from the two upstream YAMLs, **LGPL-3.0-or-later**.
* `rebuild/custom/rfnoc_block_gain16.sv`, `rebuild/custom/rfnoc_block_gain16_tb.sv` — generated from
  `rfnoc_modtool` templates, **GPL-3.0-or-later**.
* `rebuild/port-vivado-2026.1.patch` is a diff against nine files under `fpga/usrp3/`, all covered by
  `uhd/fpga/usrp3/LICENSE.md`, and is offered under **LGPL-3.0-or-later**.

## 4. This bundle's own work

`notes/00-…07-*.md` (nine notes), `README.md`, `MANIFEST.md`, `CORRECTIONS.md`, `pre-pin/README.md`, this file,
`shipped/b3xx_b310_fw_default-gc20e60a/PROFILE-DECODE.md` and
`shipped/b3xx_b310_fw_default-gc20e60a/decode_profile.py`, plus the 49 files under `rebuild/` not
listed in §3 (build and simulation reports, netlist hierarchy dumps, host-build evidence,
`rebuild/host/{blackout_check.py,ioctl_calc.c,dmaheap_calc.c}`, `rebuild/custom/tb/*`, and the
`README.md` / research notes in `rebuild/`).

> **Licence (decided 2026-08-25):** the prose — the nine notes, `README.md`, `MANIFEST.md`,
> `CORRECTIONS.md`, `pre-pin/README.md`, this file, `PROFILE-DECODE.md` and the author-written reports and notes under `rebuild/` — is
> licensed **CC BY 4.0** (full text in `LICENSE`; https://creativecommons.org/licenses/by/4.0/legalcode).
> The author-written code — `decode_profile.py`, `rebuild/host/{blackout_check.py,ioctl_calc.c,dmaheap_calc.c}`,
> `rebuild/custom/tb/{gen_expect.py,Makefile,b310_image_core_tb.sv}`, `rebuild/custom/gain16.yml` —
> is licensed **MIT** (full text in `LICENSE.MIT`; https://opensource.org/license/mit). `custom/gain16.yml` is a
> modtool descriptor whose scaffolding comes from upstream's `descriptor.yml.mako`, which emits no licence header;
> its content (block spec, NoC ID, ports) is this bundle's own, so it is offered MIT. The two modtool-generated
> `.sv` files in §3 keep the template's unfilled copyright-holder placeholder exactly as generated.
> Upstream-derived files keep their own licences (§1–§3) regardless.

## 5. Deliberately not included

Each of these is identified by SHA-256 so any analysis in this bundle can be reproduced against a
fresh download, but the payload itself is not redistributed.

| Not included | Why | Hashes are in |
|---|---|---|
| 3 encrypted EDIF netlists, `fpga/usrp3/top/b300/netlists/*.edf` (≈5.9 MB) | opaque vendor IP with unstated redistribution terms; only the plain VHDL wrappers next to them are bundled | `uhd/fpga/usrp3/top/b300/netlists/EXCLUDED-NETLISTS.md` |
| 2 B310 bitstreams (`usrp_b310_fpga_{replay,fifo}.bit`) and 1 B210 bitstream (`usrp_b210_fpga.bin`) | opaque vendor payloads with unstated redistribution terms; the reports next to them carry the facts the notes use | `MANIFEST.md`, "Shipped image packages" |
| The 6 ADI files shipped in both firmware packages (`b3xx_b310_fw_default-gc20e60a.zip` and its byte-identical rc2 successor `…-g05443d3.zip`) — `ADRV9032_FW.bin`, two profile and two stream binaries, and the RX gain-table CSV | Analog Devices firmware and configuration payloads, no stated terms; `shipped/…/decode_profile.py` reproduces the whole decode from a fresh download | `MANIFEST.md`, "Shipped image packages" |
| ADI's ADRV9032R Data Sheet Rev. A (163 pp.) and UG-2278 Rev. B (207 pp.) | Analog Devices copyright; cited by URL + printed page number instead | `notes/01-hardware-architecture.md` §16 |
| The bitstreams built locally with Vivado 2026.1 — the two stock images and the five custom ones | large binaries; the reports in `rebuild/` carry everything the notes take from those runs | not published |
| Everything else in the UHD repository | not cited by the notes; get it from upstream at the same commit | — |

## 6. No affiliation; trademarks

This bundle is **independent research**. It reconstructs a description of an unannounced device from
material its vendors published themselves: source code in a public git repository, image packages on
a public download server, and public data sheets. No confidential material, no leaked document and no
hardware was used; the FPGA work in `rebuild/` is build- and simulation-only.

It is **not affiliated with, sponsored by, endorsed by or reviewed by** Ettus Research, National
Instruments, Emerson Electric, Analog Devices or Advanced Micro Devices (Xilinx). Nothing here is a
product specification, and everything may be superseded without notice.

USRP, Ettus Research, UHD, RFNoC, InChWORM and National Instruments are trademarks of National
Instruments / Emerson; ADRV9032, ADRV903x, RadioVerse and Analog Devices are trademarks of Analog
Devices, Inc.; Vivado, Kintex, Spartan, Artix and Xilinx are trademarks of Advanced Micro Devices,
Inc.; Thunderbolt is a trademark of Intel Corporation; Linux is a trademark of Linus Torvalds. All
are used here nominatively, to refer to the products they name.
