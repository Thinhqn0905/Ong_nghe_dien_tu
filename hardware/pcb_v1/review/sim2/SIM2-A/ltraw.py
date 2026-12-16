"""Doc .raw nhi phan LTspice (tran/ac/noise, 1 buoc). Tra (ten_bien, ndarray[diem, bien])."""
import re, numpy as np
def read_raw(path):
    b = open(path, "rb").read()
    for mk in (b"B\x00i\x00n\x00a\x00r\x00y\x00:\x00\n\x00", b"V\x00a\x00l\x00u\x00e\x00s\x00:\x00\n\x00"):
        i = b.find(mk)
        if i >= 0: break
    head = b[:i].decode("utf-16le"); data = b[i + len(mk):]
    nv = int(re.search(r"No\. Variables:\s*(\d+)", head)[1]); npt = int(re.search(r"No\. Points:\s*(\d+)", head)[1])
    names = [l.split()[1] for l in head.split("Variables:\n", 1)[1].splitlines() if l.strip()]
    flags = re.search(r"Flags:\s*(.*)", head)[1]
    if "complex" in flags:
        a = np.frombuffer(data[:npt * nv * 16], dtype=np.complex128).reshape(npt, nv)
    elif "double" in flags:
        a = np.frombuffer(data[:npt * nv * 8], dtype=np.float64).reshape(npt, nv)
    else:  # time = double, con lai float32
        rec = np.dtype([("t", "<f8"), ("v", "<f4", (nv - 1,))])
        r = np.frombuffer(data[:npt * rec.itemsize], dtype=rec)
        a = np.column_stack([r["t"], r["v"].astype(np.float64)])
    return names, a
