# `netlists/` — what Vivado exposes of the three encrypted B310 netlists

The B310's PCIe/DMA host interface, JESD204B core and CPLD link ship only as encrypted
binary EDIF (`XlxV18EB`) paired with port-only VHDL stubs (note 04 §5). The `.edf`
payloads themselves are **not** in this bundle (policy: `uhd/fpga/usrp3/top/b300/netlists/EXCLUDED-NETLISTS.md`
records their hashes). What *is* here is what Vivado prints after `read_edif` +
`link_design`: **module and instance names, and resource counts** — no ports, no
parameter values, no connectivity, no RTL.

| File | Produced by | Contents |
|---|---|---|
| `<netlist>.hier.txt` | Vivado 2020.1, `xc7z030fbg676-1` (mechanics run), 2026-08-22 | `get_cells -hierarchical` instance → module map, depth 2 |
| `<netlist>.hier_util.rpt` | same run | `report_utilization -hierarchical -hierarchical_depth 2` |
| `<netlist>.util.rpt` | Vivado 2026.1 build 6511674, **`xc7k325tfbg676-1`** (the real part), 2026-08-22 | `report_utilization` (flat: primitives, GT, clocking) |
| `b310_g2x4_host_interface.refnames.uniq.txt` | derived here from the 5,234-line `refnames.txt` dump | unique module names with their parameter-elaboration counts; trim rule in its own header |
| `b310_replay_image.hier_util.rpt` | Vivado 2026.1 on the port's `build-usrp_b310_fpga_replay/post_route.dcp`, 2026-09-06 | `report_utilization -hierarchical -hierarchical_depth 2` of the **whole placed-and-routed replay image** — the netlists' real in-context cost |

The 2020.1/Zynq and 2026.1/Kintex-7 numbers for all three netlists are **identical**
(LUT, LUTRAM, SRL, FF, RAMB36, RAMB18, DSP), so the part swap in the mechanics run does
not affect any figure quoted from these files.

Provenance of the runs: the 2020.1 and 2026.1 "test 02" netlist-link runs described in
`../README.md` (read_edif + link_design of each `.edf`/`.vhd` pair, then the reports above);
the whole-image report was taken from the routed checkpoint of the `replay` build whose
`build.rpt` is `../usrp_b310_fpga_replay.rpt`. Absolute paths in the Vivado report headers
have been shortened to `<WS>/…`; the report bodies are verbatim.

The three `.edf` files are byte-identical at all three pins this bundle has used
(`1c0dfa23d`, `874c196fe` and `323d066e6`: `git diff` over
`fpga/usrp3/top/b300/netlists` between them is empty), so the four link-run dumps above
are the original 2026-08-22 runs, carried over unchanged: nothing in them can have moved.
Only the whole-image report is pin-dependent, and it was regenerated on 2026-09-06 from
the routed checkpoint of the 2026-09-05 `replay` build. In that image the three netlists
occupy 32,860 LUTs / 39,512 registers (host interface), 1,369 / 2,335 (JESD204B) and
340 / 388 (CPLD interface) of a 113,197-LUT, 175,727-register design — the host interface
alone is 29 % of its LUTs.
