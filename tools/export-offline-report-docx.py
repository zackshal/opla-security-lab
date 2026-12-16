#!/usr/bin/env python3
"""Export the factual offline verification Markdown into an editable DOCX.

This exporter intentionally handles the fixed report source only; it does not
invent practical-work assignments or live measurements.
"""
from pathlib import Path
import re
import sys

from docx import Document
from docx.shared import Pt


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
from opla_docs import chapter
SOURCE = ROOT / "docs/three-vm.md"
DEFAULT_OUTPUT = ROOT / "release-artifacts/offline/OPLA_Operations.docx"


def add_table(document, rows):
    if not rows:
        return
    table = document.add_table(rows=1, cols=len(rows[0]))
    table.style = "Table Grid"
    for cell, value in zip(table.rows[0].cells, rows[0]):
        cell.text = value
    for row in rows[1:]:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            cell.text = value


def export(source=SOURCE, output=DEFAULT_OUTPUT):
    document = Document()
    normal = document.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10)
    table_rows = []
    in_table = False
    for raw in (chapter(source) if source == SOURCE else source.read_text(encoding="utf-8")).splitlines():
        line = raw.strip()
        if line.startswith("|"):
            if set(line.replace("|", "").replace("-", "").replace(":", "").strip()) == set():
                continue
            cells = [part.strip() for part in line.strip("|").split("|")]
            table_rows.append(cells)
            in_table = True
            continue
        if in_table:
            add_table(document, table_rows)
            table_rows = []
            in_table = False
        if not line:
            continue
        if line.startswith("# "):
            document.add_heading(line[2:], level=0)
        elif line.startswith("## "):
            document.add_heading(line[3:], level=1)
        elif line.startswith("### "):
            document.add_heading(line[4:], level=2)
        elif line.startswith("- "):
            document.add_paragraph(line[2:], style="List Bullet")
        elif re.match(r"^\d+\. ", line):
            document.add_paragraph(re.sub(r"^\d+\. ", "", line), style="List Number")
        else:
            document.add_paragraph(line)
    if table_rows:
        add_table(document, table_rows)
    output.parent.mkdir(parents=True, exist_ok=True)
    document.save(output)
    return output


if __name__ == "__main__":
    target = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else DEFAULT_OUTPUT
    print(export(output=target))
