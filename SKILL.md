---
name: latex-hw-figures
description: Draw hardware figures in LaTeX the way they look in Vivado, Questa/ModelSim and digital-design textbooks (Harris & Harris, Patterson-Hennessy, IEEE papers) - RTL schematics and datapaths, timing diagrams/waveforms, SoC and block diagrams with AXI links and clock domains, FSM state diagrams, gate-level logic and CMOS transistor circuits. Output is TikZ/circuitikz/tikz-timing code using a shared hwfigures.sty with a textbook/tool style switch, compiled and visually checked before delivery. Use this whenever someone wants a hardware, digital-design, FPGA, ASIC or computer-architecture figure for a LaTeX report, thesis, paper or slides - including "draw the schematic of this Verilog/VHDL", "make a timing diagram", "turn this VCD into a waveform", "redraw this Vivado screenshot", "block diagram of my design", "draw the FSM", "datapath figure", "CMOS gate", or any tikz/circuitikz question about hardware - even if they don't say TikZ or name the skill.
---

# Hardware figures for LaTeX

Hardware figures in a thesis are judged against what readers already know: Vivado's
RTL view, Questa's wave window, and the figures in Harris & Harris or Patterson-Hennessy.
A figure that looks like a generic flowchart reads as amateur. This skill makes
figures that follow those conventions, compile on Overleaf and on local TeX Live,
and are checked by eye before delivery.

Everything is built on `assets/hwfigures.sty` (TikZ + circuitikz + tikz-timing,
all on any TeX Live >= 2020 and Overleaf). The package gives hardware primitives
(registers, muxes, ALUs, pins, ports, domains, wave styles) and two looks:

| mode | load with | looks like |
|---|---|---|
| `textbook` (default) | `\usepackage{hwfigures}` | monochrome, document font, Harris/P&H/IEEE |
| `tool` | `\usepackage[tool]{hwfigures}` | Vivado schematic (blue cells, green nets, pin stubs, port arrows) and Questa waves (green traces, yellow bus boxes, red X) on white paper |

`\hwfsetmode{tool}` / `\hwfsetmode{textbook}` switches inside a group, so one document
can mix them (e.g. textbook figures, plus one "this is what Vivado showed" figure).
Write figures with the `hw ...` styles and the named colours (`hwline`, `hwnet`,
`hwfill`, ...), never hard-coded colours, so the same code renders in both modes.

## Workflow

### 1. Pick the diagram type and read its reference

