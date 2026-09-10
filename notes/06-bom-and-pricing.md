# USRP B310 — BOM Reconstruction, Cost Model and Inferred Pricing

*Independent research — not affiliated with, endorsed by or reviewed by Ettus Research, National Instruments, Emerson, Analog Devices or AMD; reconstructed from public sources only, without hardware. Status, licence and corrections: the bundle [README](../README.md) and [NOTICE.md](../NOTICE.md) §6.*

This file estimates what a USRP B310 costs to build and what it would sell for. It is the least
certain document in this set, and it says so repeatedly. Two hard facts anchor it: the B310 has
**no public price, no vendor product page, no datasheet and no distributor listing anywhere** as of 2026-08-21, and the final `v4.11.0.0` release of 2026-09-08 adds none (§3) —
its public traces are one line in the UHD changelog ([`CHANGELOG:6`](../uhd/CHANGELOG#L6), repeated in the GitHub 4.11.0.0-rc1 release notes), the binary image packages on `files.ettus.com` (note 07 §7), and — from 2026-08-26, with `v4.11.0.0-rc2` — a documentation page inside UHD itself naming three orderable NI part numbers and carrying five product photographs, but no price ([`host/docs/devices/usrp_b3xx.dox:26-28`](../uhd/host/docs/devices/usrp_b3xx.dox#L26-L28); §3) — and the single most
expensive part on the board, the Analog Devices ADRV9032, **has no published price from ADI or any
distributor**. Everything downstream of those two gaps is modelled, not measured. What follows is:
(1) the B210's price history and current list price, all STATED from vendor pages; (2) a
part-by-part BOM for both boards, with each line labelled *code-stated part*, *proxy part*, or
*estimated line item*, and each price carrying its distributor, quantity basis, and URL; (3) an
all-in landed-cost model with every assumption exposed; (4) an inferred B310 list price of
**~$10,000 (range $8,500–$13,700, ±30%, right-skewed)**; and (5) a comparison against the rest of
the USRP line. Every total in this file was recomputed from its own line items; where that
recomputation disagreed with the upstream research input, the discrepancy is flagged in
[§8](#8-corrections-applied-to-earlier-drafts-of-this-bom).

---

## 1. Label conventions

| Label | Meaning |
|---|---|
| **STATED** | Literal in the UHD source tree (cited `path:line`) or on a vendor/distributor page (cited URL) |
| **INFERRED** | Derived by reasoning from STATED facts; the derivation is shown |
| **ESTIMATE** | An engineering guess with no source. Never a quote. |
| **(P)** | Proxy part — the repo names a *function*, not a manufacturer part number, so a plausible representative part is priced instead |

Distributor prices are catalog prices captured **2026-08-21**. They are a poor proxy for what an
NI-scale buyer pays; the "@~1k" column is the more decision-relevant one and is far softer.

---

## 2. B210 price history and current price — STATED

| Date / era | Price | Configuration | Source |
|---|---|---|---|
| ~2015 | **~$1,100** | B210 board | [rtl-sdr.com HackRF vs bladeRF vs USRP](https://www.rtl-sdr.com/hackrf-vs-bladerf-vs-usrp/) — era-approximate, secondary source |
| 2026-08-21 | **$2,387.00** | B210 board only, P/N 782981-01 | [ettus.com/all-products/ub210-kit](https://www.ettus.com/all-products/ub210-kit/) |
| 2026-08-21 | **+$1,502.00** | GPSDO (TCXO) option | same page |
| 2026-08-21 | **+$191.00** | B200/B210 enclosure kit | same page |
| 2026-08-21 | **$3,889.00** | **INFERRED** fully-optioned board + GPSDO (2,387 + 1,502) | arithmetic on the above |
| 2026-08-21 | **$4,080.00** | **INFERRED** board + GPSDO + enclosure | arithmetic on the above |
| 2026-08-23 | **$2,685.38** | B210 board only, Digi-Key (mfr P/N 782981-01, listed "RADIO DEVICE 70MHZ KIT") | [digikey.com](https://www.digikey.com/en/products/detail/ni/782981-01/16648712) |
| 2026-08-23 | **$1,689.75** | GPSDO (TCXO) option, Digi-Key (mfr P/N 783454-01) | [digikey.com](https://www.digikey.com/en/products/detail/ni/783454-01/16647905) |
| 2026-08-23 | **$4,375.13** | **INFERRED** Digi-Key board + GPSDO (2,685.38 + 1,689.75) | arithmetic on the above |
| 2026-08-23 | **$2,387.00 / +$1,502.00** | ettus.com re-checked, unchanged from 2026-08-21 | [ettus.com/all-products/ub210-kit](https://www.ettus.com/all-products/ub210-kit/) |

**Second-distributor anchor (TODO B4, 2026-08-23):** Digi-Key prices the identical manufacturer part
numbers **12.5% above ettus.com's direct list price** on both the board (782981-01) and the GPSDO
(783454-01) — ordinary distributor markup, not a different configuration (Digi-Key's page shows no
bundle contents beyond the single part). Newark and Farnell carry the same part number but blocked
automated fetches during this pass (Newark: Akamai "Access Denied"; Farnell: repeated timeout), so no
third price point was obtained.

Sibling B-series, for slope: B200 $1,534.21, B200mini $1,513.01, B200mini w/enclosure $1,590.01,
B205mini-i $1,942.42 — all [Digi-Key product highlight](https://www.digikey.com/en/product-highlight/d/digilent/ettus-usrp-b200mini-radio).

**INFERRED:** the B210 list price roughly **2.17×'d over ~11 years** ($1,100 → $2,387). Only two
data points were recoverable; no archived year-by-year store snapshots were found, so this is a
slope, not a curve. Part of that rise is silicon inflation (see the Spartan-6 line in §4b), part is
NI's post-acquisition price positioning (Emerson closed its ~$8.2 B acquisition of NI on
2023-10-11 — [Emerson IR](https://ir.emerson.com/news-events/press-releases/detail/74/emerson-to-advance-global-automation-leadership-through-acquisition-of-ni)).

### The GPSDO line matters for the B310 comparison

On the B210 the GPSDO is a **$1,502 plug-in option** (P/N 783454-01), and the host code knows it in five
separate places: `_gpsdo_capable = not is_b2xx_mini(_product)` gates the feature by product
([`host/lib/usrp/b200/b200_impl.cpp:435`](../uhd/host/lib/usrp/b200/b200_impl.cpp#L435)); an FPGA status word then reports whether a module is actually
fitted, `(_local_ctrl->peek32(RB32_CORE_STATUS) & 0xff) != B200_GPSDO_ST_NONE` ([`host/lib/usrp/b200/b200_impl.cpp:533`](../uhd/host/lib/usrp/b200/b200_impl.cpp#L533));
`gps_ctrl::make()` sits in a `try`/`catch` that logs and continues ([`host/lib/usrp/b200/b200_impl.cpp:535-540`](../uhd/host/lib/usrp/b200/b200_impl.cpp#L535-L540));
`gps_detected()` is checked before any GPS sensor is published ([`host/lib/usrp/b200/b200_impl.cpp:541`](../uhd/host/lib/usrp/b200/b200_impl.cpp#L541)); and the
advertised clock-source list drops `"gpsdo"` on boards that cannot take one ([`host/lib/usrp/b200/b200_impl.cpp:747-749`](../uhd/host/lib/usrp/b200/b200_impl.cpp#L747-L749)). **The B310 has none of those five mechanisms.** `b300_gps_control::make(...)` is constructed unconditionally inside `b300_impl::setup_mb()`, with no enclosing `if` and no `try` ([`host/lib/usrp/b300/b300_impl.cpp:432`](../uhd/host/lib/usrp/b300/b300_impl.cpp#L432)); `get_time_sources()` and `get_clock_sources()` return a fixed `{"internal","external","gpsdo","sync","sync_gpsdo"}` ([`host/lib/usrp/b300/b300_mb_controller.cpp:240,289`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L240)); `gps_pps_present` sits in the unconditional half of the sensor list ([`host/lib/usrp/b300/b300_mb_controller.cpp:588`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L588)); the GPS control register carries reset, antenna-bias, power-fault and PPS-monitor bits but **no "module present" bit** ([`host/lib/usrp/b300/b300_regs.hpp:291-294`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L291-L294)); and selecting `gpsdo` or `sync_gpsdo` calls `initialize()` with no `try`/`catch` ([`host/lib/usrp/b300/b300_mb_controller.cpp:378-380`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L378-L380)), which throws `"Error initializing GPS Chip!"` at the first CFG-VALSET batch the u-blox fails to acknowledge ([`host/lib/usrp/b300/b300_gps_control.cpp:134,155,175`](../uhd/host/lib/usrp/b300/b300_gps_control.cpp#L134)). All of that is **STATED**. The hardware description matches: an LMK05318 DPLL disciplined by an on-board u-blox receiver,
with antenna bias (`ANT_PWR_EN`) and a power-fault input ([`fpga/usrp3/top/b300/b310.sv:952-955`](../uhd/fpga/usrp3/top/b300/b310.sv#L952-L955); [`host/lib/usrp/b300/b300_regs.hpp:287-298`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L287-L298)). **INFERRED**: the GNSS module is populated on every B310 and the GPSDO is not an option — UHD advertises it on every board and has no way to discover, or to hide, its absence. (Honest limit: `initialize()` runs only once a GPSDO source is selected, so a hypothetical unpopulated board would still *open* and only fail later; what is missing is any mechanism by which UHD, or a buyer, could tell.) So the like-for-like B210 anchor for a B310 is the GPSDO-equipped **$3,889** (ettus.com) or **$4,375.13** (Digi-Key), not the bare $2,387 — worked through in §7a and §7c.

---

## 3. B310 price status — STATED (and it is a null result)

| Question | Answer | Evidence |
|---|---|---|
| Is there an Ettus/NI product page? | **No** | Not on [ettus.com bus-series](https://www.ettus.com/product-categories/usrp-bus-series/); absent from [Selecting a USRP Device](https://kb.ettus.com/Selecting_a_USRP_Device), which lists all current models |
| Distributor listing (Digi-Key / Mouser / Arrow / Avnet / Digilent / Farnell / Newark / RS)? | **No** | Site-restricted `site:<distributor> "USRP B310"` searches on all eight, 2026-08-23 — zero hits beyond the known B200/B200mini/B205mini-i/B206mini-i/B210/N-series/X-series catalogue |
| NI part-number search (neighbours of 782981-01; official ER-USRP↔NI-USRP mapping AN-832; Wayback of ettus.com/all-products and NI's USRP model page)? | **No** | 782980-01 (one below B210) is the **B200**, not a B310; Ettus KB app note AN-832 (archived 2026-04-28, [wayback](https://web.archive.org/web/20260428163048/https://kb.ettus.com/Mapping_Between_ER-USRP_and_NI-USRP_Product_Numbers)) enumerates every Bus/Embedded/Network/X-series ER-USRP↔NI-USRP number with no B300/B310/B320 row; a 2026-07-03 crawl of [ettus.com/all-products](https://web.archive.org/web/20260703103706/https://www.ettus.com/all-products/) and a 2026-05-14 crawl of [NI's USRP model page](https://web.archive.org/web/20260514193311/https://www.ni.com/en/shop/wireless-design-test/what-is-a-usrp-software-defined-radio/which-usrp-is-right-for-you.html) list every current model but no B3xx beyond B200/B206mini-i/B210 |
| FCC equipment authorization? | **No** | The one FCC hit (0268-EX-ST-2015) is an unrelated 2015 Carnegie Mellon experimental license |
| Press release / roadmap statement? | **No** | NI-USRP 2024 Q4 driver notes extend support to N3xx and X440, never a B-series successor ([NI KB](https://knowledge.ni.com/KnowledgeArticleDetails?id=kA0VU0000004NPR0A2&l=en-US)) |
| Any public trace at all? | **One CHANGELOG line + the image binaries** | [`CHANGELOG:6`](../uhd/CHANGELOG#L6): *"Add support for the new USRP B310, a PCIe/Thunderbolt-based device which supports 2x2 RF channels at up to 100 MHz bandwidth per channel."* under UHD `004.011.000.000` ([`CHANGELOG:3-7`](../uhd/CHANGELOG#L3-L7)); 4.11.0.0-rc1 tagged 2026-08-18, GitHub release notes (same text) published 2026-08-20 ([GitHub releases](https://github.com/EttusResearch/uhd/releases)); FPGA and firmware image packages `b3xx_b310_{fpga,fw}_default-gc20e60a.zip` publicly served from `files.ettus.com` since 2026-08-12, replaced at `v4.11.0.0-rc2` by `…-g05443d3.zip` ([`874c196fe:images/manifest.txt:64-65`](../pre-pin/uhd-874c196fe/images/manifest.txt#L64-L65)) and the FPGA half again at `v4.11.0.0-rc3` by `…-g881f19d.zip`, the firmware package staying at `uhd-05443d3`, and both lines carried unchanged into the final release `v4.11.0.0` (tagged 2026-09-08), whose GitHub release object — "UHD 4.11.0.0", published 2026-09-09T13:55:37Z, not a pre-release — reproduces the same CHANGELOG section, B310 bullet included, verbatim ([GitHub releases](https://github.com/EttusResearch/uhd/releases), accessed 2026-09-09) ([`images/manifest.txt:64-65`](../uhd/images/manifest.txt#L64-L65)) (note 07 §7); and, from 2026-08-26, UHD's own B310 documentation page `host/docs/devices/usrp_b3xx.dox` with three NI part numbers and five product photographs — still no vendor page and no price |

**INFERRED:** the B310 is an unannounced product whose enablement landed in the open-source tree
ahead of any commercial launch — a pattern with precedent at Ettus. The B310 commits in the UHD
history behind `v4.11.0.0-rc1` carry author dates from 2025-11-11 to 2026-08-16 and reached public `master` between 2026-07-17 and 2026-08-18 (note 07 §1), and the CHANGELOG line itself was added just over two weeks before
this writing; the 4.11.0.0-rc1 tag carrying it is only days old as of 2026-08-21. That timeline is
ordinary pre-launch silence, not evidence of a shelved product — a public product page, if one is
coming, would plausibly follow a release tag rather than precede it. Ten days later `v4.11.0.0-rc2` did exactly that inside the source tree — a product page, three part numbers, five photographs, still no price — `v4.11.0.0-rc3`, eight days after that, extended the page with validated streaming rates and still no price, and the final `v4.11.0.0` (tagged 2026-09-08) added a documented multi-device sync cable with an orderable NI accessory number — and still no price for the radio (§3). Every price in §7 is therefore
an **ESTIMATE with no vendor data behind it whatsoever**.

**TODO B4 addendum (2026-08-23):** a widened sweep — distributors, NI/Ettus's own official part-number
mapping, Wayback snapshots, GSA Advantage, and job/conference search — found nothing that changes this
null result. One string match
surfaced and was run down: a Chinese clone-board reseller's auto-generated spec table (Wuhan Tabebuia
Technology Co., Ltd., trademark "Luowave", model "USRP-LW B210") has a stray `Specification: USRP B310`
cell with no other B310 content anywhere on the listing — the same class of noise as the Scribd deck in
note 07 §7, not evidence of a real product. The most recently issued NI part numbers found in this pass
are the **USRP B206mini-i** (789156-01, launched 2025-09-08) and the **USRP X420** (789917-01, launched
~April 2026) — both comfortably shipping, neither a B310, and both suggesting that *if* a B310 SKU is
ever cut, a number in the 789xxx–79xxxx range (chronological issuance) is a more plausible watch point
than the B210's own long-occupied neighbourhood.

**The SKUs are named; the price is not.** UHD's B310 documentation page, added 2026-08-26 with `v4.11.0.0-rc2`, lists three orderable form factors with NI part numbers — `790817-01` "Full Height PCIe 2.0 x 4 for desktop and standard workstations", `790415-01` "OEM PCIe 2.0 x 4 for embedded and customer system integration" and `790414-01` "Enclosed Thunderbolt™ housed in a passively cooled enclosure with accommodations for attachment to an optional rackmount kit (accessory)" ([`host/docs/devices/usrp_b3xx.dox:26-28`](../uhd/host/docs/devices/usrp_b3xx.dox#L26-L28)) — **STATED**. Two consequences for this section. The watch point above was wrong in detail: the numbers actually issued are `790414-01`/`790415-01`/`790817-01`, i.e. `7904xx`/`7908xx`, not the `789xxx`-range extrapolation from the B206mini-i and X420. And **nothing about price changed**: the page carries no price, there is still no ettus.com or ni.com product page, and the three part numbers postdate every distributor, part-number, Wayback and FCC search recorded above, so they are unpriced here and have not themselves been searched. Every figure in §7 remains an ESTIMATE with no vendor data behind it. `v4.11.0.0-rc3` (2026-09-03) extended the same page with measured host-streaming rates and Vivado utilization tables ([`host/docs/devices/usrp_b3xx.dox:136-175,452-621`](../uhd/host/docs/devices/usrp_b3xx.dox#L136-L175)) and republished the FPGA image package as `uhd-881f19d` ([`images/manifest.txt:64`](../uhd/images/manifest.txt#L64), the firmware package unchanged at `:65`) — engineering detail, no commercial detail: still no price, no vendor page, no announcement, and nothing in this section moves. `v4.11.0.0` — the final 4.11 release, tagged 2026-09-08 — adds the first B310 part number that is not the radio: the accessory `791010-01`, "USRP MULTI DEVICE DIRECT SYNC CABLE, 0.3M", *"orderable through ni.com or your local sales representative"*, a mini-HDMI (HDMI Type C) to 8× SMA breakout for the back-panel SYNC port ([`host/docs/devices/usrp_b3xx.dox:275-276`](../uhd/host/docs/devices/usrp_b3xx.dox#L275-L276); note 01 §5) — **STATED**. The accessory is no better priced than the radio: `791010-01` has no ni.com or ettus.com page as of 2026-09-09 (404 at https://www.ni.com/en/shop/model/791010-01.html, absent from NI's 1,950-entry product-model sitemap), though NI does list a newly released same-geometry `789939-01`, "Mini-HDMI Breakout Cable to 8 SMA for PFI 0-7, 0.3 m", on a family starting at US$255.00 (https://www.ni.com/en/shop/hardware/cables/model-mini-hdmi-breakout-cable, accessed 2026-09-09) — **INFERRED** to be the same cable, ESTIMATE-grade as a price (§5a, §10). The radio itself is unchanged in this respect: the page still carries no price for `790414-01`, `790415-01` or `790817-01`; as of 2026-09-09 the B310 appears on no ettus.com page (https://www.ettus.com/?s=B310 returns "Showing 1–0 of 0 result.") and in no entry of NI's product-model sitemap, where https://www.ni.com/en/shop/hardware/software-defined-radios/model-ettus-usrp-b310 is 404 against a 200 for the same URL shape with `-x420` — **STATED, negative**; and the image packages the release ships are the rc3 ones ([`images/manifest.txt:64-65`](../uhd/images/manifest.txt#L64-L65)), so no figure in §4–§7 moves. What the page does settle is the variants question of §11 — one board in three mechanical forms — which removes the BOM-difference uncertainty without touching the pricing one.

---

## 4. Component prices

### 4a. What the repo actually names

This is the load-bearing constraint on BOM quality: **Ettus publishes no B200/B210 or B310
schematics** (design files require a support request — [kb.ettus.com](https://kb.ettus.com/B200/B210/B200mini/B205mini)),
so every BOM below is reconstructed from part numbers that leaked into UHD source plus the handful
of RF parts Ettus names publicly. The B310 parts that are **STATED in code** are:

| Function | Part | Citation |
|---|---|---|
| FPGA | `xc7k325t/fbg676/-1` | [`fpga/usrp3/top/b300/setupenv.sh:9,13`](../uhd/fpga/usrp3/top/b300/setupenv.sh#L9) |
| RFIC | ADRV9032, orderable part **`ADRV9032BBPZ-2T1`** — 506-ball BGA_ED, −40 °C to +110 °C, ADI Ordering Guide p. 163 | [`host/lib/include/uhdlib/usrp/common/adrv9032_ctrl.hpp`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_ctrl.hpp); [`host/lib/usrp/common/adrv903x_driver/`](../uhd/host/lib/usrp/common/adrv903x_driver/) |
| Jitter cleaner | TI LMK04832 | [`host/lib/usrp/b300/b300_clock_ctrl.cpp:12`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.cpp#L12) |
| GPSDO DPLL | TI LMK05318 | [`host/lib/usrp/b300/b300_clock_ctrl.hpp:12,43`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.hpp#L12) |
| Reference tuning DAC | **ADI AD5623** | [`fpga/usrp3/top/b300/constraints/timing.xdc:625,638,640,642`](../uhd/fpga/usrp3/top/b300/constraints/timing.xdc#L625) |
| Temp sensor | TI TMP468 @ 0x4A | [`host/lib/usrp/b300/b300_regs.hpp:152`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L152), [`host/lib/usrp/b300/b300_mb_controller.cpp:118`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L118) |
| Power monitor | TI INA231 @ 0x40 | [`host/lib/usrp/b300/b300_regs.hpp:151`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L151), [`host/lib/usrp/b300/b300_mb_controller.cpp:122`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L122) |
| DDR3 | Micron `MT41K256M16XX-125` (custom `-HighTemp`) ×2 | [`fpga/usrp3/top/b300/ip/ddr3_32bit/mig_xc7k325tfbg676-1.prj:46,64`](../uhd/fpga/usrp3/top/b300/ip/ddr3_32bit/mig_xc7k325tfbg676-1.prj#L46) |
| CPLD | **Lattice MachXO2 family** | [`fpga/usrp3/top/b300/constraints/timing.xdc:469`](../uhd/fpga/usrp3/top/b300/constraints/timing.xdc#L469) ("From MACHXO2 datasheet") |
| GNSS | u-blox (unspecified model) | [`host/lib/usrp/b300/b300_gps_control.cpp:11`](../uhd/host/lib/usrp/b300/b300_gps_control.cpp#L11) |
| Thunderbolt | "Ridge"-class controller + PD controller | [`fpga/usrp3/top/b300/b310.sv:163-167,181-189`](../uhd/fpga/usrp3/top/b300/b310.sv#L163-L167) |
| Authentication IC (net **STATED**, part **INFERRED**) | Atmel/Microchip **ATSHA204(A)** SHA-256 crypto-authentication IC on the open-drain `AUTH_SDA` line — inferred from the encrypted host-interface netlist's `AtmelAuthenticationTop`, six `nirioATSHA204*`, `nirioSha256` and `nirioCrc16` modules (note 01 §2, note 04 §5.1); no manufacturer part number appears anywhere in the tree | [`fpga/usrp3/top/b300/b310.sv:195-196,331-343`](../uhd/fpga/usrp3/top/b300/b310.sv#L195-L196); [`rebuild/netlists/b310_g2x4_host_interface.refnames.uniq.txt:19,25-26,123-130`](../rebuild/netlists/b310_g2x4_host_interface.refnames.uniq.txt#L19) |

Everything else — config flash, Thunderbolt/PD MPNs, GNSS model, RF switches, baluns, filters,
regulators, connectors — is **(P) proxy** or **ESTIMATE**. Note that AD5623 and MachXO2 are
*better* attested than proxy parts: the DAC family and the CPLD vendor family are both
code-stated; only the package/density suffix is guessed.

### 4b. Priced parts, with quantity basis

**B310 silicon.**

| Part | Price | Qty basis | Source | Note |
|---|---|---|---|---|
| ADRV9032 / ADRV9032R | **none exists** | — | [analog.com/adrv9032r](https://www.analog.com/en/products/adrv9032r.html) | No ADI buy price; no Mouser/Digi-Key/Arrow/Avnet/findchips/digipart listing found — **re-checked 2026-08-23, still a null result**, including under the exact orderable part number `ADRV9032BBPZ-2T1` (note 01 §3). ADI's data sheet **was** obtained on 2026-08-23 and its Ordering Guide (p. 163) lists `ADRV9032BBPZ-2T1` and `ADRV9032BBPZRL-2T1` as real orderable models with a package and temperature grade — but no price, and ADI publishes none (note 01 §16) |
| ADRV903X-MB/PCBZ (or -UB/PCBZ) + ADS10-V1EBZ eval kit | **no price found** | — | ADI data sheet Rev. A Table 12, p. 163 (downloaded 2026-08-23) | ADI's own ADRV903x evaluation hardware: a 1.8–4.8 GHz midband daughter board on the ADS10 motherboard — the `ADS10` named in the vendored driver's HAL platform enum (note 01 §16a). Tier context only, and unpriced, so it cannot even bracket the RFIC the way the ADRV9026 eval board does |
| ADRV9026BBCZ **(P)** | $1,409.24 | qty 1, tray, 13 in stock, no published breaks | [Digi-Key](https://www.digikey.com/en/products/detail/analog-devices-inc/ADRV9026BBCZ/10820166) | **4T4R sibling — twice the channel count and JESD complement of the 2T2R ADRV9032; using this price un-scaled biases the BOM's single largest line. Scaled to a $500–$1,400 qty-1 bracket (half-of-proxy to full-proxy), central estimate ~$950 qty-1 / ~$650 @1k, used below.** A second cached snippet showed $2,376.00 |
| ADRV9026-MB/PCBZ eval board | $3,196.55 | qty 1 | [Digi-Key](https://www.digikey.com/en/products/detail/analog-devices-inc/ADRV9026-MB-PCBZ/10820162) | Tier context only, not a BOM line |
| XC7K325T-1FBG676C | $1,723.15 | qty 1, 0 stock, 52-wk lead | [Digi-Key](https://www.digikey.com/en/products/detail/amd/XC7K325T-1FBG676C/2767543) | Exact B310 part — **commercial grade assumed**; see the temperature-grade caveat below |
| XC7K325T-1FBG676C | $1,506.25 | qty 1, NCNR | [Newark](https://www.newark.com/amd/xc7k325t-1fbg676c/fpga-326080-logic-cells-fcbga/dp/32AC9816) | |
| XC7K325T-1FBG676C | from $177.59 | qty 1 | [LCSC](https://lcsc.com/product-detail/programmable-logic-device-cplds-fpgas_amd-xilinx-xc7k325t-1fbg676c_C1551233.html) | Lower-tier channel; ~10× spread vs authorised |
| LMK04832NKDT | $42.95 / $41.07 | qty 1 / qty 30 | [LCSC](https://www.lcsc.com/product-detail/Jitter-Attenuators_Texas-Instruments-LMK04832NKDT_C2868953.html) | TI's own page shows out-of-stock with prices as em-dashes |
| LMK05318BRGZR | $15.43 / $14.78 / $13.64 / $12.65 | qty 1 / 10 / 30 / 100 | [LCSC](https://www.lcsc.com/product-detail/Jitter-Attenuators_Texas-Instruments-LMK05318BRGZR_C3611586.html) | Digi-Key shows $16.16 only at 2,500 T&R |
| AD5623RBRMZ-5 **(P suffix only)** | $7.65 / $5.91 / $5.00 | qty 1 / 10 / 100 | [Digi-Key](https://www.digikey.com/en/products/detail/analog-devices-inc/AD5623RBRMZ-5/1141734) | Family confirmed by [`timing.xdc:625`](../uhd/fpga/usrp3/top/b300/constraints/timing.xdc#L625) |
| CVHD-950X-122.880 VCXO | $24.39 / $18.43 / $17.39 | qty 1 / 100 / 500 | [Digi-Key](https://www.digikey.com/en/products/detail/crystek-corporation/CVHD-950X-122-880/6827021) | |
| CVHD-950-125.000 VCXO | price not captured | — | [Digi-Key listing exists](https://www.digikey.com/en/products/detail/crystek-corporation/CVHD-950-125-000/1826575) | **ESTIMATE** — assumed equal to the 122.88 sibling |
| MT41K256M16TW-107:P | $24.32 / $23.26 / $21.42 / $18.88 | qty 1 / 10 / 30 / 100 | [LCSC](https://www.lcsc.com/product-detail/C253882.html) | Recommended substitute |
| MT41K256M16HA-125:E | $51.30 | qty 1, **obsolete** | [Digi-Key](https://www.digikey.com/en/products/detail/MT41K256M16HA-125:E/MT41K256M16HA-125:E-ND/4251401) | The exact `-125` bin the MIG project names is EOL — supply flag |
| MT41K256M16TW-107 AAT:P | from $12.39 | qty 1 | [LCSC](https://www.lcsc.com/product-detail/ddr-sdram_micron-mt41k256m16tw-107-aat-p_C524865.html) | Cheapest grade; low end of the DRAM band |
| TMP468AIRGTR | $2.35 / $1.99 / $1.451 | qty 1 / 10 / 3,000 | [Digi-Key](https://www.digikey.com/en/products/detail/texas-instruments/TMP468AIRGTR/7653217) | |
| INA231AIYFFR | $1.99 / $1.18 / $1.07 / $0.998 | qty 1 / 100 / 1,000 / 3,000 | [Digi-Key](https://www.digikey.com/product-detail/en/texas-instruments/INA231AIYFFR/296-41263-1-ND/5222728) | |
| LCMXO2-1200HC-4TG100C **(P)** | $13.15 | qty 1 | [Digi-Key](https://www.digikey.com/en/products/detail/lattice-semiconductor-corporation/LCMXO2-1200HC-4TG100C/2764797) | Family stated, density/package guessed; 32-pin variant $7.65 ([DK](https://www.digikey.com/en/products/detail/lattice-semiconductor-corporation/LCMXO2-1200HC-4SG32C/6173798)) |
| MT25QL256ABA1EW9-0SIT **(P)** | $24.21 (re-pricing pending) | qty 1 | [Digi-Key](https://www.digikey.com/en/products/detail/micron-technology-inc/MT25QL256ABA1EW9-0SIT-TR/6623438) | ≥512 Mb implied: `FLASH_USER_ADDR = 0x2000000` (32 MiB) + `FLASH_MAX_IMAGE_SIZE = 0xF2471C` (~15.14 MiB), enforced at the write site, ⇒ ~47.14 MiB minimum extent — exceeds a 256 Mb (32 MiB) part, requires the 512 Mb (64 MiB) tier ([`host/lib/usrp/b300/b300_image_loader.cpp:49,52,389,393`](../uhd/host/lib/usrp/b300/b300_image_loader.cpp#L49)) |
| 24AA025E48T-I/OT **(P)** | $0.37 / $0.336 | qty 1 / 3,000 | [Digi-Key](https://www.digikey.com/en/products/detail/microchip-technology/24AA025E48T-I-OT/2352075) | Repo gives only the I²C address 0x50 |
| ATSHA204A-SSHDA-B (SOIC-8) / ATSHA204A-MAHDA-T (UDFN-8) **(P)** | **$1.00 / $0.60 — ESTIMATE, Low confidence** | qty 1 / ~1k | **none — no page could be fetched** | The device is INFERRED, not code-stated (§4a), so both mainstream order codes of the base part stand as the proxy. **No price was obtainable on 2026-08-27.** Twenty-three catalogue URLs were tried — Digi-Key (both order codes and the security-authentication filter), Mouser, Arrow, microchipDIRECT, microchip.com, LCSC (site search and its search endpoint), Newark, Farnell, TME, Avnet, Verical, Rutronik24, Octopart, findchips, oemsecrets, Component Search Engine, Chip1Stop, UTSource, Win Source — and every one returned HTTP 403, a reset connection, a 404, an anti-bot interstitial, or a JavaScript-only page carrying no price in the served HTML; not one price string was recovered. The figures are therefore a pure **ESTIMATE** with no source, pegged at ~2–3× the 24AA025E48 row above at qty 1 (~1.8× at 1k) — the same vendor and the same 8-pin serial-device class, without the SHA-256 core and OTP fuses. It is a ~$1 line in a ~$3,400 BOM: nothing downstream turns on it |
| u-blox ZED-F9T-00B **(P, timing case)** | $227.21 | qty 1; **always-fitted line, not an option** — the driver builds the GPS control unconditionally at open ([`host/lib/usrp/b300/b300_impl.cpp:432-438`](../uhd/host/lib/usrp/b300/b300_impl.cpp#L432-L438)) | [Digi-Key](https://www.digikey.com/en/products/detail/u-blox/ZED-F9T-00B/9818022) | Timing-grade end of the proxy bracket, and now one of only two firmware families consistent with the driver's key set: u-blox **F9 TIM** defines all 26 `CFG-VALSET` key IDs the header names, as does u-blox **F10** (note 01 §6). Still nothing in code *asks* for a timing module — one 1 Hz time pulse and GPS L1C/A is the whole configuration — so the row remains the high end of a bracket, not an identification |
| u-blox MAX-M10S-00B **(P, nav case)** | $11.42 | qty 1 | [Digi-Key](https://www.digikey.com/en/products/detail/u-blox/MAX-M10S-00B/15712906) | **Excluded as the actual part, 2026-08-27**: both MAX-M10S production type numbers ship **ROM** SPG 5.10 firmware (MAX-M10S data sheet, p. 2 — https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf, accessed 2026-08-27), and that firmware's configuration reference has no `CFG-TP-DRSTR_TP1`, the single key of the driver's first `CFG-VALSET` batch — the batch would be NAK'd and `initialize()` would throw (note 01 §6). Kept as the **price floor** of a navigation-grade module: the cheapest part the key set does permit is an F10 standard-precision module, for which no distributor page could be fetched from this workspace, so the low end of the ~$216 swing is unpriced |
| Intel JHL7440 TB3 controller **(P)** | $11.50 | Intel RCP (guidance, not a quote) | [Intel ARK ordering](https://www.intel.com/content/www/us/en/products/sku/97401/intel-jhl7440-thunderbolt-3-controller/ordering.html) | |
| Intel JHL8040R TB4 retimer **(P)** | $2.90 RCP / $3.776 | qty 1 | [Arrow](https://www.arrow.com/en/products/jhl8040r-s-lmn7/intel) | Retimer only — lower bound on host-interface silicon |
| TPS65988DHRSHR **(P)** | $8.31 / $5.45 / $4.81 | qty 1 / 100 / 2,500 | [Digi-Key](https://www.digikey.com/en/products/detail/texas-instruments/TPS65988DHRSHR/9608026) | Flagged *Not For New Designs* |
| USB-C receptacle 12401610E4#2A **(P)** | $1.19–1.35 | qty 1 | [Digi-Key](https://www.digikey.com/en/products/detail/amphenol-cs-commercial-products/12401610E4-2A/5775519) | |
| TPS546D24ARVFR **(P)** | $12.26 / $9.624 / $8.239 | qty 1 / 10 / 100 | [Digi-Key](https://www.digikey.com/en/products/detail/texas-instruments/TPS546D24ARVFR/11502189) | Power tree unknown; 4 assumed |
| CONSMA002 SMA **(P)** | $3.91–5.54 | qty 1 | [Digi-Key](https://www.digikey.com/en/products/detail/linx-technologies-inc/CONSMA002/1577204) | $4.35 used |

**FPGA temperature grade — re-opened 2026-08-26.** UHD's B310 documentation page, new in `v4.11.0.0-rc2`, calls the part a "Kintex-7 Industrial-Grade FPGA (XC7K325T)" ([`host/docs/devices/usrp_b3xx.dox:18`](../uhd/host/docs/devices/usrp_b3xx.dox#L18)) — **STATED**; nothing at `v4.11.0.0-rc1` named a temperature grade at all. This note and note 05 both price the *commercial* `XC7K325T-1FBG676C`, a choice the tree neither supports nor contradicts: [`fpga/usrp3/top/b300/setupenv.sh:5,9,13`](../uhd/fpga/usrp3/top/b300/setupenv.sh#L5) gives only `xc7k325t`/`fbg676`/`-1`, and the shipped build reports of all three image packages (`uhd-881f19d` at the pin, [`replay.rpt:8`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L8); `uhd-05443d3` before it, [`replay-rc2.rpt:8`](../shipped/b3xx_b310_fpga_default-g05443d3/usrp_b310_fpga_replay.rpt#L8); `uhd-c20e60a` before that, [`replay-rc1.rpt:8`](../shipped/b3xx_b310_fpga_default-gc20e60a/usrp_b310_fpga_replay.rpt#L8)) target `7k325tfbg676-1` with no temperature-grade suffix — Vivado's device string carries speed grade, not temperature grade. If the documentation is literal about the fitted part rather than loose about the die family, an I-grade orderable number is a different and generally dearer part, so the $1,723.15 / $1,506.25 anchors below are a **lower** bound on this line. No number in §5–§7 is changed here; the FPGA line keeps its ESTIMATE grade and the part choice moves to the open questions (§11).

**B210 silicon.**

| Part | Price | Qty basis | Source |
|---|---|---|---|
| AD9361BBCZ | $344.98 (Arrow) / $354.31 (DK) / $366.97 (LCSC, $360.56 @30) / $414.90 (Newark) | qty 1 | [Arrow](https://www.arrow.com/en/products/ad9361bbcz/analog-devices.html), [Digi-Key](https://www.digikey.com/en/products/base-product/analog-devices-inc/505/AD9361/116174), [LCSC](https://www.lcsc.com/product-detail/C515884.html) |
| XC6SLX150-3FGG484C | $388.96 | qty 1, 0 stock, 28-wk lead, **Active** | [Digi-Key](https://www.digikey.com/en/products/detail/amd-xilinx/XC6SLX150-3FGG484C/2339800) |
| CYUSB3014-BZXC | $36.51 / $29.63 / $26.01 / $25.47 | qty 1 / 10 / 100 / 168 (mfr pack) | [Digi-Key](https://www.digikey.com/en/products/detail/cypress-semiconductor-corp/CYUSB3014-BZXC/3679585) |
| ADF4001BCPZ | $6.09 / $4.31 / $3.76 / $3.52 / $3.42 | qty 1 / 25 / 219 / 1,095 / 2,628 | [Digi-Key](https://www.digikey.com/en/products/detail/analog-devices-inc/ADF4001BCPZ/996648) |
| ASVTX-12-A-40.000MHZ **(P)** | $1.94 | qty 3,000 T&R (no qty-1 tier shown) | [Digi-Key](https://www.digikey.com/en/products/detail/abracon-llc/ASVTX-12-A-40-000MHZ-H10-T/2810130) |
| SKY13317-373LF | $1.46 / $0.855 / $0.79156 | qty 1 / 100 / 500 | [Digi-Key](https://www.digikey.com/en/products/detail/skyworks-solutions-inc/SKY13317-373LF/863-1056-1-ND/2052188) |
| BD3150L50100AHF **(P suffix)** | $0.87 / $0.26 | qty 1 / 4,000 T&R | [Digi-Key](https://www.digikey.com/en/products/detail/ttm-technologies-inc/BD3150L50100AHF/5723734) |
| PGA-102+ | $15.70 / $3.20 / $2.46 / $2.01 | qty 1 / 20 / 50 / 1,000 | [Digi-Key](https://www.digikey.com/en/products/detail/mini-circuits/PGA-102/13927131) |

SKY13317, BD3150L50100A00 and PGA-102+ are the only RF parts either vendor names publicly — from
the [Ettus B2xx KB page](https://kb.ettus.com/B200/B210/B200mini/B205mini). **Quantities of each
are my ESTIMATE**; the schematic is not public.

Lifecycle note (matters for a 2026 cost model): Spartan-6 is **Active**, not last-time-buy — AMD
extended the family to at least 2030 in June 2023, unlike the Spartan-3 line (LTB 2024-06-29)
([Microchip USA](https://www.microchipusa.com/industry-news/amd-discontinuing-older-fpgas),
[Opal Kelly](https://www.opalkelly.com/supply-chain-update-spartan-6-edition/)). But both TI clock
chips and the exact Micron DRAM bin are out of stock or obsolete — the B310's clocking chain is
the more supply-fragile of the two designs.

---

## 5. BOM tables

### 5a. B310 — reconstructed BOM (recomputed here)

Prices from §4b. `@1` = distributor qty-1; `@1k` = distributor break near 1,000 units where one
exists, otherwise a **labelled assumption** about a negotiated OEM price.

| # | Function | Part / basis | Qty | @1 | @1k | Sub @1 | Sub @1k | Conf. |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | RF transceiver | ADRV9032 → ADRV9026BBCZ **(P, scaled 2T2R/4T4R)** | 1 | **950.00 assumed** | **650.00 assumed** | 950.00 | 650.00 | **Low** |
| 2 | FPGA | XC7K325T-1FBG676C | 1 | 1,723.15 | **500.00 assumed** | 1,723.15 | 500.00 | Med |
| 3 | DDR3L SDRAM | MT41K256M16TW-107:P | 2 | 24.32 | 18.88 | 48.64 | 37.76 | High |
| 4 | Jitter cleaner | LMK04832NKDT | 1 | 42.95 | 32.00 assumed | 42.95 | 32.00 | Med |
| 5 | GPSDO DPLL | LMK05318BRGZR | 1 | 15.43 | 12.00 | 15.43 | 12.00 | High |
| 6 | Ref-tuning DAC | AD5623R **(P suffix)** | 1 | 7.65 | 5.00 | 7.65 | 5.00 | Med-High |
| 7 | VCXO 122.88 MHz | CVHD-950X-122.880 | 1 | 24.39 | 17.39 | 24.39 | 17.39 | High |
| 8 | VCXO 125 MHz | CVHD-950-125.000 | 1 | 24.39 assumed | 17.39 assumed | 24.39 | 17.39 | Med |
| 9 | CPLD | MachXO2, LCMXO2-1200HC **(P)** | 1 | 13.15 | 7.00 | 13.15 | 7.00 | Med |
| 10 | Config / user flash | MT25QL256ABA **(P)** | 1 | 24.21 | 8.00 | 24.21 | 8.00 | Low-Med |
| 11 | Temp sensor | TMP468AIRGTR | 1 | 2.35 | 1.45 | 2.35 | 1.45 | High |
| 12 | Power monitor | INA231AIYFFR | 1 | 1.99 | 1.07 | 1.99 | 1.07 | High |
| 13 | MB EEPROM | 24AA025E48 **(P)** | 1 | 0.37 | 0.34 | 0.37 | 0.34 | Med |
| 14 | GNSS module | u-blox ZED-F9T **(P, timing)** | 1 | 227.21 | 180.00 assumed | 227.21 | 180.00 | **Low** |
| 15 | Thunderbolt ctrl | JHL7440 **(P)** | 1 | 11.50 | 11.50 | 11.50 | 11.50 | Low-Med |
| 16 | USB-C PD ctrl | TPS65988DHRSHR **(P)** | 1 | 8.31 | 4.81 | 8.31 | 4.81 | Med |
| 17 | USB-C receptacle | 12401610E4#2A **(P)** | 1 | 1.35 | 0.60 | 1.35 | 0.60 | Med |
| 18 | POL regulators | TPS546D24ARVFR **(P)** | 4 | 12.26 | 8.24 | 49.04 | 32.96 | Med (qty EST) |
| 19 | LDOs / magnetics / bulk | ~10 rails | lot | — | — | 40.00 | 15.00 | **ESTIMATE** |
| 20 | RF front end | switches / baluns / filters | lot | — | — | 40.00 | 20.00 | **ESTIMATE** |
| 21 | Coax receptacles | CONSMA002 **(P)** | 7 | 4.35 | 2.00 | 30.45 | 14.00 | Med |
| 22 | Passives / LEDs / PCIe edge | ~1,000 parts | lot | — | — | 150.00 | 40.00 | **ESTIMATE** |
| 23 | Authentication IC | ATSHA204A **(P)** | 1 | 1.00 EST | 0.60 EST | 1.00 | 0.60 | **Low** |
| | **TOTAL — timing-grade GNSS** | | | | | **$3,437.53** | **$1,608.87** | |
| | **TOTAL — MAX-M10S nav GNSS** | | | | | **$3,221.74** | **$1,437.87** | |

Working @1k range, honouring the assumption bands: **$1,390 – $1,790**.

**Quantity justifications (INFERRED from code):**
- **DDR3 ×2** — 32-bit bus from two x16 devices ([`fpga/usrp3/top/b300/b310.sv:64`](../uhd/fpga/usrp3/top/b300/b310.sv#L64); MIG [`mig_xc7k325tfbg676-1.prj:58`](../uhd/fpga/usrp3/top/b300/ip/ddr3_32bit/mig_xc7k325tfbg676-1.prj#L58)).
- **INA231 ×1** — code names exactly one I²C address, `I2C_PWR_MONITOR 0x40` ([`host/lib/usrp/b300/b300_regs.hpp:151`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L151)). An earlier draft of this BOM used qty 2 without justification; corrected here (−$1.99 @1).
- **VCXO ×2** — two master clock rates selected by a hardware pin `LMK32_VCXO_SEL_122M88` ([`b310.sv:937`](../uhd/fpga/usrp3/top/b300/b310.sv#L937)), which only makes sense with two oscillators.
- **Coax ×7** — 4 RF ports (2 channels × {TX/RX0, RX1}, [`host/lib/usrp/b300/b300_radio_control.cpp:202-228`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L202-L228)) + 1 `EXT_PPS_IN` ([`fpga/usrp3/top/b300/constraints/b310.xdc:181`](../uhd/fpga/usrp3/top/b300/constraints/b310.xdc#L181)) + 1 `EXT_REFCLK` ([`b310.xdc:21-22`](../uhd/fpga/usrp3/top/b300/constraints/b310.xdc#L21-L22)) + 1 GNSS antenna (bias implied by `ANT_PWR_EN`) = 7, matching the B210's own coax count in §5b. `PPS_OUT[3:0]` are **not** counted as SMAs: they are LVCMOS33 DRIVE-16 FPGA outputs ([`b310.xdc:563-574`](../uhd/fpga/usrp3/top/b300/constraints/b310.xdc#L563-L574)), and since 2026-08-26 the documentation says where they go — "4x External high-frequency reference output … and PPS output over mini HDMI", brought out on the back panel's single SYNC port and distributed by the multi-device sync cable ([`host/docs/devices/usrp_b3xx.dox:11,55`](../uhd/host/docs/devices/usrp_b3xx.dox#L11); note 01 §5). So the four share **one mini-HDMI receptacle**, already carried as a connector line rather than as coax; the earlier "header or internal test point" reading was wrong in detail and right in conclusion, and the count stays 7 (eleven SMAs would not physically fit a standard full-height bracket either). An earlier draft used 8; net effect of this correction is −$4.35 @1 vs. that basis, and −$17.40 @1 vs. an earlier (over-)corrected draft of 11 that briefly appeared in this file.
- **The multi-device sync cable is an accessory, not a BOM line (STATED, 2026-09-08).** `v4.11.0.0` names it and prices nothing: *"NI recommends using the accessory '791010-01 - USRP MULTI DEVICE DIRECT SYNC CABLE, 0.3M', orderable through ni.com or your local sales representative. This cable breaks out the mini-HDMI (HDMI Type C) to 8x SMA."* ([`host/docs/devices/usrp_b3xx.dox:275-276`](../uhd/host/docs/devices/usrp_b3xx.dox#L275-L276)), serving up to four B310s from one mini-HDMI connection ([`host/docs/devices/usrp_b3xx.dox:273-274`](../uhd/host/docs/devices/usrp_b3xx.dox#L273-L274); note 01 §5). It sits outside this BOM on the same basis as the B210's separate $191 enclosure kit (§6): the board side of it is the single mini-HDMI SYNC receptacle already carried as a connector line, and the eight SMAs are on the cable, not on the card. No line above changes, and because §7 projects a *unit* list price from board content and multipliers, no projection changes either — an accessory is not an input to it. Its own price is not published: `791010-01` has no page on ni.com or ettus.com as of 2026-09-09 — NI's complete product-model sitemap (1,950 entries, https://www.ni.com/product-details/en/sitemap.xml) has no such model and https://www.ni.com/en/shop/model/791010-01.html is HTTP 404 (both accessed 2026-09-09). The nearest public anchor is a same-geometry sibling NI *does* list, part `789939-01`, "Mini-HDMI Breakout Cable to 8 SMA for PFI 0-7, 0.3 m", flagged a new release and web-orderable on a cable family whose list price starts at **US$255.00** (https://www.ni.com/en/shop/hardware/cables/model-mini-hdmi-breakout-cable, HTTP 200, accessed 2026-09-09) — **STATED** for `789939-01`, **INFERRED** that it is the same cable as `791010-01` (same connector, same 8× SMA `PFI 0-7` fan-out, same 0.3 m length), and only **ESTIMATE**-grade as a price for it, since US$255.00 is a *family* starting price and that page names no USRP and no B310 at all.
- **ATSHA204A ×1** — the pinout carries exactly one `AUTH_SDA` net, driven by one open-drain IOBUF ([`fpga/usrp3/top/b300/b310.sv:195-196,331-343`](../uhd/fpga/usrp3/top/b300/b310.sv#L195-L196)). A single-wire bus can carry more than one device, so ×1 is the minimum the RTL supports rather than a proven count.
- **POL ×4, RF-FE lot, passives lot** — pure ESTIMATE. No power tree, no RF part numbers, and no passive count exist in the repo.

### 5b. B210 — reconstructed BOM (recomputed here)

| # | Function | Part / basis | Qty | @1 | @1k | Sub @1 | Sub @1k | Conf. |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | RF transceiver | AD9361BBCZ | 1 | 344.98 | **200.00 assumed** | 344.98 | 200.00 | Med |
| 2 | FPGA | XC6SLX150-3FGG484C | 1 | 388.96 | **150.00 assumed** | 388.96 | 150.00 | Med |
| 3 | USB 3.0 controller | CYUSB3014-BZXC | 1 | 36.51 | 25.47 | 36.51 | 25.47 | High |
| 4 | Reference PLL | ADF4001BCPZ | 1 | 6.09 | 3.52 | 6.09 | 3.52 | High |
| 5 | 40 MHz VCTCXO | ASVTX-12-A-40.000MHZ **(P)** | 1 | 4.00 EST | 1.94 | 4.00 | 1.94 | Med |
| 6 | Antenna switches | SKY13317-373LF | 4 | 1.46 | 0.79156 | 5.84 | 3.17 | Med (qty EST) |
| 7 | Baluns | BD3150L50100AHF **(P)** | 8 | 0.87 | 0.26 | 6.96 | 2.08 | Med (qty EST) |
| 8 | RF amplifiers | PGA-102+ | 4 | 15.70 | 2.01 | 62.80 | 8.04 | Med (qty EST) |
| 9 | EEPROM | 24AA025E48 **(P)** | 1 | 0.37 | 0.34 | 0.37 | 0.34 | Med |
| 10 | SMA receptacles | CONSMA002 **(P)** | 7 | 4.35 | 2.00 | 30.45 | 14.00 | Med |
| 11 | USB3-B receptacle | — | 1 | 2.00 EST | 0.60 EST | 2.00 | 0.60 | **ESTIMATE** |
| 12 | Power ICs / magnetics | ~6 rails | lot | — | — | 25.00 | 12.00 | **ESTIMATE** |
| 13 | Passives / LEDs / headers | ~500 parts | lot | — | — | 80.00 | 25.00 | **ESTIMATE** |
| | **TOTAL** | | | | | **$993.96** | **$446.16** | |

B210 coax count = 4 RF (J800-803) + PPS in (J104) + ext 10 MHz in (J100) + GPSDO antenna = 7,
from the connector table in [`host/docs/devices/usrp_b200.dox:340-455`](../uhd/host/docs/devices/usrp_b200.dox#L340-L455). B210 excludes the FPGA
config flash line the B310 carries, because the B210 bitstream is uploaded over USB into
configuration RAM on every boot ([`host/lib/usrp/b200/b200_iface.cpp:490-503`](../uhd/host/lib/usrp/b200/b200_iface.cpp#L490-L503)) — a genuine BOM
saving of the flash part, at the cost of a cold-start.

### 5c. BOM delta, B210 → B310

| | B210 | B310 | Ratio |
|---|---:|---:|---:|
| Electronics BOM @1 | $993.96 | $3,437.53 | **3.46×** |
| Electronics BOM @~1k | $446.16 | $1,608.87 | **3.61×** |
| Two most expensive parts as % of @1k BOM | 78.4% (RFIC+FPGA) | 71.5% (RFIC+FPGA) | — |

**INFERRED:** the entire cost story of this board is two parts. RFIC + FPGA are ~72–78% of the @1k
BOM on both designs; the AD9361→ADRV9032 and Spartan-6→Kintex-7 substitutions alone account for
roughly **$800 of the ~$1,163 @1k delta** ($650−$200 = $450 RFIC, $500−$150 = $350 FPGA). Clocking,
GNSS, Thunderbolt, DRAM and the flash/CPLD pair make up the rest. Nothing about the enclosure,
connectors or passives moves the needle.

---

## 6. All-in cost model — ESTIMATE

```mermaid
flowchart LR
  A["Electronics BOM<br/>B210 $446 · B310 $1,609"] --> B["+ PCB<br/>$28 · $100"]
  B --> C["+ SMT assembly, AOI, X-ray<br/>$35 · $90"]
  C --> D["+ Functional test + RF cal<br/>$50 · $130"]
  D --> E["+ Enclosure &amp; thermal<br/>excluded (B210) · $90"]
  E --> F["+ Cable &amp; PSU<br/>excluded (B210) · $45"]
  F --> G["+ Packaging<br/>$8 · $12"]
  G --> H["Factory cost<br/>$567 · $2,076"]
  H --> I["+ Warranty/RMA ~4%<br/>$23 · $83"]
  I --> J["+ NRE amortisation<br/>$15 · $85"]
  J --> K["All-in landed<br/>B210 ~$605<br/>B310 ~$2,244"]
  K -->|"x3.95 (B210 anchor)"| L["B310 list ~$8,854"]
  K -->|"x6.03 (X310 anchor)"| M["B310 list ~$13,537"]
```

| Line, per unit @~1k | B210 | B310 | Reasoning |
|---|---:|---:|---|
| Electronics BOM | $446.16 | $1,608.87 | §5 |
| PCB | $28 | $100 | below — board outline measured from the product renders, 23–28 in² |
| SMT assembly + AOI/X-ray | $35 (30–50) | $90 (60–120) | B310 has ~2× the placements; a 676-ball BGA, a 506-ball RFIC and two 96-ball DRAMs all require X-ray |
| Functional test + RF calibration | $50 (30–80) | $130 (80–200) | B310 calibrates 2 channels over 350 MHz–7.225 GHz ([`host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp:48`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp#L48)) and must margin a JESD204B link |
| Enclosure + thermal | **excluded from B210 basis — see note** | $90 (60–120) | The B210's $2,387 SKU (P/N 782981-01) is **board-only**; the enclosure is a separate $191 accessory kit ([ettus.com/ub210-kit](https://www.ettus.com/all-products/ub210-kit/)), so it is excluded here to keep numerator and denominator on the same basis (see below). The B310 has a 100 °C XADC OT trip ([`fpga/usrp3/top/b300/b310.sv:1162-1168`](../uhd/fpga/usrp3/top/b300/b310.sv#L1162-L1168)) and **no fan-control pin anywhere in the pinout**, implying a substantial passive heatsink, and its price is unknown, so it stays in the B310 estimate |
| Cable + PSU | **excluded from B210 basis** | $45 | The B210 SKU likewise ships without a bundled cable/PSU as standard; a certified Thunderbolt cable dominates the B310 line, whose bundling is unknown (kept in as a conservative inclusion). For reference, X310 sells its power cord separately at $29–30 |
| Packaging / manual | $8 | $12 | |
| **Factory cost** | **$567.16** | **$2,075.87** | |
| Warranty / RMA (~4%) | $22.69 | $83.03 | |
| NRE amortisation | $15 | $85 | below |
| **All-in landed** | **≈$605** (basis: board-only, excl. enclosure/cable) | **≈$2,244** (1,880–2,460) | |

**B210 landed-cost basis.** Earlier drafts of this file added $45 enclosure/thermal and $15
cable/PSU to the B210's factory cost, then divided the $2,387 board-only list price by the result —
a basis mismatch, since that price excludes the very enclosure the numerator was charging for. With
enclosure and cable removed, the B210 landed cost is **≈$605** (not $667) and the list/landed
multiplier is **$2,387 / $605 ≈ 3.95×** (not 3.58×). This is the multiplier used as the "B210
anchor" throughout §7. (Adding the $191 kit to the list-price side instead, i.e. $2,578/$667≈3.87×,
gives essentially the same answer — the basis, not the direction, was the bug.)

**PCB.** No quote for a 12-layer low-loss board was obtainable, so it is bracketed from published
guidance of **$0.50–$5 per in²** with each added layer pair adding **30–40%** over double-sided
([bestpcbs](https://www.bestpcbs.com/blog/2025/06/pcb-board-price-how-much-does-a-pcb-board-cost/),
[RayPCB](https://www.raypcb.com/pcb-cost-per-square-inch/)). B210 ≈ 97×155 mm ≈ 23 in², 8L FR-4 →
$20–45, use **$28**. B310: JESD204B (4 GTX lanes (= 2 GTX channels) at PCIe Gen2 ×4's 5 GT/s-class signalling, not a
high-loss regime) + a 32-bit DDR3 interface + an fbg676 escape ⇒ **10–12 layers, mid-loss
(Megtron-4/IT-170-class) laminate**; back-drilling is optional at these lane rates and short
JESD204B runs, not assumed by default. Board outline **measured from the product renders** (2026-09-05): the OEM module's front plate is 1853 px tall against a 17.5–18.6 px/mm scale taken from the SMA jacks, and integrating the 1.0 mm card-edge contact pitch along the receding axis with the measured 0.81 near/far ratio gives ≈ **100–106 × 150–170 mm ≈ 23–28 in²**, ±15 % (`host/docs/res/b310_oem.png`, crops (470,1850)-(830,1930) and (40,0)-(130,1974)) — a full-height, roughly half-length card, and 20–30 % less area than the ~120×180 mm ≈ 33.5 in² this file previously assumed. At $2–4.5/in² → $50–115, use
**$100** (was $130 on the assumed area, itself down from $140 under an over-specified
Megtron-6/back-drilled assumption). The outline is now **ESTIMATED** from the renders to ±15 %;
layer count, stack-up, laminate and thickness remain **ESTIMATE** inferred from the interface set,
since no artwork, stack-up or board photograph states them. The knock-on effects are carried
through the table above and §7b, and are itemised in §8 item 8.

**NRE.** A 12–14-layer JESD204B/PCIe design with an ADI-licensed RFIC, Thunderbolt certification,
and EMC/FCC/CE plausibly costs **$1.5–4 M**. Over five years at 8k–20k units that is **$75–500 per
unit**; $85 is used because UHD/RFNoC and the ADI-supplied `adrv903x_driver` are shared costs. **This
is the softest line in the model** — at a 2k-unit lifetime it becomes ~$400–500/unit and the landed
cost jumps by ~18%.

---

## 7. Inferred B310 retail price — ESTIMATE

### 7a. Multipliers derived from real products

| Anchor | List price | Est. @1k BOM | Est. landed | BOM multiple | Landed multiple |
|---|---:|---:|---:|---:|---:|
| **B210** | $2,387.00 | $446.16 | $604.85 | **5.35×** | **3.95×** |
| **X310** (chassis, no daughterboards) | $11,462.00 | ~$1,365 | ~$1,900 | **8.40×** | **6.03×** |

B210 anchor: [ettus.com/ub210-kit](https://www.ettus.com/all-products/ub210-kit/).
X310 anchor: [ettus.com/x310-kit](https://www.ettus.com/all-products/x310-kit/), with a
same-method BOM of XC7K410T ~$900 @1k ([DK qty-1 $3,136.25](https://www.digikey.com/en/products/detail/amd/XC7K410T-1FFG900C/3543155)),
2× AD9146 ~$70 ([Findchips](https://www.findchips.com/search/ad9146)), 2× ADS62P48 ~$70
(proxy [ADS62P42IRGCT](https://www.digikey.com/en/products/detail/texas-instruments/ADS62P42IRGCT/13449966)),
LMK04816 ~$25, SFP+/10G PHY/DRAM/power ~$150, misc ~$150 → **~$1,365**.
Cross-check on the low end: B200 $1,534.21 vs B210 $2,387 — an LX75 + AD9364 saves roughly
$150–250 of qty-1 BOM for $853 less list, i.e. a **3.5–5× marginal multiplier**. Consistent with 5.35×.

**Basis check (2026-08-26).** Both multipliers are bare-board on *both* sides, and they stay that way now that
the B310's GPSDO is known to be standard (§2). The B210 BOM in §5b has no GNSS and no GPSDO row, so its
$446.16 @1k and the $604.85 landed cost derived from it are on exactly the basis of the $2,387 board-only
list; the B310 BOM in §5a already carries the GPSDO DPLL (row 5, $12.00 @1k) and the GNSS module (row 14,
$180.00 @1k), so the $1,608.87 / $2,243.90 the multipliers are applied to are already GPSDO-inclusive.
Nothing in §7b therefore moves. What that choice *does* mean is that the projection prices the B310's
integrated GPSDO at the **board** multiplier rather than at NI's **option** multiplier: $192.00 @1k × 5.350 =
**$1,027** of list, or $192.00 × 1.414 = $271.53 landed × 3.946 = **$1,071**, against the **$1,502** NI charges
for the same function on a B210. **ESTIMATE**: the ~$10,000 projection is conservative by roughly $430–$475 on
this line alone — and by ~$1,385–$1,390 if the module turns out to be nav-grade rather than timing-grade (§7d).

### 7b. The four projections

| Method | Arithmetic | Result |
|---|---|---:|
| B210 landed multiplier | $2,243.90 × 3.946 | **$8,854** |
| B210 BOM multiplier | $1,608.87 × 5.350 | **$8,607** |
| X310 landed multiplier | $2,243.90 × 6.033 | **$13,537** |
| X310 BOM multiplier | $1,608.87 × 8.397 | **$13,510** |

(Both B310 figures — $2,243.90 landed, $1,608.87 @1k BOM — reflect the measured PCB area of §6, the corrected ADRV9032 proxy
scaling and coax count from §5a/§6; the B210 landed anchor reflects the board-only cost basis from
§6.) The B210 anchor here is deliberately the **board-only** $2,387 configuration, which matches the board-only B210 BOM (§5b) and landed cost; substituting the GPSDO-equipped $3,889 without also adding the GPSDO module's own cost to the B210's landed side would repeat exactly the basis error §6 corrected. See the basis check in §7a, and §7c for the comparison that *does* use $3,889.

### 7c. The number

> **B310 estimated list price: ~$10,000 for the board alone — no enclosure, no cable, but GPSDO included (§2) — range $8,500–$13,700, ±30%, skewed high.**

The low end moves down from an earlier $8,000 estimate to **$8,500** once the ADRV9032 proxy is
correctly scaled for a 2T2R part rather than priced off the unscaled 4T4R ADRV9026BBCZ (§4b/§5a) and
the coax count is corrected from 11 to 7 (§5a): the B-series projections in §7b now bracket
$8,600–$8,900 rather than $8,760–$9,450.

Reasoning for landing near the B-series multiplier rather than the X-series one: the B310's *packaging
and channel* are bus-series (one board, host-powered, no daughterboard slots, no 10 GbE), which is
where the 3.5–5.35× multiplier historically applies, even though its *silicon* is X-series-grade.
The upper bound is pulled toward $13.7k by the fact that NI has priced every recent USRP above what a
BOM multiplier predicts, and by the GPSDO: it is **standard on the B310** (§2), so the like-for-like B210 is the
$3,889 board+GPSDO configuration and the inferred position is $10,000 ÷ $3,889 = **2.57× a fully-optioned B210**
— 2.29× against Digi-Key's $4,375.13 pair — for ~2× the channel bandwidth, PCIe/Thunderbolt, a Kintex-7, on-board
DRAM and RFNoC; across the whole $8,500–$13,700 range, **2.19×–3.52×**. The bare-board ratios this supersedes,
kept for reference, are $10,000 ÷ $2,387 = **4.19×** (ettus.com) and ÷ $2,685.38 = **3.72×** (Digi-Key); they
compare a GPSDO-equipped board with one that has none, and overstate the step by that much. This is the largest
effect the GNSS finding has on this file: the **price** estimate does not move at all, its **plausibility** does —
a 2.6× step for that feature list is a far easier commercial position to defend than a 4.2× one.

### 7d. Error bars, honestly

| Driver | Band used | BOM swing @1k | List swing at 5.35× |
|---|---|---:|---:|
| ADRV9032 volume price (widened — see §4b/§5a) | $500–$800 | ±$150 | ±$803 |
| Kintex-7 XC7K325T volume price | $350–$700 | ±$175 | ±$936 |
| GNSS module grade (timing vs nav) | $9–$180 | ±$86 | ±$460 |
| DRAM market (2026 elevated) | ±$20 | ±$20 | ±$107 |
| **RSS of the above** | | **±$247 (±15.4%)** | **±$1,321** |
| **Choice of multiplier (5.35× vs 8.40×)** | — | — | **+$4,905** |
| NRE at 2k vs 8k lifetime units | — | +$315–415 cost | +$1,690–2,220 |

The RSS on the BOM drivers is ±15%. **The multiplier choice dominates everything else** — the same
BOM yields $8,604 under B-series pricing and $13,505 under X-series pricing. The distribution is
right-skewed because NI's recent list prices (E320 $10,210; N310 $20,826; X410 $33,020) sit above
BOM-multiplier predictions. Note the ADRV9032 band was widened *downward* from the earlier $600–$1,000
(centred on the unscaled 4T4R proxy price) to $500–$800 (centred on a proxy scaled for the 2T2R
device), which is the main driver of the recomputed low end in §7c.

**What would collapse the error bars:** an actual ADRV9032 price (currently unobtainable anywhere),
a B310 product page, or an FCC filing with internal photographs. None exist — the five product
renders settle the outline (§6) but carry no part marking, no stack-up and no price.

### 7e. The build-it-yourself number

Anyone reconstructing a B310-class board in-house should budget the **~$2,244 landed cost**, not
~$10,000. For scale, Nuand's bladeRF 2.0 micro xA9 (Artix-7 200T + AD9361, USB 3.0) lists at
**$720** ([nuand.com](https://www.nuand.com/product/bladerf-xa9/)) — the ~5.35× USRP multiplier
buys factory calibration, NI support and channel, not silicon.

---

## 8. Corrections applied to earlier drafts of this BOM

The BOM figures in this file were recomputed line-by-line and differ from the earlier drafts they replace:

1. **Arithmetic.** The earlier draft reported B310 totals of $3,903.11 @1 and $1,760.34 @1k. Summing that
   same table's own line items gives **$3,902.11 and $1,761.34** — a $1.00 error in each, opposite
   in sign. B210's $993.96 @1 reproduces exactly; its @1k reproduces as $446.16 (the earlier draft's
   $446.15 rounds the SKY13317 line down).
2. **INA231 quantity.** Reduced from 2 to 1 — code names exactly one I²C address ([`b300_regs.hpp:151`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L151)).
3. **Coax connector quantity.** Corrected to 7 — 4 RF + `EXT_PPS_IN` + `EXT_REFCLK` + GNSS antenna,
   all code-visible. An earlier pass in this file over-corrected to 11 by also counting the four
   `PPS_OUT[3:0]` signals as coax; those are LVCMOS33 DRIVE-16 FPGA outputs ([`b310.xdc:563-574`](../uhd/fpga/usrp3/top/b300/constraints/b310.xdc#L563-L574)),
   far more likely a header or internal test point than four more SMAs — eleven would not fit a
   standard PCIe full-height bracket. The original figure was 8.
4. **AD5623 is not a proxy family.** [`fpga/usrp3/top/b300/constraints/timing.xdc:625,638,640,642`](../uhd/fpga/usrp3/top/b300/constraints/timing.xdc#L625)
   names the AD5623 explicitly; only the package/grade suffix is proxied.
5. **The CPLD vendor family is code-stated.** [`timing.xdc:469`](../uhd/fpga/usrp3/top/b300/constraints/timing.xdc#L469) reads "From MACHXO2 datasheet", so
   Lattice MachXO2 is STATED, not guessed; only the density and package are ESTIMATE.
6. **"X310 uses the same FPGA as the B310" is false.** Verified in-repo:
   [`fpga/usrp3/top/x300/setupenv.sh:9-10`](../uhd/fpga/usrp3/top/x300/setupenv.sh#L9-L10) maps **X300 → `kintex7/xc7k325t/ffg900/-2`** and
   **X310 → `kintex7/xc7k410t/ffg900/-2`**, while [`fpga/usrp3/top/b300/setupenv.sh:9,13`](../uhd/fpga/usrp3/top/b300/setupenv.sh#L9) gives the
   B310 `kintex7/xc7k325t/fbg676/-1`. The B310 shares a **die** with the X300 but in a different
   package and a slower speed grade; the X310 carries the larger and much more expensive 410T
   ($3,136.25 vs $1,723.15 at qty 1). This changes the X310 comparison materially — see §9.

7. **A missing BOM line: the authentication IC.** The `AUTH_SDA` device identified from the
   encrypted host-interface netlist (§4a; note 01 §2, note 04 §5.1) had no row in this BOM at
   all. It is added as row 23 of §5a at an unsourced **ESTIMATE** of $1.00 @1 / $0.60 @1k — no
   distributor page for any ATSHA204A order code could be fetched (§4b). The totals become
   $3,437.53 / $1,608.87 (timing-grade GNSS) and $3,221.74 / $1,437.87 (nav-grade); the @1k
   B210→B310 ratio moves from 3.60× to 3.61× (§5c, a 2-decimal step, not a real change), the
   all-in landed cost from ≈$2,274 to ≈$2,275 (§6; since revised to ≈$2,244 by item 8), and the four projections of §7b by $3–$5
   each. The @1k working range in §5a, quoted to the nearest $10, does not move.

8. **PCB area, measured (2026-09-05).** The bare-board line was **$130** on an assumed ~120×180 mm
   ≈ 33.5 in². The product renders of `v4.11.0.0-rc2` give ≈ 100–106 × 150–170 mm ≈ **23–28 in²**
   (§6), 20–30 % less area, so the line becomes **$100**, factory cost $2,105.87 → **$2,075.87**,
   warranty $84.23 → $83.03 and all-in landed ≈$2,275 → **≈$2,244** (−1.4 %); the two landed-multiplier
   projections of §7b move to **$8,854** and **$13,537**. The conclusion does not move: the shift is an
   order of magnitude inside both the ±30 % band of §7c and the ±15.4 % BOM RSS of §7d, and §7c's
   headline ~$10,000 / $8,500–$13,700 stands unchanged.

Net effect: the B310 BOM above is **$465.58 lower @1** and **$151.47 lower @1k** than the earlier draft's $3,903.11 / $1,760.34 (item 1; the 2026-08-27 ATSHA204A row adds $1.00 / $0.60 to the corrected totals), and the
inferred list price is unchanged at the stated precision.

---

## 9. Comparison against the rest of the USRP line

| Device | List price (2026-08-21) | Host link | FPGA | Source |
|---|---:|---|---|---|
| B200mini | $1,513.01 | USB 3.0 | Spartan-6 | [Digi-Key](https://www.digikey.com/en/product-highlight/d/digilent/ettus-usrp-b200mini-radio) |
| B200 | $1,534.21 | USB 3.0 | XC6SLX75 | same |
| B205mini-i | $1,942.42 | USB 3.0 | Spartan-6 | same |
| **B210** | **$2,387.00** | USB 3.0 | XC6SLX150 | [ettus.com](https://www.ettus.com/all-products/ub210-kit/) |
| B210 + GPSDO | $3,889.00 | USB 3.0 | XC6SLX150 | arithmetic, same page |
| **B310 (ESTIMATE)** | **~$10,000 (8.5k–13.7k)** | PCIe Gen2 ×4 / Thunderbolt | **XC7K325T-1FBG676-1** | this file; FPGA from [`fpga/usrp3/top/b300/setupenv.sh:9,13`](../uhd/fpga/usrp3/top/b300/setupenv.sh#L9) |
| E320 | $10,210.00 | 1/10 GbE, embedded | Zynq-7045 | [ettus.com](https://www.ettus.com/all-products/usrp-e320/) |
| X310 (chassis only) | $11,462.00 | 10 GbE / PCIe | **XC7K410T-ffg900-2** | [ettus.com](https://www.ettus.com/all-products/x310-kit/); [`fpga/usrp3/top/x300/setupenv.sh:10`](../uhd/fpga/usrp3/top/x300/setupenv.sh#L10) |
| X310 + 2× UBX-160 | $16,752.00 (+$29–30 cord → $16,782) | 10 GbE / PCIe | XC7K410T | X310 $11,462 + 2×$2,645 UBX-160 = $16,752; power cord sold separately, +$30 if included — arithmetic on the X310 page |
| N310 | $20,826.00 | 10 GbE, embedded | Zynq-7100 | [ettus.com](https://www.ettus.com/all-products/usrp-n310/) |
| N320 | $23,717.00 | 10 GbE, embedded | Zynq-7100 | [ettus.com](https://www.ettus.com/all-products/usrp-n320/) |
| X410 | $33,020.00 | 100 GbE | Zynq UltraScale+ | [ettus.com](https://www.ettus.com/all-products/usrp-x410/) |

FPGA-family attributions for E320/N310/N320/X410 are **general knowledge, uncited by this research
pass** — treat them as indicative only. The B310, B210, X300 and X310 FPGA parts are all repo-STATED.

### 9a. The X310 comparison, corrected

The B310 does **not** share the X310's FPGA. Against the X300's XC7K325T it shares the die but
differs in package (fbg676 / 400 I/O vs ffg900) and speed grade (−1 vs −2), which is a materially
cheaper part. Against the X310's XC7K410T it is a **~$1,400 qty-1 saving on the FPGA line alone**.

| Axis | B310 (est.) | X310 + 2× UBX-160 |
|---|---|---|
| Price | ~$10,000 | $16,752 |
| Est. @1k BOM | $1,609 | ~$1,365 chassis + 2 daughterboards (not modelled) |
| RF channels | 2×2, 100 MHz/ch ([`CHANGELOG:6`](../uhd/CHANGELOG#L6); [`host/lib/usrp/b300/b300_radio_control.cpp:353-382`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L353-L382)) | 2×2, UBX-160 |
| Tuning | 350 MHz – 7.225 GHz ([`adrv9032_manager.hpp:49`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp#L49)) | 10 MHz – 6 GHz (UBX) |
| FPGA | XC7K325T-fbg676-1 | XC7K410T-ffg900-2 |
| Host link | PCIe Gen2 ×4 / Thunderbolt ([`b310_bsp.yml:15,27`](../uhd/host/include/uhd/rfnoc/core/b310_bsp.yml#L15)) | 10 GbE / PCIe ×4 |
| Modularity | Fixed front end, no daughterboards | Two daughterboard slots |
| GPSDO | Integrated (INFERRED, no option gate in code) | Option |

**INFERRED positioning:** the B310 is a *cheaper, less modular, wider-tuning* alternative to an
X310+UBX pair. It sacrifices the daughterboard ecosystem and 10 GbE for a monolithic ADRV9032 front
end reaching 7.225 GHz and a host-attached PCIe/TB link — and, if priced near $10k, undercuts the
equivalent X310 configuration by ~40% while nearly doubling per-channel bandwidth.

### 9b. Competitive landscape

No commercial **Thunderbolt-interface SDR** from any vendor was found in current market roundups —
the field splits between USB-class compact SDRs (HackRF One, ADALM-PLUTO, bladeRF, RTL-SDR/SDRplay)
and much pricier networked units (X310/X410/N3xx). A shipping B310 would face **essentially no
direct Thunderbolt-class competitor**, which is itself an argument for pricing at the top of the
inferred band.

---

## 10. What could not be priced at all

1. **ADRV9032 / ADRV9032R** — no distributor listing, no ADI buy price. The entire model rests on
   the ADRV9026 proxy, and ADRV9026 is a *4T4R* part where the B310 uses a 2T2R device populating
   channels 0 and 4 of an 8-channel die ([`host/lib/usrp/common/adrv9032_ctrl.cpp:159,246-252`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L159)) —
   so the proxy may over- or under-state the real cost.
2. **LMK04832 and LMK05318 at TI 1ku** — TI publishes no price; both show out-of-stock with
   em-dash pricing.
3. **B310 CPLD density, config flash, Thunderbolt controller, PD controller, GNSS model, RF
   switches, baluns, filters, regulators, connectors** — the repo names functions, I²C/SPI
   addresses and pin names, never MPNs.
4. **B310 layer count, stack-up and laminate** — inferred from the interface set. The board
   *outline* is no longer assumed: it is measured from the product renders to ±15 % (§6).
5. **Ettus's actual purchase prices** — an NI-scale buyer negotiates below any published break.
   Every "@1k" figure here is either a distributor break or a labelled assumption.
6. **B210 year-by-year list price history** — only two data points (~2015 and today) were recoverable.
7. **The `791010-01` multi-device sync cable** — the one B310 accessory NI names ([`host/docs/devices/usrp_b3xx.dox:275`](../uhd/host/docs/devices/usrp_b3xx.dox#L275)), and the only one with any price anchor at all — but not its own. `791010-01` has no ni.com or ettus.com page as of 2026-09-09 (404 at https://www.ni.com/en/shop/model/791010-01.html; absent from NI's 1,950-entry product-model sitemap, https://www.ni.com/product-details/en/sitemap.xml). NI's same-geometry `789939-01`, "Mini-HDMI Breakout Cable to 8 SMA for PFI 0-7, 0.3 m", sits on a family starting at **US$255.00** (https://www.ni.com/en/shop/hardware/cables/model-mini-hdmi-breakout-cable, accessed 2026-09-09) — an **ESTIMATE**-grade proxy only: a family starting price, on a page that names no USRP (§5a).

---

## 11. Open questions

- **Does a B310 exist as a shippable product?** The CHANGELOG line and the B310 commits behind it
  all became public between 2026-07-17 and 2026-08-18, though they were authored from 2025-11-11 onward (note 07 §1), with the 4.11.0.0-rc1 tag carrying them only days old as of 2026-08-21 — too recent to
  read the absence of a product page as shelving. The alternative hypothesis — an internal or
  single-customer program whose UHD enablement was upstreamed without a public launch — is not
  excluded by any evidence found, but neither is ordinary pre-launch timing. **Narrowed 2026-08-26**: `v4.11.0.0-rc2` adds a B310 documentation page naming three orderable NI part numbers and showing photographs of assembled units in all three form factors ([`host/docs/devices/usrp_b3xx.dox:26-28,36-38`](../uhd/host/docs/devices/usrp_b3xx.dox#L26-L28); §3) — hardware that exists and is meant to be ordered. Still absent: a price, a vendor product page, an announcement.
- **Is the ADRV9032 a catalogued part or a semi-custom one?** ADI's canonical name is "ADRV9032R";
  the only substantive public discussion is on ADI's own EngineerZone. A part with no distributor
  listing and no published price may be sold only under direct contract, which would make the
  ADRV9026 proxy meaningless in either direction.
- **Timing-grade or navigation-grade GNSS?** Narrowed, not closed (2026-08-27). All 26 `CFG-VALSET` key IDs the driver defines appear together only in the u-blox **F9 TIM** (ZED-F9T, LEA-F9T) and **F10** (NEO-F10T timing, F10 standard precision) interface descriptions; u-blox 8/M8, M9 (NEO-M9N), F9 HPG (ZED-F9P), M10 SPG 5.10 (MAX-M10S) and X20 (ZED-X20P) are each missing at least one, and the drive-strength key the driver writes *first* is missing from M9, M10 SPG 5.10 and X20 — those parts NAK the batch and `initialize()` throws (note 01 §6). So the $11.42 MAX-M10S row of §4b is excluded as the actual part, but the bracket does not collapse onto the ZED-F9T price: an F10 standard-precision module satisfies every key, and code still shows only a 1 Hz TP1 and GPS L1C/A ([`host/lib/usrp/b300/b300_gps_control.cpp:129-174`](../uhd/host/lib/usrp/b300/b300_gps_control.cpp#L129-L174)), nothing timing-specific. No distributor page for any F10 part answered from this workspace, so the low end of the swing stays unpriced and the ±$86 / ±$460 error-bar line of §7d is unchanged.
- ~~**Is the GPSDO standard or optional on the B310?**~~ — **answered 2026-08-26** (§2): it is standard. UHD
  constructs `b300_gps_control` unconditionally ([`host/lib/usrp/b300/b300_impl.cpp:432`](../uhd/host/lib/usrp/b300/b300_impl.cpp#L432)), always advertises `gpsdo`/`sync_gpsdo` as clock and time sources ([`host/lib/usrp/b300/b300_mb_controller.cpp:240,289`](../uhd/host/lib/usrp/b300/b300_mb_controller.cpp#L240)), exposes no "module present" bit ([`host/lib/usrp/b300/b300_regs.hpp:291-294`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L291-L294)), and throws `"Error initializing GPS Chip!"`
  if the u-blox does not answer ([`host/lib/usrp/b300/b300_gps_control.cpp:134,155,175`](../uhd/host/lib/usrp/b300/b300_gps_control.cpp#L134)) — none of the five B2xx option mechanisms ([`host/lib/usrp/b200/b200_impl.cpp:435,533,536-540,541,747-749`](../uhd/host/lib/usrp/b200/b200_impl.cpp#L435)) exists here. The B210 comparison anchor is therefore $3,889 and the inferred multiple 2.57× rather than 4.19× (§7c). What is still open is the module's *grade*, the question above.
- **Do the PCIe (PID 0x7B9A) and Thunderbolt (0x7B9B) variants differ in BOM?** If Thunderbolt is a
  populate-option, the PCIe-only SKU saves the JHL-class controller, the PD controller and the USB-C
  receptacle (~$21 @1) and would likely list lower. [`host/lib/usrp/b300/b300_regs.hpp:21-25`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L21-L25) gives
  three PIDs; nothing states whether the boards differ. **Answered 2026-08-26** (`v4.11.0.0-rc2`): one board, three mechanical forms. UHD's B310 page states "The PCIe variant is a superset of the OEM variant, including a PCIe front panel bracket and attached heatsink … the Thunderbolt™ variant differs only by the added Thunderbolt™ circuitry to connect the module over Thunderbolt™ rather than PCIe card edge. The other pieces of the board are equivalent." ([`host/docs/devices/usrp_b3xx.dox:40-41`](../uhd/host/docs/devices/usrp_b3xx.dox#L40-L41)), with the part numbers `790817-01` / `790415-01` / `790414-01` (§3) — **STATED**. So the Thunderbolt silicon is a populate-option delta (~$21 @1 by the §4b lines), the OEM SKU additionally drops the bracket and heatsink, and the three should price as three points on one BOM rather than as separate designs. Still not stated: any price for any of them.
- **Is the fitted Kintex-7 an industrial-grade part?** New with `v4.11.0.0-rc2` (2026-08-26). UHD's B310 documentation page says "Kintex-7 Industrial-Grade FPGA (XC7K325T)" ([`host/docs/devices/usrp_b3xx.dox:18`](../uhd/host/docs/devices/usrp_b3xx.dox#L18)), while every in-tree artefact gives only `7k325tfbg676-1`, which encodes speed grade and not temperature grade, and §4b prices the commercial `XC7K325T-1FBG676C`. If the documentation is literal, the largest BOM line after the RFIC is understated by whatever the I-grade premium is — a figure no distributor page consulted here carries, since none stocks an I-grade `XC7K325T` in FBG676.
- **Actual NRE and lifetime volume.** The $85/unit NRE line assumes 8k–20k units over five years.
  A B-series successor could plausibly ship far fewer, in which case landed cost rises ~$400/unit
  and the price floor rises with it.
- **Does the multiplier still hold post-Emerson?** Every multiplier here is calibrated on prices
  set under a pricing regime that may already have changed; the B210's 2.17× rise since ~2015 hints
  that it has.

---

## Sources

**Repository** (all paths relative to the bundled [`uhd/`](../uhd/) snapshot, at commit `0d7ed3b1a`, tag `v4.11.0.0`, tagged 2026-09-08)

- [`CHANGELOG:3-7`](../uhd/CHANGELOG#L3-L7) — the sole public B310 announcement text
- [`fpga/usrp3/top/b300/setupenv.sh:5,9,13`](../uhd/fpga/usrp3/top/b300/setupenv.sh#L5) — B310 FPGA part `xc7k325t/fbg676/-1`
- [`fpga/usrp3/top/x300/setupenv.sh:9-10,14`](../uhd/fpga/usrp3/top/x300/setupenv.sh#L9-L10) — X300 = `xc7k325t/ffg900/-2`, X310 = `xc7k410t/ffg900/-2`
- [`fpga/usrp3/top/b300/constraints/timing.xdc:469`](../uhd/fpga/usrp3/top/b300/constraints/timing.xdc#L469) — CPLD is MachXO2 family
- [`fpga/usrp3/top/b300/constraints/timing.xdc:625,638,640,642`](../uhd/fpga/usrp3/top/b300/constraints/timing.xdc#L625) — AD5623 reference-tuning DAC
- [`fpga/usrp3/top/b300/ip/ddr3_32bit/mig_xc7k325tfbg676-1.prj:46,58,64`](../uhd/fpga/usrp3/top/b300/ip/ddr3_32bit/mig_xc7k325tfbg676-1.prj#L46) — `MT41K256M16XX-125`, 32-bit bus, custom high-temp part
- [`fpga/usrp3/top/b300/b310.sv:64,394,937,952-955,1162-1168`](../uhd/fpga/usrp3/top/b300/b310.sv#L64) — DRAM width, CPLD reload, VCXO select, GPS PPS, XADC OT
- [`fpga/usrp3/top/b300/constraints/b310.xdc:181`](../uhd/fpga/usrp3/top/b300/constraints/b310.xdc#L181) — `EXT_PPS_IN`; `:21-22` — `EXT_REFCLK`; `:182-185,563-574` — `PPS_OUT[3:0]` (LVCMOS33, DRIVE 16 — FPGA outputs, not counted as coax)
- [`host/lib/usrp/b300/b300_regs.hpp:21-25,151-152`](../uhd/host/lib/usrp/b300/b300_regs.hpp#L21-L25) — PIDs; INA231 @0x40, TMP468 @0x4A
- [`host/lib/usrp/b300/b300_clock_ctrl.cpp:12`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.cpp#L12), [`b300_clock_ctrl.hpp:12,43`](../uhd/host/lib/usrp/b300/b300_clock_ctrl.hpp#L12) — LMK04832, LMK05318
- [`host/lib/usrp/b300/b300_radio_control.cpp:202-228,353-382`](../uhd/host/lib/usrp/b300/b300_radio_control.cpp#L202-L228) — antennas; 100 MHz bandwidth
- [`host/lib/usrp/b300/b300_image_loader.cpp:45-70`](../uhd/host/lib/usrp/b300/b300_image_loader.cpp#L45-L70) — flash geometry, user image at `0x2000000`
- [`host/lib/usrp/b300/b300_gps_control.cpp:11,129-174`](../uhd/host/lib/usrp/b300/b300_gps_control.cpp#L11) — u-blox, UBX TP1 configuration
- [`host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp:49`](../uhd/host/lib/include/uhdlib/usrp/common/adrv9032_manager.hpp#L49) — 350 MHz–7.225 GHz
- [`host/lib/usrp/common/adrv9032_ctrl.cpp:159,246-252`](../uhd/host/lib/usrp/common/adrv9032_ctrl.cpp#L159) — ADRV channels 0 and 4 of 8
- [`host/include/uhd/rfnoc/core/b310_bsp.yml:15,27`](../uhd/host/include/uhd/rfnoc/core/b310_bsp.yml#L15) — PCIe Gen2 ×4
- [`host/lib/usrp/b200/b200_impl.cpp:435`](../uhd/host/lib/usrp/b200/b200_impl.cpp#L435) — B2xx GPSDO capability gate
- [`host/lib/usrp/b200/b200_iface.cpp:490-503`](../uhd/host/lib/usrp/b200/b200_iface.cpp#L490-L503) — B210 bitstream uploaded over USB each boot
- [`host/docs/devices/usrp_b200.dox:340-455`](../uhd/host/docs/devices/usrp_b200.dox#L340-L455) — B210 connector inventory
- [`host/docs/devices/usrp_b3xx.dox:18,26-28,40-41`](../uhd/host/docs/devices/usrp_b3xx.dox#L18) — UHD's B310 documentation page, new in `v4.11.0.0-rc2` (2026-08-26): the "Industrial-Grade" FPGA wording, the three NI part numbers, and the one-board-three-forms statement; `:11,55` — the four `PPS_OUT` copies and the reference output leave on the back-panel SYNC mini-HDMI (§5a); `:270-276` — the multi-device sync cable and the `791010-01` accessory, added in `v4.11.0.0` (2026-09-08) (§3, §5a)
- [`replay.rpt:8`](../shipped/b3xx_b310_fpga_default-g881f19d/usrp_b310_fpga_replay.rpt#L8), [`replay-rc2.rpt:8`](../shipped/b3xx_b310_fpga_default-g05443d3/usrp_b310_fpga_replay.rpt#L8), [`replay-rc1.rpt:8`](../shipped/b3xx_b310_fpga_default-gc20e60a/usrp_b310_fpga_replay.rpt#L8) — the device string of the shipped FPGA build, in the `uhd-881f19d` package at the pin and in the `uhd-05443d3` and `uhd-c20e60a` packages that preceded it (§4b)
- `host/docs/res/b310_{oem,pcie}.png` — the product renders the board outline of §6 is measured from

**Vendor / product pages**

- USRP B210 kit — https://www.ettus.com/all-products/ub210-kit/
- USRP X310 kit — https://www.ettus.com/all-products/x310-kit/
- USRP X410 — https://www.ettus.com/all-products/usrp-x410/
- USRP N310 — https://www.ettus.com/all-products/usrp-n310/
- USRP N320 — https://www.ettus.com/all-products/usrp-n320/
- USRP E320 — https://www.ettus.com/all-products/usrp-e320/
- Ettus bus-series category (no B310 present) — https://www.ettus.com/product-categories/usrp-bus-series/
- Selecting a USRP Device (no B310 present) — https://kb.ettus.com/Selecting_a_USRP_Device
- B200/B210/B200mini/B205mini KB (RF part names, schematic policy) — https://kb.ettus.com/B200/B210/B200mini/B205mini
- X300/X310 KB — https://kb.ettus.com/X300/X310
- UHD releases — https://github.com/EttusResearch/uhd/releases
- Digi-Key USRP B200mini highlight — https://www.digikey.com/en/product-highlight/d/digilent/ettus-usrp-b200mini-radio
- Nuand bladeRF 2.0 micro xA9 — https://www.nuand.com/product/bladerf-xa9/
- rtl-sdr.com HackRF vs bladeRF vs USRP (B210 ~2015 price) — https://www.rtl-sdr.com/hackrf-vs-bladerf-vs-usrp/

**Component pricing** — every distributor URL cited inline in §4b. Primary sources: Digi-Key,
Newark, Arrow, LCSC, Mouser, Intel ARK, TI.com, analog.com.

**PCB cost guidance**

- https://www.bestpcbs.com/blog/2025/06/pcb-board-price-how-much-does-a-pcb-board-cost/
- https://www.raypcb.com/pcb-cost-per-square-inch/

**Corporate context**

- Emerson–NI acquisition completion — https://ir.emerson.com/news-events/press-releases/detail/74/emerson-to-advance-global-automation-leadership-through-acquisition-of-ni
- NI-USRP driver support scope — https://knowledge.ni.com/KnowledgeArticleDetails?id=kA0VU0000004NPR0A2&l=en-US
- Spartan-6 lifecycle extension — https://www.microchipusa.com/industry-news/amd-discontinuing-older-fpgas · https://www.opalkelly.com/supply-chain-update-spartan-6-edition/
- MAX-M10S Data sheet, UBX-20035208 R08 (ROM SPG 5.10 firmware, p. 2) — https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf (accessed 2026-08-27)
- u-blox F9 TIM 2.24 Interface description, UBXDOC-963802114-13046 R02 — https://content.u-blox.com/sites/default/files/documents/u-blox-F9-TIM-2.24_InterfaceDescription_UBXDOC-963802114-13046.pdf (accessed 2026-08-27)
- u-blox F10 TIM 3.01 Interface description, UBX-23003447 R02 — https://content.u-blox.com/sites/default/files/documents/u-blox-F10-TIM-3.01_InterfaceDescription_UBX-23003447.pdf (accessed 2026-08-27)
- u-blox M10 SPG 5.10 Interface description, UBX-21035062 R03 — https://content.u-blox.com/sites/default/files/u-blox-M10-SPG-5.10_InterfaceDescription_UBX-21035062.pdf (accessed 2026-08-27)
