#!/usr/bin/env python3
"""
decode_profile.py -- Decode an ADI ADRV903x/ADRV9032 CPU profile binary
(e.g. ADRV9032_PROFILE_122_88.bin) against the C struct definitions shipped
in the UHD-vendored ADI driver (ADRV903X API 2.12.1.4).

Everything below is transcribed *from the headers*; every struct carries the
`path:line` citation of its definition, relative to the UHD repo root
(the bundled `uhd/` snapshot, i.e. `../../uhd` relative to this file).

Key facts established from the driver source
--------------------------------------------
* Container parsing is defined by
      host/lib/usrp/common/adrv903x_driver/devices/adrv903x/public/src/adi_adrv903x_utilities.c:6980
        adi_adrv903x_InitDataExtract()
  which, when the file is *larger* than sizeof(adrv903x_DeviceProfile_t),
  calls
      host/lib/usrp/common/adrv903x_driver/devices/adrv903x/private/src/adrv903x_binloader.c:335
        adrv903x_LoadBinFile(..., fileOffset = sizeof(adrv903x_DeviceProfile_t))
  and reports ADI_ADRV903X_EXTRACT_INIT_DATA_POPULATED
  (adi_adrv903x_utilities.c:7073).  If the file size is *exactly*
  sizeof(adrv903x_DeviceProfile_t) it reports
  ADI_ADRV903X_EXTRACT_INIT_DATA_LEGACY_PROFILE_BIN (adi_adrv903x_utilities.c:7054).
* Every profile struct is wrapped in ADI_ADRV903X_PACK_START /
  ADI_ADRV903X_PACK_FINISH, which expand to `#pragma pack(1)` / `#pragma pack()`
  (devices/adrv903x/public/include/adi_adrv903x_platform_pack.h:30-31).
  => byte-packed, no padding anywhere.
* Byte order is the RFIC CPU's, i.e. little-endian; on a little-endian host
  adrv903x_SafeBinFileRead() does no swapping at all
  (adrv903x_binloader.c:87-90, adrv903x_platform_byte_order.h:80-88).
"""

import argparse
import json
import os
import struct
import sys

# ---------------------------------------------------------------------------
# Primitive types
# ---------------------------------------------------------------------------
PRIM = {
    'u8':  ('<B', 1), 'i8':  ('<b', 1),
    'u16': ('<H', 2), 'i16': ('<h', 2),
    'u32': ('<I', 4), 'i32': ('<i', 4),
    'u64': ('<Q', 8), 'i64': ('<q', 8),
}

# ---------------------------------------------------------------------------
# Struct definitions, transcribed from the driver headers.
# Each entry:  name -> (citation, [ (fieldname, type, count), ... ])
# `count` == None means a scalar; an int means a C array of that many elements.
# ---------------------------------------------------------------------------
D = 'host/lib/usrp/common/adrv903x_driver/devices/adrv903x'
H_PROF = D + '/private/include/adrv903x_cpu_device_profile_types.h'
H_JESD = D + '/private/include/adrv903x_cpu_device_profile_jesd_types.h'
H_PFIR = D + '/private/include/adrv903x_cpu_device_profile_pfir_types.h'
H_VER = D + '/public/include/adi_adrv903x_version_types.h'
C_BIN = D + '/private/src/adrv903x_binloader.c'

STRUCTS = {}


def S(name, citation, fields):
    STRUCTS[name] = (citation, fields)


S('adrv903x_Version_t', H_VER + ':18-24', [
    ('majorVer', 'u32', None),
    ('minorVer', 'u32', None),
    ('maintenanceVer', 'u32', None),
    ('buildVer', 'u32', None),
])

S('adrv903x_PllConfig_t', H_PROF + ':202-219', [
    ('freqHz', 'u64', None),
    ('vcoFreqHz', 'u64', None),
    ('loDiv', 'u8', None),
    ('divRange', 'u8', None),
    ('div2', 'u8', None),
    ('extLoInFreqHz', 'u64', None),
    ('extLoOutDiv', 'u8', None),
    ('selInternalExt', 'u8', None),
    ('power', 'u8', None),
    ('phaseMargin', 'u8', None),
    ('loopBandwidth', 'u32', None),
    ('refClock_kHz', 'u32', None),
    ('refClkDiv', 'u8', None),
    ('iBleedEnb', 'u8', None),
    ('reserved', 'u8', 2),
])

S('adrv903x_ClkGenConfig_t', H_PROF + ':226-233', [
    ('div1enb', 'u8', None),
    ('div3enb', 'u8', None),
    ('intDiv', 'u8', None),
    ('clkDiv', 'u8', None),
    ('reserved', 'u8', 4),
])

S('adrv903x_NcoShifter_t', H_PROF + ':240-264', [
    ('ncoEnabled', 'u8', None),
    ('totalDecimation', 'u32', None),
    ('ncoFreqin_kHz', 'i32', None),
    ('ncoFtw', 'i64', None),
    ('tinClockFreq_kHz', 'u32', None),
    ('hb3Enable', 'u8', None),
    ('hb2Enable', 'u8', None),
    ('hb1Enable', 'u8', None),
    ('hb3OutputClkDiv', 'u8', None),
    ('hb2OutputClkDiv', 'u8', None),
    ('hb1OutputClkDiv', 'u8', None),
    ('hb3DpClkDiv', 'u8', None),
    ('hb2DpClkDiv', 'u8', None),
    ('hb1DpClkDiv', 'u8', None),
    ('tinClkDiv', 'u8', None),
    ('rxBandEnb', 'u8', None),
    ('resampleMode', 'u8', None),
    ('rfCenterFreq_kHz', 'u32', None),
    ('instBw_kHz', 'u32', None),
    ('inputSigBw_kHz', 'u32', None),
    ('rxGainDelay', 'u8', None),
    ('reserved', 'u8', 4),
])

S('adrv903x_FscConfig_t', H_PROF + ':272-287', [
    ('lbn', 'u8', None), ('lbd', 'u8', None), ('lbw', 'u8', None),
    ('txn', 'u8', None), ('txd', 'u8', None), ('txw', 'u8', None),
    ('rxn', 'u8', None), ('rxd', 'u8', None), ('rxw', 'u8', None),
    ('fastClkDiv', 'u8', None), ('slowClkDiv', 'u8', None),
    ('fastClk_kHz', 'u32', None), ('slowClk_kHz', 'u32', None),
])

S('adrv903x_RxPfirData_t', H_PFIR + ':31-37', [
    ('enable', 'u8', None),
    ('gain', 'u8', None),
    ('sym', 'u8', None),
    ('pfirCoef', 'i16', 24),          # ADRV903X_NUM_PFIR_COEF, H_PFIR:20
])

S('adrv903x_TxPfirData_t', H_PFIR + ':41-49', [
    ('enable', 'u8', None),
    ('gain', 'u8', None),
    ('sym', 'u8', None),
    ('reserved', 'u8', None),
    ('pfirCoefI', 'i16', 24),
    ('pfirCoefQ', 'i16', 24),
])

S('adrv903x_RxConfig_t', H_PROF + ':294-326', [
    ('ibw_kHz', 'u32', None),
    ('ibwCenterFreq_kHz', 'u32', None),
    ('tia1dB_Bw_kHz', 'u32', None),
    ('tia3dB_Bw_kHz', 'u32', None),
    ('adcClockRate_kHz', 'u32', None),
    ('iQRate_kHz', 'u32', None),
    ('rxOutputRate_kHz', 'u32', None),
    ('pfirOutputRate_kHz', 'u32', None),
    ('routRate_kHz', 'u32', None),
    ('totalDecimation', 'u8', None),
    ('rxddc', 'adrv903x_NcoShifter_t', 2),   # ADRV903X_DDC_NUM_BAND, H_PROF:187
    ('dpFilterSel', 'u8', None),
    ('reserved1', 'u8', None),
    ('hb2Enable', 'u8', None),
    ('rxRinClkDiv', 'u8', None),
    ('rxAgcClkDiv', 'u8', None),
    ('rxDcOffsetDiv', 'u8', None),
    ('rxFir1InClkDiv', 'u8', None),
    ('rxFir2InClkDiv', 'u8', None),
    ('rxHb2InClkDiv', 'u8', None),
    ('rxHb2OutClkDiv', 'u8', None),
    ('rxHb2OutClk_kHz', 'u32', None),
    ('routClkDiv', 'u8', None),
    ('rxPfirBank', 'adrv903x_RxPfirData_t', None),
    ('clkGenConfig', 'adrv903x_ClkGenConfig_t', None),
    ('loLeafDiv', 'u8', None),
    ('clkdiv1p5enable', 'u8', None),
    ('clkdiv1p3enable', 'u8', None),
    ('reserved', 'u8', 10),
])

