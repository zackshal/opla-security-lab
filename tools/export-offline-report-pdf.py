#!/usr/bin/env python3
"""Create a black-and-white PDF from the factual offline report source."""
from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "bin"))
from opla_docs import chapter
SOURCE = ROOT / "docs/three-vm.md"
OUTPUT = ROOT / "release-artifacts/offline/OPLA_Operations.pdf"


def lines_for_pdf():
    result = []
    for raw in chapter(SOURCE).splitlines():
        line = raw.strip()
        if not line:
            result.append("")
            continue
        if line.startswith("|"):
            line = line.replace("|", "  ").strip()
        if line.startswith("#"):
            line = line.lstrip("# ").upper()
        result.extend(textwrap.wrap(line, width=108) or [""])
    return result


def export(output=OUTPUT):
    output.parent.mkdir(parents=True, exist_ok=True)
    lines = lines_for_pdf()
    with PdfPages(output) as pdf:
        page_size = 44
        for start in range(0, len(lines), page_size):
            fig = plt.figure(figsize=(8.27, 11.69), facecolor="white")
            ax = fig.add_axes([0.09, 0.06, 0.84, 0.88])
            ax.axis("off")
            ax.text(0, 1, "\n".join(lines[start:start + page_size]),
                    va="top", ha="left", family="DejaVu Sans", fontsize=8.5,
                    color="black", linespacing=1.35)
            pdf.savefig(fig, facecolor="white")
            plt.close(fig)
    return output


if __name__ == "__main__":
    print(export())
