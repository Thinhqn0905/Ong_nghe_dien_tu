"""Sinh preview có chú thích từ SVG footprint xuất bằng KiCad."""

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
import pymupdf


ROOT = Path(__file__).resolve().parents[3]
LIBRARY = ROOT / "hardware/schematic/cartridge_a1/AnalogV2.pretty"
KICAD = Path.home() / "AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe"


def render(svg, output):
    source = ET.parse(svg).getroot()
    x, y, width, height = map(float, source.attrib["viewBox"].split())
    circles = [(float(c.get("r")), float(c.get("cx")), float(c.get("cy")))
               for c in source.findall(".//{http://www.w3.org/2000/svg}circle")]
    pads = sorted({(cy, cx) for r, cx, cy in circles if r == .45})
    [(top, left), middle, (bottom, _)] = pads
    [(marker_x, marker_y)] = [(cx, cy) for r, cx, cy in circles if r == .225]
    [(port_x, port_y)] = sorted({(cx, cy) for r, cx, cy in circles if abs(r-1) < .00001})
    if not (marker_x < left < port_x and marker_y == top and port_y == middle[0]):
        raise ValueError("Bố trí chân trên SVG khác footprint tham chiếu")
    with pymupdf.open(svg) as document:
        pix = document[0].get_pixmap(matrix=pymupdf.Matrix(64, 64))
        bitmap = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
    fig = plt.figure(figsize=(8.2, 4.65))
    fig.suptitle("ICS-40730 · PROVISIONAL", y=.95, fontsize=22, weight="bold", color="#162e3d")
    fig.text(.5, .83, "Nhìn từ trên PCB · mặt đặt linh kiện (F.Cu)", ha="center", fontsize=12)
    ax = fig.add_axes((.02, .14, .96, .66))
    ax.imshow(bitmap, extent=(x, x+width, y+height, y))
    ax.set(xlim=(-2, width+2.4), ylim=(bottom+.81, top-.82))
    ax.set_axis_off()
    for index, (cy, cx) in enumerate(pads, 1):
        ax.text(cx, cy, str(index), ha="center", va="center", fontsize=15, weight="bold")
    # Tô đậm dấu silk hiện có mà không đổi vị trí.
    ax.add_patch(plt.Circle((marker_x, marker_y), .225, color="#162e3d"))
    ax.annotate("Dấu chân 1", (marker_x-.225, marker_y), (-1.65, marker_y),
                va="center", weight="bold", arrowprops={"arrowstyle": "->"})
    ax.annotate("Pad 4 · GND", (port_x+1.25, port_y-.33), (width-.75, port_y-.65),
                va="center", weight="bold", arrowprops={"arrowstyle": "->"})
    ax.annotate("Lỗ âm qua PCB", (port_x+.75, port_y+.68), (width-.75, port_y+.85),
                va="center", weight="bold", arrowprops={"arrowstyle": "->"})
    fig.text(.5, .08, "1 VDD   ·   2 OUT+   ·   3 OUT−   ·   4 GND", ha="center", fontsize=11)
    fig.savefig(output, dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        subprocess.run([str(KICAD), "fp", "export", "svg", str(LIBRARY), "-o", temp,
                        "--layers", "F.Cu,F.Paste,F.Fab,F.SilkS,Edge.Cuts"], check=True)
        render(Path(temp) / "ICS-40730_DS000139.svg", args.output)


if __name__ == "__main__":
    main()
