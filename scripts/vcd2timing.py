#!/usr/bin/env python3
"""Convert a VCD dump (Questa/ModelSim, Vivado xsim, Icarus, Verilator) into a
tikz-timing table that uses the hwfigures `hw wave` style.

Usage:
  python3 vcd2timing.py sim.vcd --clock clk --signals clk,rst_n,valid,ready,data \
        [--start 100ns] [--end 400ns] [--radix hex] [--names "data=tdata"] [-o wave.tex]
  python3 vcd2timing.py sim.vcd --list          # show available signals

How it samples: one character = half a clock period (auto-detected from the
first two edges of --clock), or --step <time> if there is no clock. Each
signal's value at the start of a step is used for the whole step, so every
change lands exactly on a step boundary - the clock edges.

Scalars -> L/H/X/Z.   Vectors -> D{value} (merged while unchanged),
any x bit -> U (unknown bus), all z -> Z.
Keep windows short: more than ~40 half-cycles makes an unreadable figure.
"""
import argparse
import re
import sys

UNITS = {"s": 1e15, "ms": 1e12, "us": 1e9, "ns": 1e6, "ps": 1e3, "fs": 1.0}


def to_fs(text, default_unit_fs):
    m = re.fullmatch(r"\s*([\d.]+)\s*([a-z]*)\s*", text)
    if not m:
        raise ValueError(f"bad time: {text}")
    val, unit = float(m.group(1)), m.group(2)
    return val * (UNITS[unit] if unit else default_unit_fs)


def parse_vcd(path):
    timescale_fs = 1e3  # default 1 ps
    vars_ = {}          # id -> list of (fullname, width)
    scope = []
    changes = {}        # id -> list of (time, value)
    t = 0
    with open(path, errors="replace") as f:
        data = f.read()
    # header
    head, _, body = data.partition("$enddefinitions")
    ts = re.search(r"\$timescale\s+([\d.]+)\s*([a-z]+)\s+\$end", head)
    if ts:
        timescale_fs = float(ts.group(1)) * UNITS[ts.group(2)]
    for tok in re.finditer(r"\$(scope|upscope|var)\b(.*?)\$end", head, re.S):
        kind, rest = tok.group(1), tok.group(2).split()
        if kind == "scope":
            scope.append(rest[1] if len(rest) > 1 else rest[0])
        elif kind == "upscope":
            scope and scope.pop()
        else:  # var type size id name [range]
            width, ident, name = int(rest[1]), rest[2], rest[3]
            full = ".".join(scope + [name])
            vars_.setdefault(ident, []).append((full, width))
            changes.setdefault(ident, [])
    body = body.partition("$end")[2]
    keywords = {"$dumpvars", "$dumpall", "$dumpon", "$dumpoff", "$end", "$comment"}
    pending = None          # value of a b.../r... token waiting for its identifier
    in_comment = False
    for tok in body.split():
        if pending is not None:            # identifier after a vector/real value
            if tok in changes and pending != "real":
                changes[tok].append((t, pending))
            pending = None
            continue
        if in_comment:
            in_comment = tok != "$end"
            continue
        if tok == "$comment":
            in_comment = True
        elif tok in keywords:
            continue
        elif tok.startswith("#"):
            t = int(tok[1:])
        elif tok[0] in "bB":
            pending = tok[1:].lower()
        elif tok[0] in "rR":
            pending = "real"
        elif tok[0] in "01xXzZ" and len(tok) > 1 and tok[1:] in changes:
            changes[tok[1:]].append((t, tok[0].lower()))
    return timescale_fs, vars_, changes


def find(vars_, wanted):
    hits = []
    for ident, names in vars_.items():
        for full, width in names:
            if full == wanted or full.endswith("." + wanted) or full.split(".")[-1] == wanted:
                hits.append((ident, full, width))
    if not hits:
        sys.exit(f"signal '{wanted}' not found - run with --list")
    hits.sort(key=lambda h: h[1].count("."))  # prefer the shallowest match
    return hits[0]


def value_at(chg, time):
    v = None
    for t, val in chg:
        if t > time:
            break
        v = val
    return v


def fmt_vec(bits, width, radix):
    if bits is None or "x" in bits:
        return "U"
    if set(bits) == {"z"}:
        return "Z"
    bits = bits.replace("z", "0").zfill(width)
    n = int(bits, 2)
    if radix == "dec":
        return f"D{{{n}}}"
    if radix == "bin":
        return f"D{{{bits}}}"
    return f"D{{{n:0{(width + 3) // 4}X}}}"