S('adrv903x_TxConfig_t', H_PROF + ':334-387', [
    ('ibw_kHz', 'u32', None),
    ('ibwCenterFreq_kHz', 'u32', None),
    ('butterFilter_kHz', 'u32', None),
    ('txDacRate_kHz', 'u32', None),
    ('txOutputRate_kHz', 'u32', None),
    ('txduc', 'adrv903x_NcoShifter_t', 1),   # ADRV903X_DUC_NUM_BAND, H_PROF:179
    ('txFir1Enable', 'u8', None),
    ('txFir2Enable', 'u8', None),
    ('txFir3Enable', 'u8', None),
    ('txInt3Enable', 'u8', None),
    ('txPfirClkDiv', 'u8', None),
    ('txPfirClk_kHz', 'u32', None),
    ('txDacClkDiv', 'u8', None),
    ('txToutClockDiv', 'u8', None),
    ('txFir2OutClkDiv', 'u8', None),
    ('txFir1InClkDiv', 'u8', None),
    ('txFir2InClkDiv', 'u8', None),
    ('txFir1OutClkDiv', 'u8', None),
    ('txAttenClkDiv', 'u8', None),
    ('lpbkHb1OutClkDiv', 'u8', None),
    ('lpbkHb1OutRate_kHz', 'u32', None),
    ('lpbkHb1enb', 'u8', None),
    ('lpbkReSampleEnb', 'u8', None),
    ('lbbkResampFilter', 'i16', 10),
    ('lpbkCoarseNcoFtw', 'i32', None),
    ('lpbkAdcClkRate_kHz', 'u32', None),
    ('txClkGenConfig', 'adrv903x_ClkGenConfig_t', None),
    ('lpbkClkGenConfig', 'adrv903x_ClkGenConfig_t', None),
    ('overloadHb1ThresPre', 'u8', None),
    ('overloadHb1Thres', 'u8', None),
    ('overloadMode', 'u8', None),
    ('overloadEn', 'u8', None),
    ('peakCountThresHb1', 'u8', None),
    ('peakCountSpacing', 'u8', None),
    ('peakWinSize', 'u8', None),
    ('peakCount', 'u8', None),
    ('peakExperation', 'u8', None),
    ('fscConfig', 'adrv903x_FscConfig_t', None),
    ('loLeafDiv', 'u8', None),
    ('quadDiv', 'u8', None),
    ('dacPowerDownDiv_i', 'u8', None),
    ('dacPowerDownDiv_q', 'u8', None),
    ('dacPowerUpDiv_i', 'u8', None),
    ('dacPowerUpDiv_q', 'u8', None),
    ('maxTxSynBw_kHz', 'u32', None),
    ('maxTxInstBw_kHz', 'u32', None),
    ('maxTxTestToneBw_kHz', 'u32', None),
    ('txAttenDelay', 'u8', None),
    ('lowNoiseModeEnb', 'u8', None),
    ('reserved', 'u8', 2),
])

S('adrv903x_OrxConfig_t', H_PROF + ':394-427', [
    ('sbw_kHz', 'u32', None),
    ('sbwCenterFreq_kHz', 'u32', None),
    ('adcClockRate_kHz', 'u32', None),
    ('iQRate_kHz', 'u32', None),
    ('orxOutputRate_kHz', 'u32', None),
    ('orxRinClockRate_kHz', 'u32', None),
    ('orxHb2OutRate_kHz', 'u32', None),
    ('orxHb1OutRate_kHz', 'u32', None),
    ('totalDecimation', 'u8', None),
    ('dec3Enable', 'u8', None),
    ('stageMode', 'u8', None),
    ('fir2Enable', 'u8', None),
    ('fir1Enable', 'u8', None),
    ('hb2Enable', 'u8', None),
    ('hb1Enable', 'u8', None),
    ('rinEnable', 'u8', None),
    ('orxRinClkDiv', 'u8', None),
    ('orxRoutClkDiv', 'u8', None),
    ('orxFir1ClkDiv', 'u8', None),
    ('orxHb2OutClkDiv', 'u8', None),
    ('orxHb2InClkDiv', 'u8', None),
    ('stageModeClkDiv', 'u8', None),
    ('orxHb1OutClkDiv', 'u8', None),
    ('orxAdcOutNcoFreq_kHz', 'i32', None),
    ('orxDpNcoFreq_khz', 'i32', None),
    ('orxAdcOutNcoFreqArray_kHz', 'i32', 4),   # ADRV903X_NUM_TX_PROFILES, H_PROF:192
    ('orxDpNcoFreqArray_kHz', 'i32', 4),
    ('orxLolPathDelayHb2Out', 'u8', 4),
    ('orxLolPathDelayHb1Out', 'u8', 4),
    ('clkGenConfig', 'adrv903x_ClkGenConfig_t', None),
    ('reserved', 'u8', 9),
])

S('adrv903x_JesdFramerConfig_t', H_JESD + ':259-294', [
    ('mode', 'u8', None),
    ('E', 'u8', None),
    ('bankId', 'u8', None),
    ('deviceId', 'u8', None),
    ('lane0Id', 'u8', None),
    ('M', 'u8', None),
    ('Kminus1', 'u8', None),
    ('F', 'u8', None),
    ('Np', 'u8', None),
    ('S', 'u8', None),
    ('scramble', 'u8', None),
    ('serializerLanesEnabled', 'u8', None),
    ('lmfcOffset', 'u8', 2),
    ('newSysref', 'u8', None),
    ('syncbInSPIMode', 'u8', None),
    ('syncbInSelect', 'u8', None),
    ('syncbInLvdsMode', 'u8', None),
    ('syncbInLvdsPnInvert', 'u8', None),
    ('laneXbar', 'u8', 8),        # ADRV903X_JESD_MAX_SERIALIZER_LANES, H_JESD:22
    ('sampleXBar', 'u8', 64),     # ADRV903X_JESD_MAX_FRM_SAMPLE_XBAR_IDX, H_JESD:23
    ('reserved', 'u8', 2),
    ('iqRate_kHz', 'u32', None),
    ('laneRate_kHz', 'u32', None),
    ('subclass', 'u8', None),
    ('convClockMode', 'u8', None),
    ('reserved1', 'u8', 5),
])

S('adrv903x_JesdDeframerConfig_t', H_JESD + ':298-332', [
    ('mode', 'u8', None),
    ('E', 'u8', None),
    ('bankId', 'u8', None),
    ('deviceId', 'u8', None),
    ('lane0Id', 'u8', None),
    ('M', 'u8', None),
    ('Kminus1', 'u8', None),
    ('F', 'u8', None),
    ('Np', 'u8', None),
    ('S', 'u8', None),
    ('scramble', 'u8', None),
    ('deserializerLanesEnabled', 'u8', None),
    ('lmfcOffset', 'u8', 2),
    ('newSysref', 'u8', None),
    ('syncbOutSelect', 'u8', None),
    ('syncbOutLvdsMode', 'u8', None),
    ('syncbOutLvdsPnInvert', 'u8', None),
    ('syncbOutCmosDriveLevel', 'u8', None),
    ('laneXbar', 'u8', 8),        # ADRV903X_JESD_MAX_DESERIALIZER_LANES, H_JESD:21
    ('sampleXBar', 'u8', 32),     # ADRV903X_JESD_MAX_DFRM_SAMPLE_XBAR_IDX, H_JESD:24
    ('reserved', 'u8', 1),
    ('iqRate_kHz', 'u32', None),
    ('laneRate_kHz', 'u32', None),
    ('subclass', 'u8', None),
    ('convClockMode', 'u8', None),
    ('interleavingEnabled', 'u8', None),
    ('reserved1', 'u8', 1),
])

S('adrv903x_JesdSerializerLane_t', H_JESD + ':336-344', [
    ('serAmplitude', 'u8', None),
    ('serPreEmphasis', 'u8', None),
    ('serPostEmphasis', 'u8', None),
    ('serInvertLanePolarity', 'u8', None),
    ('bitRepeatLog2', 'u8', None),
    ('reserved', 'u8', 3),
])

S('adrv903x_JesdDeserializerLane_t', H_JESD + ':348-355', [
    ('highBoost', 'u8', None),
    ('desInvertLanePolarity', 'u8', None),
    ('bitSplitLog2', 'u8', None),
    ('cpuId', 'u8', None),
    ('configOption', 'u32', 10),
])

S('adrv903x_JesdLinkSharingConfig_t', H_JESD + ':359-372', [
    ('linkSharingEnabled', 'u8', None),
    ('M', 'u8', None),
    ('Kminus1', 'u8', None),
    ('F', 'u8', None),
    ('Np', 'u8', None),
    ('S', 'u8', None),
    ('sampleXBar', 'u8', 32),     # ADRV903X_JESD_MAX_LKSH_SAMPLE_XBAR_IDX, H_JESD:25
    ('convClockMode', 'u8', None),
    ('iqRate_kHz', 'u32', None),
])

S('adrv903x_JesdSettings_t', H_JESD + ':376-395', [
    ('framer', 'adrv903x_JesdFramerConfig_t', 3),        # ADRV903X_JESD_FRAMER_NUM
    ('deframer', 'adrv903x_JesdDeframerConfig_t', 2),    # ADRV903X_JESD_DEFRAMER_NUM
    ('serializerLane', 'adrv903x_JesdSerializerLane_t', 8),
    ('deserializerLane', 'adrv903x_JesdDeserializerLane_t', 8),
    ('linkSharingCfg', 'adrv903x_JesdLinkSharingConfig_t', 2),
    ('jrxAuxSysrefMode', 'u8', None),
    ('jrxAuxSysrefClkDivideRatio', 'u8', None),
    ('jrxAuxSysrefK', 'u16', None),
    ('jrxAuxSysrefDevClkRatio', 'u8', None),
    ('jtxAuxSysrefMode', 'u8', None),
    ('jtxAuxSysrefClkDivideRatio', 'u8', None),
    ('jtxAuxSysrefK', 'u16', None),
    ('jtxAuxSysrefDevClkRatio', 'u8', None),
    ('rxdesQhfrate', 'u8', None),
    ('txserTxPathClkDiv', 'u8', None),
    ('devClkKminus1', 'u16', None),
    ('reserved', 'u8', 2),
])

