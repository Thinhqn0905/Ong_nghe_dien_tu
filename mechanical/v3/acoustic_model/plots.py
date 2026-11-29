"""Vẽ đáp tuyến dense từ cùng mô hình. py -3.10 plots.py --geometry <run CAD> --out <run>"""
import argparse, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parent))
import run  # noqa: E402

F = np.geomspace(20, 2000, 600)
COL = {"A-D": "#2f6db0", "A-A": "#d17a22", "B1": "#2a9d8f", "B2": "#8e5ea2"}


def rel(H, f=F):
    h = np.abs(H)
    return 20 * np.log10(h / np.interp(100, f, h))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--geometry", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(); out = Path(a.out); g, p = run.load_geometry(a.geometry)
    fig, ax = plt.subplots(2, 2, figsize=(13, 9), constrained_layout=True)

    # 1) Nguồn áp suất lý tưởng, PVC tự do 15/30/60 mm: cộng hưởng ống
    for c in ("A-D", "B2"):
        for Lf, ls in ((15, ":"), (30, "-"), (60, "--")):
            _, H = run.resp(g, p, c, Lf, 1.0, "pressure", f=F)
            ax[0, 0].semilogx(F, rel(H["D"]), ls, color=COL[c], label=f"{c} · PVC {Lf} mm")
    ax[0, 0].set_title("Nguồn áp suất lý tưởng · cảm biến D · tương đối 100 Hz")

    # 2) Suy hao chung B so A (nguồn thể tích, V_cp 0,3/1/3 cm³), PVC 30 mm
    for vcp, ls in (("0.3", ":"), ("1", "-"), ("3", "--")):
        _, HA = run.resp(g, p, "A-D", 30, 1.0, vcp, f=F)
        for c in ("B1", "B2"):
            _, HB = run.resp(g, p, c, 30, 1.0, vcp, f=F)
            ax[0, 1].semilogx(F, 20 * np.log10(np.abs(HB["D"]) / np.abs(HA["D"])), ls, color=COL[c],
                              label=f"{c}/A-D · V_cp {vcp} cm³")
    ax[0, 1].set_title("Chênh tuyệt đối B so A-D (cảm biến D) · nguồn thể tích · PVC 30 mm")

    # 3) Rò ở gioăng
    for d, ls in ((0.0, "-"), (0.1, ":"), (0.2, "--"), (0.3, "-.")):
        for c in ("A-D", "B2"):
            _, H = run.resp(g, p, c, 30, 1.0, "1", leak=d, f=F)
            ax[1, 0].semilogx(F, 20 * np.log10(np.abs(H["D"])) - 20 * np.log10(np.abs(run.resp(g, p, c, 30, 1.0, "1", f=F)[1]["D"])),
                              ls, color=COL[c], label=f"{c} · rò Ø{d} mm")
    ax[1, 0].set_title("Ảnh hưởng rò (so cùng cấu hình kín) · nguồn thể tích 1 cm³ · PVC 30 mm")

    # 4) Lệch nhánh trong B: D vs A
    for c in ("B1", "B2"):
        for vf, ls in ((0.2, ":"), (1.0, "-"), (3.0, "--")):
            _, H = run.resp(g, p, c, 30, vf, "pressure", f=F)
            ax[1, 1].semilogx(F, 20 * np.log10(np.abs(H["D"] / H["A"])), ls, color=COL[c], label=f"{c} · V_front {vf} mm³")
    ax[1, 1].set_title("Lệch biên độ nhánh D/A trong B · PVC 30 mm")

    for x in ax.flat:
        x.grid(True, which="both", alpha=.3); x.set_xlabel("Tần số (Hz)"); x.set_ylabel("dB"); x.legend(fontsize=7)
        for fb in (20, 500, 2000):
            x.axvline(fb, color="#999", lw=.6)
    fig.suptitle(f"Mô hình âm học 1D adapter V3 · MODEL_SIM sàng lọc · hình học {Path(a.geometry).name}", fontsize=12)
    fig.savefig(out / "acoustic_overview.png", dpi=150)
    print(out / "acoustic_overview.png")


if __name__ == "__main__":
    main()