def fmt_bit(v):
    return {"0": "L", "1": "H", "x": "X", "z": "Z", None: "X"}[v]


def runs(chars):
    out, prev, n = [], None, 0
    for c in chars + [None]:
        if c == prev:
            n += 1
            continue
        if prev is not None:
            out.append(f"{n}{prev}" if n > 1 else prev)
        prev, n = c, 1
    return " ".join(out)


def tex_escape(s):
    return s.replace("\\", r"\textbackslash{}").replace("_", r"\_").replace("&", r"\&").replace("#", r"\#")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vcd")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--signals", default="")
    ap.add_argument("--clock")
    ap.add_argument("--step", help="time per character if no clock, e.g. 5ns")
    ap.add_argument("--start", default="0")
    ap.add_argument("--end")
    ap.add_argument("--radix", default="hex", choices=["hex", "dec", "bin"])
    ap.add_argument("--names", default="", help='rename rows: "a.b.data=tdata,clk=aclk"')
    ap.add_argument("-o", "--out")
    a = ap.parse_args()

    ts_fs, vars_, changes = parse_vcd(a.vcd)
    if a.list:
        for ident, names in vars_.items():
            for full, w in names:
                print(f"{full}  [{w} bit{'s' if w > 1 else ''}]")
        return
    sigs = [s.strip() for s in a.signals.split(",") if s.strip()]
    if not sigs:
        sys.exit("give --signals (or --list to see them)")
    start = to_fs(a.start, ts_fs) / ts_fs
    if a.clock:
        cid, _, _ = find(vars_, a.clock)
        edges = [t for t, _ in changes[cid] if t >= start]
        if len(edges) < 3:
            sys.exit("clock has fewer than 3 edges in the window")
        step = edges[2] - edges[1]
        start = edges[0]
    elif a.step:
        step = to_fs(a.step, ts_fs) / ts_fs
    else:
        sys.exit("give --clock or --step")
    last = max((c[-1][0] for c in changes.values() if c), default=start)
    end = to_fs(a.end, ts_fs) / ts_fs if a.end else last + step
    nsteps = int((end - start) // step)
    if nsteps > 40:
        print(f"% warning: {nsteps} half-cycles - consider a shorter --start/--end window",
              file=sys.stderr)
    rising = []
    if a.clock:
        cchg = changes[cid]
        prev = value_at(cchg, start - 1)
        for k in range(nsteps):
            v = value_at(cchg, start + k * step)
            if prev == "0" and v == "1":
                rising.append(k)
            prev = v
    rename = dict(kv.split("=", 1) for kv in a.names.split(",") if "=" in kv)
    rows = []
    for s in sigs:
        ident, full, width = find(vars_, s)
        chg = changes[ident]
        chars = []
        for k in range(nsteps):
            v = value_at(chg, start + k * step)
            chars.append(fmt_vec(v, width, a.radix) if width > 1 else fmt_bit(v))
        label = rename.get(s, rename.get(full, s.split(".")[-1]))
        rows.append((tex_escape(label), runs(chars)))
    w = max(len(r[0]) for r in rows)
    lines = [f"% from {a.vcd}: {nsteps} half-cycles of {step * ts_fs / 1e6:g} ns, "
             f"window {start * ts_fs / 1e6:g}-{(start + nsteps * step) * ts_fs / 1e6:g} ns",
             "% grid lines mark rising clock edges; add cursors with \\hwfcursor{x}{label}",
             r"\begin{tikztimingtable}[hw wave]"]
    for name, seq in rows:
        lines.append(f"  {name.ljust(w)} & {seq} \\\\")
    lines += [r"\extracode",
              r"  \begin{background}",
              f"    \\vertlines[black!12, line width=0.3pt]{{{','.join(map(str, rising)) or '0,2,...,' + str(nsteps)}}}",
              r"  \end{background}",
              r"\end{tikztimingtable}"]
    text = "\n".join(lines) + "\n"
    if a.out:
        open(a.out, "w").write(text)
        print(f"wrote {a.out} ({nsteps} half-cycles, {len(rows)} rows)")
    else:
        print(text)


if __name__ == "__main__":
    main()
