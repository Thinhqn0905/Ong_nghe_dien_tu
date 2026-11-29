"""Chạy sweep mô hình âm học V3. Ví dụ:
py -3.10 mechanical/adapter/acoustic_model/run.py --geometry <run CAD có results.json> --out <run mới>
"""
import argparse, csv, hashlib, json, subprocess, sys, datetime, platform
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import model  # noqa: E402

TONES = [20, 30, 40, 60, 100, 200, 500, 1000, 1600, 2000]
MM, MM2, MM3, CM3 = 1e-3, 1e-6, 1e-9, 1e-6
HERE = Path(__file__).resolve().parent


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_geometry(run):
    r = json.loads((Path(run) / "results.json").read_text(encoding="utf-8"))
    g, p = r["acoustic_geometry"], {k: v["value"] for k, v in r["parameters"].items()}
    return g, p


def circ(d_mm):
    return np.pi * (d_mm * MM) ** 2 / 4


def mic_stack(g, p, s, branch_L_mm, leak_d, tol=None):
    """Đoạn riser → gioăng → lỗ carrier → cổng package cho cảm biến s ∈ {D, A}."""
    tol = tol or {}
    seg = {x["name"]: x for x in g["branches"][s]["segments"]}
    hole = p[f"CarrierHole_{s}"] + tol.get(f"hole_{s}", 0.0)
    out = [dict(kind="tube", L=branch_L_mm * MM, A=seg["branch"]["area_mm2"] * MM2),
           dict(kind="tube", L=seg["seal"]["length_mm"] * MM, A=seg["seal"]["area_mm2"] * MM2)]
    if leak_d > 0:
        out.append(dict(kind="leak", d=leak_d * MM))
    out += [dict(kind="tube", L=seg["carrier"]["length_mm"] * MM, A=circ(hole)),
            dict(kind="tube", L=seg["package_entry_proxy"]["length_mm"] * MM,
                 A=seg["package_entry_proxy"]["area_mm2"] * MM2)]
    return out


def build_v2(g, p, config, Lf_mm, vfront_mm3, leak_d=0.0, tol=None):
    """Schema CAD M-W2 (`ft801.v3.cad/2`): mỗi cấu hình có shared_segments + branches[s] = list đoạn."""
    tol = tol or {}
    c = g[config]
    lat_P = {"B1": 2 * (p["PlenumW"] + p["PlenumH"]), "B2": 2 * (p["B2Width"] + p["B2Depth"])}.get(config)

    def segs_of(lst, s=None):
        out = []
        for x in lst:
            L, A = x["length_mm"], x["area_mm2"]
            if x["name"] == "lateral":
                L += tol.get(f"dL_{s}", 0.0)
            if x["name"] == "carrier" and f"hole_{s}" in tol:
                A = np.pi * (np.sqrt(4 * A / np.pi) + tol[f"hole_{s}"]) ** 2 / 4
            seg = dict(kind="tube", L=L * MM, A=A * MM2)
            if x["name"] == "lateral" and lat_P:
                seg["P"] = lat_P * MM
            out.append(seg)
            if x["name"] == "seal" and leak_d > 0:
                out.append(dict(kind="leak", d=leak_d * MM))
        return out

    up = [dict(kind="tube", L=Lf_mm * MM, A=circ(p["TubeFit"]))] + segs_of(c["shared_segments"])
    arms = {s: dict(segs=segs_of(lst, s), term_V=vfront_mm3 * MM3) for s, lst in c["branches"].items()}
    return dict(up=up, arms=arms)


