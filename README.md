# latex-hw-figures

**A Claude skill that draws hardware figures in LaTeX the way they look in Vivado, Questa and digital-design textbooks.** It covers RTL schematics, pipeline datapaths, timing diagrams, SoC block diagrams, FSMs, and gate/CMOS circuits.

Every figure is one TikZ file that renders in two looks:

| `textbook` (default) | `tool` |
|---|---|
| Monochrome, document font, in the style of Harris & Harris, Patterson–Hennessy and IEEE papers | Vivado schematic look (blue cells, green nets, pin stubs, port arrows) and Questa wave look (green traces, yellow bus boxes, red X), printed on white |
| ![](docs/img/rtl_counter_textbook.png) | ![](docs/img/rtl_counter_tool.png) |
| ![](docs/img/wave_axil_write_textbook.png) | ![](docs/img/wave_axil_write_tool.png) |

Full gallery: [`docs/img/gallery.png`](docs/img/gallery.png)

## Why

Ask an LLM for "a schematic of my Verilog module" and you usually get either a generic flowchart or a figure 25 cm wide that has to be shrunk until the text is unreadable. This skill gives Claude three things to prevent that:

- **A hardware symbol set**: `hwfigures.sty`, which provides registers with clock triangles, numbered muxes, ALUs, bus-width slashes, Vivado `RTL_*` cells, AXI link styles, clock domains, and waveform cursors and handshake markers.
- **Hardware rules**: how to map HDL to what synthesis infers, how to align waveform edges with the clock, CDC marking, and a CMOS pull-up/pull-down duality check.
- **A compile-and-look loop**: every figure is compiled in both modes, measured against the page width, rendered to PNG and checked by eye before it is delivered.

## What it can draw

| Figure | Built on | Example |
|---|---|---|
| RTL schematic / Vivado elaborated view | `hw reg`, `hw mux`, `hw op`, `hw cell` + `\hwfpins`, `\hwfplace` | `examples/rtl_counter.tex` |
| Pipeline datapath (P&H) | `hw alu`, `hw regfile`, `hw pipereg`, `hw ctrl` | `examples/rtl_datapath.tex` |
| Timing diagrams / protocols | tikz-timing + `hw wave`, `\hwfcursor`, `\hwfgroup`, `\hwfhandshake` | `examples/wave_axil_write.tex`, `examples/wave_axis.tex` |
| Waveform from simulation | `scripts/vcd2timing.py` (VCD from Questa, xsim, Icarus, Verilator) | `examples/counter_sim.vcd` |
| SoC / block diagram, IP Integrator look | `hw block`, `hw ip`, `hw axi`/`axil`/`axis`, `hw cdc`, `hw domain` | `examples/block_soc.tex` |
| FSM (Moore/Mealy) | `hw moore`, `hw state`, `hw trans` | `examples/fsm_moore.tex` |
| Gate level, CMOS transistor level | circuitikz IEEE ports, `hw gates` | `examples/gates_cmos.tex` |

## Install the skill

**Claude Code** (personal skills folder):

```bash
git clone https://github.com/Revenant01/latex-hw-figures.git ~/.claude/skills/latex-hw-figures
```

**claude.ai / Claude desktop**: download `dist/latex-hw-figures.skill` (or zip this folder) and upload it under *Settings → Capabilities → Skills*.

Then just ask, for example: *"draw the RTL schematic of this Verilog for my thesis"*, *"timing diagram of an AXI4-Lite write"* or *"turn sim.vcd into a waveform figure"*. The skill triggers on hardware-figure requests even if you don't name it.

Requirements for the compile check: `pdflatex` (TeX Live ≥ 2020 or MiKTeX), `pdftoppm`/`pdfinfo` (poppler) and Python 3.

## Use the LaTeX package on its own

`assets/hwfigures.sty` works without Claude:

```latex
\usepackage{hwfigures}          % textbook look
% \usepackage[tool]{hwfigures}  % Vivado / Questa look
...
\begin{figure}[t]
  \centering
  \input{figures/fig_counter}           % a tikzpicture using the hw styles
  \caption{8-bit loadable counter.}
\end{figure}

{\hwfsetmode{tool}\input{figures/fig_counter}}   % one figure in the other look
```

It depends only on `tikz`, `circuitikz`, `tikz-timing` and `xcolor`, so it compiles on Overleaf and on local TeX installs. If you load `circuitikz` with options, load it before `hwfigures`. The full API is in [`references/api.md`](references/api.md).

Compile and preview any figure in both looks:

```bash
python3 scripts/hwfig_check.py fig_counter.tex --mode both --maxwidth 15.5
```

## Repository layout

```
SKILL.md                 workflow Claude follows (pick type → understand HW → grid → write → compile & look → deliver)
assets/hwfigures.sty     the LaTeX package
references/              per-figure-type guides: api, rtl-schematics, timing-diagrams,
                         block-diagrams, fsm, gates-cmos, inputs (HDL / screenshots / VCD)
scripts/hwfig_check.py   compile in both modes, report errors + width, render PNG
scripts/vcd2timing.py    VCD → tikz-timing table
examples/                checked example figures (+ a sample VCD)
evals/                   test cases (claude plugin eval layout)
docs/                    gallery images, test report
dist/                    packaged .skill file
```

## Testing

The skill was tested on three real-world prompts: Verilog MAC unit → RTL schematic, an AXI4-Lite write waveform, and a 10G Ethernet MAC FPGA block diagram. Each prompt was run with and without the skill, on Claude Opus and on Claude Sonnet. Results are in [`docs/testing.md`](docs/testing.md).

In short: without the skill, Claude usually gets the logic right but produces figures 15–28 cm wide, which print at about 58% text size. With the skill, every figure fit the page at 100% and looked like tool or textbook output. With Sonnet, 100% of checks passed with the skill and 88% without it.

## License

MIT, see [LICENSE](LICENSE). It covers the skill text, scripts and `hwfigures.sty`. The bundled LaTeX dependencies keep their own licenses (LPPL).
