# Gate-level and CMOS transistor figures

Example: `examples/gates_cmos.tex` (full adder with input rails; static CMOS NAND2).

These use circuitikz directly; `hw gates` on the picture sets wire width and gate
fill (white / light blue in tool mode). `hwfigures` already sets
`\ctikzset{logic ports=ieee}` (IEEE distinctive-shape gates, as in modern textbooks)
and open pMOS gate bubbles.

## Gates

Node names: `and port`, `or port`, `nand port`, `nor port`, `xor port`, `xnor port`,
`not port`, `buffer port`. Pins: `.in 1`, `.in 2` (more with
`number inputs=3`), `.out`. Size: `\ctikzset{logic ports/scale=0.8}` inside the picture.

Rules:
- Place gates by their input pin (`\node[and port, anchor=in 1] (g) at (x,y) {};`)
  so wires from rails or previous gates are straight.
- **Input rails**: vertical lines on the left, one per input, labelled at the top;
  each gate input taps its rail with `node[circ]{}`. Crossings of a rail by other
  inputs have no dot. This is the Harris/Mano style and keeps big circuits readable.
- Inverted inputs: either a `not port` or the bubble notation
  (`\node[and port, inputs=nn]`... in recent circuitikz; check it compiles, else use
  `not port`).
- Outputs on the right edge, labelled with `node[right]{$s$}`.
- Columns per logic level, 2-2.3 cm apart; rows at least 1.1 cm apart for scale 0.8
  gates, so bodies don't touch.

Flip-flops at gate/FF level: circuitikz `flipflop D`, `flipflop JK`, `flipflop T`, `flipflop SR`
(`\node[flipflop D] (ff) {};`, pins `.pin 1` (D), `.pin 3` (clock), `.bpin 6` (Q),
`.bpin 4` (Q-bar)), which look like textbook FF symbols. In RTL-level figures use `hw reg`.

## CMOS transistor level

- Pull-up network of pMOS on top to `VDD` (`node[vcc]{$V_{DD}$}`), pull-down
  network of nMOS below to ground (`node[ground]{}`), output node in the middle with
  a dot and a label on the right.
- NAND: pMOS in parallel, nMOS in series. NOR: pMOS in series, nMOS in parallel.
  Check the duality before compiling. It's the most common error in generated figures.
- Place transistors by anchor: `\node[nmos, anchor=D] (n2) at (n1.S) {};` stacks n2
  under n1. Mirror a pMOS to get the gate on the right: `xscale=-1`.
- Gates (inputs) labelled at each transistor (`$a$`, `$b$`), or one input line feeding
  both the pMOS and the nMOS, joined by a vertical wire on the left.
- Optional W/L sizing as small labels next to the device: `node[right, font=\hwftiny]{$4/1$}`.
- Body terminals are omitted unless the figure is about body effect.
- Transmission gates: nMOS and pMOS in parallel with complementary gate signals
  (`$\phi$`, `$\overline{\phi}$`).
