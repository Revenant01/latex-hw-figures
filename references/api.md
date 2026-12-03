# hwfigures.sty API

All styles start with `hw`. Coordinates created by primitives are named
`<node>-<pin>`, e.g. `(r-q)`, `(mx-in1)`, `(alu-b)`. In tool mode, pins have short
stubs and the coordinate sits at the stub end, so always connect wires to the pin
coordinate, never to `node.west`.

## Picture-level styles
| style | use on |
|---|---|
| `hw` | any `tikzpicture` (font, arrow tips, round caps) |
| `hw fsm` | state diagrams (adds node distance, Stealth arrows) |
| `hw gates` | circuitikz logic / transistor drawings |
| `hw wave` | `\begin{tikztimingtable}[hw wave]` |

## Mode
`\usepackage[tool]{hwfigures}` / `\usepackage{hwfigures}`; `\hwfsetmode{tool|textbook}`
(inside `{...}` to limit it to one figure). `\hwftoolonly{x}` / `\hwftextbookonly{x}`
print `x` only in that mode.

Fonts: `\hwffont` (cells), `\hwfsmall` (signals, labels), `\hwftiny` (pins, nets,
widths), `\hwfsigfont` (waveform names: document font / monospace in tool mode).

Colours: `hwline` (cell outline), `hwfill` (cell fill), `hwnet` (wires), `hwbusc`
(buses), `hwclk`, `hwtext`, `hwaccent` + `hwaccentfill` (highlight, critical path),
`hwpin`, `hwwave`, `hwwavebus`, `hwwavebusfill`, `hwwaveX`, `hwwaveXfill`,
`hwwaveZ`, `hwcursor`, `hwdomA..D` (domain fills), `hwdomline`.

## Wires
| style | meaning |
|---|---|
| `hw wire` | single-bit net |
| `hw bus` | multi-bit net (thick) |
| `hw clk` | clock net |
| `hw ctrl` | control signal, dashed (Patterson-Hennessy convention) |
| `hw highlight` | thick accent line, e.g. critical path |
| `node[hw width=8]{}` | bus-width slash with number above-right, put it on the path: `-- node[hw width=8, pos=.3]{}` |
| `node[hw width below=8]{}` | same, number below-right: use when an instance name or label sits above the wire |
| `\node[hw dot] at (p) {};` | junction dot |
| `\node[hw open] at (p) {};` | open terminal circle |
| `hw net label`, `hw signal` | text styles for net names / signal labels |

## Ports
`node[hw in, anchor=east] {din[7:0]}` at a wire's left end, `node[hw out,
anchor=west] {q}` at a right end. Textbook mode: plain text. Tool mode: Vivado
port arrows.

## Cells
| style | pins created | notes |
|---|---|---|
| `hw reg` | `-d -clk -q` | clock triangle; Q is level with D |
| `hw reg={en,rst}` | `+ -en (top) -rst (bottom)` | textbook layout |
| `hw reg={en=left,rst=left}` | all inputs on the left, order D, set, EN/CE, clk, R | Vivado RTL_REG layout; box grows |
| `hw reg={set}` / `set=left` | `-set` | |
| `hw mux` / `hw mux={n=4, sel=top}` | `-in0 .. -in<n-1> -sel -out` | in0 at the top; `nolabels` hides numbers |
| `hw op` + text (`{$+$}`, `{$=$}`, `{$\times$}`, `{$<$}`, `{$\ll 2$}`) | `-a -b -y -ci -co` | adders, comparators, shifters |
| `hw alu` + text | `-a -b -y -ctrl (bottom) -flag (top)` | notched P&H/Harris ALU |
| `hw cell` + text | none: add with `\hwfpins` | generic box: memories, LUTs, IP, Vivado cells |
| `hw mem`, `hw regfile` | none: add with `\hwfpins` | bigger boxes |
| `hw pipereg=<height>` | none: use `.west`/`.east` + `|-` | tall thin pipeline register |
| `hw inst={name}` | | instance name above the cell |
| `hw type={\hwftoolonly{RTL\_ADD}}` | | cell type below, tool mode only |

Default register height: D pin sits above the centre by
n=2 left pins: 0.325 cm | 3: 0.433 cm | 4: 0.63 cm | 5: 0.84 cm.
Easier: use `\hwfplace[hw reg]{r}{-d}{<target>}{}`.

## Pins on any box
```latex
\hwfpins[<label node options>]{<node>}{west|east|north|south}{name/label, name/label, ...}
\hwfpins{u1}{west}{clk/clk, rst/rst, din/din[7:0]}   % creates (u1-clk) (u1-rst) (u1-din)
\hwfpins{u1}{north}{we/}                             % empty label
```
Pins are spaced evenly along that side and labelled just inside. Names must be
plain (no brackets, no spaces); the label can be anything.

**Pin names must be unique per node across all sides.** `\hwfpins{mac}{west}{tx/..}`
and `\hwfpins{mac}{east}{tx/..}` both create `(mac-tx)`; the second silently replaces
the first, and wires drawn to it later run through the box. Use side-specific names
(`axis_tx`, `xgmii_tx`) and keep the pretty text in the label.

## Placing a cell by one of its pins
```latex
\hwfplace[<node options>]{<name>}{<pin>}{<target coordinate>}{<node text>}
\hwfplace[hw alu]{alu}{-a}{rf-d1 -| 6,0}{ALU}   % alu-a lands at (6, y of rf-d1)
\hwfplace[hw mux={sel=top}]{m}{-out}{alu-b -| 4.7,0}{}
```
The target uses TikZ coordinate syntax without the outer parentheses.

## Block diagrams
| style | use |
|---|---|
| `hw block` | module / subsystem |
| `hw ip` | vendor IP / hard macro (double outline) |
| `hw cpu` | processor (thicker) |
| `hw ext` | off-chip or external (dashed, white) |
| `hw domain=A..D` | clock/power domain: `\node[hw domain=A, fit=(a)(b), label={[hw domain label, anchor=south west]north west:clk 200\,MHz}] {};` inside `\begin{scope}[on background layer]` |
| `hw link` | generic directed link |
| `hw axi` | AXI4 memory-mapped (thick, both arrows) |
| `hw axil` | AXI-Lite (thin, both arrows) |
| `hw axis` | AXI-Stream (thick, one arrow) |
| `hw cdc` | clock-domain crossing (accent colour + synchroniser slashes) |
| `hw link label` | label on a link (white background) |

## FSM
`hw state` (circle), `hw moore` (`{S0 \nodepart{lower} $y{=}1$}`), `hw trans`,
`hw cond` (transition label), `hw reset`.

## Timing
`\begin{tikztimingtable}[hw wave]`; in `\extracode`:
`\hwfcursor{x}{label}` vertical cursor; `\hwfmeasure{x1}{x2}{row}{text}` dimension
arrow under row `row`; `\hwfgroup{r1}{r2}{label}` bracket + channel name on the
right of rows r1..r2; `\hwfseparator{r}` thin line under row r; `\hwfhandshake{x}{r}`
dot on row r at time x (put it on the READY row of each completed handshake); styles `hw cursor`, `hw measure`, `hw cursor label`.
Macros from tikz-timing: `\vertlines[opts]{list}`, `\horlines`, `\tablegrid`,
`\nrows`, `\rowdist`, `\twidth`.