def build(g, p, config, Lf_mm, vfront_mm3, leak_d=0.0, tol=None):
    if "A-D" in g:
        return build_v2(g, p, config, Lf_mm, vfront_mm3, leak_d, tol)
    tol = tol or {}
    up = [dict(kind="tube", L=Lf_mm * MM, A=circ(p["TubeFit"])),
          dict(kind="tube", L=g["inlet_length_mm"] * MM, A=g["inlet_area_mm2"] * MM2)]
    V = vfront_mm3 * MM3
    if config in ("A-D", "A-A"):
        s = config[-1]
        return dict(up=up, arms={s: dict(segs=mic_stack(g, p, s, g["single_branch_length_mm"], leak_d, tol), term_V=V)})
    kind, _, blank = config.partition("-blank")
    half = p["PortSpacing"] / 2
    arms, junction_V = {}, []
    for s in ("D", "A"):
        L = half + tol.get(f"dL_{s}", 0.0)
        if kind == "B1":
            ch = dict(kind="tube", L=L * MM, A=g["plenum_area_mm2"] * MM2,
                      P=2 * (p["PlenumW"] + p["PlenumH"]) * MM)
            end_V = (g["plenum_volume_mm3"] - p["PortSpacing"] * g["plenum_area_mm2"]) / 2 * MM3
            segs = [ch, dict(kind="cavity", V=end_V)]
        else:  # B2 tròn Ø B2Bore
            segs = [dict(kind="tube", L=L * MM, A=circ(p["B2Bore"]))]
        if blank == s:
            arms[s] = dict(segs=segs, term_V=g["blank_stub_mm3"] * MM3)
        else:
            arms[s] = dict(segs=segs + mic_stack(g, p, s, p[f"BranchL_{s}"], leak_d, tol), term_V=V)
    if kind == "B2":  # riser trung tâm Ø B2Bore cao PlenumH từ inlet
        up.append(dict(kind="tube", L=p["PlenumH"] * MM, A=circ(p["B2Bore"])))
    return dict(up=up, arms=arms, junction_V=junction_V)


def total_volume(cfg):
    v = 0.0
    for s in cfg["up"]:
        v += s["L"] * s["A"]
    for a in cfg["arms"].values():
        for s in a["segs"]:
            v += s["L"] * s["A"] if s["kind"] == "tube" else s.get("V", 0.0)
        v += a["term_V"]
    return v


def resp(g, p, config, Lf, vf, src, leak=0.0, tol=None, f=TONES):
    cfg = build(g, p, config, Lf, vf, leak, tol)
    source = ("pressure",) if src == "pressure" else ("volume", float(src) * CM3)
    return cfg, model.network(np.asarray(f, float), cfg, source)


def self_checks(g, p):
    out = []
    f_lo = np.array([1.0])
    for config in ("A-D", "B1", "B2"):
        cfg, H = resp(g, p, config, 30, 1.0, "pressure", f=f_lo)
        for s, h in H.items():
            out.append(dict(check=f"pressure_lowf_unity_{config}_{s}", value=float(abs(h[0])), expect="≈1 (±1e-3)",
                            ok=bool(abs(abs(h[0]) - 1) < 1e-3)))
        # Nguồn thể tích tần thấp: |p/U| → 1/(ω C_tổng), C_tổng = (V_cp + V_khí)/(ρc²).
        # Ống hẹp ở 1 Hz gần đẳng nhiệt (compliance ×γ) nên kiểm ở giới hạn gần không nhớt (η nhỏ).
        eta0 = model.AIR["eta"]
        model.AIR["eta"] = 1e-9
        try:
            cfg, H = resp(g, p, config, 30, 1.0, 1.0, f=f_lo)
        finally:
            model.AIR["eta"] = eta0
        Vt = total_volume(cfg) + 1.0 * CM3
        ref = model.AIR["rho"] * model.AIR["c"] ** 2 / (2 * np.pi * 1.0 * Vt)
        for s, h in H.items():
            err = abs(abs(h[0]) / ref - 1)
            out.append(dict(check=f"volume_lowf_compliance_{config}_{s}", value=float(err), expect="rel err < 5e-3 (lớp biên nhiệt còn sót ở cổng Ø0,25 mm)",
                            ok=bool(err < 5e-3)))
    # Ống không tổn hao lớn: so cosh lý thuyết của ống kín một đầu (bán kính lớn → tổn hao nhỏ)
    f = np.array([500.0])
    L, A = 0.1, np.pi * 0.02**2
    T = model.tube_abcd(f, L, A)
    k = 2 * np.pi * f / model.AIR["c"]
    err = abs(abs(1 / T[0, 0][0]) - abs(1 / np.cos(k * L))[0]) / abs(1 / np.cos(k * L))[0]
    out.append(dict(check="tube_wide_vs_lossless_cos", value=float(err), expect="rel err < 0.02", ok=bool(err < 0.02)))
    return out


