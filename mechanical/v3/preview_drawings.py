"""Vẽ hình từ lưới B-rep đã lưu."""

import json
import sys

from adapter_v2_build import record, write_json


def render(run):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import FancyBboxPatch, Patch
    import numpy as np

    saved = json.loads((run / "render_data.json").read_text(encoding="utf-8"))
    cases, p, centers = (saved[key] for key in ("assemblies", "dimensions", "centers"))
    colors = {"base": "#286978", "top": "#6b9ea9", "face": "#eb9a40", "seal": "#eb9a40",
              "carrier": "#58835c", "package": "#303747", "mount": "#a4aab2",
              "interface": "#59616c", "clamp": "#59616c", "air": "#39bcf3"}
    titles = {"A-D": "A-D · INMP441", "A-A": "A-A · ICS-40730", "B": "B2 · INMP441 + ICS-40730"}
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
        faces, depths, shades = [], [], []
        for name, (vertices, indices) in meshes.items():
            if not indices:
                continue
            xyz = np.asarray(vertices) + [0, 0, (offsets or {}).get(name.split("_")[0], 0)]
            triangles = xyz[np.asarray(indices)]
            normals = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
            dot = normals @ eye
            front = triangles[dot > 1e-10]
            base = np.array(matplotlib.colors.to_rgb(color(name))) * 255
            light = 0.58 + 0.42*dot[dot > 1e-10]/np.linalg.norm(normals[dot > 1e-10], axis=1)
            faces.extend(np.stack((front @ right, front @ up), axis=-1))
            depths.extend(front @ eye)
            shades.extend(light[:, None] * base)
        faces = np.asarray(faces)
        lo, hi = faces.min(axis=(0, 1)), faces.max(axis=(0, 1))
        scale = 1400 / max(hi-lo)
        width, height = np.ceil((hi-lo)*scale).astype(int) + 2
        origin = lo - 1/scale
        z_buffer = np.full((height, width), -np.inf)
        raster = np.zeros((height, width, 4), dtype=np.uint8)
        # So chiều sâu tại mỗi pixel để mặt lớn không che sai vít và carrier.
        for tri, depth, shade in zip((faces-origin)*scale, depths, shades):
            x0, y0 = np.floor(tri.min(axis=0)).astype(int)
            x1, y1 = np.ceil(tri.max(axis=0)).astype(int)
            y, x = np.ogrid[y0:y1, x0:x1]
            a, b = tri[1:] - tri[0]
            dx, dy = x+0.5-tri[0, 0], y+0.5-tri[0, 1]
            determinant = a[0]*b[1] - a[1]*b[0]
            u = (dx*b[1] - dy*b[0])/determinant
            v = (a[0]*dy - a[1]*dx)/determinant
            z = depth[0] + u*(depth[1]-depth[0]) + v*(depth[2]-depth[0])
            window = z_buffer[y0:y1, x0:x1]
            visible = (u >= 0) & (v >= 0) & (u+v <= 1) & (z > window)
            window[visible] = z[visible]
            raster[y0:y1, x0:x1][visible] = [*shade, 255]
        ax.imshow(raster, origin="lower", interpolation="antialiased",
                  extent=(origin[0], origin[0]+width/scale, origin[1], origin[1]+height/scale))
        ax.use_sticky_edges = False
        ax.autoscale()
        ax.set_aspect("equal")
        ax.axis("off")

    def legend(fig, keys, fontsize=10):
        fig.legend(handles=[Patch(color=colors[key], label=label) for key, label in keys],
                   loc="lower center", ncols=len(keys), frameon=False,
                   bbox_to_anchor=(0.5, 0.056 if fontsize > 10 else 0.037),
                   fontsize=fontsize)

    def save(fig, filename, note, *, slide=False):
        fig.text(0.5, 0.027 if slide else 0.018, note, ha="center",
                 color="#384752", fontsize=15 if slide else 9)
        path = run / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=180 if slide else 145, facecolor="white" if slide else paper)
        files.append(record(path))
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

    def mm_label(value):
        return f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ",")

    def dimension(ax, a, b, value, side, fontsize=8):
        ax.annotate("", xy=a, xytext=b, arrowprops={"arrowstyle": "<->", "color": "#23313d", "lw": 0.9})
        center = np.mean([a, b], axis=0)
        vertical = a[0] == b[0]
        ax.annotate(mm_label(value), center, xytext=(3*side, 0) if vertical else (0, 2*side),
                    textcoords="offset points", ha=("left" if side > 0 else "right") if vertical else "center",
                    va="center" if vertical else ("bottom" if side > 0 else "top"), fontsize=fontsize,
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

    def slide_figure(title):
        fig = plt.figure(figsize=(13.33, 7.5), facecolor="white")
        fig.suptitle(title, y=0.95, fontsize=30, fontweight="bold", color="#23313d")
        return fig

    def slide_save(fig, name, note):
        save(fig, f"drawings/slides/{name}.png", note, slide=True)

    names = {"A-D": "ad_assembly", "A-A": "aa_assembly", "B": "b2_assembly"}
    notes = {"A-D": "Top một cổng · 01 INMP441 · dây 6P",
             "A-A": "Top một cổng · 01 ICS-40730 cùng A1 · dây 8P",
             "B": "Manifold chữ T · dùng lại cả hai gá và đúng hai mic từ A-D/A-A"}
    for case in ordered:
        fig = slide_figure(f"{titles[case]} · Cụm lắp")
        ax = fig.add_axes((0.08, 0.135, 0.84, 0.72))
        project(ax, assembled(case), eye=(0.65, -1, 0.95))
        ax.margins(0.09)
        legend(fig, (("base", "Đế chung"), ("top", "Top"), ("carrier", "Carrier tham chiếu"),
                     ("package", "Mic"), ("mount", "Gá")), 15)
        slide_save(fig, names[case], f"PROVISIONAL · {notes[case]} · Chọn một cấu hình mỗi lần lắp")

    fig = slide_figure("B2 · Hình tách cụm lắp")
    ax = fig.add_axes((0.10, 0.135, 0.59, 0.74))
    project(ax, assembled("B"), eye=(0.32, -1, 0.60),
            offsets={"face": 14, "top": 27, "seal": 36, "carrier": 44,
                     "package": 44, "mount": 52, "clamp": 52, "interface": 0})
    ax.margins(0.06)
    for y, key, label in zip(np.linspace(0.72, 0.24, 6),
                             ("mount", "package", "carrier", "seal", "top", "base"),
                             ("Gá kẹp và vít M2.5", "Hai mic bottom-port", "Hai carrier tham chiếu",
                              "Gioăng mic và mặt ghép", "Manifold B2 chữ T", "Đế và barb chung")):
        fig.text(0.70, y, "■", color=colors[key], fontsize=20, va="center")
        fig.text(0.73, y, label, color="#23313d", fontsize=17, va="center")
    slide_save(fig, "b2_exploded", "PROVISIONAL · Tách lớp theo trục Z để thấy thứ tự lắp")

    fig = slide_figure("B2 · Mặt cắt qua hai cổng âm")
    ax = fig.add_axes((0.07, 0.44, 0.86, 0.40))
    section(ax, "B")
    ax.set(xlim=(-27, 27), ylim=(-12, 13), xlabel="", ylabel="")
    ax.axis("off")
    for key, x in centers.items():
        label = "INMP441" if key == "D" else "ICS-40730"
        port_z = p["TopT"] + p["BoardGap"] + p[f"CarrierT_{key}"] + p["PortEntry"]
        ax.annotate(label, xy=(x, port_z), xytext=(x, 12.4), ha="center", fontsize=16,
                    arrowprops={"arrowstyle": "-", "color": "#23313d"})
    ax.annotate("Inlet từ barb", xy=(0, -9), xytext=(5, -9), va="center", fontsize=15,
                arrowprops={"arrowstyle": "-", "color": "#23313d"})
    for left, key, label in ((0.15, "D", "Cổng số D"), (0.56, "A", "Cổng tương tự A")):
        x = centers[key]
        detail = fig.add_axes((left, 0.14, 0.29, 0.23))
        section(detail, "B")
        detail.set(xlim=(x-3.7, x+3.7), ylim=(3.6, 10.8), xlabel="", ylabel="")
        detail.set_title(label, fontsize=17)
        detail.axis("off")
    legend(fig, (("air", "Miền khí"), ("seal", "Gioăng ép"), ("carrier", "Carrier"),
                 ("package", "Mic")), 15)
    slide_save(fig, "b2_section", "PROVISIONAL · Mặt cắt Y = 0 · Miền khí kết thúc ở cửa package tham chiếu")

    fig = slide_figure("B2 · Kích thước chính")
    plan = fig.add_axes((0.06, 0.14, 0.46, 0.70))
    project(plan, assembled("B"), (0, 0, 1))
    plan.set(xlim=(-30, 35), ylim=(-33, 35))
    plan.set_title("Mặt bằng", fontsize=21)
    dimension(plan, (-w, 29), (w, 29), p["DeckW"], 1, 16)
    dimension(plan, (29, -l), (29, l), p["DeckL"], 1, 16)
    for x in (-w, w):
        plan.plot((x, x), (l, 30), color="#647784", lw=0.8)
    for y in (-l, l):
        plan.plot((w, 30), (y, y), color="#647784", lw=0.8)
    for x in centers.values():
        plan.plot(x, 0, marker="+", color="white", ms=10, mew=2)
        plan.plot((x, x), (-27, 0), color="#23313d", ls=":", lw=1)
    dimension(plan, (centers["D"], -27), (centers["A"], -27), p["PortSpacing"], -1, 16)
    profile = fig.add_axes((0.54, 0.27, 0.41, 0.55))
    section(profile, "B")
    profile.set(xlim=(-28, 32), ylim=(-15, 15), xlabel="", ylabel="")
    profile.set_title("Mặt cắt dọc qua tâm cổng", fontsize=21)
    profile.axis("off")
    dimension(profile, (27, -p["BaseT"]), (27, p["TopT"]), p["BaseT"]+p["TopT"], 1, 16)
    dimension(profile, (-6, tip), (-6, -p["BaseT"]), p["BarbRamp"]+p["BarbHeel"], -1, 16)
    profile.text(0, -13, f"Lỗ barb Ø{mm_label(p['Bore'])}", ha="center", va="top", fontsize=16)
    fig.text(0.745, 0.25, f"Rãnh T · {mm_label(p['B2Width'])} × {mm_label(p['B2Depth'])} mm",
             ha="center", fontsize=17, color="#23313d")
    fig.text(0.745, 0.19, f"Lỗ đứng · Ø{mm_label(p['BranchBore_A'])} mm", ha="center",
             fontsize=17, color="#23313d")
    slide_save(fig, "b2_dimensions", "PROVISIONAL · Kích thước danh định tính bằng mm · Dấu + chỉ tâm cổng")

    fig = slide_figure("Một main PCB · Hai bó dây · Adapter B2")
    diagram = fig.add_axes((0.04, 0.14, 0.92, 0.70))
    diagram.set(xlim=(0, 1), ylim=(0, 1))
    diagram.axis("off")
    adapter = diagram.inset_axes((0, 0.12, 0.32, 0.68))
    project(adapter, assembled("B"), (0, 0, 1))
    adapter.set(xlim=(-30, 30), ylim=(-28, 28))
    diagram.text(0.16, 0.90, "Adapter B2", ha="center", fontsize=23, weight="bold")
    diagram.add_patch(FancyBboxPatch((0.73, 0.16), 0.24, 0.66, boxstyle="round,pad=0.016",
                                    facecolor="#edf4f4", edgecolor="#286978", lw=2))
    diagram.text(0.85, 0.53, "Main PCB V3", ha="center", fontsize=24, weight="bold")
    diagram.text(0.85, 0.45, "Bao PROVISIONAL", ha="center", fontsize=15)
    for points, label, pin, color_code in (
        ([(0.095, 0.76), (0.095, 0.82), (0.66, 0.82), (0.66, 0.70), (0.74, 0.70)],
         "Bó số 6P · +Y", "J_DIG", "#286978"),
        ([(0.225, 0.16), (0.225, 0.08), (0.66, 0.08), (0.66, 0.28), (0.74, 0.28)],
         "Bó tương tự 8P · −Y qua A1", "J_ANA", "#9d5419"),
    ):
        xs, ys = zip(*points)
        diagram.plot(xs, ys, color=color_code, linewidth=4, solid_capstyle="round", zorder=6)
        diagram.text(0.46, ys[1]+0.024, label, color=color_code, fontsize=17, ha="center", va="bottom")
        diagram.text(0.76, ys[-1], pin, color=color_code, fontsize=16, va="center", weight="bold")
    slide_save(fig, "system_overview", "PROVISIONAL · Đường dây minh họa kết nối · Outline main và A1 chờ kỹ sư")

    manifest_path = run / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["render"] = {"command": [sys.executable, *sys.argv], "python": sys.version,
                          "matplotlib": matplotlib.__version__, "outputs": files}
    if manifest["MG2_geometry"] == "TOOL_CHECK":
        manifest["MG2_geometry"] = "CAD_PREVIEW_READY"
    write_json(manifest_path, manifest)
