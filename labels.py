#!/usr/bin/env python3
"""Avery 5167 (laser) / 8167 (inkjet) return-address label PDF generator.
Stdlib only. Usage: python3 make_labels.py [--guides] [-o out.pdf]

Sheet spec (US Letter, 8.5" x 11"):
  80 labels, 4 cols x 20 rows, each 1.75" x 0.5"
  top/bottom margin 0.5", left/right margin 0.3"
  horizontal pitch 2.05" (0.3" gutter), vertical pitch 0.5" (no gap)
"""
import argparse

LINES = [
    "Bert & Ernie",
    "123 Sesame Place",
    "New York, NY 10001",
]

PT = 72.0
PAGE_W, PAGE_H = 8.5 * PT, 11 * PT
COLS, ROWS = 4, 20
LABEL_W, LABEL_H = 1.75 * PT, 0.5 * PT
LEFT, TOP = 0.3 * PT, 0.5 * PT
H_PITCH, V_PITCH = 2.05 * PT, 0.5 * PT

FONT_SIZE = 7.5
LEADING = 8.6
INSET_X = 0.12 * PT          # left padding inside each label
# Nudge whole grid if your printer is off (points; +x right, +y up)
OFFSET_X, OFFSET_Y = 0.0, 0.0


def esc(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build(guides):
    ops = []
    block_h = LEADING * (len(LINES) - 1) + FONT_SIZE * 0.72  # cap-height approx
    for r in range(ROWS):
        for c in range(COLS):
            x = LEFT + c * H_PITCH + OFFSET_X
            y_top = PAGE_H - TOP - r * V_PITCH + OFFSET_Y
            y_bot = y_top - LABEL_H
            if guides:
                ops.append(f"0.6 0.6 0.6 RG 0.3 w {x:.2f} {y_bot:.2f} {LABEL_W:.2f} {LABEL_H:.2f} re S")
            # vertically center the text block; first baseline below top
            first_base = y_bot + (LABEL_H + block_h) / 2 - FONT_SIZE * 0.72
            ops.append(f"BT 0 0 0 rg /F1 {FONT_SIZE} Tf {LEADING} TL "
                       f"{x + INSET_X:.2f} {first_base:.2f} Td")
            for i, line in enumerate(LINES):
                ops.append(("" if i == 0 else "T* ") + f"({esc(line)}) Tj")
            ops.append("ET")
    stream = "\n".join(ops).encode("latin-1")

    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_W:.0f} {PAGE_H:.0f}] "
        f"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>".encode(),
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--guides", action="store_true", help="draw label outlines (test on plain paper)")
    ap.add_argument("-o", "--out", default="avery5167_return_address.pdf")
    a = ap.parse_args()
    with open(a.out, "wb") as f:
        f.write(build(a.guides))
    print("wrote", a.out)
