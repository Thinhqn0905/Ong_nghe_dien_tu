"""Wrapper ngspice (cung DLL voi ../ngspice_run.py) nhung in log khi load loi. Usage: ng.py deck.cir out.txt"""
import ctypes, sys, os
DLL = r"C:\Users\ADMIN\AppData\Local\Programs\KiCad\10.0\bin\ngspice.dll"
os.add_dll_directory(os.path.dirname(DLL))
ng = ctypes.CDLL(DLL); out = []
CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
@CB
def pf(s, i, p): out.append(s.decode(errors="replace")); return 0
EX = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
@EX
def ox(st, u, q, i, p): return 0
ng.ngSpice_Init(pf, None, ox, None, None, None, None)
lines = open(sys.argv[1]).read().splitlines()
arr = (ctypes.c_char_p * (len(lines) + 1))(*[l.encode() for l in lines], None)
rc = ng.ngSpice_Circ(arr)
if rc == 0: ng.ngSpice_Command(b"run")
txt = "\n".join(l[7:] if l.startswith("stdout ") else l for l in out)
open(sys.argv[2], "w", encoding="utf8").write(txt)
print(txt if rc else "\n".join(l for l in txt.splitlines() if not l.startswith(("*","Note","Using","Doing"))))
sys.exit(rc)
