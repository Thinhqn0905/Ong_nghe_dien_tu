"""SIM2-A buoc 3: trich .kicad_pcb (chi doc) -> do dai song song / khe ho / lop BCLK,MCLK,WS vs ADC_L,ADC_VREF,AFE_IN,AMP_OUT
va tu ghep tuong ho Cm. Cong thuc (2 day tron song song tren mat dat, anh guong, moi truong dong nhat eps_eff):
  a = w/4 (ban kinh tuong duong dai mong), h = chieu cao tam day so voi mat dat (B.Cu doi dien, dielectric 1.51 mm), s = khoang cach tam-tam
  p_ii = ln(2h/a_i)/(2*pi*eps), p_ij = ln( sqrt(s^2+4h^2)/s )/(2*pi*eps)   (he so the)
  C = P^-1  ->  Cm' = -C_ij = p_ij/(p_ii*p_jj - p_ij^2)  [F/m];  eps = eps0*eps_eff, eps_eff=(er+1)/2 (vi dai, er=4.5)
Tich phan doc theo tuyen: lay mau tam doan xung (0.05 mm), khe ho = khoang cach mep-mep toi doan nan nhan gan nhat tren CUNG lop (cat tai 5 mm);
doan nan nhan o lop kia: tu ghep 'broadside' qua dielectric 1.51 mm (tu phang + vien) -> chi bao cao chong lan (khong tinh vao Cm vi mat dat B.Cu/F.Cu pour che chan).
GIOI HAN: khong tinh pour GND ke ben (che chan, thuc te nho hon -> Cm la CAN TREN), khong tinh coupling cam ung, khong tinh pad/via."""
import re, math, json, sys, hashlib
PCB = "E:/PROJECTS/ongnghe/ong_nghe_dien_tu/hardware/pcb_v1/Cartridge_board/Cartridge_board.kicad_pcb"
txt = open(PCB, encoding="utf8").read()
nets = {int(m[1]): m[2] for m in re.finditer(r'\(net (\d+) "([^"]*)"\)', txt)}
segs = []
for m in re.finditer(r'\(segment\s*\(start ([\-\d.]+) ([\-\d.]+)\)\s*\(end ([\-\d.]+) ([\-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "([^"]+)"\)\s*\(net (\d+)\)', txt):
    x1, y1, x2, y2, w = map(float, m.groups()[:5]); segs.append(dict(a=(x1, y1), b=(x2, y2), w=w, layer=m[6], net=nets[int(m[7])]))
H = 1.51 + 0.035 / 2 + 0.0   # mm: tam day -> mat dat doi dien (B.Cu pour/plane duoi), 2 lop
ER = 4.5; EEFF = (ER + 1) / 2; EPS = 8.854e-12 * EEFF
def cm_per_m(w1, w2, s):          # s: tam-tam (mm)
    a1, a2 = w1 / 4, w2 / 4
    k = 1 / (2 * math.pi * EPS)
    p11 = k * math.log(2 * H / a1); p22 = k * math.log(2 * H / a2); p12 = k * math.log(math.sqrt(s * s + 4 * H * H) / s)
    return p12 / (p11 * p22 - p12 ** 2)
def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))
AGG = ["/BCLK", "/MCLK", "/WS", "/ADC_DOUT"]; VIC = ["/ADC_L", "/ADC_VREF", "/AFE_IN", "/AMP_OUT", "/02_Bias_gain/AA"]
step = 0.05; CUT = 5.0; out = {}
for A in AGG:
    for V in VIC:
        L_tot = 0.0; L_close = 0.0; cm = 0.0; smin = 1e9; lay = {}; par = 0.0; opp = 0.0
        for sa in [s for s in segs if s["net"] == A]:
            vs = [s for s in segs if s["net"] == V]
            ln = math.dist(sa["a"], sa["b"]); n = max(1, int(ln / step))
            for i in range(n):
                t = (i + 0.5) / n; p = (sa["a"][0] + t * (sa["b"][0] - sa["a"][0]), sa["a"][1] + t * (sa["b"][1] - sa["a"][1]))
                best = None
                for sv in vs:
                    d = seg_dist(p, sv["a"], sv["b"]); gap = d - (sa["w"] + sv["w"]) / 2
                    if sv["layer"] == sa["layer"]:
                        if best is None or gap < best[0]: best = (gap, sv)
                    elif d < (sa["w"] + sv["w"]) / 2 + 0.1: opp += ln / n
                if best and best[0] < CUT:
                    gap, sv = best; gap = max(gap, 0.05); sc = gap + (sa["w"] + sv["w"]) / 2
                    c = cm_per_m(sa["w"], sv["w"], sc)  # F/m
                    cm += c * (ln / n) * 1e-3; par += ln / n if gap < 1.0 else 0; smin = min(smin, gap)
                    lay[sa["layer"]] = lay.get(sa["layer"], 0) + ln / n
        out[f"{A}->{V}"] = dict(Cm_fF=round(cm * 1e15, 2), len_gap_lt_1mm_mm=round(par, 2), gap_min_mm=None if smin > 1e8 else round(smin, 3),
                                len_by_layer_gap_lt_5mm=({k: round(v, 2) for k, v in lay.items()}), len_crosslayer_overlap_mm=round(opp, 2))
tot = {}
for A in AGG:
    for V in VIC: pass
meta = dict(pcb=PCB, sha256=hashlib.sha256(open(PCB, "rb").read()).hexdigest(), h_mm=H, er=ER, eps_eff=EEFF, cut_mm=CUT,
            len_nets={n: round(sum(math.dist(s["a"], s["b"]) for s in segs if s["net"] == n), 2) for n in AGG + VIC},
            layers_used={n: sorted({s["layer"] for s in segs if s["net"] == n}) for n in AGG + VIC},
            widths_mm={n: sorted({s["w"] for s in segs if s["net"] == n}) for n in AGG + VIC})
json.dump(dict(meta=meta, pairs=out), open(sys.argv[1], "w"), indent=1)
for k, v in out.items():
    if v["Cm_fF"] > 0: print(k, v)
print(meta["len_nets"], meta["layers_used"], meta["widths_mm"])