S('adrv903x_RadioProfile_t', H_PROF + ':436-474', [
    ('deviceProfileVersion', 'adrv903x_Version_t', None),
    ('hsDigFreq_kHz', 'u32', None),
    ('deviceClkFreq_kHz', 'u32', None),
    ('deviceClkScaledFreq_kHz', 'u32', None),
    ('refClkFreq_kHz', 'u32', None),
    ('armClkFreq_kHz', 'u32', None),
    ('padDiv', 'u8', None),
    ('armClkDiv', 'u8', None),
    ('armClkDivDevClk', 'u8', None),
    ('hsDigDiv', 'u8', None),
    ('ncoGoldenClkDiv', 'u8', None),
    ('clkGenSel', 'u8', None),
    ('clkGenConfig', 'adrv903x_ClkGenConfig_t', None),
    ('loPhaseSync', 'u8', None),
    ('clkPll', 'adrv903x_PllConfig_t', None),
    ('rf0Pll', 'adrv903x_PllConfig_t', None),
    ('rf1Pll', 'adrv903x_PllConfig_t', None),
    ('rf0MuxEastTx', 'u8', None),
    ('rf0MuxWestTx', 'u8', None),
    ('rf0MuxEastRx', 'u8', None),
    ('rf0MuxWestRx', 'u8', None),
    ('chanConfig', 'u32', None),
    ('chanAssign', 'u8', 8),                              # ADRV903X_NUM_TXRX_CHAN
    ('rxConfig', 'adrv903x_RxConfig_t', 4),               # ADRV903X_NUM_RX_PROFILES
    ('txConfig', 'adrv903x_TxConfig_t', 4),               # ADRV903X_NUM_TX_PROFILES
    ('txPfirBank', 'adrv903x_TxPfirData_t', 8),
    ('rxTxCpuConfig', 'u8', 8),
    ('orxConfig', 'adrv903x_OrxConfig_t', 2),             # ADRV903X_NUM_ORX_PROFILES
    ('orxCpuConfig', 'u8', 2),
    ('serdesPll', 'adrv903x_PllConfig_t', None),
    ('jesdProfile', 'adrv903x_JesdSettings_t', None),
    ('pid', 'u8', None),
    ('productId', 'u8', 20),
    ('featureMask', 'u8', 16),
    ('reserved', 'u8', 8),
    ('profileChecksum', 'u32', None),
])

S('adrv903x_DeviceProfile_t', H_PROF + ':481-484', [
    ('radioProfile', 'adrv903x_RadioProfile_t', None),
])

# ---------------------------------------------------------------------------
# The trailing blocks.  These are NOT plain memory images of the C structs --
# they are a hand-rolled serialisation written field-by-field by
# adrv903x_binloader.c.  Each block starts with a 16-byte "STRUCT_HASH"
# magic that the loader memcmp()s.
# ---------------------------------------------------------------------------
HASH_APIVER = bytes([0xD1, 0xE9, 0xDC, 0x16, 0x3B, 0x18, 0x9F, 0xFD,
                     0x95, 0xB9, 0xE6, 0x24, 0x39, 0x13, 0xF7, 0xCC])   # C_BIN:99
HASH_FWVER = bytes([0x8D, 0xDA, 0x34, 0xE4, 0x46, 0x71, 0x5D, 0xC8,
                    0xA4, 0x08, 0x00, 0xC0, 0x2D, 0x59, 0x32, 0x2B])    # C_BIN:133
HASH_INIT = bytes([0x46, 0x0C, 0xA4, 0x04, 0xA4, 0x35, 0x6A, 0x03,
                   0x47, 0xE4, 0xDC, 0x6E, 0x9F, 0x5D, 0x95, 0x9D])     # C_BIN:169
HASH_POSTMCS = bytes([0xAC, 0xB7, 0x4F, 0x9A, 0xF2, 0x5E, 0xD2, 0x96,
                      0xDD, 0xA8, 0xA8, 0x75, 0xAC, 0xDB, 0xA4, 0xF2])  # C_BIN:288

# adrv903x_LoadVersionFromBin(), C_BIN:95-127
S('BIN_Version', C_BIN + ':122-125', [
    ('majorVer', 'u32', None),
    ('minorVer', 'u32', None),
    ('maintenanceVer', 'u32', None),
    ('buildVer', 'u32', None),
])

# adrv903x_LoadFwVersionFromBin(), C_BIN:129-162
S('BIN_FwVersion', C_BIN + ':156-160', [
    ('commVer.majorVer', 'u32', None),
    ('commVer.minorVer', 'u32', None),
    ('commVer.maintenanceVer', 'u32', None),
    ('commVer.buildVer', 'u32', None),
    ('cpuFwBuildType', 'i32', None),
])

# adrv903x_LoadInitStructFromBin(), C_BIN:164-282
S('BIN_InitRxChan', C_BIN + ':202-234', [
    ('rxDataFormat.formatSelect', 'i32', None),
    ('rxDataFormat.floatingPointConfig.fpDataFormat', 'i32', None),
    ('rxDataFormat.floatingPointConfig.fpRoundMode', 'i32', None),
    ('rxDataFormat.floatingPointConfig.fpNumExpBits', 'i32', None),
    ('rxDataFormat.floatingPointConfig.fpAttenSteps', 'i32', None),
    ('rxDataFormat.floatingPointConfig.fpHideLeadingOne', 'i32', None),
    ('rxDataFormat.floatingPointConfig.fpEncodeNan', 'i32', None),
    ('rxDataFormat.integerConfigSettings.intEmbeddedBits', 'i32', None),
    ('rxDataFormat.integerConfigSettings.intSampleResolution', 'i32', None),
    ('rxDataFormat.integerConfigSettings.intParity', 'i32', None),
    ('rxDataFormat.integerConfigSettings.intEmbeddedPos', 'i32', None),
    ('rxDataFormat.slicerConfigSettings.extSlicerStepSize', 'i32', None),
    ('rxDataFormat.slicerConfigSettings.intSlicerStepSize', 'i32', None),
    ('rxDataFormat.slicerConfigSettings.extSlicerGpioSelect', 'i32', None),
    ('rxDataFormat.slicerConfigSettings.intSlicerGpioSelect', 'i32', 4),
    ('rxDataFormat.embOvldMonitorSettings.embeddedMonitorSrcLsbI', 'i32', None),
    ('rxDataFormat.embOvldMonitorSettings.embeddedMonitorSrcLsbQ', 'i32', None),
    ('rxDataFormat.embOvldMonitorSettings.embeddedMonitorSrcLsbPlusOneI', 'i32', None),
    ('rxDataFormat.embOvldMonitorSettings.embeddedMonitorSrcLsbPlusOneQ', 'i32', None),
    ('rxDataFormat.embOvldMonitorSettings.embeddedMonitorHb2LowSrcSel', 'i32', None),
    ('rxDataFormat.embOvldMonitorSettings.embeddedMonitorHb2HighSrcSel', 'i32', None),
    ('rxDataFormat.embOvldMonitorSettings.embeddedMonitorApdLowSrcSel', 'i32', None),
    ('rxDataFormat.embOvldMonitorSettings.embeddedMonitorApdHighSrcSel', 'i32', None),
    ('rxDataFormat.embOvldMonitorSettings.invertHb2Flag', 'u8', None),
    ('rxDataFormat.embOvldMonitorSettings.invertApdFlag', 'u8', None),
    ('rxDataFormat.externalLnaGain', 'u8', None),
    ('rxDataFormat.tempCompensationEnable', 'u8', None),
    ('rxGainIndexInit', 'u8', None),
])

S('BIN_InitTxChan', C_BIN + ':239-267', [
    ('txAttenCfg.updateCfg.srcCfg.updateSrc', 'i32', None),
    ('txAttenCfg.updateCfg.srcCfg.s0OrS1Gpio', 'i32', None),
    ('txAttenCfg.updateCfg.trgCfg.updateTrg', 'i32', None),
    ('txAttenCfg.updateCfg.trgCfg.triggerGpio', 'i32', None),
    ('txAttenCfg.txAttenStepSize', 'i32', None),
    ('txAttenInit_mdB', 'u16', None),
    ('txpowerMonitorCfg.inputSel', 'i32', None),
    ('txpowerMonitorCfg.peakThreshold', 'u16', None),
    ('txpowerMonitorCfg.measDuration', 'u8', None),
    ('txpowerMonitorCfg.peakCount', 'u8', None),
    ('txpowerMonitorCfg.peakErrorClearRequired', 'u8', None),
    ('txpowerMonitorCfg.peakPowerEnable', 'u8', None),
    ('txpowerMonitorCfg.peakPowerIrqEnable', 'u8', None),
    ('txpowerMonitorCfg.avgThreshold', 'u16', None),
    ('txpowerMonitorCfg.avgErrorClearRequired', 'u8', None),
    ('txpowerMonitorCfg.avgPowerEnable', 'u8', None),
    ('txpowerMonitorCfg.avgPowerIrqEnable', 'u8', None),
    ('txpowerMonitorCfg.avgPeakRatioEnable', 'u8', None),
    ('srlCfg.inputSel', 'i32', None),
    ('srlCfg.srdOffset', 'u16', None),
    ('srlCfg.srdEnable', 'u8', None),
    ('srlCfg.srdIrqEnable', 'u8', None),
    ('srlCfg.autoRecoveryWaitTime', 'u8', None),
    ('srlCfg.autoRecoveryEnable', 'u8', None),
    ('srlCfg.autoRecoveryDisableTimerWhenTxOff', 'u8', None),
    ('srlCfg.srdStatisticsEnable', 'u8', None),
    ('srlCfg.srdStatisticsMode', 'u8', None),
    ('protectionRampCfg.rampDownMask', 'u32', None),
    ('protectionRampCfg.altEventClearReqd', 'u8', None),
])

