"""Thu vien chay LTspice (batch) va ngspice (ngspice.dll trong tien trinh) cho SIM2-P.
Deck dung tap con chung cua hai trinh mo phong (B-source, .meas, ddt)."""
import ctypes, os, re, subprocess, hashlib, json, tempfile, shutil
from pathlib import Path

LTSPICE = r"D:/Subject_ProjectClass/AnalogDesign/LTspice.exe"
NGDLL = r"C:\Users\ADMIN\AppData\Local\Programs\KiCad\10.0\bin\ngspice.dll"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def _readtxt(p):
    b = Path(p).read_bytes()
    for enc in ("utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8", "cp1252"):
        try: return b.decode(enc)
        except UnicodeDecodeError: pass

def parse_meas_lt(log):
    r = {}
    for m in re.finditer(r"^(\w+):\s+.*?=\s*([-+\d.eE]+)(?:\s+FROM|\s+AT\s+([-+\d.eE]+))?", log, re.M):
        r[m.group(1).lower()] = float(m.group(3) if m.group(3) else m.group(2))
    return r

def run_lt(deck_text, name, outdir, keep_raw=False, ascii_raw=False):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    cir = outdir / f"{name}.cir"; cir.write_text(deck_text)
    for attempt in range(1):
        try: (outdir / f"{name}.log").unlink(missing_ok=True)
        except PermissionError: name = name + "_r"; cir = outdir / f"{name}.cir"; cir.write_text(deck_text)
        try:
            subprocess.run([LTSPICE, "-b"] + (["-ascii"] if ascii_raw else []) + [str(cir)], capture_output=True, timeout=120, cwd=outdir)
        except subprocess.TimeoutExpired:
            continue
        if (outdir / f"{name}.log").exists(): break
    else:
        return {"_err": True, "_timeout": True, "_fail": "LTspice wall-clock timeout 120 s"}
    log = _readtxt(outdir / f"{name}.log")
    bad = re.search(r"^(Error|Fatal)|Time step too small|singular matrix|Gmin stepping failed|Analysis: Convergence", log, re.M | re.I)
    res = parse_meas_lt(log); res["_err"] = bool(bad)
    if not keep_raw:
        for e in (".raw", ".op.raw"):
            (outdir / f"{name}{e}").unlink(missing_ok=True)
    return res

class NG:
    def __init__(self):
        os.add_dll_directory(os.path.dirname(NGDLL))
        self.ng = ctypes.CDLL(NGDLL); self.out = []
        CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
        EX = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
        self._cb = CB(lambda s, i, p: (self.out.append(s.decode(errors="replace")), 0)[1])
        self._ex = EX(lambda a, b, c, d, e: 0)
        self.ng.ngSpice_Init(self._cb, None, self._ex, None, None, None, None)
    def run(self, deck_text):
        self.out.clear(); self.ng.ngSpice_Command(b"reset")
        lines = [l for l in deck_text.splitlines()]
        arr = (ctypes.c_char_p * (len(lines) + 1))(*[l.encode() for l in lines], None)
        if self.ng.ngSpice_Circ(arr) != 0: return {"_err": True}
        self.ng.ngSpice_Command(b"run")
        txt = "\n".join(l[7:] if l.startswith("stdout ") else l for l in self.out)
        r = {}
        for m in re.finditer(r"^(\w+)\s*=\s*([-+\d.eE]+)", txt, re.M):
            r[m.group(1).lower()] = float(m.group(2))
        r["_err"] = bool(re.search(r"Error|aborted|no convergence|timestep too small", txt, re.I)) and not r
        r["_txt"] = txt[-400:] if r["_err"] else ""
        return r


def read_raw(path):
    """ASCII .raw (mot analysis) -> (ten bien, ndarray [diem, bien])"""
    import numpy as np
    txt = _readtxt(path).replace("\r\n", "\n")
    header, values = txt.split("Values:\n", 1)
    names = [l.split()[1] for l in header.split("Variables:\n", 1)[1].splitlines() if l.strip()]
    n = len(names); toks = values.split()
    arr = np.empty((len(toks) // (n + 1), n))
    for i in range(arr.shape[0]):
        arr[i] = [float(x) for x in toks[i*(n+1)+1: (i+1)*(n+1)]]
    return names, arr
