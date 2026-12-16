"""Duong dan dong va dien tro/dien cam track thuc tren Main_board.kicad_pcb (doc-chi). KiCad python.
R = rho*L/(w*t) (rho_Cu 1.72e-8 @20C, t=35um, 1 oz). 
L_partial (Grover/Ruehli, thanh dep): L[nH] = 0.2*l[mm]*(ln(2l/(w+t)) + 0.5 + 0.2235*(w+t)/l)
L_loop (hoi tiep GND dong phang, khoang cach d): L_loop = 2*(Lself - M), M = 0.2*l*(ln(2l/d) - 1 + d/l)  [nH, mm]"""
import pcbnew, json, math, sys, heapq
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
RHO, T = 1.72e-8, 35e-6
def key(p): return (round(mm(p.x), 3), round(mm(p.y), 3))
def graph(netname):
    g = {}
    def add(a, b_, w, L, lay):
        g.setdefault(a, []).append((b_, w, L)); g.setdefault(b_, []).append((a, w, L))
    for t in b.GetTracks():
        if t.GetNetname() != netname: continue
        if t.GetClass() == "PCB_VIA":
            p = key(t.GetPosition()); g.setdefault(p, [])
            g[p].append((("via", p), 0.0, 0.0)); g.setdefault(("via", p), []).append((p, 0.0, 0.0))
            continue
        add(key(t.GetStart()), key(t.GetEnd()), mm(t.GetWidth()), mm(t.GetLength()), t.GetLayer())
    return g
def pads(netname):
    r = {}
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() == netname: r[f.GetReference() + "." + p.GetNumber()] = key(p.GetPosition())
    return r
def path(netname, a, c):
    g = graph(netname); P = pads(netname)
    if not g: g = {}
    def near(pt): return min([n for n in g if isinstance(n[0], float)], key=lambda n: math.hypot(n[0]-pt[0], n[1]-pt[1]))
    s, e = near(P[a]), near(P[c]); d = {s: (0, 0, [])}; pq = [(0, s)]
    while pq:
        c0, u = heapq.heappop(pq)
        if u == e: break
        for v, w, L in g[u]:
            nr = d[u][0] + L
            if v not in d or nr < d[v][0]:
                d[v] = (nr, 0, d[u][2] + [(w, L)]); heapq.heappush(pq, (nr, v))
    if e not in d:
        dist = math.hypot(P[a][0]-P[c][0], P[a][1]-P[c][1]); w = 0.4
        Ls = 0.2*dist*(math.log(2*dist/(w+0.035))+0.5+0.2235*(w+0.035)/dist); M = 0.2*dist*(math.log(2*dist/3.0)-1+3.0/dist)
        return dict(net=netname, a=a, b=c, len_mm=dist, w_avg_mm=w, w_min_mm=w, R_mohm=RHO*dist*1e-3/(w*1e-3*T)*1e3,
                    L_partial_nH=Ls, L_loop_nH=2*(Ls-M), via_hops=0, note="no track path (copper pour/zone): straight-line, w=0.4 mm assumed (upper bound)")
    segs = d[e][2]; Ltot = sum(L for w, L in segs)
    R = sum(RHO * L * 1e-3 / (max(w, 0.05) * 1e-3 * T) for w, L in segs if L > 0)
    wavg = Ltot / sum(L / w for w, L in segs if L > 0) if Ltot else 0
    t_mm = 0.035
    Lself = 0.2 * Ltot * (math.log(2 * Ltot / (wavg + t_mm)) + 0.5 + 0.2235 * (wavg + t_mm) / Ltot) if Ltot else 0
    dd = 3.0
    M = 0.2 * Ltot * (math.log(2 * Ltot / dd) - 1 + dd / Ltot) if Ltot else 0
    return dict(net=netname, a=a, b=c, len_mm=Ltot, w_avg_mm=wavg, w_min_mm=min(w for w, L in segs if L > 0), R_mohm=R * 1e3,
                L_partial_nH=Lself, L_loop_nH=2 * (Lself - M), via_hops=len([1 for w, L in segs if L == 0]))
out = []
q = [("/VBUS", "USB1.A4", "J1.3"), ("/VBUS", "USB1.A4", "D1.5"), ("/VBUS", "D1.5", "J1.3"), ("/VBAT", "J1.2", "U1.1"), ("/VBAT", "J1.2", "C1.1"), ("/VBAT", "C1.1", "U1.1"),
     ("/3V3_SYS", "U1.5", "C2.1"), ("/3V3_SYS", "U1.5", "C5.1"), ("/3V3_SYS", "U1.5", "U2.2"), ("/3V3_SYS", "U1.5", "TP2.1"), ("/01_Power_input/VBAT+", "Q1.2", "J1.1"), ("/01_Power_input/BAT_RAW", "CN1.1", "Q1.3"),
     ("/VBAT", "J1.2", "R14.1"), ("/EN", "R2.2", "U2.3")]
print({n: sorted(pads(n))[:14] for n in ("/VBUS", "/VBAT", "/3V3_SYS", "GND")})
for n, a, c in q:
    try:
        r = path(n, a, c)
    except Exception as ex:
        r = {"net": n, "a": a, "b": c, "error": repr(ex)}
    out.append(r); print(r)
json.dump(out, open(sys.argv[2], "w"), indent=1)