S('BIN_InitUart', C_BIN + ':272-273', [
    ('enable', 'u8', None),
    ('pinSelect', 'i32', None),
])

S('BIN_Init', C_BIN + ':194-279', [
    ('spiOptionsInit.allowSpiStreaming', 'u8', None),
    ('spiOptionsInit.allowAhbAutoIncrement', 'u8', None),
    ('spiOptionsInit.allowAhbSpiFifoMode', 'u8', None),
    ('clocks.DevClkOnChipTermResEn', 'u8', None),
    ('cpuMemDump.filePath', 'u8', 256),
    ('rx.rxChannelCfg', 'BIN_InitRxChan', 10),
    ('tx.txChannelCfg', 'BIN_InitTxChan', 8),
    ('uart', 'BIN_InitUart', 4),
    ('gpIntPreInit.gpInt0Mask.lowerMask', 'u64', None),
    ('gpIntPreInit.gpInt0Mask.upperMask', 'u64', None),
    ('gpIntPreInit.gpInt1Mask.lowerMask', 'u64', None),
    ('gpIntPreInit.gpInt1Mask.upperMask', 'u64', None),
])

# adrv903x_LoadPostMcsInitStructFromBin(), C_BIN:284-333
S('BIN_PostMcsInit', C_BIN + ':310-330', [
    ('radioCtrlCfg.txRadioCtrlModeCfg.txEnableMode', 'i32', None),
    ('radioCtrlCfg.txRadioCtrlModeCfg.txChannelMask', 'u32', None),
    ('radioCtrlCfg.rxRadioCtrlModeCfg.rxEnableMode', 'i32', None),
    ('radioCtrlCfg.rxRadioCtrlModeCfg.rxChannelMask', 'u32', None),
    ('radioCtrlCfg.orxRadioCtrlModeCfg.orxEnableMode', 'i32', None),
    ('radioCtrlCfg.orxRadioCtrlModeCfg.orxChannelMask', 'u32', None),
    ('radioCtrlGpioCfg.txEnMapping', 'u8', 8),
    ('radioCtrlGpioCfg.txAltMapping', 'u8', 8),
    ('radioCtrlGpioCfg.rxEnMapping', 'u8', 8),
    ('radioCtrlGpioCfg.rxAltMapping', 'u8', 8),
    ('radioCtrlTxRxEnPinSel', 'u8', None),
    ('radioCtrlTxRxEnCfgSel', 'u8', None),
    ('gpIntPostInit.gpInt0Mask.lowerMask', 'u64', None),
    ('gpIntPostInit.gpInt0Mask.upperMask', 'u64', None),
    ('gpIntPostInit.gpInt1Mask.lowerMask', 'u64', None),
    ('gpIntPostInit.gpInt1Mask.upperMask', 'u64', None),
    ('initCals.calMask', 'u64', None),
    ('initCals.rxChannelMask', 'u32', None),
    ('initCals.txChannelMask', 'u32', None),
    ('initCals.orxChannelMask', 'u32', None),
    ('initCals.warmBoot', 'u8', None),
])


# ---------------------------------------------------------------------------
# Layout engine (pack(1): every offset is a simple running sum)
# ---------------------------------------------------------------------------
_size_cache = {}


def sizeof(t):
    if t in PRIM:
        return PRIM[t][1]
    if t in _size_cache:
        return _size_cache[t]
    total = 0
    for (_n, ft, cnt) in STRUCTS[t][1]:
        total += sizeof(ft) * (1 if cnt is None else cnt)
    _size_cache[t] = total
    return total


def read_prim(buf, off, t):
    fmt, sz = PRIM[t]
    return struct.unpack_from(fmt, buf, off)[0]


def walk(buf, base, t, path, out):
    """Append (abs_offset, path, ctype, value) tuples for every leaf field."""
    off = base
    citation, fields = STRUCTS[t]
    for (name, ft, cnt) in fields:
        fpath = path + '.' + name if path else name
        n = 1 if cnt is None else cnt
        esz = sizeof(ft)
        if ft in PRIM:
            if cnt is None:
                out.append((off, fpath, ft, read_prim(buf, off, ft)))
            else:
                vals = [read_prim(buf, off + i * esz, ft) for i in range(n)]
                out.append((off, fpath + '[0..%d]' % (n - 1), ft + '[%d]' % n, vals))
            off += esz * n
        else:
            for i in range(n):
                sub = fpath if cnt is None else '%s[%d]' % (fpath, i)
                walk(buf, off, ft, sub, out)
                off += esz
    return off


def to_dict(buf, base, t):
    d = {}
    off = base
    _c, fields = STRUCTS[t]
    for (name, ft, cnt) in fields:
        n = 1 if cnt is None else cnt
        esz = sizeof(ft)
        if ft in PRIM:
            if cnt is None:
                d[name] = read_prim(buf, off, ft)
            else:
                d[name] = [read_prim(buf, off + i * esz, ft) for i in range(n)]
        else:
            if cnt is None:
                d[name] = to_dict(buf, off, ft)
            else:
                d[name] = [to_dict(buf, off + i * esz, ft) for i in range(n)]
        off += esz * n
    return d


# ---------------------------------------------------------------------------
# CRC32 exactly as adrv903x_Crc32ForChunk(), adrv903x_cpu.c:1337-1381
# (nibble-wise, poly 0x04C11DB7, MSB-first, no reflection, no final xor;
#  `finalCrc` appends 4 zero bytes)
# ---------------------------------------------------------------------------
LUT_CRC32 = [0x00000000, 0x04c11db7, 0x09823b6e, 0x0d4326d9,
             0x130476dc, 0x17c56b6b, 0x1a864db2, 0x1e475005,
             0x2608edb8, 0x22c9f00f, 0x2f8ad6d6, 0x2b4bcb61,
             0x350c9b64, 0x31cd86d3, 0x3c8ea00a, 0x384fbdbd]
M32 = 0xFFFFFFFF


def crc32_adi(buf, seed=0, final=True):
    a = seed & M32
    for d in buf:
        c = LUT_CRC32[(a >> 28) & 0xF]
        a = (((a << 4) & M32) | (d >> 4)) ^ c
        c = LUT_CRC32[(a >> 28) & 0xF]
        a = (((a << 4) & M32) | (d & 0xF)) ^ c
    if final:
        for _ in range(4):
            c = LUT_CRC32[(a >> 28) & 0xF]
            a = ((a << 4) & M32) ^ c
            c = LUT_CRC32[(a >> 28) & 0xF]
            a = ((a << 4) & M32) ^ c
    return a & M32


# ---------------------------------------------------------------------------
# Container layout
# ---------------------------------------------------------------------------
def container_layout(size):
    """Return the list of blocks the driver expects in a POPULATED profile bin.

    A LEGACY_PROFILE_BIN (size == sizeof(adrv903x_DeviceProfile_t)) has no
    trailing blocks at all, so only the device-profile block is returned.
    """
    dp = sizeof('adrv903x_DeviceProfile_t')
    blocks = []
    off = 0
    blocks.append(('DeviceProfile', 'adrv903x_DeviceProfile_t', off, dp, None))
    off += dp
    if size is not None and size <= dp:
        return blocks, off
    for (label, st, h) in (('apiVersion', 'BIN_Version', HASH_APIVER),
                           ('cpuFwVersion', 'BIN_FwVersion', HASH_FWVER),
                           ('streamVersion', 'BIN_Version', HASH_APIVER),
                           ('init', 'BIN_Init', HASH_INIT),
                           ('postMcsInit', 'BIN_PostMcsInit', HASH_POSTMCS)):
        blocks.append((label, st, off, 16 + sizeof(st), h))
        off += 16 + sizeof(st)
    return blocks, off


# ---------------------------------------------------------------------------
# Pretty printing helpers
# ---------------------------------------------------------------------------
def fmt_val(v):
    if isinstance(v, list):
        if len(v) > 16:
            return '[' + ', '.join(str(x) for x in v[:16]) + ', ... ] (%d)' % len(v)
        return '[' + ', '.join(str(x) for x in v) + ']'
    return str(v)


LANE_XBAR_UNUSED = 0xFF
SPLXBAR_INVALID = 0x7F
SPLXBAR_UNUSED = 0x80          # value the configurator writes for "not used"


