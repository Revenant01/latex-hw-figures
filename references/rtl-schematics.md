# RTL schematics and datapaths

Examples: `examples/rtl_counter.tex` (counter with load mux, comparator, all
ports on the left edge), `examples/rtl_datapath.tex` (P&H pipeline slice with a
register file, `\hwfplace`, control lines).

## What the reader expects

**Textbook / paper look (Harris & Harris, Patterson-Hennessy, IEEE):**
- registers are plain boxes with a clock triangle, with no pin letters; EN on top and
  reset at the bottom; the clock is often drawn only as the triangle with a short
  stub (in a datapath figure you may omit clock wiring entirely, and say so in the caption);
- muxes are trapezoids with numbered inputs (0 at the top) and select from the bottom or top;
- adders are `+` boxes; the ALU is the notched trapezoid; memories and the register
  file are tall boxes with labelled ports inside;
- pipeline registers (P&H) are tall thin bars labelled IF/ID, ID/EX, ...;
- control signals are dashed (P&H uses blue; here `hw ctrl`, which is monochrome
  in textbook mode);
- monochrome, thin wires, thicker buses with width slashes.

**Vivado elaborated design (RTL view) look (`tool` mode):**
- cells are boxes with pin names inside (D, C, CE, R, Q; I0, I1, S, O) and short pin
  stubs; the instance name is above (`cnt_q_reg`), the cell type below (`RTL_REG`,
  `RTL_MUX`, `RTL_ADD`, `RTL_EQ`, `RTL_SUB`, `RTL_MULT`, `RTL_LT`, `RTL_ROM`, `RTL_RAM`);
- register inputs are all on the left (`hw reg={en=left,rst=left}`);
- I/O ports are arrow-shaped (`hw in` / `hw out`); nets are green, cells dark blue;
- buses are thick and named (`q[7:0]`).

**Vivado synthesized design look:** technology cells, not operators. Draw them
with `hw cell` + `\hwfpins`:
- `LUT1..LUT6`: pins `I0..I5`, `O`, type label `LUT4`;
- `FDRE` (D-FF, sync reset, clock enable): `C CE D R` → `Q`; `FDCE` (async clear: `CLR`),
  `FDPE` (async preset: `PRE`), `FDSE` (sync set: `S`);
- `CARRY4`/`CARRY8`: `CI CYINIT DI[3:0] S[3:0]` → `O[3:0] CO[3:0]`;
- `IBUF`/`OBUF`/`BUFG`: small triangular buffers - a `hw cell` with text works, or
  circuitikz `buffer port`;
- `DSP48E2`, `RAMB36E2`: large boxes with grouped pins.

```latex
\node[hw cell, minimum width=1.1cm, minimum height=1.6cm,
      hw inst={tc\_i\_1}, hw type={\hwftoolonly{LUT4}}] (l1) at (0,0) {};
\hwfpins{l1}{west}{i0/I0, i1/I1, i2/I2, i3/I3}
\hwfpins{l1}{east}{o/O}
```

## Mapping HDL to cells

| HDL construct | cell |
|---|---|
| `always_ff @(posedge clk) q <= d;` / `if rising_edge(clk)` | `hw reg` |
| `if (rst) q <= 0;` inside the clocked block | sync reset → `rst` pin (FDRE R) |
| `always_ff @(posedge clk or posedge rst)` | async reset → still `rst` pin, label `CLR`/`arst` in tool mode via `\hwfpins` or say "async" in the caption |
| `if (en) q <= d;` | `en` pin (CE); do not draw a feedback mux for enable |
| `a ? b : c`, `if/else` choosing a value, `case` | `hw mux` (n = number of cases) |
| `+ - * < == >>` | `hw op` with the symbol; `hw alu` only for real ALUs |
| `assign y = a & b;` (bit-level) | gate (circuitikz) only in gate-level figures; in RTL figures fold small logic into a labelled `hw cell` |
| memory array `reg [7:0] mem [0:255]` | `hw mem` with `\hwfpins` (addr, din, we, dout) |
| module instance | `hw cell`/`hw block` with `hw inst={u\_name}` |

Name nets after the HDL signals. Merge bit-slicing into width labels instead of
drawing splitters, unless the slicing is the point of the figure.

## Layout recipe

1. Order the cells by pipeline depth (number of registers from the inputs) and give
   each depth a column. Combinational cells sit between register columns.
2. Put the main datapath on one row, then hang side logic (comparators, flags) below
   it, and feedback above or below.
3. Place registers and muxes with `\hwfplace` so the main path is one straight line.
4. Route control and clocks last, from the bottom, each on its own horizontal
   track 0.4-0.5 cm apart, so they never overlap. Use `|-` and `-|` only; no diagonal wires.
5. Tap points: put the dot a few mm after the source pin, and give each branch its own
   tap (two T-junctions, never one + junction).

## Common mistakes found in testing
- A cell's fill hides decorations drawn before it: draw cells first, wires after.
- Labels inside a box (pin names) collide with the box title: put the title outside
  (`label=below:Registers`) or make the box wider.
- A north pin label collides with the top west pin label: leave the north label empty
  and put the name at the end of the wire.
- Wires attached to `node.west` instead of the pin coordinate miss the tool-mode stubs.
- A bus-width slash next to a junction or another label: move it with `pos=`, or use
  `hw width below=` when an instance name (`hw inst`) or net label sits above the wire.
  The skill's own test runs hit this several times: the instance name of the
  next cell (`prod_q_reg[31:0]`) sits right above the incoming bus.
- Reusing a pin name on two sides of one node (`-tx` west and east) overwrites the
  coordinate silently; name pins per side.
