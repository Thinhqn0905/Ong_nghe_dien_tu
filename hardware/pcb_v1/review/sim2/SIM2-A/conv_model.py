"""Chuyen model Microchip MCP6021 (PSpice) sang cu phap LTspice: G..TABLE -> B..I=table(); sua 2 loi ngoac (G35,G36).
Khong doi tham so. Dung: python conv_model.py in.txt out.txt"""
import re, sys
src = open(sys.argv[1], encoding="latin1").read().replace("\r\n", "\n")
# noi dong tiep '+'
src = re.sub(r"\n\+", " ", src)
src = src.replace("((-1,-1n)(0,0)(50.0,1n))(55.0,1))", "((-1,-1n)(0,0)(50.0,1n)(55.0,1))")
src = src.replace("((-55.0,-1)((-50.0,-1n)(0,0)(1,1n))", "((-55.0,-1)(-50.0,-1n)(0,0)(1,1n))")
out = []
for ln in src.split("\n"):
    m = re.match(r"^(G\w+)\s+(\S+)\s+(\S+)\s+TABLE\s*\{(.*?)\}\s*(\(\(.*\)\))\s*$", ln)
    if m:
        pts = re.findall(r"\(\s*([^,()]+?)\s*,\s*([^,()]+?)\s*\)", m[5])
        if len(sys.argv) <= 3:  # LTspice giu gia tri cuoi ngoai khoang; PSpice/ngspice noi suy tuyen tinh -> them diem ngoai suy
            from decimal import Decimal
            def num(t):
                t = t.strip().replace("MEG", "e6").replace("meg", "e6")
                for k, v in (("u", "e-6"), ("U", "e-6"), ("n", "e-9"), ("p", "e-12"), ("m", "e-3"), ("M", "e-3")):
                    if t.endswith(k): t = t[:-1] + v; break
                return float(t)
            xy = [(num(x), num(y)) for x, y in pts]
            (x0, y0), (x1, y1) = xy[0], xy[1]; (xa, ya), (xb, yb) = xy[-2], xy[-1]
            F = 1e3
            xy = [(x0 - F, y0 - (y1 - y0) / (x1 - x0) * F)] + xy + [(xb + F, yb + (yb - ya) / (xb - xa) * F)]
            pts = [(repr(x), repr(y)) for x, y in xy]
        tab = ",".join(f"{x},{y}" for x, y in pts)
        ln = f"B{m[1]} {m[2]} {m[3]} I=table({m[4]},{tab})"
    out.append(ln)
# POLY(n) bac 1 -> B-source tuyen tinh (ngspice khong co spice2poly; LTspice cung de hoi tu hon)
def poly(m):
    name, a, b, n, rest = m[1], m[2], m[3], int(m[4]), m[5].split()
    ctl = [f"V({rest[2*i]},{rest[2*i+1]})" if rest[2*i+1] != "0" else f"V({rest[2*i]})" for i in range(n)]
    co = rest[2*n:]
    expr = co[0] + "".join(f"+({co[i+1]})*{ctl[i]}" for i in range(n))
    return f"B{name} {a} {b} {'V' if name[0]=='E' else 'I'}={expr}"
out = [re.sub(r"^([EG]\w+)\s+(\S+)\s+(\S+)\s+POLY\((\d)\)\s+(.*)$", poly, l) for l in out]
if len(sys.argv) > 3: out = [l.replace("=table(", "=pwl(") for l in out]  # ngspice
open(sys.argv[2], "w", newline="\n").write("\n".join(out))