def frm_splxbar_name(v):
    """adrv903x_JesdFramerSampleXbarSelect_e, jesd_types.h:103-175.
    The framer sampleXBar array is indexed by CONVERTER number; the value names
    the Rx/ORx data source (cf. adi_adrv903x_datainterface.c:1057, which indexes
    adcCrossbar.AdcSampleXbar[] by converter)."""
    if v in (SPLXBAR_INVALID, SPLXBAR_UNUSED):
        return 'UNUSED(0x%02X)' % v
    if v < 32:
        return 'RX%d_BAND_%d_DATA_%s' % (v // 4, (v % 4) // 2, 'IQ'[v % 2])
    if v < 64:
        w = v - 32
        return 'ORX%d_DATA_%s_%d' % (w // 16, 'IQ'[(w % 16) // 8], w % 8)
    return 'UNKNOWN(%d)' % v


def dfrm_splxbar_index_name(i):
    """The deframer sampleXBar array is indexed by DAC INPUT
    (adi_adrv903x_datainterface.c:674-744 / 1795-1810 index
    dacXbar.txDacChan[dacIdx], dacIdx = txChannel*2 + (0=I,1=Q));
    the VALUE is the deframer output / JESD converter number
    (adi_adrv903x_DacSampleXbarSel_e, adi_adrv903x_datainterface_types.h:158-179)."""
    return 'TX%d_%s' % (i // 2, 'IQ'[i % 2])


def bits(mask, n=8):
    return [i for i in range(n) if mask & (1 << i)]


def jesd_summary(prof, fs_khz_note=''):
    """Human-readable JESD204 summary, all values straight out of the binary."""
    out = []
    j = prof['radioProfile']['jesdProfile']
    for i, f in enumerate(j['framer']):
        L = bin(f['serializerLanesEnabled']).count('1')
        M, Np, S = f['M'], f['Np'], f['S']
        K = f['Kminus1'] + 1
        enabled = (M != 0 and f['serializerLanesEnabled'] != 0)
        out.append('Framer %d  (JTX / device->BBIC, carries Rx data)' % i)
        out.append('  enabled                : %s  (M=%d, serializerLanesEnabled=0x%02X)'
                   % (enabled, M, f['serializerLanesEnabled']))
        if not enabled:
            out.append('  (all remaining fields are zero/default)')
            out.append('')
            continue
        out.append('  mode                   : %d (%s)' % (f['mode'], '204C' if f['mode'] else '204B'))
        out.append('  L (lanes)              : %d  [popcount of serializerLanesEnabled=0x%02X -> phys lanes %s]'
                   % (L, f['serializerLanesEnabled'], bits(f['serializerLanesEnabled'])))
        out.append('  M (converters)         : %d' % M)
        out.append('  F (octets/frame)       : %d   [stored]   computed M*Np*S/(8*L) = %s'
                   % (f['F'], (M * Np * S) / (8.0 * L) if L else 'n/a'))
        out.append('  S (samples/conv/frame) : %d' % S)
        out.append('  K (frames/multiframe)  : %d   [Kminus1=%d]' % (K, f['Kminus1']))
        out.append('  Np / N                 : %d   (N not stored separately)' % Np)
        out.append('  subclass               : %d' % f['subclass'])
        out.append('  scrambling             : %d' % f['scramble'])
        out.append('  E (204C blocks/MB)     : %d' % f['E'])
        out.append('  bankId/deviceId/lane0Id: %d / %d / %d' % (f['bankId'], f['deviceId'], f['lane0Id']))
        out.append('  lmfcOffset             : %d  [lmfcOffset[0]|lmfcOffset[1]<<8]'
                   % (f['lmfcOffset'][0] | (f['lmfcOffset'][1] << 8)))
        ns = f['newSysref']
        out.append('  newSysref              : 0x%02X -> forRelink=%d forStartup=%d nShotCount=%d '
                   'nShotEnable=%d ignoreWhenLinked=%d'
                   % (ns, ns & 1, (ns >> 1) & 1, (ns >> 2) & 0xF, (ns >> 6) & 1, (ns >> 7) & 1))
        out.append('  syncbIn SPIMode/Select/LvdsMode/PnInvert : %d / %d / %d / %d'
                   % (f['syncbInSPIMode'], f['syncbInSelect'], f['syncbInLvdsMode'],
                      f['syncbInLvdsPnInvert']))
        xb = f['laneXbar']
        out.append('  laneXbar               : %s' % xb)
        out.append('    -> phys lane -> logical lane: %s'
                   % {p: v for p, v in enumerate(xb) if v != LANE_XBAR_UNUSED})
        sx = [(k, v) for k, v in enumerate(f['sampleXBar'])
              if v not in (SPLXBAR_UNUSED, SPLXBAR_INVALID)]
        out.append('  sampleXBar (used)      : %s' % sx)
        out.append('    -> converter <- source  : %s'
                   % ', '.join('conv%d <- %s' % (k, frm_splxbar_name(v)) for k, v in sx))
        out.append('  iqRate_kHz             : %d' % f['iqRate_kHz'])
        out.append('  laneRate_kHz           : %d' % f['laneRate_kHz'])
        out.append('    check M*Np*S*fs*(10/8)/(L*S) = %.3f kHz'
                   % (M * Np * f['iqRate_kHz'] * 10.0 / (8.0 * L)))
        out.append('  convClockMode          : %d' % f['convClockMode'])
        out.append('')
    for i, f in enumerate(j['deframer']):
        L = bin(f['deserializerLanesEnabled']).count('1')
        M, Np, S = f['M'], f['Np'], f['S']
        K = f['Kminus1'] + 1
        enabled = (M != 0 and f['deserializerLanesEnabled'] != 0)
        out.append('Deframer %d  (JRX / BBIC->device, carries Tx data)' % i)
        out.append('  enabled                : %s  (M=%d, deserializerLanesEnabled=0x%02X)'
                   % (enabled, M, f['deserializerLanesEnabled']))
        if not enabled:
            out.append('  (all remaining fields are zero/default)')
            out.append('')
            continue
        out.append('  mode                   : %d (%s)' % (f['mode'], '204C' if f['mode'] else '204B'))
        out.append('  L (lanes)              : %d  [popcount of deserializerLanesEnabled=0x%02X -> phys lanes %s]'
                   % (L, f['deserializerLanesEnabled'], bits(f['deserializerLanesEnabled'])))
        out.append('  M (converters)         : %d' % M)
        out.append('  F (octets/frame)       : %d   [stored]   computed M*Np*S/(8*L) = %s'
                   % (f['F'], (M * Np * S) / (8.0 * L) if L else 'n/a'))
        out.append('  S (samples/conv/frame) : %d' % S)
        out.append('  K (frames/multiframe)  : %d   [Kminus1=%d]' % (K, f['Kminus1']))
        out.append('  Np / N                 : %d' % Np)
        out.append('  subclass               : %d' % f['subclass'])
        out.append('  scrambling             : %d' % f['scramble'])
        out.append('  E (204C blocks/MB)     : %d' % f['E'])
        out.append('  bankId/deviceId/lane0Id: %d / %d / %d' % (f['bankId'], f['deviceId'], f['lane0Id']))
        out.append('  lmfcOffset             : %d' % (f['lmfcOffset'][0] | (f['lmfcOffset'][1] << 8)))
        ns = f['newSysref']
        out.append('  newSysref              : 0x%02X -> forRelink=%d forStartup=%d nShotCount=%d '
                   'nShotEnable=%d ignoreWhenLinked=%d'
                   % (ns, ns & 1, (ns >> 1) & 1, (ns >> 2) & 0xF, (ns >> 6) & 1, (ns >> 7) & 1))
        out.append('  syncbOut Select/LvdsMode/PnInvert/CmosDrive : %d / %d / %d / %d'
                   % (f['syncbOutSelect'], f['syncbOutLvdsMode'],
                      f['syncbOutLvdsPnInvert'], f['syncbOutCmosDriveLevel']))
        xb = f['laneXbar']
        out.append('  laneXbar               : %s' % xb)
        out.append('    -> phys lane -> logical lane: %s'
                   % {p: v for p, v in enumerate(xb) if v != LANE_XBAR_UNUSED})
        sx = [(k, v) for k, v in enumerate(f['sampleXBar'])
              if v not in (SPLXBAR_UNUSED, SPLXBAR_INVALID)]
        out.append('  sampleXBar (used)      : %s' % sx)
        out.append('    -> DAC input <- converter: %s'
                   % ', '.join('%s <- conv%d' % (dfrm_splxbar_index_name(k), v)
                               for k, v in sx))
        out.append('  iqRate_kHz             : %d' % f['iqRate_kHz'])
        out.append('  laneRate_kHz           : %d' % f['laneRate_kHz'])
        out.append('    check M*Np*S*fs*(10/8)/(L*S) = %.3f kHz'
                   % (M * Np * f['iqRate_kHz'] * 10.0 / (8.0 * L)))
        out.append('  convClockMode          : %d' % f['convClockMode'])
        out.append('  interleavingEnabled    : %d' % f['interleavingEnabled'])
        out.append('')
    out.append('Serializer lanes (adrv903x_JesdSerializerLane_t):')
    for i, s in enumerate(j['serializerLane']):
        out.append('  lane %d: amplitude=%d preEmph=%d postEmph=%d invertPolarity=%d bitRepeatLog2=%d'
                   % (i, s['serAmplitude'], s['serPreEmphasis'], s['serPostEmphasis'],
                      s['serInvertLanePolarity'], s['bitRepeatLog2']))
    out.append('Deserializer lanes (adrv903x_JesdDeserializerLane_t):')
    for i, s in enumerate(j['deserializerLane']):
        out.append('  lane %d: highBoost=%d invertPolarity=%d bitSplitLog2=%d cpuId=%d configOption=%s'
                   % (i, s['highBoost'], s['desInvertLanePolarity'], s['bitSplitLog2'],
                      s['cpuId'], s['configOption']))
    out.append('Link sharing:')
    for i, s in enumerate(j['linkSharingCfg']):
        out.append('  switcher %d: enabled=%d M=%d Kminus1=%d F=%d Np=%d S=%d convClockMode=%d iqRate_kHz=%d'
                   % (i, s['linkSharingEnabled'], s['M'], s['Kminus1'], s['F'], s['Np'],
                      s['S'], s['convClockMode'], s['iqRate_kHz']))
    out.append('SYSREF / misc:')
    out.append('  jrxAuxSysrefMode=%d clkDivideRatio=%d K=%d devClkRatio=%d'
               % (j['jrxAuxSysrefMode'], j['jrxAuxSysrefClkDivideRatio'],
                  j['jrxAuxSysrefK'], j['jrxAuxSysrefDevClkRatio']))
    out.append('  jtxAuxSysrefMode=%d clkDivideRatio=%d K=%d devClkRatio=%d'
               % (j['jtxAuxSysrefMode'], j['jtxAuxSysrefClkDivideRatio'],
                  j['jtxAuxSysrefK'], j['jtxAuxSysrefDevClkRatio']))
    out.append('  rxdesQhfrate=%d txserTxPathClkDiv=%d devClkKminus1=%d (devClkK=%d)'
               % (j['rxdesQhfrate'], j['txserTxPathClkDiv'],
                  j['devClkKminus1'], j['devClkKminus1'] + 1))
    return out


# adi_adrv903x_InitCalibrations_e, adi_adrv903x_cals_types.h:41-60
INIT_CALS = {
    2: 'RX_DC_OFFSET', 4: 'ADC_RX', 8: 'ADC_ORX', 16: 'ADC_TXLB', 32: 'TXDAC',
    64: 'TXBBF', 128: 'TXLB_PATH_DLY', 256: 'TX_ATTEN_CAL', 512: 'HRM',
    1024: 'TXQEC', 2048: 'TXLOL', 4096: 'SERDES', 16384: 'TXLB_FILTER',
    131072: 'TXRX_PHASE', 262144: 'RXSPUR',
}


def init_cal_names(mask):
    on = [n for b, n in sorted(INIT_CALS.items()) if mask & b]
    off = [n for b, n in sorted(INIT_CALS.items()) if not (mask & b)]
    return 'ON: ' + ','.join(on) + '  || OFF: ' + ','.join(off)


def clock_summary(prof):
    rp = prof['radioProfile']
    o = []
    v = rp['deviceProfileVersion']
    o.append('deviceProfileVersion   : %d.%d.%d.%d'
             % (v['majorVer'], v['minorVer'], v['maintenanceVer'], v['buildVer']))
    o.append('hsDigFreq_kHz          : %d' % rp['hsDigFreq_kHz'])
    o.append('deviceClkFreq_kHz      : %d' % rp['deviceClkFreq_kHz'])
    o.append('deviceClkScaledFreq_kHz: %d' % rp['deviceClkScaledFreq_kHz'])
    o.append('refClkFreq_kHz         : %d' % rp['refClkFreq_kHz'])
    o.append('armClkFreq_kHz         : %d' % rp['armClkFreq_kHz'])
    o.append('padDiv=%d armClkDiv=%d armClkDivDevClk=%d hsDigDiv=%d ncoGoldenClkDiv=%d clkGenSel=%d'
             % (rp['padDiv'], rp['armClkDiv'], rp['armClkDivDevClk'], rp['hsDigDiv'],
                rp['ncoGoldenClkDiv'], rp['clkGenSel']))
    c = rp['clkGenConfig']
    o.append('system clkGenConfig    : div1enb=%d div3enb=%d intDiv=%d clkDiv=%d'
             % (c['div1enb'], c['div3enb'], c['intDiv'], c['clkDiv']))
    o.append('loPhaseSync            : %d' % rp['loPhaseSync'])
    for nm in ('clkPll', 'rf0Pll', 'rf1Pll', 'serdesPll'):
        p = rp[nm]
        o.append('%-9s: freqHz=%d vcoFreqHz=%d loDiv=%d divRange=%d div2=%d '
                 'extLoInFreqHz=%d extLoOutDiv=%d selInternalExt=%d power=%d '
                 'phaseMargin=%d loopBandwidth=%d refClock_kHz=%d refClkDiv=%d iBleedEnb=%d'
                 % (nm, p['freqHz'], p['vcoFreqHz'], p['loDiv'], p['divRange'], p['div2'],
                    p['extLoInFreqHz'], p['extLoOutDiv'], p['selInternalExt'], p['power'],
                    p['phaseMargin'], p['loopBandwidth'], p['refClock_kHz'],
                    p['refClkDiv'], p['iBleedEnb']))
    cc = rp['chanConfig']
    o.append('chanConfig             : 0x%08X -> Tx mask=0x%02X %s | Rx mask=0x%02X %s | ORx mask=0x%X %s'
             % (cc, cc & 0xFF, bits(cc & 0xFF),
                (cc >> 8) & 0xFF, bits((cc >> 8) & 0xFF),
                (cc >> 16) & 0x3, bits((cc >> 16) & 0x3, 2)))
    o.append('chanAssign             : %s   (255 = channel disabled)' % rp['chanAssign'])
    o.append('rxTxCpuConfig          : %s' % rp['rxTxCpuConfig'])
    o.append('orxCpuConfig           : %s' % rp['orxCpuConfig'])
    o.append('rf0Mux EastTx/WestTx/EastRx/WestRx : %d/%d/%d/%d'
             % (rp['rf0MuxEastTx'], rp['rf0MuxWestTx'], rp['rf0MuxEastRx'], rp['rf0MuxWestRx']))
    pid = bytes(rp['productId'])
    o.append('pid                    : %d' % rp['pid'])
    o.append('productId              : %s  (ascii %r)' % (list(pid), pid.split(b'\0')[0]))
    o.append('featureMask            : %s' % ' '.join('%02X' % b for b in rp['featureMask']))
    o.append('profileChecksum        : 0x%08X' % rp['profileChecksum'])
    return o


def chan_summary(prof):
    rp = prof['radioProfile']
    o = []
    for i, r in enumerate(rp['rxConfig']):
        used = i in [a for a in rp['chanAssign'] if a != 255]
        o.append('rxConfig[%d] %s' % (i, '(referenced by chanAssign)' if used else '(unused)'))
        o.append('  ibw_kHz=%d ibwCenterFreq_kHz=%d tia1dB_Bw_kHz=%d tia3dB_Bw_kHz=%d'
                 % (r['ibw_kHz'], r['ibwCenterFreq_kHz'], r['tia1dB_Bw_kHz'], r['tia3dB_Bw_kHz']))
        o.append('  adcClockRate_kHz=%d iQRate_kHz=%d rxOutputRate_kHz=%d pfirOutputRate_kHz=%d routRate_kHz=%d'
                 % (r['adcClockRate_kHz'], r['iQRate_kHz'], r['rxOutputRate_kHz'],
                    r['pfirOutputRate_kHz'], r['routRate_kHz']))
        o.append('  totalDecimation=%d dpFilterSel=%d hb2Enable=%d rxHb2OutClk_kHz=%d'
                 % (r['totalDecimation'], r['dpFilterSel'], r['hb2Enable'], r['rxHb2OutClk_kHz']))
        o.append('  clk dividers: rin=%d agc=%d dcOffset=%d fir1In=%d fir2In=%d hb2In=%d hb2Out=%d rout=%d'
                 % (r['rxRinClkDiv'], r['rxAgcClkDiv'], r['rxDcOffsetDiv'], r['rxFir1InClkDiv'],
                    r['rxFir2InClkDiv'], r['rxHb2InClkDiv'], r['rxHb2OutClkDiv'], r['routClkDiv']))
        for b, d in enumerate(r['rxddc']):
            o.append('  rxddc[%d]: ncoEnabled=%d rxBandEnb=%d totalDecimation=%d ncoFreqin_kHz=%d ncoFtw=%d'
                     % (b, d['ncoEnabled'], d['rxBandEnb'], d['totalDecimation'],
                        d['ncoFreqin_kHz'], d['ncoFtw']))
            o.append('            tinClockFreq_kHz=%d hb3/2/1En=%d/%d/%d rfCenterFreq_kHz=%d '
                     'instBw_kHz=%d inputSigBw_kHz=%d resampleMode=%d rxGainDelay=%d'
                     % (d['tinClockFreq_kHz'], d['hb3Enable'], d['hb2Enable'], d['hb1Enable'],
                        d['rfCenterFreq_kHz'], d['instBw_kHz'], d['inputSigBw_kHz'],
                        d['resampleMode'], d['rxGainDelay']))
        p = r['rxPfirBank']
        nz = sum(1 for c in p['pfirCoef'] if c != 0)
        o.append('  rxPfirBank: enable=%d gain=%d sym=%d nonZeroCoefs=%d/24 coefs=%s'
                 % (p['enable'], p['gain'], p['sym'], nz, p['pfirCoef']))
        c = r['clkGenConfig']
        o.append('  clkGenConfig: div1enb=%d div3enb=%d intDiv=%d clkDiv=%d ; loLeafDiv=%d '
                 'clkdiv1p5enable=%d clkdiv1p3enable=%d'
                 % (c['div1enb'], c['div3enb'], c['intDiv'], c['clkDiv'],
                    r['loLeafDiv'], r['clkdiv1p5enable'], r['clkdiv1p3enable']))
    for i, t in enumerate(rp['txConfig']):
        o.append('txConfig[%d]' % i)
        o.append('  ibw_kHz=%d ibwCenterFreq_kHz=%d butterFilter_kHz=%d txDacRate_kHz=%d txOutputRate_kHz=%d'
                 % (t['ibw_kHz'], t['ibwCenterFreq_kHz'], t['butterFilter_kHz'],
                    t['txDacRate_kHz'], t['txOutputRate_kHz']))
        for b, d in enumerate(t['txduc']):
            o.append('  txduc[%d]: ncoEnabled=%d totalDecimation(interp)=%d ncoFreqin_kHz=%d ncoFtw=%d '
                     'tinClockFreq_kHz=%d hb3/2/1En=%d/%d/%d rfCenterFreq_kHz=%d instBw_kHz=%d inputSigBw_kHz=%d'
                     % (b, d['ncoEnabled'], d['totalDecimation'], d['ncoFreqin_kHz'], d['ncoFtw'],
                        d['tinClockFreq_kHz'], d['hb3Enable'], d['hb2Enable'], d['hb1Enable'],
                        d['rfCenterFreq_kHz'], d['instBw_kHz'], d['inputSigBw_kHz']))
        o.append('  txFir1/2/3En=%d/%d/%d txInt3En=%d txPfirClkDiv=%d txPfirClk_kHz=%d'
                 % (t['txFir1Enable'], t['txFir2Enable'], t['txFir3Enable'],
                    t['txInt3Enable'], t['txPfirClkDiv'], t['txPfirClk_kHz']))
        o.append('  clk dividers: dac=%d tout=%d fir2Out=%d fir1In=%d fir2In=%d fir1Out=%d atten=%d lpbkHb1Out=%d'
                 % (t['txDacClkDiv'], t['txToutClockDiv'], t['txFir2OutClkDiv'], t['txFir1InClkDiv'],
                    t['txFir2InClkDiv'], t['txFir1OutClkDiv'], t['txAttenClkDiv'], t['lpbkHb1OutClkDiv']))
        o.append('  lpbkHb1OutRate_kHz=%d lpbkHb1enb=%d lpbkReSampleEnb=%d lpbkCoarseNcoFtw=%d lpbkAdcClkRate_kHz=%d'
                 % (t['lpbkHb1OutRate_kHz'], t['lpbkHb1enb'], t['lpbkReSampleEnb'],
                    t['lpbkCoarseNcoFtw'], t['lpbkAdcClkRate_kHz']))
        f = t['fscConfig']
        o.append('  fscConfig: lb(n,d,w)=(%d,%d,%d) tx(n,d,w)=(%d,%d,%d) rx(n,d,w)=(%d,%d,%d) '
                 'fastClkDiv=%d slowClkDiv=%d fastClk_kHz=%d slowClk_kHz=%d'
                 % (f['lbn'], f['lbd'], f['lbw'], f['txn'], f['txd'], f['txw'],
                    f['rxn'], f['rxd'], f['rxw'], f['fastClkDiv'], f['slowClkDiv'],
                    f['fastClk_kHz'], f['slowClk_kHz']))
        o.append('  maxTxSynBw_kHz=%d maxTxInstBw_kHz=%d maxTxTestToneBw_kHz=%d txAttenDelay=%d lowNoiseModeEnb=%d'
                 % (t['maxTxSynBw_kHz'], t['maxTxInstBw_kHz'], t['maxTxTestToneBw_kHz'],
                    t['txAttenDelay'], t['lowNoiseModeEnb']))
    for i, p in enumerate(rp['txPfirBank']):
        nzi = sum(1 for c in p['pfirCoefI'] if c != 0)
        nzq = sum(1 for c in p['pfirCoefQ'] if c != 0)
        o.append('txPfirBank[%d]: enable=%d gain=%d sym=%d nonZero I/Q=%d/%d  I=%s'
                 % (i, p['enable'], p['gain'], p['sym'], nzi, nzq, p['pfirCoefI']))
    for i, r in enumerate(rp['orxConfig']):
        o.append('orxConfig[%d]' % i)
        o.append('  sbw_kHz=%d sbwCenterFreq_kHz=%d adcClockRate_kHz=%d iQRate_kHz=%d orxOutputRate_kHz=%d'
                 % (r['sbw_kHz'], r['sbwCenterFreq_kHz'], r['adcClockRate_kHz'],
                    r['iQRate_kHz'], r['orxOutputRate_kHz']))
        o.append('  orxRinClockRate_kHz=%d orxHb2OutRate_kHz=%d orxHb1OutRate_kHz=%d totalDecimation=%d'
                 % (r['orxRinClockRate_kHz'], r['orxHb2OutRate_kHz'],
                    r['orxHb1OutRate_kHz'], r['totalDecimation']))
        o.append('  dec3En=%d stageMode=%d fir2En=%d fir1En=%d hb2En=%d hb1En=%d rinEn=%d'
                 % (r['dec3Enable'], r['stageMode'], r['fir2Enable'], r['fir1Enable'],
                    r['hb2Enable'], r['hb1Enable'], r['rinEnable']))
        o.append('  NCO: adcOut=%d dp=%d adcOutArray=%s dpArray=%s'
                 % (r['orxAdcOutNcoFreq_kHz'], r['orxDpNcoFreq_khz'],
                    r['orxAdcOutNcoFreqArray_kHz'], r['orxDpNcoFreqArray_kHz']))
    return o


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def decode_file(path, args):
    data = open(path, 'rb').read()
    blocks, expected = container_layout(len(data))
    dp_size = sizeof('adrv903x_DeviceProfile_t')

    print('=' * 100)
    print('FILE: %s   (%d bytes)' % (path, len(data)))
    print('=' * 100)
    print()
    print('--- CONTAINER ---')
    print('sizeof(adrv903x_DeviceProfile_t) = %d  (computed from headers, pack(1))' % dp_size)
    if len(data) == dp_size:
        print('file size == sizeof(DeviceProfile) -> adi_adrv903x_InitDataExtract would return')
        print('  ADI_ADRV903X_EXTRACT_INIT_DATA_LEGACY_PROFILE_BIN  (adi_adrv903x_utilities.c:7052-7056)')
    else:
        print('file size  > sizeof(DeviceProfile) -> adrv903x_LoadBinFile() is called with')
        print('  fileOffset = %d, and InitDataExtract returns' % dp_size)
        print('  ADI_ADRV903X_EXTRACT_INIT_DATA_POPULATED  (adi_adrv903x_utilities.c:7066-7073)')
    print()
    print('%-16s %-34s %8s %8s %8s  %s' % ('BLOCK', 'C TYPE', 'OFFSET', 'SIZE', 'END', 'MAGIC'))
    ok = True
    for (label, st, off, sz, h) in blocks:
        magic = ''
        if h is not None:
            got = data[off:off + 16]
            magic = ('hash OK' if got == h else 'HASH MISMATCH got=' + got.hex())
            if got != h:
                ok = False
        print('%-16s %-34s %8d %8d %8d  %s' % (label, st, off, sz, off + sz, magic))
    print('total expected = %d, actual file size = %d  -> %s'
          % (expected, len(data), 'MATCH' if expected == len(data) else 'MISMATCH'))
    print()

    # ---- checksum ------------------------------------------------------
    prof = to_dict(data, 0, 'adrv903x_DeviceProfile_t')
    stored = prof['radioProfile']['profileChecksum']
    cks_off = 3948
    cands = {
        'CRC32(bytes 0..%d) final' % (cks_off - 1): crc32_adi(data[0:cks_off], 0, True),
        'CRC32(bytes 0..%d) no-final' % (cks_off - 1): crc32_adi(data[0:cks_off], 0, False),
        'CRC32(bytes 0..%d incl. zeroed cks) final' % (dp_size - 1):
            crc32_adi(data[0:cks_off] + b'\x00\x00\x00\x00', 0, True),
    }
    print('--- PROFILE CHECKSUM (adrv903x_RadioProfile_t.profileChecksum @ 0x%04X / %d) ---'
          % (cks_off, cks_off))
    print('stored value                 : 0x%08X' % stored)
    for k, v in cands.items():
        print('%-46s: 0x%08X   %s' % (k, v, 'MATCH' if v == stored else ''))
    print('(CRC engine = adrv903x_Crc32ForChunk(), adrv903x_cpu.c:1337-1381)')
    print()

    # ---- summaries -----------------------------------------------------
    print('--- CLOCKS / TOP-LEVEL ---')
    for line in clock_summary(prof):
        print(line)
    print()
    print('--- JESD204 ---')
    for line in jesd_summary(prof):
        print(line)
    print()
    print('--- RX / TX / ORX CHANNEL PROFILES ---')
    for line in chan_summary(prof):
        print(line)
    print()

    # ---- trailing blocks ----------------------------------------------
    tail = {}
    for (label, st, off, sz, h) in blocks[1:]:
        tail[label] = to_dict(data, off + 16, st)
    if not tail:
        print('--- NO EMBEDDED Init/PostMcsInit BLOCKS (LEGACY_PROFILE_BIN) ---')
        print()
        if args.all_fields:
            print('--- EVERY FIELD, BY BYTE OFFSET ---')
            print('%8s  %-8s %-78s %s' % ('OFFSET', 'CTYPE', 'FIELD', 'VALUE'))
            leaves = []
            walk(data, 0, 'adrv903x_DeviceProfile_t', '', leaves)
            for (off, p, ct, val) in leaves:
                print('%8d  %-8s %-78s %s' % (off, ct, p, fmt_val(val)))
            print()
        return data, prof, tail
    v = tail['apiVersion']
    print('--- EMBEDDED VERSIONS ---')
    print('apiVersion    : %d.%d.%d.%d' % (v['majorVer'], v['minorVer'], v['maintenanceVer'], v['buildVer']))
    f = tail['cpuFwVersion']
    print('cpuFwVersion  : %d.%d.%d.%d  buildType=%d'
          % (f['commVer.majorVer'], f['commVer.minorVer'],
             f['commVer.maintenanceVer'], f['commVer.buildVer'], f['cpuFwBuildType']))
    v = tail['streamVersion']
    print('streamVersion : %d.%d.%d.%d' % (v['majorVer'], v['minorVer'], v['maintenanceVer'], v['buildVer']))
    print()
    ini = tail['init']
    print('--- adi_adrv903x_Init_t (embedded) ---')
    fp = bytes(ini['cpuMemDump.filePath']).split(b'\0')[0]
    print('spiOptionsInit: allowSpiStreaming=%d allowAhbAutoIncrement=%d allowAhbSpiFifoMode=%d'
          % (ini['spiOptionsInit.allowSpiStreaming'], ini['spiOptionsInit.allowAhbAutoIncrement'],
             ini['spiOptionsInit.allowAhbSpiFifoMode']))
    print('clocks.DevClkOnChipTermResEn = %d' % ini['clocks.DevClkOnChipTermResEn'])
    print('cpuMemDump.filePath = %r' % fp)
    for i, rc in enumerate(ini['rx.rxChannelCfg']):
        print('  rxChannelCfg[%d]: formatSelect=%d intSampleResolution=%d intEmbeddedBits=%d '
              'intParity=%d rxGainIndexInit=%d externalLnaGain=%d tempCompensationEnable=%d'
              % (i, rc['rxDataFormat.formatSelect'],
                 rc['rxDataFormat.integerConfigSettings.intSampleResolution'],
                 rc['rxDataFormat.integerConfigSettings.intEmbeddedBits'],
                 rc['rxDataFormat.integerConfigSettings.intParity'],
                 rc['rxGainIndexInit'], rc['rxDataFormat.externalLnaGain'],
                 rc['rxDataFormat.tempCompensationEnable']))
    for i, tc in enumerate(ini['tx.txChannelCfg']):
        print('  txChannelCfg[%d]: txAttenInit_mdB=%d txAttenStepSize=%d updateSrc=%d updateTrg=%d '
              'srdEnable=%d rampDownMask=0x%08X'
              % (i, tc['txAttenInit_mdB'], tc['txAttenCfg.txAttenStepSize'],
                 tc['txAttenCfg.updateCfg.srcCfg.updateSrc'],
                 tc['txAttenCfg.updateCfg.trgCfg.updateTrg'],
                 tc['srlCfg.srdEnable'], tc['protectionRampCfg.rampDownMask']))
    for i, u in enumerate(ini['uart']):
        print('  uart[%d]: enable=%d pinSelect=%d' % (i, u['enable'], u['pinSelect']))
    print('  gpIntPreInit: gpInt0 lower=0x%016X upper=0x%016X / gpInt1 lower=0x%016X upper=0x%016X'
          % (ini['gpIntPreInit.gpInt0Mask.lowerMask'], ini['gpIntPreInit.gpInt0Mask.upperMask'],
             ini['gpIntPreInit.gpInt1Mask.lowerMask'], ini['gpIntPreInit.gpInt1Mask.upperMask']))
    print()
    pm = tail['postMcsInit']
    print('--- adi_adrv903x_PostMcsInit_t (embedded) ---')
    for k in ('radioCtrlCfg.txRadioCtrlModeCfg.txEnableMode',
              'radioCtrlCfg.txRadioCtrlModeCfg.txChannelMask',
              'radioCtrlCfg.rxRadioCtrlModeCfg.rxEnableMode',
              'radioCtrlCfg.rxRadioCtrlModeCfg.rxChannelMask',
              'radioCtrlCfg.orxRadioCtrlModeCfg.orxEnableMode',
              'radioCtrlCfg.orxRadioCtrlModeCfg.orxChannelMask',
              'radioCtrlTxRxEnPinSel', 'radioCtrlTxRxEnCfgSel',
              'initCals.rxChannelMask', 'initCals.txChannelMask',
              'initCals.orxChannelMask', 'initCals.warmBoot'):
        print('  %-56s = %s' % (k, pm[k]))
    print('  initCals.calMask                                         = 0x%016X -> %s'
          % (pm['initCals.calMask'], init_cal_names(pm['initCals.calMask'])))
    for k in ('radioCtrlGpioCfg.txEnMapping', 'radioCtrlGpioCfg.txAltMapping',
              'radioCtrlGpioCfg.rxEnMapping', 'radioCtrlGpioCfg.rxAltMapping'):
        print('  %-56s = %s' % (k, pm[k]))
    print('  gpIntPostInit: gpInt0 lower=0x%016X upper=0x%016X / gpInt1 lower=0x%016X upper=0x%016X'
          % (pm['gpIntPostInit.gpInt0Mask.lowerMask'], pm['gpIntPostInit.gpInt0Mask.upperMask'],
             pm['gpIntPostInit.gpInt1Mask.lowerMask'], pm['gpIntPostInit.gpInt1Mask.upperMask']))
    print()

    if args.all_fields:
        print('--- EVERY FIELD, BY BYTE OFFSET ---')
        print('%8s  %-8s %-78s %s' % ('OFFSET', 'CTYPE', 'FIELD', 'VALUE'))
        leaves = []
        walk(data, 0, 'adrv903x_DeviceProfile_t', '', leaves)
        for (off, p, ct, val) in leaves:
            print('%8d  %-8s %-78s %s' % (off, ct, p, fmt_val(val)))
        for (label, st, off, sz, h) in blocks[1:]:
            print('%8d  %-8s %-78s %s' % (off, 'u8[16]', label + '.STRUCT_HASH', data[off:off + 16].hex()))
            leaves = []
            walk(data, off + 16, st, label, leaves)
            for (o2, p, ct, val) in leaves:
                print('%8d  %-8s %-78s %s' % (o2, ct, p, fmt_val(val)))
        print()

    return data, prof, tail


def dump_sizes():
    print('%-40s %8s' % ('C TYPE', 'sizeof'))
    for n in STRUCTS:
        print('%-40s %8d   %s' % (n, sizeof(n), STRUCTS[n][0]))


def diff_files(a, b, pa, pb):
    da, dbb = a, b
    print('=' * 100)
    print('BYTE-LEVEL DIFF: %s  vs  %s' % (os.path.basename(pa), os.path.basename(pb)))
    print('=' * 100)
    if len(da) != len(dbb):
        print('sizes differ: %d vs %d' % (len(da), len(dbb)))
    n = min(len(da), len(dbb))
    diffs = [i for i in range(n) if da[i] != dbb[i]]
    print('%d differing bytes out of %d' % (len(diffs), n))
    # group into runs
    runs = []
    for i in diffs:
        if runs and i == runs[-1][1] + 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    print('%d differing runs:' % len(runs))
    # map offsets back to field names
    leaves = []
    walk(da, 0, 'adrv903x_DeviceProfile_t', '', leaves)
    blocks, _ = container_layout(len(da))
    for (label, st, off, sz, h) in blocks[1:]:
        leaves.append((off, label + '.STRUCT_HASH', 'u8[16]', None))
        walk(da, off + 16, st, label, leaves)
    leaves.sort(key=lambda x: x[0])

    def field_at(o):
        best = None
        for (fo, p, ct, v) in leaves:
            if fo <= o:
                best = (fo, p, ct)
            else:
                break
        return best

    for (s, e) in runs:
        f = field_at(s)
        loc = '%s (+%d)' % (f[1], s - f[0]) if f else '?'
        print('  [%5d .. %5d] (%d bytes)  %-72s A=%s  B=%s'
              % (s, e, e - s + 1, loc, da[s:e + 1].hex(), dbb[s:e + 1].hex()))
    print()
    print('DECODED DIFF (leaf fields whose value differs):')
    la, lb = [], []
    walk(da, 0, 'adrv903x_DeviceProfile_t', '', la)
    walk(dbb, 0, 'adrv903x_DeviceProfile_t', '', lb)
    for (label, st, off, sz, h) in blocks[1:]:
        walk(da, off + 16, st, label, la)
        walk(dbb, off + 16, st, label, lb)
    for (x, y) in zip(la, lb):
        if x[3] != y[3]:
            print('  %8d  %-70s  A=%-24s B=%s' % (x[0], x[1], fmt_val(x[3]), fmt_val(y[3])))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='*', help='profile .bin file(s)')
    ap.add_argument('--all-fields', action='store_true',
                    help='print every leaf field with its byte offset')
    ap.add_argument('--sizes', action='store_true', help='print sizeof() of every struct and exit')
    ap.add_argument('--diff', action='store_true', help='byte + decoded diff of the two given files')
    ap.add_argument('--json', metavar='OUT', help='dump the decoded profile as JSON')
    args = ap.parse_args()

    if args.sizes:
        dump_sizes()
        return

    if not args.files:
        ap.error('no input files')

    results = []
    for p in args.files:
        results.append((p,) + decode_file(p, args))

    if args.json and results:
        with open(args.json, 'w') as fh:
            json.dump({'profile': results[0][2], 'tail': results[0][3]}, fh, indent=1)

    if args.diff and len(results) == 2:
        diff_files(results[0][1], results[1][1], results[0][0], results[1][0])


if __name__ == '__main__':
    main()
