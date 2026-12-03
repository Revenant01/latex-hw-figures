# FSM state diagrams

Example: `examples/fsm_moore.tex` (overlapping "101" detector, Moore).

## Conventions (Harris & Harris, most digital-design courses)

- **Moore**: outputs depend only on the state, so they are written inside the state.
  Use `hw moore` (circle split: name on top, outputs below):
  `\node[hw moore] (s1) {S1 \nodepart{lower} $y{=}0$};`
  Transition labels carry input conditions only.
- **Mealy**: outputs depend on state and input, so they go on the arcs as
  `input/output`, e.g. `$a/y{=}1$`; states use `hw state` with just the name.
- **Reset**: an arrow from nowhere into the reset state, labelled `reset`
  (`hw reset`). No other initial-state marker.
- **Conditions**: complete and mutually exclusive per state. Write unconditional
  arcs without a label. A self-loop is needed when the state can hold; draw it when
  it exists, even though some books drop it.
- **Names**: S0, S1, ... or meaningful (IDLE, LOAD, SHIFT, DONE) in small caps or
  upright text; inputs/outputs in math italic, matching the HDL names.
- Encoding is not part of the diagram; give it as a small table next to it if it matters.

## Layout recipe

1. Order states along the main path (usually the "success" sequence) left to right
   with `right=of`; `node distance=2.2cm` is set by `hw fsm`.
2. Forward arcs: straight. Backward arcs: `bend left`/`bend right` 30-50°, going
   under the row for long returns and over it for short ones, so arcs don't cross.
   Use larger bends for longer jumps (S3→S0) so they clear intermediate states.
3. Self-loops: `loop above` (or `loop below` if the arc above is taken).
4. Labels: `node[hw cond, above]` for arcs going right, `below` for arcs bending
   under. Check that no label sits on another arc.
5. More than ~6 states: use two rows or a circle layout
   (`\foreach \s [count=\i] in {...} \node[hw state] (\s) at ({90-360/n*(\i-1)}:2.5cm) {\s};`).

## Algorithmic state machine (ASM) charts
If the user asks for an ASM chart: state boxes are rectangles (`hw cell`), decision
boxes diamonds (`diamond, draw=hwline, fill=hwfill, aspect=2`), conditional output
boxes rounded rectangles; flow top to bottom with `hw link` arrows, and a dashed
outline per ASM block (`hw domain=A` with `fit`).
