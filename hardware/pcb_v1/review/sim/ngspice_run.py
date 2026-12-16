"""Run a SPICE netlist through KiCad's ngspice.dll (shared API). Usage: python ngspice_run.py deck.cir [out.txt]
The deck should contain a .control block that 'wrdata'/'print's results, ending with 'quit' not required."""
import ctypes, sys, os
DLL = r"C:\Users\ADMIN\AppData\Local\Programs\KiCad\10.0\bin\ngspice.dll"
os.add_dll_directory(os.path.dirname(DLL))
ng = ctypes.CDLL(DLL)
out = []
CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
@CB
def printf(s, i, p): out.append(s.decode(errors="replace")); return 0
EXIT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
@EXIT
def onexit(st, unl, q, i, p): return 0
ng.ngSpice_Init(printf, None, onexit, None, None, None, None)
lines = open(sys.argv[1]).read().splitlines()
arr = (ctypes.c_char_p * (len(lines) + 1))(*[l.encode() for l in lines], None)
assert ng.ngSpice_Circ(arr) == 0, "circuit load failed"
ng.ngSpice_Command(b"run")
txt = "\n".join(l[7:] if l.startswith("stdout ") else l for l in out)
print(txt)
if len(sys.argv) > 2: open(sys.argv[2], "w").write(txt)