def resonance(g, p, config, Lf, vf, src):
    f = np.geomspace(10, 8000, 4000)
    _, H = resp(g, p, config, Lf, vf, src, f=f)
    res = {}
    for s, h in H.items():
        m = np.abs(h)
        pk = [i for i in range(1, len(m) - 1) if m[i] > m[i - 1] and m[i] > m[i + 1]]
        res[s] = float(f[pk[0]]) if pk else None
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--geometry", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    g, p = load_geometry(a.geometry)

    configs = ["A-D", "A-A", "B1", "B2", "B1-blankA", "B1-blankD", "B2-blankA", "B2-blankD"]
    if "A-D" in g:  # schema M-W2 không xuất cấu hình blank (A dùng top một cổng)
        configs = [c for c in configs if c in g]
    sources = ["pressure", "0.3", "1", "3"]
    rows, cases = [], []

    def add(case, config, Lf, vf, src, leak=0.0, tol=None, sweep="base"):
        _, H = resp(g, p, config, Lf, vf, src, leak, tol)
        for s, h in H.items():
            i100 = TONES.index(100)
            for i, fr in enumerate(TONES):
                rows.append(dict(case=case, sweep=sweep, config=config, sensor=s, Lf_mm=Lf, Vfront_mm3=vf, source=src,
                                 leak_mm=leak, tol=json.dumps(tol or {}), f_Hz=fr,
                                 mag_dB=20 * np.log10(abs(h[i])), phase_deg=np.degrees(np.angle(h[i])),
                                 rel100_dB=20 * np.log10(abs(h[i]) / abs(h[i100]))))
        cases.append(case)

    n = 0
    for Lf in (15, 30, 60):
        for config in configs:
            for src in sources:
                for vf in (0.2, 1.0, 3.0):
                    n += 1; add(f"base{n:03d}", config, Lf, vf, src)
    for config in ("A-D", "A-A", "B1", "B2"):
        for src in ("pressure", "1"):
            for leak in (0.05, 0.1, 0.2, 0.3):
                n += 1; add(f"leak{n:03d}", config, 30, 1.0, src, leak, sweep="leak")
    tols = [{"dL_A": 1.0}, {"dL_D": 1.0}, {"hole_A": -0.1}, {"hole_A": 0.1}, {"hole_D": -0.1}, {"hole_D": 0.1}]
    for config in ("B1", "B2"):
        for tol in tols:
            for src in ("pressure", "1"):
                n += 1; add(f"tol{n:03d}", config, 30, 1.0, src, tol=tol, sweep="tolerance")

    keys = list(rows[0])
    with open(out / "sweep.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, keys); w.writeheader(); w.writerows(rows)

    # Tóm tắt
    def pick(**kw):
        return [r for r in rows if all(r[k] == v for k, v in kw.items())]

    summary = {}
    # 1) Suy hao chung B so A cùng cảm biến, nguồn thể tích, 100 Hz
    common = []
    for Lf in (15, 30, 60):
        for src in ("0.3", "1", "3"):
            for vf in (0.2, 1.0, 3.0):
                for s in ("D", "A"):
                    a_ = pick(sweep="base", config=f"A-{s}", sensor=s, Lf_mm=Lf, source=src, Vfront_mm3=vf, f_Hz=100)[0]
                    for b in ("B1", "B2", f"B1-blank{'A' if s == 'D' else 'D'}", f"B2-blank{'A' if s == 'D' else 'D'}"):
                        if b not in configs:
                            continue
                        r = pick(sweep="base", config=b, sensor=s, Lf_mm=Lf, source=src, Vfront_mm3=vf, f_Hz=100)[0]
                        common.append(dict(Lf_mm=Lf, Vcp_cm3=src, Vfront_mm3=vf, sensor=s, config=b,
                                           delta_vs_A_dB=r["mag_dB"] - a_["mag_dB"]))
    summary["common_loss_vs_A_100Hz"] = common
    # 2) Lệch nhánh B: D vs A (biên độ, pha, trễ nhóm xấp xỉ) — nguồn áp suất
    imb = []
    for Lf in (15, 30, 60):
        for b in ("B1", "B2"):
            for vf in (0.2, 1.0, 3.0):
                for fr in TONES:
                    d = pick(sweep="base", config=b, sensor="D", Lf_mm=Lf, source="pressure", Vfront_mm3=vf, f_Hz=fr)[0]
                    aa = pick(sweep="base", config=b, sensor="A", Lf_mm=Lf, source="pressure", Vfront_mm3=vf, f_Hz=fr)[0]
                    dph = (d["phase_deg"] - aa["phase_deg"] + 180) % 360 - 180
                    imb.append(dict(config=b, Lf_mm=Lf, Vfront_mm3=vf, f_Hz=fr, dmag_dB=d["mag_dB"] - aa["mag_dB"],
                                    dphase_deg=dph, delay_us=-dph / 360 / fr * 1e6))
    summary["branch_imbalance_B"] = imb
    # 3) B1 vs B2 cùng cảm biến
    b12 = []
    for r1 in pick(sweep="base", config="B1"):
        r2 = pick(sweep="base", config="B2", sensor=r1["sensor"], Lf_mm=r1["Lf_mm"], source=r1["source"],
                  Vfront_mm3=r1["Vfront_mm3"], f_Hz=r1["f_Hz"])[0]
        b12.append(dict(sensor=r1["sensor"], Lf_mm=r1["Lf_mm"], source=r1["source"], Vfront_mm3=r1["Vfront_mm3"],
                        f_Hz=r1["f_Hz"], dmag_B1_minus_B2_dB=r1["mag_dB"] - r2["mag_dB"]))
    summary["B1_vs_B2"] = b12
    # 4) Cộng hưởng đầu tiên (sàng lọc), nguồn áp suất
    summary["first_peak_Hz_pressure_source"] = [
        dict(config=c, Lf_mm=Lf, peaks=resonance(g, p, c, Lf, 1.0, "pressure")) for c in ("A-D", "A-A", "B1", "B2") for Lf in (15, 30, 60)]
    # 5) Thể tích khí từng cấu hình
    summary["air_volume_mm3"] = {c: total_volume(build(g, p, c, 30, 1.0)) / MM3 for c in configs}
    checks = self_checks(g, p)
    summary["self_checks"] = checks
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")

    git = lambda *x: subprocess.run(["git", *x], capture_output=True, text=True, cwd=HERE).stdout.strip()
    manifest = dict(id="M2_ACOUSTIC", created_utc=datetime.datetime.utcnow().isoformat() + "Z",
                    command=" ".join(sys.argv), python=platform.python_version(), numpy=np.__version__,
                    commit=git("rev-parse", "HEAD"), dirty=bool(git("status", "--porcelain", ".")),
                    geometry_run=str(a.geometry), geometry_sha256=sha(Path(a.geometry) / "results.json"),
                    sources={f.name: sha(f) for f in (HERE / "model.py", HERE / "run.py")},
                    air=model.AIR, tones_Hz=TONES, n_cases=len(cases), n_rows=len(rows),
                    checks_ok=all(c["ok"] for c in checks), label="MODEL_SIM")
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(dict(cases=len(cases), rows=len(rows), checks_ok=manifest["checks_ok"]), ensure_ascii=False))
    return 0 if manifest["checks_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
