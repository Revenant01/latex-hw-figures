#!/usr/bin/env python3
"""Compile a hardware figure, render it to PNG, and report problems.

Usage:
  python3 hwfig_check.py FIGURE.tex [--mode textbook|tool|both] [--out DIR]
                         [--dpi 200] [--maxwidth 15.5] [--sty PATH]

FIGURE.tex may be
  * a snippet (a tikzpicture / circuitikz / tikztimingtable, no \\documentclass):
    it is wrapped in a standalone document that loads hwfigures.sty, or
  * a full document (has \\documentclass): compiled as is, with hwfigures.sty
    copied next to it so \\usepackage{hwfigures} resolves.

For every mode it prints: PDF/PNG paths, figure size in cm, LaTeX errors,
and warnings that usually mean a visibly broken figure (overfull boxes,
missing characters, undefined control sequences, unknown pgf keys).
Then LOOK at the PNG (Read tool) - the script cannot see overlapping labels
or wires running through boxes; you can.

Exit code 0 = compiled in every requested mode, 1 = at least one failure.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_STY = os.path.normpath(os.path.join(HERE, "..", "assets", "hwfigures.sty"))

WRAPPER = r"""\documentclass[border=4pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath}
\usepackage[%(mode)s]{hwfigures}
%(preamble)s
\begin{document}
%(body)s
\end{document}
"""

WARN_PATTERNS = [
    (re.compile(r"Overfull \\[hv]box"), "overfull box (text sticking out)"),
    (re.compile(r"Missing character"), "missing glyph (character not in font)"),
    (re.compile(r"Package pgf(keys)? (Warning|Error)"), "pgf warning"),
    (re.compile(r"I do not know the key"), "unknown TikZ key"),
    (re.compile(r"Undefined control sequence"), "undefined command"),
    (re.compile(r"LaTeX Warning: .*undefined"), "undefined reference"),
]


def split_preamble(src):
    """Snippet files may carry extra preamble lines marked '%% preamble: ...'."""
    pre, body = [], []
    for line in src.splitlines():
        m = re.match(r"\s*%%\s*preamble:\s*(.*)$", line)
        if m:
            pre.append(m.group(1))
        else:
            body.append(line)
    return "\n".join(pre), "\n".join(body)


def pdf_size_cm(pdf):
    if shutil.which("pdfinfo"):
        out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
        m = re.search(r"Page size:\s*([\d.]+)\s*x\s*([\d.]+)", out)
        if m:
            return tuple(round(float(v) * 2.54 / 72, 2) for v in m.groups())
    try:
        data = open(pdf, "rb").read()
    except OSError:
        return None
    m = re.search(rb"/MediaBox\s*\[\s*([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)", data)
    if not m:
        return None
    x0, y0, x1, y1 = (float(v) for v in m.groups())
    return round((x1 - x0) * 2.54 / 72, 2), round((y1 - y0) * 2.54 / 72, 2)


def parse_log(log):
    errors, warnings = [], []
    lines = log.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("!"):
            ctx = " | ".join(l.strip() for l in lines[i:i + 3] if l.strip())
            errors.append(ctx)
        for pat, label in WARN_PATTERNS:
            if pat.search(line):
                warnings.append(f"{label}: {line.strip()[:160]}")
                break
    # de-duplicate while keeping order
    seen, uniq = set(), []
    for w in warnings:
        if w not in seen:
            seen.add(w)
            uniq.append(w)
    return errors, uniq


def build(src_path, mode, out_dir, dpi, sty, maxwidth):
    src = open(src_path, encoding="utf-8").read()
    stem = os.path.splitext(os.path.basename(src_path))[0]
    tag = f"{stem}_{mode}"
    work = tempfile.mkdtemp(prefix="hwfig_")
    shutil.copy(sty, os.path.join(work, "hwfigures.sty"))
    if r"\documentclass" in src:
        text = src
        if mode == "tool":
            text = re.sub(r"\\usepackage(\[[^\]]*\])?\{hwfigures\}",
                          r"\\usepackage[tool]{hwfigures}", text)
    else:
        pre, body = split_preamble(src)
        text = WRAPPER % {"mode": mode, "preamble": pre, "body": body}
    tex = os.path.join(work, tag + ".tex")
    open(tex, "w", encoding="utf-8").write(text)
    # copy sibling input files (e.g. \input{data.tex}) so relative inputs work
    src_dir = os.path.dirname(os.path.abspath(src_path))
    for f in os.listdir(src_dir):
        if f.endswith((".tex", ".dat", ".csv", ".sty")) and f != os.path.basename(src_path):
            try:
                shutil.copy(os.path.join(src_dir, f), work)
            except OSError:
                pass
    shutil.copy(sty, os.path.join(work, "hwfigures.sty"))
    proc = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tag + ".tex"],
        cwd=work, capture_output=True, text=True, errors="replace", timeout=180)
    log_path = os.path.join(work, tag + ".log")
    log = open(log_path, errors="replace").read() if os.path.exists(log_path) else proc.stdout
    errors, warnings = parse_log(log)
    pdf = os.path.join(work, tag + ".pdf")
    result = {"mode": mode, "ok": proc.returncode == 0 and os.path.exists(pdf),
              "errors": errors, "warnings": warnings}
    os.makedirs(out_dir, exist_ok=True)
    if os.path.exists(pdf):
        out_pdf = os.path.join(out_dir, tag + ".pdf")
        shutil.copy(pdf, out_pdf)
        result["pdf"] = out_pdf
        size = pdf_size_cm(pdf)
        result["size_cm"] = size
        if size and maxwidth and size[0] > maxwidth:
            result["warnings"].append(
                f"figure is {size[0]} cm wide, more than --maxwidth {maxwidth} cm: "
                "it will be scaled down and the text will shrink - make it narrower")
        png_base = os.path.join(out_dir, tag)
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-singlefile", pdf, png_base],
                       capture_output=True)
        if os.path.exists(png_base + ".png"):
            result["png"] = png_base + ".png"
    shutil.copy(tex, os.path.join(out_dir, tag + ".build.tex"))
    if not result["ok"]:
        shutil.copy(log_path, os.path.join(out_dir, tag + ".log")) if os.path.exists(log_path) else None
    shutil.rmtree(work, ignore_errors=True)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("figure")
    ap.add_argument("--mode", default="textbook", choices=["textbook", "tool", "both"])
    ap.add_argument("--out", default=None, help="output dir (default: <figure dir>/build)")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--maxwidth", type=float, default=15.5,
                    help="warn if wider than this many cm (A4 thesis text ~15.5, IEEE column 8.8)")
    ap.add_argument("--sty", default=DEFAULT_STY)
    a = ap.parse_args()
    if not shutil.which("pdflatex"):
        print("pdflatex not found - install TeX Live (apt install texlive-full) and retry.")
        sys.exit(2)
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.figure)), "build")
    modes = ["textbook", "tool"] if a.mode == "both" else [a.mode]
    all_ok = True
    for m in modes:
        r = build(a.figure, m, out, a.dpi, a.sty, a.maxwidth)
        all_ok &= r["ok"]
        print(f"=== {m}: {'OK' if r['ok'] else 'FAILED'}")
        for k in ("pdf", "png", "size_cm"):
            if k in r:
                print(f"  {k}: {r[k]}")
        for e in r["errors"][:8]:
            print(f"  ERROR: {e}")
        for w in r["warnings"][:12]:
            print(f"  warning: {w}")
        if not r["errors"] and not r["warnings"]:
            print("  no warnings")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
