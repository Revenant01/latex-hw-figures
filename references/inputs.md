# Working from HDL, screenshots and simulation data

## From HDL (Verilog / SystemVerilog / VHDL)

1. Read the whole module: ports with widths, parameters (substitute concrete values
   the user cares about), internal signals.
2. Make the cell list the way synthesis would (see the table in
   `rtl-schematics.md`): registers from clocked processes, muxes from conditional
   assignments, operator cells, instances.
3. Write it as a comment: `% cells: cnt_q (reg, en, srst) | plus (+1) | mx (2:1, sel=load) | eq (== 8'hFF)`
   and `% nets: q[7:0] -> plus.a, eq.a, out` ...
4. Decide the abstraction: a 300-line module does not fit in one RTL figure. Offer a
   block diagram of its sub-blocks plus RTL figures of the interesting parts.
5. Draw, check, and tell the user anything you simplified (for example "the
   enable logic is folded into the register's EN pin").

If the user asks for "what Vivado would show", use tool mode and Vivado's cell names
(`RTL_REG`, `RTL_MUX`, ...); for the synthesized netlist use LUT/FDRE cells.

## From a screenshot (Vivado schematic, Questa wave window, textbook figure)

1. Look at the image and list every element: cells with types and instance names,
   pins, nets with widths, port names; for waves, each row's sequence of values and
   where the cursors are.
2. Recreate the content, not the pixels: tidy the layout on a grid, make wires
   orthogonal and remove the tool's routing clutter. Keep names exactly as shown.
3. For a Questa screenshot, read the time scale and set one character = half the
   clock period; check the row lengths match.
4. Default to tool mode if the user wants it to look like the tool, textbook mode if
   it is for a paper. If unsure, render both and show them.
5. If part of the screenshot is unreadable, say which part and ask, rather than guessing values.

## From simulation data (VCD, wave list export, a table)

- VCD: `scripts/vcd2timing.py` (usage in `timing-diagrams.md`). Always pick a short
  window around the event that matters and name rows for the reader, not the hierarchy.
- Questa "list" export or a CSV of values per cycle: build the rows yourself, one
  character per half period, merging repeats (`5H`, `3D{0A}`).
- Very long buses: show values in hex; for wide data busses show only the
  relevant byte, or a symbolic name (`D{pkt0}`).
