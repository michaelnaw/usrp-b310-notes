#
# b310_image_core_tb — simulate a generated B310 image core with XSim.
#
# Usage (from this directory, Vivado env sourced via the b300 setupenv.sh):
#   make xsim IMAGE=min        # IMAGE selects $(UHD_FPGA_DIR)/usrp3/top/b300/build-<IMAGE>
#   make xsim IMAGE_DIR=/abs/path/to/build-dir
#
IMAGE     ?= min
# Path to the fpga/ directory of a UHD checkout carrying the 2026.1 port patch (../port-vivado-2026.1.patch)
UHD_FPGA_DIR ?= $(error set UHD_FPGA_DIR=/path/to/uhd/fpga)
IMAGE_DIR ?= $(UHD_FPGA_DIR)/usrp3/top/b300/build-$(IMAGE)
BASE_DIR   = $(UHD_FPGA_DIR)/usrp3/top
BUILD_DIR  = $(IMAGE_DIR)
# Simulate with the real part so the IP already generated for the builds is reused
ARCH       = kintex7
PART_ID    = xc7k325t/fbg676/-1
BUILD_IP_DIR ?= $(UHD_FPGA_DIR)/usrp3/top/b300/build-ip
# Images that inherit b310_radio_base.yml carry DUC/DDC, which need lib IP + sim netlists
WITH_DUCDDC ?= 1

include $(BASE_DIR)/../tools/make/viv_sim_preamble.mak

# Everything the image core needs: RFNoC core/utils, the image's own block list
# (generated Makefile.inc: block Makefile.srcs + rfnoc_image_core.sv), plus libs the
# blocks pull in.
include $(BASE_DIR)/../lib/rfnoc/Makefile.srcs
include $(BASE_DIR)/../lib/axi4s_sv/Makefile.srcs
include $(BASE_DIR)/../lib/fifo/Makefile.srcs
include $(BASE_DIR)/../lib/control/Makefile.srcs
include $(BASE_DIR)/../lib/axi/Makefile.srcs
include $(BASE_DIR)/../lib/dsp/Makefile.srcs
include $(BASE_DIR)/../lib/timing/Makefile.srcs
include $(IMAGE_DIR)/Makefile.inc
ifeq ($(WITH_DUCDDC),1)
include $(LIB_IP_DIR)/axi_hb47/Makefile.inc
include $(LIB_IP_DIR)/complex_multiplier_dds/Makefile.inc
include $(LIB_IP_DIR)/dds_sin_cos_lut_only/Makefile.inc
include $(BASE_DIR)/x300/coregen_dsp/Makefile.srcs
IP_DESIGN_SRCS = $(LIB_IP_AXI_HB47_SRCS) $(LIB_IP_COMPLEX_MULTIPLIER_DDS_SRCS) $(LIB_IP_DDS_SIN_COS_LUT_ONLY_SRCS) $(COREGEN_DSP_SRCS)
IP_SIM_SRCS = $(abspath $(IP_BUILD_DIR)/axi_hb47/sim/axi_hb47.vhd) \
  $(abspath modelsim_proj/axi_hb47.mif) \
  $(abspath $(IP_BUILD_DIR)/dds_sin_cos_lut_only/sim/dds_sin_cos_lut_only.vhd) \
  $(abspath $(IP_BUILD_DIR)/complex_multiplier_dds/sim/complex_multiplier_dds.vhd) \
  $(VIVADO_PATH)/data/verilog/src/glbl.v
SIM_TOP_EXTRA = glbl
$(abspath modelsim_proj/axi_hb47.mif) : $(LIB_IP_AXI_HB47_OUTS)
	mkdir -p modelsim_proj
	cp $(abspath $(IP_BUILD_DIR)/axi_hb47/axi_hb47.mif) $(abspath modelsim_proj/axi_hb47.mif)
endif

DESIGN_SRCS += $(abspath \
$(RFNOC_FRAMEWORK_SRCS) \
$(RFNOC_SRCS) \
$(AXI4S_SV_SRCS) \
$(FIFO_SRCS) \
$(CONTROL_LIB_SRCS) \
$(AXI_SRCS) \
$(DSP_SRCS) \
$(TIMING_SRCS) \
$(IP_DESIGN_SRCS) \
$(RFNOC_IMAGE_CORE_SRCS) \
$(RFNOC_OOT_SRCS) \
)

# expect.svh lives in the image dir; make it findable as an include
INC_SRCS += $(abspath $(IMAGE_DIR)/expect.svh)

SIM_TOP = b310_image_core_tb $(SIM_TOP_EXTRA)
SIM_SRCS = $(IP_SIM_SRCS) $(abspath b310_image_core_tb.sv)

include $(BASE_DIR)/../tools/make/viv_simulator.mak
