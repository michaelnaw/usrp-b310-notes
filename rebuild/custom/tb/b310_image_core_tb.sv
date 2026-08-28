//
// b310_image_core_tb — drive a generated B310 rfnoc_image_core over its PCIe CHDR port
// exactly as the UHD host would: management packets (discover + route + SEP config),
// control packets (kernel and block registers), then data.
//
// The DUT is whatever rfnoc_image_core.sv the Makefile's IMAGE_DIR points at; the
// expectations come from $(IMAGE_DIR)/expect.svh (gen_expect.py).
//
// Milestone 1 (this file): reset, topology discovery, routes, SEP config, kernel global
// registers, every block's NOC_ID through the control crossbar.
//

`default_nettype none

module b310_image_core_tb;

  `include "test_exec.svh"
  `include "expect.svh"
  import PkgTestExec::*;
  import rfnoc_chdr_utils_pkg::*;
  import PkgChdrData::*;
  import PkgChdrBfm::*;

  //---------------------------------------------------------------------------
  // Parameters
  //---------------------------------------------------------------------------

  localparam int    CHDR_W    = 128;
  localparam [15:0] PROTOVER  = {8'd2, 8'd0};
  localparam [15:0] DEV_ID    = 16'hB310;
  localparam [15:0] EPID_HOST = 16'h0001;
  localparam [15:0] EPID_BASE = 16'h0100;   // SEP n gets EPID_BASE + n
  localparam [9:0]  PORT_HOST = 10'd0;      // crossbar port of the PCIe transport
  localparam int    MAX_SEPS  = 8;
  localparam bit    VERBOSE   = 0;

  typedef ChdrData #(CHDR_W)::chdr_word_t chdr_word_t;

  //---------------------------------------------------------------------------
  // Clocks and resets
  //---------------------------------------------------------------------------

  bit chdr_clk, ctrl_clk, radio_clk, ce_clk, dram_clk;
  bit core_arst;
  sim_clock_gen #(.PERIOD(6.667), .AUTOSTART(1)) chdr_clk_gen  (chdr_clk,  core_arst); // 150 MHz bus_clk
  // ctrl_clk starts late: at the first ctrl edge the kernel's backend config bus is still X
  // in simulation, and backend_iface's edge-triggered reset synchronizers would latch that X
  // permanently (a sim-only artefact; hardware registers power up defined).
  sim_clock_gen #(.PERIOD(25.0),  .AUTOSTART(0)) ctrl_clk_gen  (ctrl_clk,  );          // 40 MHz clk_40mhz
  sim_clock_gen #(.PERIOD(8.0),   .AUTOSTART(1)) radio_clk_gen (radio_clk, );          // 125 MHz
  sim_clock_gen #(.PERIOD(5.0),   .AUTOSTART(1)) ce_clk_gen    (ce_clk,    );          // 200 MHz
  sim_clock_gen #(.PERIOD(5.0),   .AUTOSTART(1)) dram_clk_gen  (dram_clk,  );          // 200 MHz ddr3_axi_clk_x2

  //---------------------------------------------------------------------------
  // Host side: CHDR BFM on the PCIe port
  //---------------------------------------------------------------------------

  AxiStreamIf #(CHDR_W) m_host_chdr (chdr_clk, core_arst);   // host -> DUT (s_pcie)
  AxiStreamIf #(CHDR_W) s_host_chdr (chdr_clk, core_arst);   // DUT -> host (m_pcie)
  ChdrBfm #(CHDR_W) host = new(m_host_chdr, s_host_chdr);

  //---------------------------------------------------------------------------
  // Radio side stub: ctrlport responder + sample source/sink + time
  //---------------------------------------------------------------------------

  wire        radio_ctrl_req_wr, radio_ctrl_req_rd;
  wire [19:0] radio_ctrl_req_addr;
  wire [31:0] radio_ctrl_req_data;
  reg         radio_ctrl_resp_ack  = 1'b0;
  reg  [31:0] radio_ctrl_resp_data = 32'h0;
  reg  [31:0] radio_regs [logic [19:0]];   // sparse register file behind the radio ctrlport

  always @(posedge radio_clk) begin
    radio_ctrl_resp_ack <= radio_ctrl_req_wr | radio_ctrl_req_rd;
    if (radio_ctrl_req_wr) radio_regs[radio_ctrl_req_addr] = radio_ctrl_req_data;
    if (radio_ctrl_req_rd) radio_ctrl_resp_data <= radio_regs.exists(radio_ctrl_req_addr) ? radio_regs[radio_ctrl_req_addr] : 32'hDEAD0000;
  end

  reg  [63:0] radio_time = 64'h0;
  reg  [63:0] radio_rx_data = 64'h0;      // {ch1, ch0} 32-bit sc16 each, spc = 1
  reg  [1:0]  radio_rx_stb  = 2'b00;
  wire [1:0]  radio_rx_running;
  wire [63:0] radio_tx_data;
  reg  [1:0]  radio_tx_stb  = 2'b00;
  wire [1:0]  radio_tx_running;
  reg  [15:0] rx_ramp = 16'h0;
  always @(posedge radio_clk) begin
    radio_time    <= radio_time + 1;
    rx_ramp       <= rx_ramp + 1;
    radio_rx_data <= {16'(rx_ramp + 16'h8000), rx_ramp, 16'(~rx_ramp), rx_ramp}; // ch1: I=ramp, Q=ramp+0x8000; ch0: I=ramp, Q=~ramp
    radio_rx_stb  <= 2'b11;
    radio_tx_stb  <= 2'b11;
  end

  //---------------------------------------------------------------------------
  // DUT
  //---------------------------------------------------------------------------

  // DRAM AXI: 8 channels concatenated; tied off for milestone 1 (ready low, no responses)
  localparam int NUM_AXI = 8;
  wire [NUM_AXI-1:0]     m_axi_awvalid, m_axi_wvalid, m_axi_arvalid, m_axi_bready, m_axi_rready;

  rfnoc_image_core #(
    .CHDR_W   (CHDR_W),
    .PORT_W   (CHDR_W),
    .PROTOVER (PROTOVER)
  ) dut (
    .chdr_aclk                  (chdr_clk),
    .ctrl_aclk                  (ctrl_clk),
    .core_arst                  (core_arst),
    .radio_clk                  (radio_clk),
    .ce_clk                     (ce_clk),
    .dram_clk                   (dram_clk),
    .device_id                  (DEV_ID),
    .m_ctrlport_radio0_req_wr       (radio_ctrl_req_wr),
    .m_ctrlport_radio0_req_rd       (radio_ctrl_req_rd),
    .m_ctrlport_radio0_req_addr     (radio_ctrl_req_addr),
    .m_ctrlport_radio0_req_data     (radio_ctrl_req_data),
    .m_ctrlport_radio0_req_byte_en  (),
    .m_ctrlport_radio0_req_has_time (),
    .m_ctrlport_radio0_req_time     (),
    .m_ctrlport_radio0_resp_ack     (radio_ctrl_resp_ack),
    .m_ctrlport_radio0_resp_status  (2'b00),
    .m_ctrlport_radio0_resp_data    (radio_ctrl_resp_data),
    .radio_time                 (radio_time),
    .radio_rx_data_radio0       (radio_rx_data),
    .radio_rx_stb_radio0        (radio_rx_stb),
    .radio_rx_running_radio0    (radio_rx_running),
    .radio_tx_data_radio0       (radio_tx_data),
    .radio_tx_stb_radio0        (radio_tx_stb),
    .radio_tx_running_radio0    (radio_tx_running),
    .axi_rst                    (core_arst),
    .m_axi_awid (), .m_axi_awaddr (), .m_axi_awlen (), .m_axi_awsize (), .m_axi_awburst (),
    .m_axi_awlock (), .m_axi_awcache (), .m_axi_awprot (), .m_axi_awqos (), .m_axi_awregion (),
    .m_axi_awuser (), .m_axi_awvalid (m_axi_awvalid), .m_axi_awready ({NUM_AXI{1'b0}}),
    .m_axi_wdata (), .m_axi_wstrb (), .m_axi_wlast (), .m_axi_wuser (),
    .m_axi_wvalid (m_axi_wvalid), .m_axi_wready ({NUM_AXI{1'b0}}),
    .m_axi_bid ({NUM_AXI{8'h0}}), .m_axi_bresp ({NUM_AXI{2'b00}}), .m_axi_buser ({NUM_AXI{1'b0}}),
    .m_axi_bvalid ({NUM_AXI{1'b0}}), .m_axi_bready (m_axi_bready),
    .m_axi_arid (), .m_axi_araddr (), .m_axi_arlen (), .m_axi_arsize (), .m_axi_arburst (),
    .m_axi_arlock (), .m_axi_arcache (), .m_axi_arprot (), .m_axi_arqos (), .m_axi_arregion (),
    .m_axi_aruser (), .m_axi_arvalid (m_axi_arvalid), .m_axi_arready ({NUM_AXI{1'b0}}),
    .m_axi_rid ({NUM_AXI{8'h0}}), .m_axi_rdata ({NUM_AXI{512'h0}}), .m_axi_rresp ({NUM_AXI{2'b00}}),
    .m_axi_rlast ({NUM_AXI{1'b0}}), .m_axi_ruser ({NUM_AXI{1'b0}}), .m_axi_rvalid ({NUM_AXI{1'b0}}),
    .m_axi_rready (m_axi_rready),
    .dna                        (),
    .s_pcie_tdata               (m_host_chdr.tdata),
    .s_pcie_tlast               (m_host_chdr.tlast),
    .s_pcie_tvalid              (m_host_chdr.tvalid),
    .s_pcie_tready              (m_host_chdr.tready),
    .m_pcie_tdata               (s_host_chdr.tdata),
    .m_pcie_tlast               (s_host_chdr.tlast),
    .m_pcie_tvalid              (s_host_chdr.tvalid),
    .m_pcie_tready              (s_host_chdr.tready)
  );

  //---------------------------------------------------------------------------
  // Host-side helpers
  //---------------------------------------------------------------------------

  int mgmt_seqnum = 0;
  int ctrl_seqnum = 0;

  // Packets arriving from the DUT are a mix of replies and data; keep what we are not
  // waiting for in a queue so nothing is lost.
  ChdrPacket #(CHDR_W) rx_q[$];
  task automatic get_pkt_of_type(input chdr_pkt_type_t types[$], output ChdrPacket #(CHDR_W) pkt);
    foreach (rx_q[i]) begin
      foreach (types[t]) if (rx_q[i].header.pkt_type == types[t]) begin pkt = rx_q[i]; rx_q.delete(i); return; end
    end
    forever begin
      ChdrPacket #(CHDR_W) got;
      host.get_chdr(got);
      foreach (types[t]) if (got.header.pkt_type == types[t]) begin pkt = got; return; end
      rx_q.push_back(got);
    end
  endtask

  // Send one management packet and wait for the reply
  task automatic mgmt_xact(input chdr_header_t tx_hdr, input chdr_mgmt_t tx_pl,
                           output chdr_header_t rx_hdr, output chdr_mgmt_t rx_pl);
    timeout_t to;
    ChdrPacket #(CHDR_W) tx = new(), rx;
    tx.write_mgmt(tx_hdr, tx_pl);
    test.start_timeout(to, 20us, "Waiting for management reply");
    if (VERBOSE) begin $write("Tx "); tx.print(); end
    host.put_chdr(tx.copy());
    get_pkt_of_type({CHDR_MANAGEMENT}, rx);
    test.end_timeout(to);
    rx.read_mgmt(rx_hdr, rx_pl);
    if (VERBOSE) begin $write("Rx "); rx.print(); end
  endtask

  function automatic chdr_mgmt_t new_mgmt(int num_hops);
    chdr_mgmt_t pl;
    pl.header = '{default:'0, prot_ver:PROTOVER, chdr_width:translate_chdr_w(CHDR_W), src_epid:EPID_HOST};
    pl.header.num_hops = num_hops;
    pl.ops.delete();
    return pl;
  endfunction

  function automatic chdr_header_t new_mgmt_hdr(logic [15:0] dst_epid = 16'h0);
    return '{pkt_type:CHDR_MANAGEMENT, seq_num:mgmt_seqnum++, dst_epid:dst_epid, default:'0};
  endfunction

  // Read a 32-bit register through the control crossbar: via SEP ep0 (EPID_BASE) to
  // ctrl-crossbar port `port`, ctrlport address `addr`.
  task automatic ctrl_read(input int port, input logic [19:0] addr, output logic [31:0] data);
    chdr_header_t      hdr, rx_hdr;
    chdr_ctrl_header_t ch, rx_ch;
    ctrl_op_word_t     op, rx_op;
    ctrl_word_t        d[$], rx_d[$];
    chdr_timestamp_t   ts;
    timeout_t          to;
    ChdrPacket #(CHDR_W) tx = new(), rx;
    hdr = '{pkt_type:CHDR_CONTROL, seq_num:ctrl_seqnum, dst_epid:EPID_BASE, default:'0};
    ch  = '{default:'0, req_size:1, seq_num:ctrl_seqnum[5:0], src_port:10'd0, src_epid:EPID_HOST,
            is_ack:1'b0, has_time:1'b0, num_data:4'd0, dst_port:port[9:0]};
    op  = '{default:'0, op_code:CTRL_OP_READ, byte_enable:4'hF, address:addr};
    d   = {};
    tx.write_ctrl(hdr, ch, op, d);
    test.start_timeout(to, 20us, $sformatf("Waiting for ctrl read reply (port %0d addr 0x%05X)", port, addr));
    if (VERBOSE) begin $write("Tx "); tx.print(); end
    host.put_chdr(tx.copy());
    get_pkt_of_type({CHDR_CONTROL}, rx);
    test.end_timeout(to);
    if (VERBOSE) begin $write("Rx "); rx.print(); end
    rx.read_ctrl(rx_hdr, rx_ch, rx_op, rx_d, ts);
    `ASSERT_ERROR(rx_ch.is_ack, "ctrl read: reply is not an ACK");
    `ASSERT_ERROR(rx_op.status == CTRL_STS_OKAY, $sformatf("ctrl read: status %0d", rx_op.status));
    data = rx_d[0];
    ctrl_seqnum++;
  endtask

  task automatic ctrl_write(input int port, input logic [19:0] addr, input logic [31:0] data);
    chdr_header_t      hdr, rx_hdr;
    chdr_ctrl_header_t ch, rx_ch;
    ctrl_op_word_t     op, rx_op;
    ctrl_word_t        d[$], rx_d[$];
    chdr_timestamp_t   ts;
    timeout_t          to;
    ChdrPacket #(CHDR_W) tx = new(), rx;
    hdr = '{pkt_type:CHDR_CONTROL, seq_num:ctrl_seqnum, dst_epid:EPID_BASE, default:'0};
    ch  = '{default:'0, req_size:1, seq_num:ctrl_seqnum[5:0], src_port:10'd0, src_epid:EPID_HOST,
            is_ack:1'b0, has_time:1'b0, num_data:4'd1, dst_port:port[9:0]};
    op  = '{default:'0, op_code:CTRL_OP_WRITE, byte_enable:4'hF, address:addr};
    d   = {data};
    tx.write_ctrl(hdr, ch, op, d);
    test.start_timeout(to, 20us, $sformatf("Waiting for ctrl write reply (port %0d addr 0x%05X)", port, addr));
    host.put_chdr(tx.copy());
    get_pkt_of_type({CHDR_CONTROL}, rx);
    test.end_timeout(to);
    rx.read_ctrl(rx_hdr, rx_ch, rx_op, rx_d, ts);
    `ASSERT_ERROR(rx_ch.is_ack, "ctrl write: reply is not an ACK");
    `ASSERT_ERROR(rx_op.status == CTRL_STS_OKAY, $sformatf("ctrl write: status %0d", rx_op.status));
    ctrl_seqnum++;
  endtask

  //---------------------------------------------------------------------------
  // Test
  //---------------------------------------------------------------------------

  initial begin : tb_main
    chdr_header_t rx_hdr;
    chdr_mgmt_t   tx_pl, rx_pl;
    logic [31:0]  val;
    int           num_found;
    logic [31:0]  edges[$];

    test.start_tb("b310_image_core_tb");
    host.run();

    //-----------------------------------------------------------------------
    test.start_test("Reset", 50us);
    // Hold every block's backend config at its documented power-up default
    // (BEC_DEFAULT_VAL: soft_chdr_rst=1, soft_ctrl_rst=1, flush_en=0, timeout=0) until the
    // kernel has come out of reset and drives it itself. Without this the bus is X for the
    // first control-clock edges and backend_iface's edge-triggered reset synchronizers latch
    // the X permanently — a simulation-only artefact (FPGA registers power up defined).
    force dut.rfnoc_core_config = {EXP_NUM_BLOCKS{512'h0000_0006_0000_0000}};
    core_arst = 1;
    repeat (20) @(posedge chdr_clk);
    ctrl_clk_gen.start();
    repeat (20) @(posedge chdr_clk);
    core_arst = 0;
    repeat (200) @(posedge ctrl_clk);
    release dut.rfnoc_core_config;
    repeat (200) @(posedge chdr_clk);   // let the kernel's reset sequencing finish
    test.end_test();

    //-----------------------------------------------------------------------
    test.start_test("Discover topology (management)", 200us);
    begin
      // Hop 1: the crossbar
      tx_pl = new_mgmt(2);
      tx_pl.ops[0] = '{op_payload:48'h0, op_code:MGMT_OP_INFO_REQ, ops_pending:8'd1};
      tx_pl.ops[1] = '{op_payload:48'h0, op_code:MGMT_OP_RETURN,   ops_pending:8'd0};
      tx_pl.ops[2] = '{op_payload:48'h0, op_code:MGMT_OP_NOP,      ops_pending:8'd0};
      mgmt_xact(new_mgmt_hdr(), tx_pl, rx_hdr, rx_pl);
      `ASSERT_ERROR(rx_pl.ops[1].op_code == MGMT_OP_INFO_RESP, "crossbar: no INFO_RESP");
      `ASSERT_ERROR(rx_pl.ops[1].op_payload[15:0] == DEV_ID, $sformatf("crossbar: device id 0x%04X", rx_pl.ops[1].op_payload[15:0]));
      `ASSERT_ERROR(rx_pl.ops[1].op_payload[19:16] == 4'd1, "crossbar: node type is not 1 (crossbar)");
      `ASSERT_ERROR(rx_pl.ops[1].op_payload[37:30] == EXP_XB_NPORTS, $sformatf("crossbar: %0d ports, expected %0d", rx_pl.ops[1].op_payload[37:30], EXP_XB_NPORTS));
      $display("  crossbar: %0d ports, %0d management ports", rx_pl.ops[1].op_payload[37:30], rx_pl.ops[1].op_payload[45:38]);

      // Tell the crossbar where we are, then probe each SEP port
      num_found = 0;
      for (int s = 0; s < EXP_NUM_SEPS; s++) begin
        tx_pl = new_mgmt(3);
        if (s == 0)
          tx_pl.ops[0] = '{op_payload:{22'h0, PORT_HOST, EPID_HOST}, op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'd1};
        else
          tx_pl.ops[0] = '{op_payload:48'h0, op_code:MGMT_OP_NOP, ops_pending:8'd1};
        tx_pl.ops[1] = '{op_payload:{38'h0, 10'(EXP_SEP_XB_PORT[s])}, op_code:MGMT_OP_SEL_DEST, ops_pending:8'd0};
        tx_pl.ops[2] = '{op_payload:48'h0, op_code:MGMT_OP_INFO_REQ, ops_pending:8'd1};
        tx_pl.ops[3] = '{op_payload:48'h0, op_code:MGMT_OP_RETURN,   ops_pending:8'd0};
        tx_pl.ops[4] = '{op_payload:48'h0, op_code:MGMT_OP_NOP,      ops_pending:8'd0};
        mgmt_xact(new_mgmt_hdr(), tx_pl, rx_hdr, rx_pl);
        `ASSERT_ERROR(rx_pl.ops[1].op_code == MGMT_OP_INFO_RESP, $sformatf("SEP %0d: no INFO_RESP", s));
        `ASSERT_ERROR(rx_pl.ops[1].op_payload[19:16] == 4'd2, $sformatf("SEP %0d: node type %0d is not 2 (stream endpoint)", s, rx_pl.ops[1].op_payload[19:16]));
        `ASSERT_ERROR(rx_pl.ops[1].op_payload[29:20] == s, $sformatf("SEP %0d: instance %0d", s, rx_pl.ops[1].op_payload[29:20]));
        $display("  crossbar port %0d: stream endpoint inst %0d (ctrl=%0b data=%0b, %0d in / %0d out)",
          EXP_SEP_XB_PORT[s], rx_pl.ops[1].op_payload[29:20], rx_pl.ops[1].op_payload[30], rx_pl.ops[1].op_payload[31],
          rx_pl.ops[1].op_payload[37:32], rx_pl.ops[1].op_payload[43:38]);
        num_found++;
      end
      `ASSERT_ERROR(num_found == EXP_NUM_SEPS, "did not find every stream endpoint");
    end
    test.end_test();

    //-----------------------------------------------------------------------
    test.start_test("Configure crossbar routes", 100us);
    begin
      tx_pl = new_mgmt(2);
      for (int s = 0; s < EXP_NUM_SEPS; s++)
        tx_pl.ops[s] = '{op_payload:{22'h0, 10'(EXP_SEP_XB_PORT[s]), 16'(EPID_BASE + s)}, op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'(EXP_NUM_SEPS - s)};
      tx_pl.ops[EXP_NUM_SEPS]   = '{op_payload:48'h0, op_code:MGMT_OP_RETURN, ops_pending:8'd0};
      tx_pl.ops[EXP_NUM_SEPS+1] = '{op_payload:48'h0, op_code:MGMT_OP_NOP,    ops_pending:8'd0};
      mgmt_xact(new_mgmt_hdr(), tx_pl, rx_hdr, rx_pl);
      `ASSERT_ERROR(rx_pl.header.num_hops == 1, "route config: bad reply");
      // The crossbar acknowledges a routing-table write when it enters the insert queue;
      // the CAM insert itself is a multi-cycle scan (kv_map over ROUTE_TBL_SIZE entries).
      // A packet that arrives before the scan finishes is routed with the stale table
      // (default port). Hosts never notice (µs between packets); a testbench must wait.
      #(2us);
    end
    test.end_test();

    //-----------------------------------------------------------------------
    test.start_test("Configure stream endpoints", 200us);
    for (int s = 0; s < EXP_NUM_SEPS; s++) begin
      logic [15:0] epid = EPID_BASE + s;
      tx_pl = new_mgmt(3);
      tx_pl.ops[0] = '{op_payload:48'h0, op_code:MGMT_OP_NOP, ops_pending:8'd0};
      tx_pl.ops[1] = '{op_payload:{32'b111, 16'h04 /*RESET_AND_FLUSH*/}, op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'd4};
      tx_pl.ops[2] = '{op_payload:{16'h0, epid, 16'h00 /*EPID_SELF*/},   op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'd3};
      tx_pl.ops[3] = '{op_payload:{32'h0, 16'h00},                       op_code:MGMT_OP_CFG_RD_REQ, ops_pending:8'd2};
      tx_pl.ops[4] = '{op_payload:{32'h0, 16'h08 /*OSTRM_CTRL_STATUS*/}, op_code:MGMT_OP_CFG_RD_REQ, ops_pending:8'd1};
      tx_pl.ops[5] = '{op_payload:48'h0, op_code:MGMT_OP_RETURN, ops_pending:8'd0};
      tx_pl.ops[6] = '{op_payload:48'h0, op_code:MGMT_OP_NOP,    ops_pending:8'd0};
      mgmt_xact(new_mgmt_hdr(epid), tx_pl, rx_hdr, rx_pl);
      begin
        bit found = 0;
        foreach (rx_pl.ops[i]) begin
          if (VERBOSE) $display("    reply op %0d: code %0d payload 0x%012X", i, rx_pl.ops[i].op_code, rx_pl.ops[i].op_payload);
          if (rx_pl.ops[i].op_code == MGMT_OP_CFG_RD_RESP && rx_pl.ops[i].op_payload[15:0] == 16'h00) begin
            found = 1;
            `ASSERT_ERROR(rx_pl.ops[i].op_payload[47:16] == epid,
              $sformatf("SEP %0d: EPID read back 0x%08X, expected 0x%04X", s, rx_pl.ops[i].op_payload[47:16], epid));
          end
        end
        `ASSERT_ERROR(found, $sformatf("SEP %0d: no EPID read response in reply", s));
      end
      $display("  SEP %0d: EPID 0x%04X set", s, epid);
    end
    test.end_test();

    //-----------------------------------------------------------------------
    test.start_test("Kernel global registers (control path through ep0)", 200us);
    begin
      ctrl_read(0, 20'h00000, val);
      `ASSERT_ERROR(val[31:16] == 16'h12C6, $sformatf("kernel signature 0x%08X", val));
      `ASSERT_ERROR(val[15:0] == PROTOVER, $sformatf("kernel protover 0x%04X", val[15:0]));
      ctrl_read(0, 20'h00004, val);
      // {static_router, chdr_xbar, transports[9:0], blocks[9:0], seps[9:0]}
      $display("  port count reg: 0x%08X (seps=%0d, blocks=%0d, transports=%0d, xbar=%0b)", val, val[9:0], val[19:10], val[29:20], val[30]);
      `ASSERT_ERROR(val[19:10] == EXP_NUM_BLOCKS, $sformatf("kernel: %0d blocks, expected %0d", val[19:10], EXP_NUM_BLOCKS));
      `ASSERT_ERROR(val[9:0] == EXP_NUM_SEPS, $sformatf("kernel: %0d SEPs, expected %0d", val[9:0], EXP_NUM_SEPS));
      ctrl_read(0, 20'h0000C, val);
      `ASSERT_ERROR(val[31:16] == 16'hB310, $sformatf("kernel device type 0x%04X", val[31:16]));
      `ASSERT_ERROR(val[15:0] == DEV_ID, $sformatf("kernel device id 0x%04X", val[15:0]));
      ctrl_read(0, 20'h00008, val);
      $display("  edge count: %0d", val[11:0]);
      // Connections ROM: header + edges
      ctrl_read(0, 20'h10000, val);
      `ASSERT_ERROR(val[13:0] > 0, "connections ROM header: zero edges");
      for (int e = 0; e < val[13:0]; e++) begin
        logic [31:0] edge_def;
        ctrl_read(0, 20'h10004 + 4*e, edge_def);
        edges.push_back(edge_def);
        $display("  edge %0d: blk %0d port %0d -> blk %0d port %0d", e, edge_def[31:22], edge_def[21:16], edge_def[15:6], edge_def[5:0]);
      end
    end
    test.end_test();

    //-----------------------------------------------------------------------
    test.start_test("Block NOC IDs via the kernel's backend status", 200us);
    for (int b = 0; b < EXP_NUM_BLOCKS; b++) begin
      // kernel slot = 1 (core) + NUM_SEPS + b ; 64 bytes per slot ; word 1 = NOC_ID
      logic [19:0] addr = 20'((1 + EXP_NUM_SEPS + b) * 64 + 4);
      ctrl_read(0, addr, val);
      $display("  block %0d (%s, ctrl port %0d): NOC_ID 0x%08X", b, EXP_BLOCK_NAME[b], EXP_BLOCK_PORT[b], val);
      `ASSERT_ERROR(val == EXP_BLOCK_NOC_ID[b], $sformatf("block %0d (%s): NOC_ID 0x%08X, expected 0x%08X", b, EXP_BLOCK_NAME[b], val, EXP_BLOCK_NOC_ID[b]));
    end
    test.end_test();

    //-----------------------------------------------------------------------
    test.start_test("Block backend: flush and reset every block (as the host does)", 500us);
    for (int b = 0; b < EXP_NUM_BLOCKS; b++) begin
      logic [19:0] addr = 20'((1 + EXP_NUM_SEPS + b) * 64);
      // config word 0 = flush timeout; word 1 bits [0]=flush_en [1]=soft_ctrl_rst [2]=soft_chdr_rst.
      // The soft resets are edge-triggered in backend_iface (pulse_synchronizer POSEDGE), so the
      // block's chdr/ctrl/radio-domain resets only ever fire if the host raises them once.
      ctrl_write(0, addr + 0, 32'd100);           // flush timeout (idle cycles)
      ctrl_write(0, addr + 4, 32'b001);           // flush_en
      do ctrl_read(0, addr + 8, val); while (!val[1] /*BES word 2: flush_active[0] flush_done[1]*/);
      ctrl_write(0, addr + 4, 32'b101);           // + soft_chdr_rst (rising edge)
      ctrl_write(0, addr + 4, 32'b011);           // + soft_ctrl_rst (rising edge), chdr released
      ctrl_write(0, addr + 4, 32'b000);           // release everything, flush off
      repeat (64) @(posedge chdr_clk);
      ctrl_read (0, addr + 0, val);   // status word 0: proto/num_data
      $display("  block %0d (%s): %0d data in, %0d data out, ctrl fifo 2^%0d — flushed and reset", b, EXP_BLOCK_NAME[b], val[11:6], val[17:12], val[23:18]);
    end
    test.end_test();

    //-----------------------------------------------------------------------
    // Milestone 2: data. Only for images whose block 0..N includes a radio and whose
    // SEP 0 is wired radio -> ep0 (true for every image in this matrix).
    //-----------------------------------------------------------------------
    test.start_test("Start ep0 output stream to the host (STRC/STRS handshake)", 200us);
    begin
      ChdrPacket #(CHDR_W) rx, strs = new();
      chdr_header_t        strc_hdr, strs_hdr;
      chdr_str_command_t   strc;
      chdr_str_status_t    sts;
      timeout_t            to;
      tx_pl = new_mgmt(3);
      tx_pl.ops[0] = '{op_payload:48'h0, op_code:MGMT_OP_NOP, ops_pending:8'd0};
      tx_pl.ops[1] = '{op_payload:{16'h0, EPID_HOST, 16'h0C /*OSTRM_DST_EPID*/},  op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'd6};
      tx_pl.ops[2] = '{op_payload:{32'd0, 16'h10 /*FC_FREQ_BYTES_LO*/},          op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'd5};
      tx_pl.ops[3] = '{op_payload:{32'd0, 16'h14 /*FC_FREQ_BYTES_HI*/},          op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'd4};
      tx_pl.ops[4] = '{op_payload:{32'd0, 16'h18 /*FC_FREQ_PKTS*/},              op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'd3};
      tx_pl.ops[5] = '{op_payload:{32'd0, 16'h1C /*FC_HEADROOM*/},               op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'd2};
      tx_pl.ops[6] = '{op_payload:{32'h1, 16'h08 /*OSTRM_CTRL_STATUS: start*/},  op_code:MGMT_OP_CFG_WR_REQ, ops_pending:8'd1};
      tx_pl.ops[7] = '{op_payload:48'h0, op_code:MGMT_OP_RETURN, ops_pending:8'd0};
      tx_pl.ops[8] = '{op_payload:48'h0, op_code:MGMT_OP_NOP,    ops_pending:8'd0};
      // Send the config; the SEP answers with a management reply AND, as soon as cfg_start
      // executes, a stream command (STRC init) to us — the two race, so accept either order.
      begin
        ChdrPacket #(CHDR_W) tx = new(), got;
        bit have_reply = 0, have_strc = 0;
        chdr_header_t cfg_hdr = new_mgmt_hdr(EPID_BASE);
        tx.write_mgmt(cfg_hdr, tx_pl);
        host.put_chdr(tx.copy());
        test.start_timeout(to, 50us, "Waiting for ep0 mgmt reply + STRC init");
        while (!(have_reply && have_strc)) begin
          get_pkt_of_type({CHDR_MANAGEMENT, CHDR_STRM_CMD}, got);
          if (got.header.pkt_type == CHDR_MANAGEMENT) have_reply = 1;
          else begin have_strc = 1; rx = got; end
        end
        test.end_timeout(to);
      end
      // Answer the STRC with an OK status and a large capacity. FC frequencies are 0, so
      // no further credit updates are needed.
      rx.read_stream_cmd(strc_hdr, strc);
      $display("  ep0 STRC: op %0d src_epid 0x%04X num_pkts %0d num_bytes %0d", strc.op_code, strc.src_epid, strc.num_pkts, strc.num_bytes);
      strs_hdr = '{pkt_type:CHDR_STRM_STATUS, seq_num:0, dst_epid:EPID_BASE, default:'0};
      sts = '{default:'0, src_epid:EPID_HOST, status:STRS_OKAY, capacity_bytes:40'h10000000, capacity_pkts:24'h100000};
      strs.write_stream_status(strs_hdr, sts);
      host.put_chdr(strs);
      repeat (200) @(posedge chdr_clk);
      // Read back OSTRM_CTRL_STATUS: expect cfg_pending=0, cfg_failed=0
      tx_pl = new_mgmt(3);
      tx_pl.ops[0] = '{op_payload:48'h0, op_code:MGMT_OP_NOP, ops_pending:8'd0};
      tx_pl.ops[1] = '{op_payload:{32'h0, 16'h08}, op_code:MGMT_OP_CFG_RD_REQ, ops_pending:8'd1};
      tx_pl.ops[2] = '{op_payload:48'h0, op_code:MGMT_OP_RETURN, ops_pending:8'd0};
      tx_pl.ops[3] = '{op_payload:48'h0, op_code:MGMT_OP_NOP,    ops_pending:8'd0};
      mgmt_xact(new_mgmt_hdr(EPID_BASE), tx_pl, rx_hdr, rx_pl);
      foreach (rx_pl.ops[i]) if (rx_pl.ops[i].op_code == MGMT_OP_CFG_RD_RESP) begin
        $display("  ep0 OSTRM_CTRL_STATUS = 0x%08X (fc_enabled=%0b failed=%0b pending=%0b)", rx_pl.ops[i].op_payload[47:16],
          rx_pl.ops[i].op_payload[47], rx_pl.ops[i].op_payload[46], rx_pl.ops[i].op_payload[45]);
        `ASSERT_ERROR(rx_pl.ops[i].op_payload[46:45] == 2'b00, "ep0 output stream configuration failed or still pending");
      end
    end
    test.end_test();

    test.start_test("Radio RX: finite acquisition from the radio stub reaches the host", 500us);
    begin
      // radio0's ctrl port and register base: RADIO_BASE_ADDR 0x1000, channel 0, RX regs at +0x100
      int radio_port = -1;
      localparam int NUM_WORDS = 256, WORDS_PER_PKT = 64;
      logic [19:0] rx_base = 20'h1000 + 20'h100;
      ChdrPacket #(CHDR_W) rx;
      timeout_t to;
      int pkts = 0, items_total = 0;
      logic [15:0] exp_i; bit have_prev = 0;
      int radio_blk = -1, direct_sep = -1;
      for (int b = 0; b < EXP_NUM_BLOCKS; b++) if (EXP_BLOCK_NOC_ID[b] == 32'h12AD1000) begin radio_port = EXP_BLOCK_PORT[b]; radio_blk = 1 + EXP_NUM_SEPS + b; end
      `ASSERT_FATAL(radio_port >= 0, "no radio block in this image");
      // Is radio output port 0 wired straight into a SEP (kernel indices 1..NUM_SEPS)?
      foreach (edges[i]) if (edges[i][31:22] == radio_blk && edges[i][21:16] == 0 && edges[i][15:6] >= 1 && edges[i][15:6] <= EXP_NUM_SEPS) direct_sep = edges[i][15:6] - 1;
      if (direct_sep != 0) begin
        $display("  radio out_0 is not wired directly to ep0 in this image (goes through another block) — RX data check skipped");
      end else begin
      ctrl_write(radio_port, rx_base + 20'h18 /*MAX_WORDS_PER_PKT*/, WORDS_PER_PKT);
      ctrl_write(radio_port, rx_base + 20'h08 /*NUM_WORDS_LO*/, NUM_WORDS);
      ctrl_write(radio_port, rx_base + 20'h0C /*NUM_WORDS_HI*/, 0);
      ctrl_write(radio_port, rx_base + 20'h04 /*RX_CMD*/, 32'd1 /*RX_CMD_FINITE*/);
      while (items_total < NUM_WORDS) begin
        ChdrData #(CHDR_W, 32)::item_queue_t items;
        test.start_timeout(to, 100us, "Waiting for radio RX data packet");
        get_pkt_of_type({CHDR_DATA_WITH_TS, CHDR_DATA_NO_TS}, rx);
        test.end_timeout(to);
        items = ChdrData #(CHDR_W, 32)::chdr_to_item(rx.data, rx.data_bytes());
        pkts++;
        foreach (items[k]) begin
          logic [15:0] i_s = items[k][15:0], q_s = items[k][31:16];
          if (have_prev) `ASSERT_ERROR(i_s == 16'(exp_i + 1), $sformatf("pkt %0d item %0d: I=0x%04X, expected 0x%04X (ramp)", pkts, k, i_s, 16'(exp_i + 1)));
          `ASSERT_ERROR(q_s == ~i_s, $sformatf("pkt %0d item %0d: Q=0x%04X, expected ~I=0x%04X", pkts, k, q_s, ~i_s));
          exp_i = i_s; have_prev = 1;
        end
        items_total += items.size();
      end
      $display("  received %0d packets, %0d samples (ramp continuous, Q = ~I), timestamps %s", pkts, items_total,
        rx.header.pkt_type == CHDR_DATA_WITH_TS ? "present" : "absent");
      `ASSERT_ERROR(items_total == NUM_WORDS, $sformatf("received %0d samples, expected %0d", items_total, NUM_WORDS));
      end
    end
    test.end_test();

    test.end_tb();
  end : tb_main

endmodule : b310_image_core_tb

`default_nettype wire
