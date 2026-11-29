"""Xuất ca cho MATLAB, chạy MATLAB độc lập (xcheck_tl.m) rồi so. py -3.10 xcheck.py --geometry <run CAD> --out <run>"""
import argparse, csv, json, subprocess, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import run, model  # noqa: E402

MATLAB = "E:/Programer/bin/matlab.exe"
CASES = [("A-D", 30, "pressure"), ("A-A", 60, "pressure"), ("B1", 30, "pressure"), ("B2", 15, "pressure"),
         ("B2", 30, "1"), ("B1-blankA", 30, "0.3")]


def flat(cfg):
    seg = lambda s: dict(s, **({"P": s.get("P") or 0.0} if s["kind"] == "tube" else {}))
    return dict(up=[seg(s) for s in model.path_with_corr(cfg["up"])],
                arms={n: dict(segs=[seg(s) for s in model.path_with_corr(a["segs"])], term_V=a["term_V"])
                      for n, a in cfg["arms"].items()})


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--geometry", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(); out = Path(a.out); g, p = run.load_geometry(a.geometry)
    cases, py = [], {}
    global CASES
    CASES = [x for x in CASES if "A-D" not in g or x[0] in g]
    for i, (c, Lf, src) in enumerate(CASES):
        cfg, H = run.resp(g, p, c, Lf, 1.0, src)
        cases.append(dict(id=i, config=c, Lf=Lf, source=src, Vcp=0.0 if src == "pressure" else float(src) * 1e-6,
                          net=flat(cfg)))
        py[i] = H
    (out / "xcheck_cases.json").write_text(json.dumps(dict(air=model.AIR, tones=run.TONES, cases=cases)), encoding="utf-8")
    m = Path(__file__).with_name("xcheck_tl.m")
    cmd = f"addpath('{m.parent.as_posix()}'); xcheck_tl('{(out / 'xcheck_cases.json').as_posix()}','{(out / 'xcheck_matlab.csv').as_posix()}')"
    r = subprocess.run([MATLAB, "-batch", cmd], capture_output=True, text=True)
    (out / "xcheck_matlab.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    if r.returncode:
        print("MATLAB lỗi", r.returncode); return 2
    worst = 0.0
    rows = []
    for row in csv.DictReader(open(out / "xcheck_matlab.csv", encoding="utf-8")):
        i, s, fi = int(row["id"]), row["arm"], run.TONES.index(int(float(row["f"])))
        hm = complex(float(row["re"]), float(row["im"]))
        hp = py[i][s][fi]
        e = abs(hm - hp) / abs(hp)
        worst = max(worst, e)
        rows.append(dict(id=i, config=CASES[i][0], arm=s, f=row["f"], rel_err=e))
    with open(out / "xcheck_compare.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    ok = worst < 1e-6
    print(json.dumps(dict(n=len(rows), worst_rel_err=float(worst), ok=bool(ok))))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
