<!-- Bundle note: the two ADRV9032_PROFILE_*.bin files this report decodes are NOT
redistributed here (opaque ADI payload, unstated terms); their SHA-256 sums are in
../../MANIFEST.md. Fetch b3xx_b310_fw_default-gc20e60a.zip from
https://files.ettus.com/binaries/cache/b3xx/uhd-c20e60a/ and run
`python3 decode_profile.py <profile.bin>` to reproduce. Produced 2026-08-21. Checked 2026-08-28
against the rc2 firmware package b3xx_b310_fw_default-g05443d3.zip (the one the pinned tree's
images/manifest.txt:65 names): its six members, these two profiles included, are byte-identical to
the rc1 package's (same sizes, dates and SHA-256 sums — see MANIFEST.md), so this report describes
the rc2 firmware drop as well. -->
<!-- Bundle note (2026-08-28): the vendored ADI driver this report decodes against is unchanged
between 1c0dfa23d and 874c196fe, so every uhd/ citation below is valid at the re-pinned tree. -->

# ADRV9032 profile binary decode report

Targets:

* `ADRV9032_PROFILE_122_88.bin` (6053 bytes)
* `ADRV9032_PROFILE_125.bin` (6053 bytes)

both from `b3xx_b310_fw_default-gc20e60a.zip`, decoded against the vendored ADI
driver **ADRV903X API 2.12.1.4** in
`uhd/host/lib/usrp/common/adrv903x_driver/` (bundled snapshot).
All `path:line` citations below are **relative to the UHD repo root**
the bundled `uhd/` snapshot (`../../uhd` relative to this file).

Artifacts: only `decode_profile.py` (the decoder, stdlib only; `--all-fields`,
`--sizes`, `--diff`, `--json OUT`) is bundled alongside this report. The working
files referred to below — `all_122_88.txt` / `all_125.txt` (full `--all-fields`
dumps), `diff.txt` (`--diff` output), `xcheck_122_88.md` / `xcheck_125.md`
(152-row binary-vs-JSON cross-check tables), `profile_122_88.json` (decoded
profile as JSON) and `verify_sizes.c` (a throwaway C program that `#include`s the
real headers and prints `sizeof`/`offsetof`, used to prove the layout table) —
are regenerable from the decoder plus the downloaded `.bin` files and the
bundled headers, and are not included.

Every claim is tagged **[STATED]** (read straight out of the binary, or copied
from a cited struct definition / JSON line) or **[INFERRED]** (derived by me).

---

## 0. Method and layout verification

**[STATED]** Every profile struct is wrapped in `ADI_ADRV903X_PACK_START` /
`ADI_ADRV903X_PACK_FINISH`, which on GCC/IAR expand to `_Pragma("pack(1)")` /
`_Pragma("pack()")` —
`host/lib/usrp/common/adrv903x_driver/devices/adrv903x/public/include/adi_adrv903x_platform_pack.h:28-41`.
(The private variant `ADRV903X_PACKED()` in
`.../private/include/adrv903x_platform_pack.h:22-46` is the same thing.)
So the whole `adrv903x_DeviceProfile_t` is **byte-packed: no padding anywhere,
every field offset is a plain running sum of sizes**.

**[STATED]** Byte order is the RFIC CPU's, i.e. little-endian. On a
little-endian host `adrv903x_SafeBinFileRead()` performs no swapping at all
(`.../private/src/adrv903x_binloader.c:87-90`, `ADRV903X_HTOCL(x) == (x)` at
`.../private/include/adrv903x_platform_byte_order.h:80-88`). The profile is
copied verbatim into on-chip CPU memory at `ADRV903X_PM_DEVICE_PROFILE_PTR`
(`0x020003E0`, `.../private/include/adrv903x_cpu_memory.h:146`).

**[STATED]** Cross-check of my Python layout table against the real compiler
(`gcc -I ... verify_sizes.c`; identical numbers come out of
`decode_profile.py --sizes`):

| C type | sizeof | definition |
|---|---:|---|
| `adrv903x_Version_t` | 16 | `.../public/include/adi_adrv903x_version_types.h:18-24` |
| `adrv903x_PllConfig_t` | 43 | `.../private/include/adrv903x_cpu_device_profile_types.h:202-219` |
| `adrv903x_ClkGenConfig_t` | 8 | `...device_profile_types.h:226-233` |
| `adrv903x_NcoShifter_t` | 50 | `...device_profile_types.h:240-264` |
| `adrv903x_FscConfig_t` | 19 | `...device_profile_types.h:272-287` |
| `adrv903x_RxPfirData_t` | 51 | `...device_profile_pfir_types.h:31-37` |
| `adrv903x_TxPfirData_t` | 100 | `...device_profile_pfir_types.h:41-49` |
| `adrv903x_RxConfig_t` | 224 | `...device_profile_types.h:294-326` |
| `adrv903x_TxConfig_t` | 187 | `...device_profile_types.h:334-387` |
| `adrv903x_OrxConfig_t` | 112 | `...device_profile_types.h:394-427` |
| `adrv903x_JesdFramerConfig_t` | 108 | `...device_profile_jesd_types.h:259-294` |
| `adrv903x_JesdDeframerConfig_t` | 72 | `...device_profile_jesd_types.h:298-332` |
| `adrv903x_JesdSerializerLane_t` | 8 | `...device_profile_jesd_types.h:336-344` |
| `adrv903x_JesdDeserializerLane_t` | 44 | `...device_profile_jesd_types.h:348-355` |
| `adrv903x_JesdLinkSharingConfig_t` | 43 | `...device_profile_jesd_types.h:359-372` |
| `adrv903x_JesdSettings_t` | 986 | `...device_profile_jesd_types.h:376-395` |
| `adrv903x_RadioProfile_t` | **3952** | `...device_profile_types.h:436-474` |
| `adrv903x_DeviceProfile_t` | **3952** | `...device_profile_types.h:481-484` |

### About the "about 2440 bytes" comment

**[STATED]** `.../private/include/adrv903x_cpu_device_profile_types.h:487` says

```c
#define ADRV903X_DEVICE_PROFILE_SIZE_BYTES sizeof(adrv903x_DeviceProfile_t) /* about 2440 bytes */
```

**[INFERRED]** The comment is **stale/wrong for this API version**: the real
`sizeof` is 3952, both by GCC and by summing the header field list by hand.
Three independent facts confirm 3952 is the number that matters, not 2440:

1. `3952 + 32 + 36 + 32 + 1874 + 127 = 6053` — exactly the file size, with the
   trailing block sizes coming from the serialiser in `adrv903x_binloader.c`
   (see §1).
2. The four 16-byte `STRUCT_HASH` magics that the loader `memcmp`s appear in the
   file at exactly the offsets that 3952 predicts (3952 / 3984 / 4020 / 4052 /
   5926).
3. `radioProfile.profileChecksum` at offset 3948 verifies as a CRC32 over bytes
   `0 .. 3947` (see §1.3).

