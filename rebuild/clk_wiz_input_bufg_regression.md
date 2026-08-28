# Clocking Wizard v6.0 input-path BUFG regression (2021.1 → 2026.1)

Research note, 2026-08-22, produced by an Opus research agent (web + local diff of the two
installed Vivado versions) for the B310 Vivado 2026.1 port. Tags: VERIFIED = page/file read,
UNVERIFIED = search snippet only, INFERRED = author's conclusion.

## What changed

- VERIFIED (local): `clk_wiz_v6_0` core revision map from
  `/opt/Xilinx/2026.1/Vivado/data/ip/xilinx/clk_wiz_v6_0/doc/clk_wiz_v6_0_changelog.txt`:
  2020.1→Rev 5, 2021.1→8, 2021.2→9, 2022.1→10, 2022.2→11, 2023.1→12, 2023.2→13, 2024.1→14,
  2024.2→15, 2025.1→16, 2025.2→17, 2025.2.1→18, 2026.1→19.
- VERIFIED (local): `diff` of `ttcl/input_buf_v.ttcl` 2020.1→2026.1 shows exactly one change —
  an added `BUFG clkin1_bufg1` in the `Differential_clock_capable_pin` branch (CLKIN1 only).
- VERIFIED (local): `input_buf_vhd.ttcl` is byte-identical between 2020.1 and 2026.1 — the VHDL
  generator still emits IBUFDS→CLKIN1 with no BUFG. The CLKIN2 differential branch and the
  CLKIN1 single-ended clock-capable branch also have no BUFG. Verilog-only, CLKIN1-only.
- VERIFIED: no changelog entry ever mentions it (Revs 10–13: "Bug Fix: CR Fixes"; 14 packaging;
  16/18 catalog taxonomy; 17 "Updated for 2025.2"). PG065's revision history ends 2022-04-20:
  https://docs.amd.com/r/en-US/pg065-clk-wiz/Revision-History
- VERIFIED (GitHub-vendored copy at coreRevision 17, 2025.2, already has the BUFG):
  https://github.com/martinhovorka/rustos/blob/master/hardware/ip_cores/clk_wiz_v6_0/ttcl/input_buf_v.ttcl
- INFERRED: introduced between Rev 9 and Rev 17; the "(c) 2017-2018, 2023 AMD" header on
  affected generated files points at Rev 12 (2023.1) or Rev 13 (2023.2). Not confirmable.

## No way to suppress it

- VERIFIED (local): in the template the BUFG is unconditional inside the branch; the only
  variables the file references are `$clkin1_buf $clkin2_buf $is_v8 $is_k8 $is_plle3
  $use_inclk_switchover $mmcm_compensation $auto_*_feedback $PRIMARY_PORT $SECONDARY_PORT
  $ComponentName $u_score`; none gates the BUFG except `PRIM_SOURCE`.
- VERIFIED (local `component.xml`, and a parsed 2025.2 `.xci` with all 256 parameters): no
  input-buffer parameter exists (`USE_INPUT_BUFFER`, `CLK_IN1_BUFFER`, `USE_BUFG_IN`, … absent);
  only output-side `CLKOUTn_DRIVES`. The XGUI exposes nothing beyond the Source dropdown.
- VERIFIED: `CLOCK_BUFFER_TYPE`/`IO_BUFFER_TYPE` are inference-only properties, they do not
  remove an instantiated primitive: https://docs.amd.com/r/2023.2-English/ug912-vivado-properties/CLOCK_BUFFER_TYPE
- Caveat: with `No_buffer`/`Global_buffer` the IP's `OOC_xdc.ttcl` emits a live `create_clock`
  on the input port (commented out for clock-capable-pin sources) — only affects the IP's
  out-of-context synthesis constraints.

## Why it breaks pin-relative I/O timing (ZHOLD → BUF_IN)

- VERIFIED — UG472 v1.13, Tables 3-7/3-8, `COMPENSATION`: "BUF_IN: Indicates that the
  configuration does not match with the other compensation modes and no delay will be
  compensated. This is the case if a clock input is driven by a BUFG/BUFH/BUFR or GTX/GTH/GTP."
  Note 1: the tools "automatically select the appropriate compensation based on circuit
  topology." https://users.ece.utexas.edu/~mcdermot/arch/articles/Zynq/ug472_7Series_Clocking.pdf
- VERIFIED — UG949 "I/O Timing with MMCM ZHOLD/BUF_IN Compensation": when a BUFG is inserted
  after the CCIO, "the MMCM with ZHOLD compensation is no longer driven directly by a CCIO,
  [and] the compensation is changed to BUF_IN."
  https://docs.amd.com/r/en-US/ug949-vivado-design-methodology/I/O-Timing-with-MMCM-ZHOLD/BUF_IN-Compensation
- VERIFIED (local `xgui/clk_wiz_v6_0.tcl`, both versions): the `MMCM_COMPENSATION` tooltip
  repeats the BUF_IN rule; the IP still hard-sets ZHOLD for non-Versal (`clk_wiz_v6_0.tcl:5389,
  :9883`) regardless of `PRIM_SOURCE` — the generated RTL is internally inconsistent.
- INFERRED: Vivado re-selects BUF_IN from topology, so the IBUFDS + BUFG insertion delay lands
  uncompensated on the PLL output — the ~6 ns shift seen in the B310 build 1 (`radio_clk`
  destination clock delay 8.25 ns vs ≈1.9 ns implied by the shipped 2021.1 report).

## Other reports

None found (≈12 search phrasings; `adaptivesupport.amd.com` is a SPA that WebFetch cannot
render, so no AMD forum thread could be verified). One adjacent snippet, UNVERIFIED:
https://adaptivesupport.amd.com/s/question/0D52E00006hpL4JSAU/ — "If you are going to go to an
MMCM/PLL, you should go directly from the IBUFDS, and not through a BUFG."

## Consequence for the port

The only supported fix is `CONFIG.PRIM_SOURCE {No_buffer}` with the `IBUFDS` in user RTL
(applied on the `port-vivado-2026.1` branch: `ip/radio_clk_gen/radio_clk_gen.xci`, `b310.sv`).
The design already uses that pattern for `ref_clk_pll`. Any VHDL user of the wizard is
unaffected, which is probably why the regression has gone unreported.
