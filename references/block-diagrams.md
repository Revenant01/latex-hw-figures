# Block and SoC diagrams

Example: `examples/block_soc.tex` (Zynq-style PS + AXI interconnect + DMA + async
FIFO + Ethernet MAC, two clock domains, a CDC crossing).

## Conventions

- **Abstraction**: one level of hierarchy per figure (top plus direct children). Show
  deeper levels as separate figures, or as a zoom-in with a dashed outline.
- **Blocks**: `hw block` for your modules, `hw ip` (double outline) for vendor IP and
  hard macros (PS, PCIe, MIG), `hw cpu` for processors, `hw ext` (dashed) for off-chip
  parts (DDR, PHY, host PC). Keep block sizes uniform per row; text is 1-2 lines.
- **Links by protocol**, which is what a reader scans for:
  `hw axi` (thick, ↔) memory-mapped AXI4; `hw axil` (thin, ↔) AXI-Lite control;
  `hw axis` (thick, →) AXI-Stream; `hw link` (thin, →) simple signals/interrupts;
  `hw cdc` marks crossings between clock domains. Label each link with the
  protocol or bus width (`hw link label`), once.
- **Clock domains**: `hw domain=A..D` with `fit=` on the background layer, with the
  label at the corner giving the clock name and frequency. Tool mode fills them with
  pastel colours; textbook mode distinguishes them by dash pattern, so they still read in
  greyscale print. A block that crosses domains (async FIFO, CDC synchroniser) sits
  on the border; fit each domain to the block's `.west` or `.east` anchor.
- **Every link that crosses a domain border must say how it crosses.** Either draw
  the synchroniser/converter block on the border (AXI Clock Converter, async FIFO,
  CDC sync) or draw the link itself with `hw cdc`. A plain line that crosses
  a domain border without a converter reads as a CDC bug to any FPGA reviewer.
  If the crossing happens inside an IP (e.g. the MAC's AXI-Lite slave on its own
  `s_axi_aclk`), still mark the link with `hw cdc` and say so in the caption.
- **Direction**: data flows left→right (or top→bottom for a processor-centric view:
  CPU top, interconnect middle, peripherals bottom). Masters left/top, slaves right/bottom.
- **Legend**: if more than three link types appear, add a small legend under the
  figure (three short sample lines with labels) rather than explaining in the caption.

## Vivado IP Integrator (block design) look, in tool mode

Vivado block designs show IP blocks as rounded boxes with interface pins: a "+" bundle
for AXI interfaces (`S_AXI`, `M_AXIS`), plain pins for clocks/resets/interrupts, the
IP name above (`axi_dma_0`) and the IP title inside (`AXI Direct Memory Access`).
Recreate it with `hw block` + `\hwfpins`:

```latex
\node[hw block, minimum width=3.2cm, minimum height=2.2cm,
      hw inst={axi\_dma\_0}] (dma) {AXI Direct\\Memory Access};
\hwfpins{dma}{west}{saxil/+ S\_AXI\_LITE, sg/+ S\_AXIS\_S2MM, clk/s\_axi\_lite\_aclk, rst/axi\_resetn}
\hwfpins{dma}{east}{mm2s/M\_AXI\_MM2S +, maxis/M\_AXIS\_MM2S +, irq/mm2s\_introut}
```
Interface connections are thick (`hw axi`/`hw axis`), clock/reset nets thin.

## Layout recipe

1. List blocks and the links between them with protocol and direction.
2. Choose columns by function (processor | interconnect | accelerators | I/O) and a
   1.6-2.0 cm row pitch; 3-3.5 cm column pitch leaves room for link labels.
3. Draw blocks, then links, then domains on the background layer.
4. Link labels sit above horizontal links and to the right of vertical ones; give
   them `fill=white` (`hw link label` does) so they cut the line cleanly.
5. Check that no link passes behind a block: route it around with `|-` / `-|`.
