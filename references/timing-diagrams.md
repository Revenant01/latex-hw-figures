# Timing diagrams and waveforms

Example: `examples/wave_axis.tex` (AXI-Stream with stall, cursors, measure).
From simulation: `scripts/vcd2timing.py` (see the end of this file).

## tikz-timing in five lines

```latex
\begin{tikztimingtable}[hw wave]
  clk   & L 12{C}                     \\   % C = clock toggle, one per half-period
  rst_n & 3L 10H                      \\   % <n><char> = n units of that char
  valid & 3L 6H 4L                    \\
  data  & 3U 2D{A0} 4D{A1} 4U         \\   % D{text} bus value, U unknown bus
  z     & 5Z 4H 4X                    \\   % Z high-impedance, X unknown bit
\extracode
  \hwfcursor{5}{T1}
\end{tikztimingtable}
```

| char | meaning |
|---|---|
| `H` `L` | high / low |
| `C` | clock: toggles each character (`n{C}` = n half periods) |
| `D{v}` | bus with value v (`D` alone: unlabeled); a new `D` starts a new segment |
| `U` | unknown/uninitialised bus (red fill in tool mode, grey in textbook) |
| `X` | unknown single bit |
| `Z` | high impedance (middle line) |
| `M` | metastable (zigzag) |
| `G` | glitch (zero-width spike) |
| `0.5H`, `1.5D{..}` | fractional widths |
| `3{HL}` | repeat a group |
| `N(name)` | inline node at this point (for arrows in `\extracode`) |
| `;[opts]` | change style from here on, e.g. `;[hwaccent]` |

Units: 1 character = 1 unit = half a clock period when the clock row uses `C`.
Rising edges of `L n{C}` are at x = 1, 3, 5, ...; of `H n{C}` at x = 2, 4, ...

## Correctness rules (check these before compiling)

1. **Every row has the same total length.** Add the numbers up per row, and write the
   total in a comment.
2. **Changes happen at clock edges**, just after the rising edge (clock-to-q). The
   value sampled at an edge is the one in the half-period before it. Put the
   event list in a comment ("edge 7: beat A0 ...") and check each edge against it.
3. **Combinational outputs** may change mid-cycle, right after their inputs.
4. **Bus segments must fit their text.** In `hw wave` one unit is 2.0ex, roughly one
   character of bus text in textbook mode. A segment needs at least
   (number of characters + 1) units: `D{10}` >= 3, `D{CAFE}` >= 5, `D{ADDR}` >= 5,
   `D{0xDEADBEEF}` >= 11. When the protocol keeps the value for fewer units,
   shorten the text (`A`, `D0`, `OK`, `1F` instead of `0x1F`) and say in the
   caption what the symbols mean. Overflowing text was the most common flaw in testing.
5. **Cursor labels need spacing**: two cursors one cycle apart (2 units) take labels
   of at most 2 characters (`AW`, `W`, `B`, `T1`). For longer labels, put the label on
   the measure arrow or in the caption.
6. **Show a handshake by the edge it completes on**, with a cursor: `\hwfcursor{7}{A0}`,
   and for protocols with several channels also with `\hwfhandshake{x}{ready row}`.
7. Keep it short: 8-20 clock cycles. More than ~40 half-periods does not fit a page;
   cut with `;[dotted] 2L ;` or show two windows.

## Annotations

```latex
\extracode
  \begin{background}                       % faint grid on rising edges
    \vertlines[black!12, line width=0.3pt]{1,3,...,19}
  \end{background}
  \hwfcursor{7}{T1}                        % vertical dashed cursor, label on top
  \hwfmeasure{7}{15}{6}{4 cycles}          % dimension arrow under row 6
  \draw[hw measure] (a) -- (a -| b);       % between inline nodes N(a), N(b), horizontal
  \node[hw cursor label] at (9,-3.5) {$t_{su}$};
```
Inline nodes `N(a)` sit on the signal edge (top or bottom), so for a horizontal
dimension line draw `(a) -- (a -| b)` or use explicit y values. Row k (1-based)
occupies y from `-(k-1)*\rowdist` to `-(k-1)*\rowdist + 1`; `\rowdist` is 2.4 in `hw wave`.

Rising-edge arrows on the clock, textbook style: put
`\usetikztiminglibrary[rising arrows]{clockarrows}` in the preamble (snippet files:
add a line `%% preamble: \usetikztiminglibrary[rising arrows]{clockarrows}`; the checker
picks it up).

## Looks

- **Textbook / datasheet**: black traces, white bus boxes, grey unknowns, cursors in
  dark grey. Signal names in the document font. This is the look of ARM AMBA specs and
  Harris & Harris timing figures.
- **Questa / ModelSim (tool mode)**: green traces, yellow bus boxes, red X/U, blue Z,
  orange cursors, monospace signal names. It's print-safe on white; the real tool
  shows black background, which wastes toner and fails in papers, so we don't copy it.
  Questa-style names may include the hierarchy (`/tb/dut/clk`); keep them short.

## Multi-channel protocols (AXI, AHB, APB)

Group the rows per channel, the way the AMBA spec figures read:
order rows `valid, ready, payload` per channel; put `\hwfseparator{r}` under the
last row of each channel; label channels on the right with `\hwfgroup`; put a
handshake dot on the ready row and a cursor at each completing edge.
Complete example: `examples/wave_axil_write.tex` (7.8 cm, fits an IEEE column).

## Protocol templates (adapt, don't paste blindly)

**AXI-Stream / ready-valid**: transfer at each rising edge with valid & ready high;
data holds while `valid & !ready` (stall); `tlast` with the final beat.

**AXI4-Lite write**: AW and W channels can complete in any order; `bvalid` comes after
both; show `awvalid/awready`, `wvalid/wready`, `bvalid/bready`, `awaddr`, `wdata`.

**SPI mode 0**: `cs_n` low around the frame; MOSI changes on falling `sclk`, sampled on
rising; `sclk` idle low: `sclk & 2L 8{LH} 2L`.

**UART frame**: idle H, start bit L, 8 data bits LSB first (`D{b0}`...), stop H; use
1 unit per bit and no clock row (or a baud tick row).

**Setup/hold**: one clock edge, data with a `D` window; mark `t_su` and `t_h` with
`hw measure` around the edge.

## From a VCD (Questa, Vivado xsim, Icarus, Verilator)

```bash
python3 scripts/vcd2timing.py sim.vcd --list                       # find signal names
python3 scripts/vcd2timing.py sim.vcd --clock clk \
    --signals clk,rst_n,s_axis_tvalid,s_axis_tready,s_axis_tdata \
    --start 120ns --end 260ns --names "s_axis_tdata=tdata" -o fig_wave.tex
```
It samples every half clock period, writes `L/H/X/Z` for bits and `D{hex}`/`U` for
vectors (merged while unchanged), puts a grid on rising edges, and warns if the
window is too long. Afterwards: rename rows to readable names, add cursors on the
interesting edges, trim the window, and run the checker. Questa: export VCD with
`vcd file sim.vcd; vcd add -r /tb/*; run -all`. Vivado xsim: `open_vcd; log_vcd [get_objects -r /*]; run all; close_vcd`.
