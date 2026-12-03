# Test report

Three test cases, in `evals/`:

1. **mac-hdl-to-rtl-schematic**: a 2-stage signed MAC in Verilog, drawn as a Vivado-elaborated-style RTL schematic for a thesis.
2. **axi-lite-write-waveform**: an AXI4-Lite write in which the address is accepted one cycle before the data and the response is OKAY, in IEEE textbook style.
3. **ethernet-mac-block-diagram**: a 10G Ethernet MAC on a Kintex-7 with a traffic generator and checker on AXI-Stream, XGMII to the PCS/PMA, SFP+, and MicroBlaze configuration over AXI-Lite, across two clock domains, delivered in both a print look and a Vivado look.

Each case was run with the skill and without it (plain Claude, same prompt).

## Round 1: Claude Opus, runs told to compile and render

| | with skill | without skill |
|---|---|---|
| assertion pass rate | 90% | 89% |
| figure widths | 9.8–14.9 cm | 8.4–28.2 cm |

Opus gets the hardware logic right on its own, so the correctness assertions did not discriminate. The visible differences were page fit, a single source file for both looks, and consistent style.

## Round 2: Claude Sonnet, prompts verbatim, no hints

| | with skill | without skill |
|---|---|---|
| assertion pass rate | **100%** | 88% |
| mean time | 91 s | 113 s |
| MAC schematic width | 14.9 cm (prints at 100%) | 26.8 cm (prints at 58%) |
| AXI waveform width (IEEE column 8.8 cm) | 6.0 cm (100%) | 15.0 cm (59%) |
| Ethernet block diagram width | 14.7 cm (100%) | 26.4 cm (59%) |

![Sonnet outputs at true printed size](img/sonnet_true_scale.png)

Left: with the skill. Right: without it. Both are shown at the size they would print in the document.

## Fixes made after testing

- `hw width below` added, and guidance on keeping bus-width numbers away from instance names.
- Waveform bus-text sizing rule (characters + 1 units), and wider default time units (2.0ex).
- Multi-channel protocol helpers: `\hwfgroup`, `\hwfseparator` and `\hwfhandshake`, plus the `wave_axil_write` example.
- Clock-domain crossings must be marked with a converter block or `hw cdc`.
- A warning that reusing a pin name on two sides of a node overwrites its coordinate.