Nothing in the code compares against a literal 2440; every use is `sizeof(...)`
(`.../public/src/adi_adrv903x_utilities.c:934`, `:943`, `:951`, `:977`,
`:7052`, `:7066`). There is no `static_assert` on the size anywhere in the tree.
The header's own consistency check `(ADRV903X_DEVICE_PROFILE_SIZE_BYTES & 0x3) == 0`
(`adi_adrv903x_utilities.c:943`) holds for 3952 (and the `reserved[8]` filler at
`...device_profile_types.h:472` is commented "adjust so Device profile size is
multiple of 4 bytes").

---

## 1. File container format

### 1.1 What `adi_adrv903x_InitDataExtract()` expects

**[STATED]** `.../public/src/adi_adrv903x_utilities.c:6980-7090`:

* it `fopen`s the profile, seeks to EOF, takes the size;
* **if `size == sizeof(adrv903x_DeviceProfile_t)`** → returns
  `ADI_ADRV903X_EXTRACT_INIT_DATA_LEGACY_PROFILE_BIN`, leaving `init` /
  `postMcsInit` untouched (`:7052-7056`);
* **otherwise** it calls
  `adrv903x_LoadBinFile(device, fp, apiVer, fwVer, streamVer, init, postMcsInit, fileOffset = sizeof(adrv903x_DeviceProfile_t))`
  (`:7066`) and returns `ADI_ADRV903X_EXTRACT_INIT_DATA_POPULATED` (`:7073`).

Enum values: `ADI_ADRV903X_EXTRACT_INIT_DATA_NOT_POPULATED = 0x00`,
`..._POPULATED = 0x02`, `..._LEGACY_PROFILE_BIN = 0x04`
(`.../public/include/adi_adrv903x_utilities_types.h:62-70`).
`adi_adrv903x_CpuProfileBinaryInfo_t` is just a `uint8_t filePath[]`
(`adi_adrv903x_utilities_types.h:99-102`).

**[STATED]** `adrv903x_LoadBinFile()` (`.../private/src/adrv903x_binloader.c:335-427`)
seeks to `fileOffset` and then reads, in order:
`adrv903x_LoadVersionFromBin` (API version, `:391`),
`adrv903x_LoadFwVersionFromBin` (`:398`),
`adrv903x_LoadVersionFromBin` again (stream version, `:405`),
`adrv903x_LoadInitStructFromBin` (`:412`),
`adrv903x_LoadPostMcsInitStructFromBin` (`:419`).

**[STATED]** Each of those five blocks starts with a hard-coded 16-byte
`STRUCT_HASH` that the loader `memcmp`s and rejects on mismatch:

| Block | magic (hex) | cited at |
|---|---|---|
| `adrv903x_Version_t` (used for API **and** stream version) | `D1E9DC16 3B189FFD 95B9E624 3913F7CC` | `adrv903x_binloader.c:99` |
| `adi_adrv903x_CpuFwVersion_t` | `8DDA34E4 46715DC8 A40800C0 2D59322B` | `adrv903x_binloader.c:133` |
| `adi_adrv903x_Init_t` | `460CA404 A4356A03 47E4DC6E 9F5D959D` | `adrv903x_binloader.c:169` |
| `adi_adrv903x_PostMcsInit_t` | `ACB74F9A F25ED296 DDA8A875 ACDBA4F2` | `adrv903x_binloader.c:288` |

Note the trailing blocks are **not** memory images of the C structs — they are a
hand-rolled field-by-field serialisation (each `SAFE_READ` reads exactly
`min(elementSize*count, sizeof(field))` bytes, `adrv903x_binloader.c:20-26`,
`:71-93`). My decoder reproduces that byte stream one `SAFE_READ` at a time.

### 1.2 Measured layout of the 6053-byte files

**[STATED]** Identical for both files; every magic verified (`decode_profile.py`):

| Offset | Size | End | Block | Type | Magic |
|---:|---:|---:|---|---|---|
| 0 | 3952 | 3952 | Device profile | `adrv903x_DeviceProfile_t` | (none) |
| 3952 | 16+16 = 32 | 3984 | API version | `adrv903x_Version_t` | hash OK |
| 3984 | 16+20 = 36 | 4020 | CPU FW version | `adi_adrv903x_CpuFwVersion_t` | hash OK |
| 4020 | 16+16 = 32 | 4052 | Stream version | `adrv903x_Version_t` | hash OK |
| 4052 | 16+1858 = 1874 | 5926 | `adi_adrv903x_Init_t` | serialised, `binloader.c:194-279` | hash OK |
| 5926 | 16+111 = 127 | 6053 | `adi_adrv903x_PostMcsInit_t` | serialised, `binloader.c:310-330` | hash OK |
| | **6053** | | | | **matches file size exactly** |

So both files are **POPULATED** profiles, not LEGACY.

**[STATED]** Embedded versions (identical in both files):
API `2.12.1.4`, CPU FW `2.12.1.4` (`cpuFwBuildType = 0` =
`ADI_ADRV903X_CPU_FW_BUILD_RELEASE`,
`.../public/include/adi_adrv903x_cpu_fw_rev_info_types.h:23-28`), stream
`2.12.1.4`. `radioProfile.deviceProfileVersion` (offset 0) is also `2.12.1.4` —
i.e. the profile was generated for exactly the API version vendored here, which
is why the layout matches.

**[STATED]** The profile references **no** external file names. The only ASCII
strings in either binary are `ADRV9032BBPZ-2T1` (`radioProfile.productId`,
offset 3904) and `DeviceCpuMemDump.bin`
(`init.cpuMemDump.filePath`, offset 4072). It does **not** reference
`ADRV9032_FW.bin` or `ADRV9032_STREAM_*.bin`; those paths are supplied
separately by UHD in `adi_adrv903x_TrxFileInfo_t`
(`host/lib/usrp/common/adrv9032_ctrl.cpp:153-157`).

**[STATED]** How the profile block reaches the chip: `adi_adrv903x_CpuProfileWrite()`
is fed in 1024-byte chunks and the **last chunk is truncated to
`ADRV903X_DEVICE_PROFILE_SIZE_BYTES`**, i.e. the trailing Init/PostMcsInit
blocks are deliberately *not* written to the CPU
(`.../public/src/adi_adrv903x_utilities.c:951`, `:974-984`;
chunk size 1024 at `.../public/include/adi_adrv903x_user.h:33`).

### 1.3 Version fields, checksums, CRC

**[STATED]** The only checksum in the container is
`adrv903x_RadioProfile_t.profileChecksum`, `uint32_t` at **offset 3948**
(`...device_profile_types.h:473`: *"Checksum of the entire profile excluding ADC
profiles, Using the CRC32 algorithm"*).

**[STATED]** The CRC engine is `adrv903x_Crc32ForChunk()`
(`.../private/src/adrv903x_cpu.c:1318-1381`): nibble-at-a-time, table
`LUT_CRC32[16]`, polynomial `0x04C11DB7`, MSB-first, **no** input/output
reflection, **no** final XOR, seed 0, and `finalCrc != 0` appends four zero
bytes.

**[STATED]** Verified — both files' stored checksums reproduce exactly as
`crc32_adi(bytes[0 .. 3947], seed = 0, final = true)`:

| File | stored `profileChecksum` | recomputed | verdict |
|---|---|---|---|
| `ADRV9032_PROFILE_122_88.bin` | `0x4087179D` | `0x4087179D` | **MATCH** |
| `ADRV9032_PROFILE_125.bin` | `0x5696E266` | `0x5696E266` | **MATCH** |

**[INFERRED]** The covered range is bytes `0 .. profileChecksum-1`, i.e. the
whole device profile except the checksum word itself; `reserved[8]` at 3940 *is*
included. Variants (no final flush; including a zeroed checksum word) do **not**
match, so the range and flush behaviour are pinned down unambiguously.
Nothing in the *host* API verifies this field — it is checked by the on-chip
firmware. There is **no** checksum over the trailing Init/PostMcsInit blocks;
their only integrity check is the 16-byte struct hash.

---

## 2. JESD204 parameters (decoded from the binary)

`radioProfile.jesdProfile` (`adrv903x_JesdSettings_t`) starts at **offset 2917**.
Sub-block offsets: `framer[0..2]` @ 2917 / 3025 / 3133 (108 B each),
`deframer[0..1]` @ 3241 / 3313 (72 B each), `serializerLane[0..7]` @ 3385
(8 B each), `deserializerLane[0..7]` @ 3449 (44 B each),
`linkSharingCfg[0..1]` @ 3801 (43 B each), SYSREF/misc tail @ 3887-3902.

### 2.1 Framers (JTX, device → BBIC, carries Rx data)

**[STATED]** Both profiles are identical here except `iqRate_kHz` / `laneRate_kHz`.

| Field | Framer 0 | Framer 1 | Framer 2 | struct member (`...device_profile_jesd_types.h`) |
|---|---|---|---|---|
| enabled | **yes** | no | no | `M != 0 && serializerLanesEnabled != 0` (**[INFERRED]** — there is no explicit `enable` bit) |
| `mode` (204B/204C) | **0 = 204B** | 0 | 0 | `:261` |
| `serializerLanesEnabled` | `0x03` → phys lanes **0 and 1** | 0x00 | 0x00 | `:272` |
| **L** | **2** | 0 | 0 | **[INFERRED]** popcount of `serializerLanesEnabled`; L is *not* stored as a field |
| **M** | **4** | 0 | 0 | `:266` |
| **F** | **4** (stored) | 0 | 0 | `:268`; **[INFERRED]** check `M·Np·S/(8·L) = 4·16·1/16 = 4` ✔ |
| **S** | **1** | 0 | 0 | `:270` |
| **K** | **32** (`Kminus1 = 31`) | 1 | 1 | `:267` |
| **Np** | **16** | 16 | 16 | `:269` |
| **N** | not stored | — | — | **[INFERRED]** the profile carries only `Np`; N is implied = Np = 16 |
| `subclass` | **1** | 1 | 1 | `:288` |
| `scramble` | **1 (on)** | 1 | 1 | `:271` |
| `E` | 1 | 0 | 0 | `:262`; 204C-only, don't-care in 204B mode |
| `bankId` / `deviceId` / `lane0Id` | 0 / 0 / 0 | 0/0/0 | 0/0/0 | `:263-265` |
| `lmfcOffset` | **0** (`[0]=0, [1]=0`) | 0 | 0 | `:273-275` (bits[7:0] and bits[18:8] of PhaseAdjust) |
| `newSysref` | **0x02** | 0x00 | 0x00 | `:276` |
| `syncbInSPIMode` / `syncbInSelect` / `syncbInLvdsMode` / `syncbInLvdsPnInvert` | 0 / 0 / **1 (LVDS)** / 0 | 0/3/0/0 | 0/3/0/0 | `:277-282` |
| `laneXbar` | `[0, 1, 255×6]` | all 255 | all 255 | `:283` |
| `iqRate_kHz` | **122880** / **125000** | 0 | 0 | `:286` |
| `laneRate_kHz` | **4915200** / **5000000** | 0 | 0 | `:287` |
| `convClockMode` | 0 (`ADRV903X_JESD_NO_RESAMPLE_FIR`, `:237`) | 0 | 0 | `:289` |

**SYSREF bitfield decode of `newSysref = 0x02`** (macros at
`...device_profile_jesd_types.h:243-256`) **[STATED]**:
`sysrefForRelink = 0`, **`sysrefForStartup = 1`**, `nShotCount = 0`,
`nShotEnable = 0`, `ignoreWhenLinked = 0`. So a single SYSREF is required at
link bring-up, none on relink, N-shot disabled.

**Lane crossbar / physical lanes [STATED]**: `laneXbar = [0, 1, 255, 255, 255, 255, 255, 255]`
→ physical serializer lane 0 carries logical lane 0, physical lane 1 carries
logical lane 1; lanes 2-7 unused (255).

**Sample crossbar [STATED]** — `sampleXBar[0..3] = [16, 17, 0, 1]`, remaining 60
entries `0x80` (unused). The framer array is indexed by **converter number**
(cf. `.../public/src/adi_adrv903x_datainterface.c:1057`, which indexes
`adcCrossbar.AdcSampleXbar[converter]`), and the value is an
`adrv903x_JesdFramerSampleXbarSelect_e` (`...jesd_types.h:103-175`):

* converter 0 ← `RX4_BAND_0_DATA_I` (16)
* converter 1 ← `RX4_BAND_0_DATA_Q` (17)
* converter 2 ← `RX0_BAND_0_DATA_I` (0)
* converter 3 ← `RX0_BAND_0_DATA_Q` (1)

### 2.2 Deframers (JRX, BBIC → device, carries Tx data)

| Field | Deframer 0 | Deframer 1 | struct member |
|---|---|---|---|
| enabled | **yes** | no | `M != 0 && deserializerLanesEnabled != 0` **[INFERRED]** |
| `mode` | **0 = 204B** | 0 | `:300` |
| `deserializerLanesEnabled` | `0x03` → phys lanes **0 and 1** | 0x00 | `:311` |
| **L** | **2** | 0 | **[INFERRED]** popcount |
| **M** | **4** | 0 | `:305` |
| **F** | **4** (stored) | 0 | `:307`; **[INFERRED]** `4·16·1/(8·2) = 4` ✔ |
| **S** | **1** | 0 | `:309` |
| **K** | **32** (`Kminus1 = 31`) | 1 | `:306` |
| **Np** | **16** | 16 | `:308` |
| `subclass` | **1** | 1 | `:325` |
| `scramble` | **0 (off)** | 1 | `:310` |
| `E` | 1 | 0 | `:301` (204C-only) |
| `bankId` / `deviceId` / `lane0Id` | 0 / 0 / 0 | 0/0/0 | `:302-304` |
| `lmfcOffset` | **0** | 0 | `:312-314` |
| `newSysref` | **0x02** → forStartup=1, all else 0 | 0x00 | `:315` |
| `syncbOutSelect` / `LvdsMode` / `LvdsPnInvert` / `CmosDriveLevel` | 0 / **1 (LVDS)** / 0 / 0 | 3/0/0/0 | `:316-319` |
| `laneXbar` | `[0, 1, 255×6]` | all 255 | `:320` |
| `iqRate_kHz` | **122880** / **125000** | 0 | `:323` |
| `laneRate_kHz` | **4915200** / **5000000** | 0 | `:324` |
| `convClockMode` | 0 | 0 | `:326` |
| `interleavingEnabled` | 0 | 0 | `:330` |

**Sample crossbar [STATED]** — `sampleXBar[0] = 2`, `[1] = 3`, `[8] = 0`,
`[9] = 1`, all other entries `0x80`. The deframer array is indexed by
**DAC input** (`dacIdx = txChannel*2 + (0 = I, 1 = Q)`; see
`adi_adrv903x_DacSampleXbarSet/Get`,
`.../public/src/adi_adrv903x_datainterface.c:674-744` and
`.../private/src/adrv903x_datainterface.c:1795-1810`, with
`ADI_ADRV903X_NUM_DAC_SAMPLE_XBAR = 16`,
`.../public/include/adi_adrv903x_datainterface_types.h:53`) and the value is the
deframer output / converter number (`adi_adrv903x_DacSampleXbarSel_e`,
`adi_adrv903x_datainterface_types.h:158-179`):

* `TX0_I` ← converter 2, `TX0_Q` ← converter 3
* `TX4_I` ← converter 0, `TX4_Q` ← converter 1

### 2.3 SERDES lane settings

**[STATED]** `serializerLane[0..7]` (`...jesd_types.h:336-344`) — **all eight
lanes are all-zero**: `serAmplitude = 0`, `serPreEmphasis = 0`,
`serPostEmphasis = 0`, `serInvertLanePolarity = 0`, `bitRepeatLog2 = 0`.
(0 dB pre-/post-emphasis, `ADRV903X_JESD_DRIVE_SWING_VTT_100` amplitude,
per the enums at `...jesd_types.h:208-233`.)

**[STATED]** `deserializerLane[0..7]` (`...jesd_types.h:348-355`):

| lane | highBoost | invertPolarity | bitSplitLog2 | cpuId | configOption[0..4] |
|---|---:|---:|---:|---:|---|
| 0 | 51 | 0 | 0 | **0** | 168036352, 14156153, 47841753, 0, 0 |
| 1 | 0 | 0 | 0 | **1** | all 0 |
| 2 | 0 | 0 | 0 | 255 | all 0 |
| 3 | 77 | 0 | 0 | 255 | 151072768, 71569218, 1064173677, 980562545, 4228 |
| 4-7 | 0 | 0 | 0 | 255 | all 0 |

`cpuId = 255` means "not used" (`...jesd_types.h:353`); it maps a lane to CPU0/1
for the SERDES cal (`.../public/src/adi_adrv903x_utilities.c:1332-1336`).
**[INFERRED]** The non-zero `highBoost`/`configOption` on lane 3 is odd given
only lanes 0-1 are enabled — it is simply carried through verbatim from
`deser_lane_cfg[3]` in the source JSON (which has the same values), so it is a
quirk of the input JSON, not a decode error.

**[STATED]** Link sharing: `linkSharingCfg[0]` and `[1]` are entirely zero →
`linkSharingEnabled = 0` on both switchers.

### 2.4 SYSREF / device-clock tail of `adrv903x_JesdSettings_t`

**[STATED]** (offsets 3887-3902, `...jesd_types.h:383-394`), identical in both files:

| Field | Offset | Value |
|---|---:|---:|
| `jrxAuxSysrefMode` | 3887 | 1 |
| `jrxAuxSysrefClkDivideRatio` | 3888 | 3 |
| `jrxAuxSysrefK` | 3889 | 32 |
| `jrxAuxSysrefDevClkRatio` | 3891 | 1 |
| `jtxAuxSysrefMode` | 3892 | 1 |
| `jtxAuxSysrefClkDivideRatio` | 3893 | 3 |
| `jtxAuxSysrefK` | 3894 | 32 |
| `jtxAuxSysrefDevClkRatio` | 3896 | 1 |
| `rxdesQhfrate` | 3897 | 0 |
| `txserTxPathClkDiv` | 3898 | 2 |
| `devClkKminus1` | 3899 | 31 (→ devClkK = 32) |

**[INFERRED]** `devClkK = 32` and `jrx/jtxAuxSysrefK = 32` equal the JESD
`K = 32`, i.e. the LMFC/multiframe period is 32 frames = 32 device-clock
periods — consistent with subclass-1 deterministic latency at
F = 4, S = 1 (one frame per sample per device clock).

### 2.5 Lane rate derivation

**[INFERRED]** The applicable `fs` is the **converter/IQ sample rate per channel**,
which for these profiles equals the device clock: 122.88 MSPS for
`ADRV9032_PROFILE_122_88.bin` and 125 MSPS for `ADRV9032_PROFILE_125.bin`
(`rxConfig[0].rxOutputRate_kHz`, `txduc[0].tinClockFreq_kHz`, and both
`framer[0].iqRate_kHz` / `deframer[0].iqRate_kHz` all carry that number).

The standard JESD204B relation is
`laneRate = M · Np · (10/8) · f_frame / L` where `f_frame = fs / S`.
With **S = 1** this is identical to the `M·Np·S·fs·(10/8)/L` form in the brief.

| Profile | fs | M | Np | S | L | computed lane rate | stored `laneRate_kHz` |
|---|---:|---:|---:|---:|---:|---:|---:|
| 122.88 (framer 0 & deframer 0) | 122.88 MHz | 4 | 16 | 1 | 2 | **4 915 200 kHz = 4.9152 Gbps** | 4 915 200 ✔ |
| 125 (framer 0 & deframer 0) | 125 MHz | 4 | 16 | 1 | 2 | **5 000 000 kHz = 5.0 Gbps** | 5 000 000 ✔ |

Rx and Tx use the same numbers (symmetric 2×2 link).

**[INFERRED]** SERDES clocking: `serdesPll.vcoFreqHz` = 9 830 400 000 Hz
(122.88 profile) / 10 000 000 000 Hz (125 profile) = exactly **2 × lane rate**;
`loDiv = 8`, `div2 = 1`. There are no per-lane rate dividers in the profile
beyond `bitRepeatLog2`/`bitSplitLog2` (both 0 = 1:1) and
`txserTxPathClkDiv = 2` / `rxdesQhfrate = 0`.

---

## 3. Clock settings

**[STATED]** `adrv903x_RadioProfile_t` head (`...device_profile_types.h:436-458`):

| Field | Offset | 122.88 profile | 125 profile |
|---|---:|---:|---:|
| `deviceProfileVersion` | 0 | 2.12.1.4 | 2.12.1.4 |
| `hsDigFreq_kHz` | 16 | **983 040** (983.04 MHz) | **1 000 000** (1.0 GHz) |
| `deviceClkFreq_kHz` | 20 | **122 880** | **125 000** |
| `deviceClkScaledFreq_kHz` | 24 | 122 880 | 125 000 |
| `refClkFreq_kHz` | 28 | 30 720 | 31 250 |
| `armClkFreq_kHz` | 32 | 491 520 | 500 000 |
| `padDiv` | 36 | 1 | 1 |
| `armClkDiv` | 37 | 1 | 1 |
| `armClkDivDevClk` | 38 | 0 | 0 |
| `hsDigDiv` | 39 | 1 | 1 |
| `ncoGoldenClkDiv` | 40 | 0 | 0 |
| `clkGenSel` | 41 | 0 | 0 |
| `clkGenConfig` (div1enb/div3enb/intDiv/clkDiv) | 42 | 0/0/1/1 | 0/0/1/1 |
| `loPhaseSync` | 50 | 0 | 0 |

**[STATED]** PLLs (`adrv903x_PllConfig_t`, `...device_profile_types.h:202-219`):

| PLL | offset | `vcoFreqHz` (122.88 / 125) | `freqHz` | `loDiv` | `div2` | `refClock_kHz` | `refClkDiv` | `selInternalExt` | other |
|---|---:|---|---|---:|---:|---:|---:|---:|---|
| `clkPll` | 51 | **11 796 480 000 / 12 000 000 000** | 0 | 2 | 0 | 122 880 / 125 000 | 1 | 0 | `phaseMargin = 60`, `loopBandwidth = 500000`, `iBleedEnb = 1` |
| `rf0Pll` | 94 | 13 000 000 000 (both) | 13 000 000 000 | 1 | 0 | 122 880 / 125 000 | 1 | 1 (internal) | — |
| `rf1Pll` | 137 | 12 200 000 000 (both) | 12 200 000 000 | 1 | 0 | 122 880 / 125 000 | 1 | 1 (internal) | — |
| `serdesPll` | 2874 | **9 830 400 000 / 10 000 000 000** | 0 | 8 | 1 | 122 880 / 125 000 | 1 | 0 | — |

**[INFERRED]** Derived relationships (all exact for both profiles):

* `hsDigFreq = clkPll.vcoFreqHz / 12`  (11.79648 GHz/12 = 983.04 MHz; 12 GHz/12 = 1 GHz)
* `armClkFreq = hsDigFreq / 2` (`armClkDiv = 1`)
* `refClkFreq_kHz = deviceClkFreq_kHz / 4`
* Rx/ORx `adcClockRate = clkPll.vcoFreqHz / 4` = 2 949 120 / 3 000 000 kHz
* `hsDigFreq = adcClockRate / 3`
* `serdesPll.vcoFreqHz = 2 × JESD lane rate`
* **Rx LO** = `rf0Pll.freqHz / 2` = 13 GHz/2 = **6.5 GHz** (matches JSON `rx_lo_frequency_in_kHz = 6500000`); the `/2` is the quadrature divider — `rf0` is wired to Rx because `rf0MuxEastRx = rf0MuxWestRx = 1` and `rf0MuxEastTx = rf0MuxWestTx = 0` (offsets 180-183).
* **Tx LO** = `rf1Pll.freqHz / 2` = 12.2 GHz/2 = **6.1 GHz** (matches JSON `tx_lo_frequency_in_kHz = 6100000` with `use_LO1 = true`).
* `clkGenSel = 0` = ClkPLL selected (not SERDES PLL) for the digital clock tree
  (`...device_profile_types.h:449`).

---

## 4. RX / TX / ORx channel profiles

### 4.1 Which channels are enabled

**[STATED]** `radioProfile.chanConfig` (offset 184) = **`0x00031111`** in both
profiles. Decoded with the masks at `...device_profile_types.h:23-34`
(`TX = 0x000000FF >> 0`, `RX = 0x0000FF00 >> 8`, `ORX = 0x00030000 >> 16`):

* **Tx mask `0x11` → Tx0 and Tx4 enabled**
* **Rx mask `0x11` → Rx0 and Rx4 enabled**
* **ORx mask `0x3` → ORx0 and ORx1 enabled**

`radioProfile.chanAssign` (offset 188) = `[0, 255, 255, 255, 0, 255, 255, 255]`
→ channels 0 and 4 both use **profile index 0** of `rxConfig[]`/`txConfig[]`;
255 = channel disabled (`.../public/src/adi_adrv903x_utilities.c:1361-1364`).
`rxTxCpuConfig` (2640) = all zeros (all channels on CPU0);
`orxCpuConfig` (2872) = `[0, 1]`.
`productId` = `ADRV9032BBPZ-2T1`, `pid = 22`,
`featureMask = 12 00 00 00 EE 00 00 00 EE 00 00 00 00 00 00 00`.

**[INFERRED]** This is the expected 2×2 configuration for a B310: two Rx and two
Tx radio chains, using the "east"/"west" channel-0 and channel-4 slices of the
8-channel ADRV9032.

Only `rxConfig[0]`, `txConfig[0]`, `orxConfig[0]`, `orxConfig[1]`,
`txPfirBank[0]` and `txPfirBank[4]` carry data; the other array entries are
entirely zero (except a few 1-valued `enable` bytes in unused PFIR banks).

### 4.2 Rx profile 0 (`rxConfig[0]` @ offset 196)

**[STATED]**

| Field | Offset | 122.88 | 125 |
|---|---:|---:|---:|
| `ibw_kHz` (RF bandwidth) | 196 | **100 000** | **100 000** |
| `ibwCenterFreq_kHz` | 200 | 6 500 000 | 6 500 000 |
| `tia1dB_Bw_kHz` / `tia3dB_Bw_kHz` | 204 / 208 | 100 000 / 200 000 | 100 000 / 200 000 |
| `adcClockRate_kHz` | 212 | **2 949 120** | **3 000 000** |
| `iQRate_kHz` (at RxQEC) | 216 | 491 520 | 500 000 |
| `rxOutputRate_kHz` | 220 | **122 880** | **125 000** |
| `pfirOutputRate_kHz` | 224 | 491 520 | 500 000 |
| `routRate_kHz` | 228 | 122 880 | 125 000 |
| `totalDecimation` | 232 | **24** | **24** |
| `dpFilterSel` | 333 | 1 | 1 |
| `hb2Enable` | 335 | 1 | 1 |
| clk divs rin/agc/dcOffset/fir1In/fir2In/hb2In/hb2Out/rout | 336-347 | 0/1/**0**/0/0/1/1/3 | 0/1/**1**/0/0/1/1/3 |
| `rxHb2OutClk_kHz` | 343 | 491 520 | 500 000 |
| `loLeafDiv` / `clkdiv1p5enable` / `clkdiv1p3enable` | 407-409 | 1 / 0 / 0 | 1 / 0 / 0 |

**Decimation chain [STATED + INFERRED]:** `totalDecimation = 24` from the
2.94912 GHz ADC to the 122.88 MSPS output. Split point: `iQRate_kHz` /
`pfirOutputRate_kHz` = 491.52 MHz = ADC/6 (fixed front-end decimate-by-6), then
`rxddc[0].totalDecimation = 4` (491.52 → 122.88 MSPS) via
`hb1Enable = 1`, `hb2Enable = 1`, `hb3Enable = 0` (two halfbands, 2×2 = 4).
`6 × 4 = 24` ✔ (the ×6 split is **[INFERRED]** from the rate ratios; only the
totals and the per-stage enables are stored).

**NCO / DDC bands [STATED]:** `rxddc[0]` (`adrv903x_NcoShifter_t` @ 233):
`ncoEnabled = 0`, `ncoFreqin_kHz = 0`, `ncoFtw = 0`, `rxBandEnb = 1`,
`resampleMode = 0`, `rfCenterFreq_kHz = 6 500 000`, `instBw_kHz = 100 000`,
`inputSigBw_kHz = 0`, `rxGainDelay = 32`,
clock dividers `hb3/hb2/hb1 OutputClkDiv = 1/2/3`, `DpClkDiv = 1/2/3`.
`rxddc[1]` (@ 283) is entirely zero → **band 1 is disabled**
(`rxBandEnb = 0`), i.e. single-band Rx.

**PFIR [STATED]:** `rxPfirBank` @ 348 — `enable = 1`, `gain = 3`
(`ADRV903X_PFIR_GAIN_PLUS_6_DB`, `...device_profile_pfir_types.h:27`),
`sym = 0`, 24 taps:

* 122.88: `[0, 1, -2, 5, -10, 19, -35, 65, -135, 366, -1992, 19821, -1992, 366, -135, 65, -35, 19, -10, 5, -2, 1, 0, 0]`
* 125: `[0, 1, -2, 5, -10, 19, -36, 67, -139, 374, -2050, 19925, -2050, 374, -139, 67, -36, 19, -10, 5, -2, 1, 0, 0]`

**[INFERRED]** Symmetric linear-phase FIR running at `pfirOutputRate_kHz`
(491.52 / 500 MHz). `rxConfig[1..3].rxPfirBank.enable` is also 1 but all 24 taps
are zero — unused profiles.

### 4.3 Tx profile 0 (`txConfig[0]` @ offset 1092)

**[STATED]**

| Field | Offset | 122.88 | 125 |
|---|---:|---:|---:|
| `ibw_kHz` (RF bandwidth) | 1092 | **100 000** | **100 000** |
| `ibwCenterFreq_kHz` | 1096 | 6 100 000 | 6 100 000 |
| `butterFilter_kHz` (TxBBF) | 1100 | 300 000 | 300 000 |
| `txDacRate_kHz` | 1104 | **1 474 560** | **1 500 000** |
| `txOutputRate_kHz` (datapath out) | 1108 | **2 949 120** | **3 000 000** |
| `txduc[0].tinClockFreq_kHz` (input IQ rate) | 1129 | **122 880** | **125 000** |
| `txduc[0].totalDecimation` (= interpolation) | 1113 | 4 | 4 |
| `txduc[0].hb1/hb2/hb3Enable` | 1133-1135 | 1 / 1 / 0 | 1 / 1 / 0 |
| `txduc[0].ncoEnabled` / `ncoFreqin_kHz` / `ncoFtw` | 1112-1128 | 0 / 0 / 0 | 0 / 0 / 0 |
| `txduc[0].rfCenterFreq_kHz` / `instBw_kHz` / `inputSigBw_kHz` | 1145-1156 | 6 100 000 / 100 000 / 100 000 | same |
| `txFir1Enable` / `txFir2Enable` / `txFir3Enable` / `txInt3Enable` | 1162-1165 | 1 / 0 / 0 / **1** | same |
| `txPfirClkDiv` / `txPfirClk_kHz` | 1166 / 1167 | 1 / **491 520** | 1 / **500 000** |
| `txDacClkDiv` | 1171 | 10 | 10 |
| clk divs tout/fir2Out/fir1In/fir2In/fir1Out/atten | 1172-1177 | 0/0/1/1/1/1 | same |
| `lpbkHb1OutClkDiv` / `lpbkHb1OutRate_kHz` / `lpbkHb1enb` | 1178-1183 | 1 / 589 824 / 1 | 1 / 600 000 / 1 |
| `lpbkAdcClkRate_kHz` | 1209 | 1 179 648 | 1 200 000 |
| `txClkGenConfig` / `lpbkClkGenConfig` (clkDiv) | 1216 / 1224 | 3 / 4 | 3 / 4 |
| `fscConfig` (lb n/d/w, tx n/d/w, rx n/d/w, fastClk, slowClk) | 1238-1256 | 3/0/0, 1/1/0, 1/1/0, **983 040**, **983 040** | 3/0/0, 1/1/0, 1/1/0, **1 000 000**, **1 000 000** |
| `maxTxSynBw_kHz` | 1263 | **432 537** | **440 000** |
| `maxTxInstBw_kHz` | 1267 | **333 334** | **339 085** |
| `maxTxTestToneBw_kHz` | 1271 | 432 537 | 440 000 |
| `txAttenDelay` | 1275 | 50 | 50 |
| `lowNoiseModeEnb` | 1276 | **1** | **1** |
| `dacPowerDownDiv_i/_q`, `dacPowerUpDiv_i/_q` | 1259-1262 | 0/0/9/9 | **1/1**/9/9 |
| `loLeafDiv` / `quadDiv` | 1257 / 1258 | 1 / 2 | 1 / 2 |

**Interpolation chain [STATED + INFERRED]:** input 122.88 MSPS →
`txduc[0]` interpolates ×4 (`hb1`+`hb2`) to `txPfirClk_kHz` = 491.52 MHz →
further ×6 to `txOutputRate_kHz` = 2.94912 GHz, with `txInt3Enable = 1`
(interpolate-by-3) and `txFir1Enable = 1` supplying the ×3 and ×2
(**[INFERRED]** — the profile stores only the enables and the resulting rates).
`txDacRate_kHz` = 1.47456 GHz = `txOutputRate/2` **[STATED]**.
The Tx NCO/DUC is **not** used (`ncoEnabled = 0`, `ncoFtw = 0`) —
frequency translation is done by the RF LO only.

**Tx PFIR [STATED]:** `txPfirBank[0]` @ 1840 and `txPfirBank[4]` @ 2240
(the two enabled Tx channels) are the only populated banks;
`enable = 1`, `sym = 0`,
`gain = 2` (`ADRV903X_PFIR_GAIN_0_DB`) in the 122.88 profile and
`gain = 3` (`ADRV903X_PFIR_GAIN_PLUS_6_DB`) in the 125 profile,
24 I taps and 24 Q taps, Q = −I. First taps:

* 122.88 I: `[42, -83, 149, -243, 372, -552, 806, -1181, 1781, -2901, 5953, -32734, -5409, 2107, -1534, 1113, ...]`
* 125 I: `[21, -41, 73, -119, 183, -271, 396, -580, 877, -1432, 2955, -16470, -2541, 982, -731, 535, ...]`

**[INFERRED]** The 125 coefficients are ≈ half the 122.88 ones, which is exactly
compensated by the +6 dB PFIR gain setting — i.e. the same filter response with
one more bit of headroom (the 122.88 centre tap −32734 is at the int16 rail).
`txPfirBank[1..3]` and `[5..7]` have `enable = 1` but all-zero coefficients.

### 4.4 ORx profiles (`orxConfig[0]` @ 2648, `orxConfig[1]` @ 2760)

**[STATED]** Both ORx profiles are byte-identical to each other within a file:

| Field | 122.88 | 125 |
|---|---:|---:|
| `sbw_kHz` (synthesis BW) | **432 537** | **440 000** |
| `sbwCenterFreq_kHz` | 0 | 0 |
| `adcClockRate_kHz` | 2 949 120 | 3 000 000 |
| `iQRate_kHz` | **491 520** | **500 000** |
| `orxOutputRate_kHz` | **491 520** | **500 000** |
| `orxRinClockRate_kHz` | 491 520 | 500 000 |
| `orxHb2OutRate_kHz` | 983 040 | 1 000 000 |
| `orxHb1OutRate_kHz` | 491 520 | 500 000 |
| `totalDecimation` | **6** | **6** |
| `dec3Enable` / `stageMode` / `fir2Enable` / `fir1Enable` / `hb2Enable` / `hb1Enable` / `rinEnable` | 1 / 1 / 0 / 0 / 0 / 1 / 1 | same |
| `orxAdcOutNcoFreq_kHz`, `orxDpNcoFreq_khz`, both 4-entry NCO arrays | 0 | 0 |
| `orxLolPathDelayHb2Out[4]`, `orxLolPathDelayHb1Out[4]` | 0 | 0 |

**[INFERRED]** ORx runs at 4× the Rx/Tx IQ rate (491.52 vs 122.88 MSPS), total
decimation 6 from the shared 2.94912 GHz ADC clock, via decimate-by-3
(`dec3Enable = 1`) then HB1 (`hb1Enable = 1`). No ORx NCO is programmed. Neither
ORx is routed into a framer (all `framer[0].sampleXBar` ORx slots are `0x80`), so
ORx is available for internal cals only in this configuration.

### 4.5 Embedded `adi_adrv903x_Init_t` / `adi_adrv903x_PostMcsInit_t`

**[STATED]** Byte-identical between the two profiles.

`Init` (block @ 4052): `allowSpiStreaming = 1`, `allowAhbAutoIncrement = 1`,
`allowAhbSpiFifoMode = 1`, `DevClkOnChipTermResEn = 0`,
`cpuMemDump.filePath = "DeviceCpuMemDump.bin"`.
All 10 `rxChannelCfg[]`: `formatSelect = 0`
(`ADI_ADRV903X_GAIN_COMPENSATION_DISABLED`,
`.../public/include/adi_adrv903x_rx_types.h:89`), `intSampleResolution = 2`,
`intParity = 2`, `rxGainIndexInit = 255`, everything else 0.
All 8 `txChannelCfg[]` are zero. All 4 UARTs `enable = 0`
(`pinSelect = 9, 10, 11, 12`).
`gpIntPreInit` masks all `0x0000FFFFFFFFFFFF`.

`PostMcsInit` (block @ 5926):
`txEnableMode = rxEnableMode = orxEnableMode = 0` (SPI mode,
`.../public/include/adi_adrv903x_radioctrl_types.h:37`, `:47`);
`txChannelMask = rxChannelMask = 17 (0x11)`, `orxChannelMask = 768 (0x300)`;
`radioCtrlTxRxEnPinSel = 255`, `radioCtrlTxRxEnCfgSel = 5`;
`txEnMapping = [16,0,0,0,1,0,0,0]`, `rxEnMapping = [0,16,0,0,0,1,0,0]`,
both Alt mappings zero; `gpIntPostInit` masks all `0x0000FFFFFFFFFFFF`;
`initCals.calMask = 0x4EFE`, `rxChannelMask = txChannelMask = 17`,
`orxChannelMask = 3`, `warmBoot = 0`.

**[INFERRED]** `calMask = 0x4EFE` decoded against
`adi_adrv903x_InitCalibrations_e` (`.../public/include/adi_adrv903x_cals_types.h:41-60`):
**enabled** = RX_DC_OFFSET, ADC_RX, ADC_ORX, ADC_TXLB, TXDAC, TXBBF,
TXLB_PATH_DLY, HRM, TXQEC, TXLOL, TXLB_FILTER;
**disabled** = TX_ATTEN_CAL (0x100), **SERDES (0x1000)**, TXRX_PHASE (0x20000),
RXSPUR (0x40000). Notably the SERDES init calibration is *not* run.

---

## 5. Diff between the two profiles

**[STATED]** `decode_profile.py --diff` (full output in `diff.txt`):
**278 differing bytes out of 6053, in 92 runs — every one of them inside the
device-profile block (offsets 16 … 3951).** The five trailing blocks
(API/FW/stream versions, `Init`, `PostMcsInit`, offsets 3952-6052) are
**byte-identical**.

Decoded field differences (A = 122.88, B = 125):

| Offset | Field | A | B |
|---:|---|---:|---:|
| 16 | `hsDigFreq_kHz` | 983 040 | 1 000 000 |
| 20 | `deviceClkFreq_kHz` | 122 880 | 125 000 |
| 24 | `deviceClkScaledFreq_kHz` | 122 880 | 125 000 |
| 28 | `refClkFreq_kHz` | 30 720 | 31 250 |
| 32 | `armClkFreq_kHz` | 491 520 | 500 000 |
| 59 | `clkPll.vcoFreqHz` | 11 796 480 000 | 12 000 000 000 |
| 86 / 129 / 172 / 2909 | `clkPll/rf0Pll/rf1Pll/serdesPll.refClock_kHz` | 122 880 | 125 000 |
| 212 | `rxConfig[0].adcClockRate_kHz` | 2 949 120 | 3 000 000 |
| 216 | `rxConfig[0].iQRate_kHz` | 491 520 | 500 000 |
| 220 | `rxConfig[0].rxOutputRate_kHz` | 122 880 | 125 000 |
| 224 | `rxConfig[0].pfirOutputRate_kHz` | 491 520 | 500 000 |
| 228 | `rxConfig[0].routRate_kHz` | 122 880 | 125 000 |
| **338** | `rxConfig[0].rxDcOffsetDiv` | **0** | **1** |
| 343 | `rxConfig[0].rxHb2OutClk_kHz` | 491 520 | 500 000 |
| 351 | `rxConfig[0].rxPfirBank.pfirCoef[24]` | see §4.2 | see §4.2 |
| 1104 | `txConfig[0].txDacRate_kHz` | 1 474 560 | 1 500 000 |
| 1108 | `txConfig[0].txOutputRate_kHz` | 2 949 120 | 3 000 000 |
| 1129 | `txConfig[0].txduc[0].tinClockFreq_kHz` | 122 880 | 125 000 |
| 1167 | `txConfig[0].txPfirClk_kHz` | 491 520 | 500 000 |
| 1179 | `txConfig[0].lpbkHb1OutRate_kHz` | 589 824 | 600 000 |
| 1209 | `txConfig[0].lpbkAdcClkRate_kHz` | 1 179 648 | 1 200 000 |
| 1249 / 1253 | `txConfig[0].fscConfig.fastClk_kHz / slowClk_kHz` | 983 040 | 1 000 000 |
| **1259 / 1260** | `txConfig[0].dacPowerDownDiv_i / _q` | **0 / 0** | **1 / 1** |
| 1263 | `txConfig[0].maxTxSynBw_kHz` | 432 537 | 440 000 |
| 1267 | `txConfig[0].maxTxInstBw_kHz` | 333 334 | 339 085 |
| 1271 | `txConfig[0].maxTxTestToneBw_kHz` | 432 537 | 440 000 |
| **1841 / 2241** | `txPfirBank[0].gain` / `txPfirBank[4].gain` | **2 (0 dB)** | **3 (+6 dB)** |
| 1844 / 1892 / 2244 / 2292 | `txPfirBank[0]/[4].pfirCoefI/Q` | see §4.3 | see §4.3 |
| 2648 / 2760 | `orxConfig[0]/[1].sbw_kHz` | 432 537 | 440 000 |
| 2656 … 2789 | ORx `adcClockRate/iQRate/orxOutputRate/orxRinClockRate/orxHb2OutRate/orxHb1OutRate` | 2 949 120 / 491 520 / 491 520 / 491 520 / 983 040 / 491 520 | 3 000 000 / 500 000 / 500 000 / 500 000 / 1 000 000 / 500 000 |
| 2882 | `serdesPll.vcoFreqHz` | 9 830 400 000 | 10 000 000 000 |
| 3010 | `jesdProfile.framer[0].iqRate_kHz` | 122 880 | 125 000 |
| 3014 | `jesdProfile.framer[0].laneRate_kHz` | 4 915 200 | 5 000 000 |
| 3301 | `jesdProfile.deframer[0].iqRate_kHz` | 122 880 | 125 000 |
| 3305 | `jesdProfile.deframer[0].laneRate_kHz` | 4 915 200 | 5 000 000 |
| 3948 | `profileChecksum` | 0x4087179D | 0x5696E266 |

**[INFERRED]** Summary: the two profiles are the **same radio configuration
re-timed for a different device clock** (122.88 MHz vs 125 MHz, a ratio of
125/122.88 = 1.01725…). Every rate scales by that factor. The **JESD204 link
structure is completely unchanged** (L/M/F/S/K/Np/subclass/scramble/crossbars all
identical) — only `iqRate_kHz`/`laneRate_kHz` move. The only *non-rate*
differences are four small settings: `rxDcOffsetDiv` 0→1,
`dacPowerDownDiv_i/_q` 0→1, and the Tx PFIR gain 0 dB→+6 dB with correspondingly
halved coefficients. The RF bandwidths (`ibw_kHz = 100 000`) and LO frequencies
are identical.

The corresponding JSON inputs differ in exactly the same places
(`DeviceClk_kHz`/`RefA_kHz`/`Vcxo_kHz`/`FpgaDeviceClk_kHz`,
`rx_band0_output_sample_rate_in_kHz`, `tx_band0_input_sample_rate_in_kHz`,
`orx_output_rate_in_kHz`, `dev_clock_in_kHz` — 8 scalars total; nothing else).

---

## 6. Cross-check: decoded binary vs configurator JSON

Generated by `crosscheck_json.py`; full 152-row tables in `xcheck_122_88.md` and
`xcheck_125.md`. **152 rows, 147 agree, 5 flagged — identically for both
profiles.** Condensed:

| Parameter | JSON | Binary | Verdict |
|---|---|---|---|
| Device clock (kHz) | `clockSetting.DeviceClk_kHz` = 122880 / 125000 | `deviceClkFreq_kHz` = 122880 / 125000 | OK |
| Device clock (kHz) | `MiscInput.dev_clock_in_kHz` | `deviceClkScaledFreq_kHz` | OK |
| CLKPLL ref (kHz) | `clockSetting.RefA_kHz` | `clkPll.refClock_kHz` | OK |
| Rx LO (kHz) | `rx_lo_frequency_in_kHz` = 6500000 | `rf0Pll.freqHz/2` = 6500000 | OK |
| Tx LO (kHz) | `tx_lo_frequency_in_kHz` = 6100000 | `rf1Pll.freqHz/2` = 6100000 | OK |
| Framer0 M / Np / S / K / subclass / scramble | 4 / 16 / 1 / 32 / 1 / true | 4 / 16 / 1 / 32 / 1 / 1 | OK |
| Framer0 L | `framer_L` = 2 | popcount(`serializerLanesEnabled` = 0x03) = 2 | OK |
| Framer0 F | derived `M·Np·S/(8L)` = 4 | stored `F` = 4 | OK |
| Framer0 204C | `enable204C` = false | `mode` = 0 | OK |
| Framer0 bankId / deviceId / lane0Id / lmfc_offset | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | OK |
| Framer0 sysref forRelink / forStartup / nShotCount / nShotEnable / ignoreWhenLinked | 0/1/0/0/0 | `newSysref = 0x02` → 0/1/0/0/0 | OK |
| Framer0 syncbIn SPIMode / Select / LvdsMode / PnInvert | 0/0/1/0 | 0/0/1/0 | OK |
| Framer0 sample xbar[0:4] | `[16,17,0,1]` | `[16,17,0,1]` | OK |
| Framer0 iqRate / laneRate | 122880 / derived 4915200 | 122880 / 4915200 | OK |
| **Framer0 E** | `framer_E` = **0** | `E` = **1** | **MISMATCH** (204C-only field, don't-care in 204B mode; the generator emits 1) |
| **Framer0 lane xbar** | `[255]*8` | `[0,1,255,255,255,255,255,255]` | **MISMATCH** (JSON 255 = "auto"; the generator resolved it) |
| Framers 1 & 2 M / L | 0 / 0 | 0 / 0 | OK |
| Deframer0 M / Np / S / K / subclass | 4 / 16 / 1 / 32 / 1 | 4 / 16 / 1 / 32 / 1 | OK |
| Deframer0 L | 2 | popcount(`deserializerLanesEnabled` = 0x03) = 2 | OK |
| Deframer0 F | derived 4 | stored 4 | OK |
| **Deframer0 scramble** | `deframer_scramble` = **false** | `scramble` = **0** | OK (asymmetric with the framer by design) |
| Deframer0 204C / bankId / deviceId / lane0Id / lmfc_offset | 0/0/0/0/0 | 0/0/0/0/0 | OK |
| Deframer0 sysref bits, syncbOut Select / LvdsMode / PnInvert / CmosDriveLevel | 0/1/0/0/0, 0/1/0/0 | same | OK |
| Deframer0 sample xbar[0:16] | `[2,3,128×6,0,1,128×6]` | identical | OK |
| Deframer0 iqRate / laneRate | 122880 / derived 4915200 | 122880 / 4915200 | OK |
| **Deframer0 E** | **0** | **1** | **MISMATCH** (same don't-care as the framer) |
| **Deframer0 lane xbar** | `[255]*8` | `[0,1,255×6]` | **MISMATCH** (same auto→resolved) |
| Deframer1 M | 0 | 0 | OK |
| Ser lanes 0-7 amplitude / preEmph / postEmph / invertPolarity (32 rows) | all 0 | all 0 | OK |
| Des lanes 0-7 highBoost / invertPolarity / configOption[1..10] (24 rows) | as in JSON | identical | OK |
| Link sharing 0 / 1 enabled | false / false | 0 / 0 | OK |
| Rx0 output sample rate | 122880 / 125000 | `rxOutputRate_kHz` | OK |
| Rx0 signal BW | 100000 | `ibw_kHz` and `rxddc[0].instBw_kHz` | OK |
| Rx0 RF center | 6500000 | `ibwCenterFreq_kHz` | OK |
| Rx0 band1 | `rx_band1_output_sample_rate_in_kHz` = 0 | `rxddc[1].rxBandEnb` = 0 | OK |
| **Rx0 PFIR** | `pfir_mode` = **0** | `rxPfirBank.enable` = **1** | **MISMATCH** (not comparable: `pfir_mode = 0` selects the *default/auto* filter, and the generator then emits an enabled, populated PFIR bank) |
| Tx0 input sample rate | 122880 / 125000 | `txduc[0].tinClockFreq_kHz` | OK |
| Tx0 signal BW / synthesis BW | 100000 / (6150000−6050000) = 100000 | `ibw_kHz` = 100000 | OK |
| Tx0 RF center | 6100000 | `ibwCenterFreq_kHz` | OK |
| Tx0 low-noise mode | true | `lowNoiseModeEnb` = 1 | OK |
| Tx/Rx channel assign | `txrx_channel_assign` = 17 | `chanConfig & 0xFF` = 0x11 = 17 | OK |
| ORx0 / ORx1 enabled | true / true | `chanConfig` bits 16, 17 | OK |
| ORx0 / ORx1 output rate | 491520 / 500000 | `orxConfig[].orxOutputRate_kHz` | OK |
| Part number | `ADRV9032BBPZ-2T1` | `productId` = `ADRV9032BBPZ-2T1` | OK |
| External LO0 / LO1 | false / false | `rf0Pll/rf1Pll.selInternalExt` = 1 (internal) | OK |
| Init: allowSpiStreaming, cpuMemDump path, rx0 rxGainIndexInit | 1, `DeviceCpuMemDump.bin`, 255 | identical | OK |
| PostMcs: calMask, tx/rx/orx channel masks, txEnMapping, rxEnMapping, TxRxEnPinSel, gpInt0 lowerMask | 20222, 17/17/768, `[16,0,0,0,1,0,0,0]`, `[0,16,0,0,0,1,0,0]`, 255, 281474976710655 | identical | OK |

**Verdict [INFERRED]:** binary and JSON agree on **every** JESD204 and clock
parameter that is directly comparable. The three distinct flagged items are all
benign: `E` (a 204C-only field the generator defaults to 1 while the JSON says 0
— irrelevant because `mode = 204B`), `lane_xbar` (JSON's 255 = "let the tool
assign"; the binary carries the resolved `[0,1,…]`), and `pfir_mode` (a filter
*selector* in the JSON, not an enable flag). None indicates a decode error or a
real configuration discrepancy.

---

## 7. What could not be decoded / remains uncertain

1. **The "about 2440 bytes" comment** (`...device_profile_types.h:487`) is
   simply wrong for API 2.12.1.4; the real size is 3952. **Checked against a public
   ADI release, 2026-08-23**: the identical comment appears verbatim in ADI's public
   ADRV904x API 2.10.0.4 (`drivers/iio/adc/adrv904x/devices/adrv904x/private/include/
   adrv904x_cpu_device_profile_types.h:773`, in `analogdevicesinc/linux` branch
   `koror_dev`, commit `706bc3ef5`, 2025-01-16), where the struct is larger still —
   it adds an `adrv904x_DfeProfile_t` and a second checksum. So the comment predates
   2025-01 and has never been correct in any obtainable release. No changelog exists
   in either tree, and ADI's software package is behind a MyAnalog login, so the
   version at which 2440 *was* right remains undeterminable. This has no functional
   effect because every code path uses `sizeof()`.
2. **`L` is never stored.** For both framers and deframers I derive it as the
   popcount of `serializerLanesEnabled` / `deserializerLanesEnabled`. That is
   what the API itself does with those bytes
   (`.../public/src/adi_adrv903x_utilities.c:1299`, `:1306`), but there is no
   literal `L` field to read.
3. **`N` (converter resolution before packing) is not stored** — only `Np`.
   `N = 16` is an assumption from `Np = 16` with no bit-packing fields present.
4. **No explicit framer/deframer "enabled" flag.** I infer enablement from
   `M != 0 && laneEnableMask != 0`. Framers 1/2 and deframer 1 have `Np = 16`
   and `subclass = 1` left over as defaults even though they are disabled.
5. **`E = 1` on both the framer and the deframer** while JSON says 0. Since
   `mode = 0` (204B), `E` (blocks per multiblock) has no meaning. I cannot tell
   from the tree whether the FW ignores it or whether the generator's default
   differs from the JSON field; the driver never reads `E`.
6. **`sbwCenterFreq_kHz = 0` for both ORx profiles** — a zero centre frequency
   is presumably "follow the paired Tx LO", but nothing in the vendored tree
   states that.
7. **`featureMask` (16 bytes @ 3924) = `12 00 00 00 EE 00 00 00 EE 00 00 00 00 00 00 00`,
   decoded 2026-08-23 against the vendored API.**
   Not opaque: `adi_adrv903x_DeviceCapabilityGet()`
   (`host/lib/usrp/common/adrv903x_driver/devices/adrv903x/public/src/adi_adrv903x_core.c:1548`)
   reads exactly these bytes as a 5-field device-capability record (bytes 5-15 unused by any code
   in the tree): byte[0]/[1] = inverted 8-bit serializer/deserializer lane-capability masks
   (`:1678,1681`); byte[2]/[3] = inverted 8-bit TX/RX channel-capability masks plus popcount
   (`:1683-1713`); byte[4] = 2-bit ORx-capability count/mask (bits 0-1) plus internal/external LO
   masks at bit-shifts 2 and 4 (`:1715-1733`). For the shipped B310 profile this decodes to:
   serializer lanes {0,2,3,5,6,7} capable (lanes 1,4 not), deserializer all 8 capable, 8/8
   TX and RX capable, 1 ORx capable, `loMask=0`. This function is registered in the API's
   multi-version dispatch table (`adi_adrv903x_ver_redirect.c:88,466`) but is **not called**
   anywhere in UHD's B310 driver (`host/lib/usrp/common/adrv9032_*.cpp`), so it documents ADI's
   own meaning of the field rather than something the B310 host stack currently exercises.
   **Still open**: byte[8] duplicates byte[4]'s value (`0xEE`) in the shipped profile, but no code
   anywhere in the tree reads index 8 — coincidence or an undocumented second use is unresolved.
   The values read as *silicon capability* (8/8 TX and RX "capable" although the profile only
   configures channels 0 and 4) rather than *this profile's active configuration* — consistent
   with one shared capability mask across the ADRV9030/32/44/49 family — but that reading is
   **INFERRED**, not stated anywhere in the tree.
   **Corroborated 2026-08-23 against a second ADI release**: ADI's public ADRV904x API
   2.10.0.4 (`analogdevicesinc/linux` branch `koror_dev`,
   `drivers/iio/adc/adrv904x/devices/adrv904x/public/src/adi_adrv904x_core.c:1794-1856`)
   contains the same function with the same decode, character for character — the same
   `^ 0xFF` lane and channel masks, the same `^ 0x03` ORx mask, and the same
   `INTERNAL_LO_DISABLE_POSITION = 2U` / `EXTERNAL_LO_DISABLE_POSITION = 4U` shifts.
   Bytes 5-15 are read by no code in the public drop either, so byte[8] duplicating
   byte[4] is not explained by anything ADI publishes.
8. **`pid = 22` (offset 3903)** is the silicon's eFuse product ID, and it is undecoded in every
   source examined — but the field next to it is now fully accounted for.
   `adi_adrv903x_DeviceCapabilityGet()`
   (`.../public/src/adi_adrv903x_core.c:1606-1670`) switches on the value returned by
   `adi_adrv903x_ProductIdGet()` (`:1485`, which polls
   `adrv903x_Core_EfuseProductIdReady_BfGet()` up to 30 times and then reads the eFuse
   product-ID bitfield), with the comment *"PID=0 for the EX an XX open feature products,
   other PID value have not filled in document"* and six cases: `0` (open-feature parts),
   `69` (9044-NB), `70` (9044-WB), `71`/`72`/`73` (AD80538/AD80539, 9049). Each case sets max
   Tx/Rx/ORx bandwidth, RF frequency range and max instantaneous bandwidth. **22 falls through
   `default:`**, leaving every capability field zero — one more reason UHD never calls the
   function. ADI's public ADRV904x API 2.10.0.4 has the identical six cases
   (`adi_adrv904x_core.c:1727-1790`); ADI's documentation table for the field is an empty
   `| TBD | TBD |` in both drops (`.../public/include/adi_adrv903x_core.h:510-512`); and
   **UG-2278 Rev. B contains no product-ID table at all** (207 pp. searched for "product id",
   "efuse", "TBD"), so nothing public fills it in.
   What the profile *does* state is the pairing: `productId[20]` at offset 3904 holds the
   NUL-padded ASCII string **`ADRV9032BBPZ-2T1`**, identical in both shipped profiles and
   matching `part_num` in the generator JSON
   (`.../images/122_88MHzPalmaSettings.json:225`). That string is a real ADI orderable model:
   the ADRV9032R Data Sheet Rev. A Ordering Guide (p. 163) lists `ADRV9032BBPZ-2T1` and
   `ADRV9032BBPZRL-2T1` (tape-and-reel), both **−40°C to +110°C**, both "506-Ball Ball Grid
   Array, Thermally Enhanced [BGA_ED]", package option `BP-506-1`, with the single footnote
   "Z = RoHS Compliant Part". So `BB` is the package family, `P` its variant, `Z` RoHS and `RL`
   reel — while **`-2T1` carries no footnote and appears nowhere in UG-2278**, and it is shared
   with the external-LO model `ADRV9032RBBPZ-2T1` (data sheet p. 1). The B310 uses the non-`R`
   part.
   (Data sheet: https://www.analog.com/media/en/technical-documentation/data-sheets/adrv9032r.pdf,
   downloaded 2026-08-23, not redistributed with this bundle.)
9. **`deserializerLane[].configOption[10]`** is documented only as "For future
   use" (`...jesd_types.h:354`). The values on lanes 0 and 3 are copied verbatim
   from the JSON `deser_lane_cfg[].configOption1..10`; I cannot interpret them.
   Related oddity: lane 3 carries non-zero `highBoost`/`configOption` even though
   only lanes 0-1 are enabled — present in the JSON too, so it is an input quirk.
10. **`jrx/jtxAuxSysrefMode`, `...ClkDivideRatio`, `...K`, `...DevClkRatio`,
    `devClkKminus1`, `rxdesQhfrate`, `txserTxPathClkDiv`** are decoded but
    **never consumed by the host driver** (only `rxdesQhfrate` is copied out, at
    `adi_adrv903x_utilities.c:1291`). Their exact meaning is on-chip-FW-internal;
    the K = 32 / devClkK = 32 correspondence in §2.4 is my inference.
11. **The decimation/interpolation split between the fixed front-end stages and
    the DDC/DUC** is inferred from rate ratios (ADC/6 then DDC ×4 on Rx; DUC ×4
    then ×6 on Tx). The profile stores the *rates* and per-stage *enables* and
    *clock dividers*, not an explicit stage-by-stage decimation list.
12. **`hsDigFreq = clkPll.vcoFreqHz / 12`, `adcClockRate = VCO / 4`,
    `refClkFreq = deviceClk / 4`, `LO = rfPll.freqHz / 2`,
    `serdesPll.vcoFreqHz = 2 × laneRate`** are all arithmetic inferences that
    hold exactly for both profiles; the profile does not store those divider
    chains explicitly, and `hsDigDiv = 1` / `loDiv` / `ncoGoldenClkDiv` do not by
    themselves reproduce the ratios.
13. **`clkPll.freqHz` and `serdesPll.freqHz` are 0** while `vcoFreqHz` is
    populated. I read that as "output frequency not applicable / derived", but
    the header does not say so.
14. **The trailing Init/PostMcsInit blocks have no checksum**, only the 16-byte
    struct hash, so their integrity cannot be verified beyond the magic.
15. **`reserved` fields throughout** are all zero and are decoded but obviously
    uninterpretable.
