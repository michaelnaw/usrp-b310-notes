# Encrypted netlists deliberately left out of this snapshot

The three encrypted EDIF netlists that live here in the upstream tree
(`fpga/usrp3/top/b300/netlists/`, commit `1c0dfa23d`) were excluded to keep
the bundle small and to avoid redistributing opaque vendor IP whose terms are
unstated. The VHDL wrappers (`*.vhd`) next to this file *are* included.

| File | Size (bytes) | SHA-256 |
|---|---|---|
| `b310_g2x4_host_interface.edf` | 5,494,312 | `c828bf68a7f227491bd8f4efb4878cb40c0a815248a25b54446c02abad7944f7` |
| `b310_jesd204b.edf` | 340,528 | `ecb51cbe8c70c482acb0c8272e50c542786f4749d0954aacb7dd7940923130dd` |
| `cpld_interface_wrapper.edf` | 54,176 | `607077e75679d5ba822218e9b52f14c56f546df05a742547bb356b033ec3ecb9` |

Get them from the upstream UHD repository at the same commit if you need to
rebuild the bitfile.