| figure | read |
|---|---|
| RTL schematic, datapath, pipeline, Vivado elaborated/synthesized view | `references/rtl-schematics.md` |
| timing diagram, waveform, protocol handshake, VCD | `references/timing-diagrams.md` |
| SoC / top-level / block diagram, AXI, clock domains, Vivado block design | `references/block-diagrams.md` |
| FSM state diagram (Moore/Mealy), ASM | `references/fsm.md` |
| gate-level logic, flip-flop level, CMOS transistor level | `references/gates-cmos.md` |
| the input is HDL code, a screenshot, or a VCD/wave export | `references/inputs.md` (then the type's file) |

`references/api.md` lists every style, key, pin name and macro in the package.
`examples/` holds compiled, checked figures of each type (`wave_axil_write.tex` shows a multi-channel protocol with channel groups and handshake dots). Open the closest one and
start from it rather than from a blank page; the layout comments in each show how the
grid was planned.

### 2. Understand the hardware before drawing anything

Write down, as a comment at the top of the figure, what is being drawn: cells with
their pins, nets with their widths, inputs/outputs, clock and reset, or, for a waveform,
the signals and what happens on each clock edge. Getting this right matters more than
styling: a wrong mux select, a register without its clock or a handshake that
transfers on the wrong edge is a factual error in a thesis, however pretty it looks.

If the source is HDL, draw what synthesis infers, not the code's text structure: each
`always_ff`/`process(clk)` assignment is a register, each `?:`/`if`/`case` driving a
value is a mux, each operator is a cell (details in `references/inputs.md`).

### 3. Plan the layout on a grid

Before writing TikZ, decide columns (x) and rows (y) and put them in a comment, as in
the examples. Rules that make hardware figures readable:

- Signal flow goes left to right. Inputs enter on the left edge, outputs leave on the
  right edge, stacked and evenly spaced (>= 0.5 cm apart; tool-mode port arrows are
  0.42 cm tall). Clock/reset/control enter from the bottom or top, data from the side.
- Feedback paths go around the outside (over the top or under the bottom) and come
  back into an input pin from the left. A wire must never run through a cell.
- Connected pins should share a y coordinate so wires are straight. Place a cell
  relative to the pin it connects to with `\hwfplace` instead of guessing numbers.
- Every T-junction gets a dot (`hw dot`). A crossing without a dot means "not
  connected". Never make a 4-way junction; split it into two T's a few mm apart.
- Buses are thick (`hw bus`) and carry a width slash (`node[hw width=8]{}`) once
  per net. Single-bit wires are thin (`hw wire`), control lines may be dashed (`hw ctrl`).
- Keep the figure within the target width so text is not shrunk: about 15.5 cm for a
  thesis/report page, 8.8 cm for an IEEE column, about 12 cm for a 16:9 beamer frame.
  Never `\resizebox` a schematic to fit; re-plan the grid instead.

### 4. Write the figure

Write a snippet file (`fig_<name>.tex`) that holds just the `tikzpicture` (or
`tikztimingtable`). Use `[hw]` on the picture (or `[hw fsm]`, `[hw gates]`,
`[hw wave]`). Prefer package primitives; when you need something the package lacks,
fall back to plain TikZ/circuitikz drawn with the hw colours and line styles
so it still matches and still switches mode.

### 5. Compile and look, every time

```bash
python3 <skill>/scripts/hwfig_check.py fig_<name>.tex --mode both --maxwidth 15.5
```

It wraps the snippet in a standalone document, compiles it in each mode, reports
errors, overfull boxes, missing glyphs, unknown keys and the figure size, and writes
PNGs. Then open the PNGs with the Read tool and check for:

1. wires passing through cells or labels, or labels sitting on wires;
2. text overlapping text (pin names vs. titles, instance names vs. width labels -
   switch to `hw width below`), and text overflowing its box (waveform bus values,
   long pin labels);
3. bent or slanted wires that should be straight (misaligned pins → `\hwfplace`);
4. missing junction dots, or accidental dots on crossings;
5. logic: every register has a clock; mux inputs are numbered in the right order;
   waveform rows have equal length and change on the right edges; every link that
   crosses a clock-domain border is marked (converter block or `hw cdc`);
6. size: within the target width, with no huge empty margins.

Fix and recompile until the figure is clean. Experience building this skill: the first
render of almost every figure had at least one overlap or bent wire that was only
visible in the image, so do not skip the look.

### 6. Deliver

Give the user:
- the snippet file(s), ready for `\input{}`;
- `hwfigures.sty` the first time (they put it next to `main.tex`, or in the Overleaf
  project root), plus the one preamble line;
- the rendered PNG so they can see it without compiling;
- a short usage block like:

```latex
% preamble
\usepackage{hwfigures}          % or [tool] for the Vivado/Questa look
% body
\begin{figure}[t]
  \centering
  \input{figures/fig_counter}
  \caption{8-bit loadable counter with terminal count.}
  \label{fig:counter}
\end{figure}
```

If the user's document already loads `circuitikz` with options, tell them to load it
before `hwfigures`. If they use `\usepackage[siunitx]{circuitikz}` etc., that is fine.

## Style conventions in one place

Use these in both modes unless the user asks otherwise:

- Signal names as in the HDL (`din[7:0]`, `rst_n`, `m_axis_tvalid`). Escape `_` in
  text (`rst\_n`). Constants in Verilog notation (`8'hFF`) set in math or as text.
- Active-low signals keep the HDL name (`rst_n`, `aresetn`); in textbook gate-level
  figures, an overbar is also fine ($\overline{\mathit{rst}}$).
- Instance names above cells (`hw inst={u\_fifo}`), Vivado cell types below
  (`hw type={\hwftoolonly{RTL\_REG}}`), shown only in tool mode via `\hwftoolonly`.
- One font size step for labels: cell text `\hwffont`, pins/nets `\hwftiny`,
  signal labels `\hwfsmall`. Don't mix ad-hoc `\large`/`\tiny`.
- Captions say what the figure shows and the key parameters (widths, clock
  frequencies), so the figure can be read without the text.

## When the request is unclear

Ask at most one or two questions, and only about things that change the drawing: which
signals/blocks to include, the abstraction level (block vs RTL vs gate), and the target
width (thesis page, IEEE column, slide). Otherwise choose sensible defaults (textbook
mode, thesis width), say which you chose, and draw it.
