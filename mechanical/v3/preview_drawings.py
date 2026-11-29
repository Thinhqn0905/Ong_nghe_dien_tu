"""Vẽ hình từ lưới B-rep đã lưu."""

import json
import sys

from adapter_v2_build import record, write_json


def render(run):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Patch
    import numpy as np

    saved = json.loads((run / "render_data.json").read_text(encoding="utf-8"))
    cases, p, centers = (saved[key] for key in ("assemblies", "dimensions", "centers"))
    colors = {"base": "#286978", "top": "#6b9ea9", "face": "#eb9a40", "seal": "#eb9a40",
              "carrier": "#58835c", "package": "#303747", "mount": "#a4aab2",
              "interface": "#59616c", "clamp": "#59616c", "air": "#39bcf3"}
    titles = {"A-D": "A-D · INMP441", "A-A": "A-A · ICS-40730", "B": "B · INMP441 + ICS-40730"}
    ordered = ("A-D", "A-A", "B")
    paper = "#f5f8fa"
    files = []

    def color(name):
        return colors[name.split("_")[0]]

    def project(ax, meshes, eye=(0.55, -1, 1.18), offsets=None):
        eye = np.asarray(eye, dtype=float)
        eye /= np.linalg.norm(eye)
        right = np.cross([0, 0, 1], eye)
        if not np.any(right):
            right = np.array([1., 0, 0])
        right /= np.linalg.norm(right)
        up = np.cross(eye, right)
        faces = []
        for name, (vertices, indices) in meshes.items():
            if not indices:
                continue
            xyz = np.asarray(vertices) + [0, 0, (offsets or {}).get(name.split("_")[0], 0)]
            triangles = xyz[np.asarray(indices)]
            normals = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
            base = np.array(matplotlib.colors.to_rgb(color(name)))
            for tri, norm, dot in zip(triangles, np.linalg.norm(normals, axis=1), normals @ eye):
                if dot > 1e-10:
                    shade = base * (0.58 + 0.42*abs(dot/norm))
                    faces.append((tri.mean(axis=0) @ eye, np.column_stack((tri @ right, tri @ up)), shade))
        faces.sort(key=lambda entry: entry[0])
        ax.add_collection(PolyCollection([entry[1] for entry in faces], facecolors=[entry[2] for entry in faces],
                                         edgecolors="none", antialiaseds=False))
        ax.autoscale()
        ax.set_aspect("equal")
        ax.axis("off")

    def legend(fig, keys):
        fig.legend(handles=[Patch(color=colors[key], label=label) for key, label in keys],
                   loc="lower center", ncols=len(keys), frameon=False, bbox_to_anchor=(0.5, 0.037))

    def save(fig, filename, note):
        fig.text(0.5, 0.018, note, ha="center", color="#384752", fontsize=9)
        fig.savefig(run / filename, dpi=145, facecolor=paper)
        files.append(record(run / filename))
        plt.close(fig)

    def assembled(case):
        return {k: shape for k, shape in cases[case]["mesh"].items() if k != "air"}

    fig, axes = plt.subplots(1, 3, figsize=(14, 6.8), facecolor=paper)
    fig.suptitle("FT-801 V3 · Ba cấu hình lắp thay thế", fontsize=19, fontweight="bold")
    for ax, case in zip(axes, ordered):
        project(ax, assembled(case), offsets={"face": 11, "top": 22, "seal": 29, "carrier": 36,
                                               "package": 36, "mount": 45, "clamp": 53, "interface": 13})
        ax.set_title(titles[case], fontweight="bold")
        ax.set_xlim(-33, 33)
        ax.set_ylim(-27, 57)
    legend(fig, (("base", "Đế chung"), ("top", "Top"), ("seal", "Gioăng"), ("carrier", "PCB proxy"),
                 ("package", "Mic"), ("mount", "Gá dùng lại"), ("clamp", "Vít và đệm")))
    fig.subplots_adjust(left=0.025, right=0.975, bottom=0.12, top=0.88, wspace=0.11)
    save(fig, "modular_preview.png",
         "PROVISIONAL · Tách chi tiết theo Z. Cả bộ dùng 01 INMP441 và 01 ICS-40730.")

    def section(ax, case):
        for name, (vertices, faces) in cases[case]["section"].items():
            if not faces:
                continue
            tri = np.asarray(vertices)[np.asarray(faces)]
            face = tri[np.max(np.abs(tri[:, :, 1]), axis=1) < 1e-8]
            ax.add_collection(PolyCollection(face[:, :, [0, 2]], facecolors=color(name),
                                             edgecolors="none", antialiaseds=False))
        ax.set_aspect("equal")
        ax.set_xlabel("X (mm)")
        ax.set_ylabel("Z (mm)")

    fig, axes = plt.subplots(2, 3, figsize=(14, 8), facecolor=paper)
    fig.suptitle("Mặt cắt Y = 0 · Đường thông từ barb tới bottom-port", fontsize=18, fontweight="bold")
    for ax, case in zip(axes[0], ordered):
        section(ax, case)
        ax.set_title(titles[case])
        ax.set_xlabel("")
        ax.set_xlim(-27, 27)
        ax.set_ylim(-12, 13)
    for ax, key, case, x in zip(axes[1], ("D", "A", "A"), ("B", "B", "A-A"),
                                (centers["D"], centers["A"], 0)):
        section(ax, case)
        ax.set_xlim(x-4.5, x+4.5)
        ax.set_ylim(3.5, 12.2)
        ax.set_title(f"{case} · chi tiết port {key}")
    legend(fig, (("air", "Miền khí"), ("seal", "Gioăng sau nén"), ("carrier", "Carrier proxy"),
                 ("package", "Package proxy")))
    fig.tight_layout(rect=(0.016, 0.10, 0.985, 0.92))
    save(fig, "plenum_section.png", "PROVISIONAL · Miền khí dừng tại cửa package proxy.")

    def dimension(ax, a, b, value, side):
        ax.annotate("", xy=a, xytext=b, arrowprops={"arrowstyle": "<->", "color": "#23313d", "lw": 0.9})
        center = np.mean([a, b], axis=0)
        vertical = a[0] == b[0]
        label = f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ",")
        ax.annotate(label, center, xytext=(3*side, 0) if vertical else (0, 2*side),
                    textcoords="offset points", ha=("left" if side > 0 else "right") if vertical else "center",
                    va="center" if vertical else ("bottom" if side > 0 else "top"), fontsize=8,
                    rotation=90 if vertical else 0)

    fig, axes = plt.subplots(3, 3, figsize=(13, 10.5), facecolor=paper)
    fig.suptitle("Hình chiếu vuông góc · Kích thước nominal (mm)", fontsize=18, fontweight="bold")
    w, l = p["DeckW"]/2, p["DeckL"]/2
    tip = -p["BaseT"]-p["BarbRamp"]-p["BarbHeel"]
    reach = l+p["TabReach"]
    for case, row in zip(ordered, axes):
        top, front, side = row
        for ax, eye, title in zip(row, ((0, 0, 1), (0, -1, 0), (1, 0, 0)),
                                  (f"{case} · +Z", f"{case} · −Y", f"{case} · +X")):
            project(ax, assembled(case), eye)
            ax.set_title(title, fontsize=11)
        top.set_xlim(-w-4, w+9)
        top.set_ylim(-reach-4, reach+6)
        dimension(top, (-w, reach+3), (w, reach+3), p["DeckW"], 1)
        dimension(top, (w+4, -l), (w+4, l), p["DeckL"], 1)
        for x in centers.values() if case == "B" else (0,):
            top.plot(x, 0, marker="+", color="white", ms=6)
        if case == "B":
            dimension(top, (centers["D"], -9), (centers["A"], -9), p["PortSpacing"], -1)
        front.set_xlim(-w-5, w+8)
        front.set_ylim(tip-8, 15)
        dimension(front, (w+3, -p["BaseT"]), (w+3, p["TopT"]), p["BaseT"]+p["TopT"], 1)
        dimension(front, (-6, tip), (-6, 0), -tip, -1)
        front.text(0, tip-3, f"Ø{p['Bore']:.2f} bore".replace(".", ","), ha="center", va="top", fontsize=8)
        side.set_xlim(-reach-6, reach+7)
        side.set_ylim(tip-8, 15)
        dimension(side, (-reach, tip-3), (reach, tip-3), 2*reach, -1)
    fig.tight_layout(rect=(0.02, 0.045, 0.98, 0.94))
    save(fig, "orthographic.png", "PROVISIONAL · Dấu + là tâm port. Các chiều dùng hệ trục CAD.")

    fig, axes = plt.subplots(2, 3, figsize=(13.5, 7.5), facecolor=paper)
    fig.suptitle("Miền khí từ CAD · A-D, A-A và hai phương án B", fontsize=18, fontweight="bold")
    full_air = [(case if case != "B" else "B2", cases[case]["mesh"]["air"]) for case in ordered]
    full_air.append(("B1", saved["air_B1"]))
    panels = [(f"{case} · toàn đường âm", shape) for case, shape in full_air]
    panels.extend((f"{name} · phân phối trong top", shape) for name, shape in saved["channels"].items())
    for ax, (label, shape) in zip(axes.flat, panels):
        project(ax, {"air": shape}, eye=(0.28, -1, 1.22))
        ax.set_title(label)
        ax.set_xlim(-16, 16)
        ax.set_ylim(-11, 12)
    fig.tight_layout(rect=(0.025, 0.06, 0.975, 0.90))
    save(fig, "air_domain.png", "DERIVED · Cùng tỷ lệ giữa A-D, A-A, B và hai vùng phân phối.")

    fig, axes = plt.subplots(2, 3, figsize=(13.5, 7), facecolor=paper)
    fig.suptitle("Mặt ghép B1/B2 và coupon", fontsize=18, fontweight="bold")
    for ax, (name, label, eye) in zip(axes.flat, (
        ("dual_manifold_B1", "B1 · mặt ghép", (0.4, -1, -1.2)),
        ("dual_manifold_B2", "B2 · mặt ghép", (0.4, -1, -1.2)),
        ("coupon_B2_channel", "Rãnh B2 và rãnh kín", (0.4, -1, -1.2)),
        ("coupon_barb_v3", "Barb · bore Ø2,05", (0.4, -1, -1.2)),
        ("coupon_barb_v2", "Barb · bore Ø2,60", (0.4, -1, -1.2)),
        ("coupon_seat_clamp", "Bore, seat, cữ và pilot M2.5", (0.4, -1, 1.2)),
    )):
        project(ax, {"top": saved["parts"][name]}, eye)
        ax.set_title(label, fontsize=11)
    fig.tight_layout(rect=(0.025, 0.07, 0.975, 0.91))
    save(fig, "parts_coupons.png", "PROVISIONAL · Các ô có tỷ lệ riêng. Xem STEP và CSV cho kích thước.")

    manifest_path = run / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["render"] = {"command": [sys.executable, *sys.argv], "python": sys.version,
                          "matplotlib": matplotlib.__version__, "outputs": files}
    if manifest["MG2_geometry"] == "TOOL_CHECK":
        manifest["MG2_geometry"] = "CAD_PREVIEW_READY"
    write_json(manifest_path, manifest)
