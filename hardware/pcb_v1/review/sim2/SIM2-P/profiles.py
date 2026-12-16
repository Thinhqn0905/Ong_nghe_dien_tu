"""Profile dong ESP32-S3-WROOM-1-N8R8 (+ mic ICS-43434 + cartridge) cho tai 3V3.
Nguon so lieu: ESP32-S3-WROOM-1 Datasheet v1.8 Table 6-4 (Wi-Fi TX 802.11b 20.5 dBm peak 355 mA), Table 6-5 (BLE TX 0 dBm 187 mA,
9 dBm 202 mA, 20 dBm 344 mA, RX 93 mA), Table 6-6 (160 MHz dual-core active 49.6-66.7 mA typ, 2 MHz clock-gated).
Phan con lai la GIA DINH cua mo hinh (thoi gian burst, chu ky, nen PSRAM/mic/cartridge) - xem bao cao."""
BASE = 0.075   # A: CPU 160 MHz dual-core ~50-67 mA (Table 6-6) + PSRAM/flash ~10 mA + mic/cartridge ~ (GIA DINH)
def _pulse(pts, t0, dur, ipk, tr=20e-6):
    pts += [(t0, None), (t0 + tr, ipk), (t0 + dur, ipk), (t0 + dur + tr, None)]
def profile(kind, tstop, base=BASE, ipk=None):
    """tra ve list (t, i) PWL; None = nen"""
    p = []
    if kind == "ble_conn":    # connection event moi 15 ms, 1.5 ms @ TX 9 dBm 202 mA (datasheet peak)
        ip = ipk or 0.202; t = 2e-3
        while t < tstop: _pulse(p, t, 1.5e-3, ip); t += 15e-3
    elif kind == "ble_adv":   # adv event moi 100 ms: 3 kenh x 0.4 ms (0.2 ms trong)
        ip = ipk or 0.202; t = 2e-3
        while t < tstop:
            for k in range(3): _pulse(p, t + k * 0.65e-3, 0.4e-3, ip, 10e-6)
            t += 100e-3 if tstop > 0.15 else 20e-3
    elif kind == "ble_20dbm":
        ip = 0.344; t = 2e-3
        while t < tstop: _pulse(p, t, 1.5e-3, ip); t += 15e-3
    elif kind == "wifi_tx":   # stress: burst 355 mA 3 ms moi 10 ms (30 % duty), Wi-Fi TAT trong firmware hien tai
        t = 2e-3
        while t < tstop: _pulse(p, t, 3e-3, 0.355); t += 10e-3
    elif kind == "boot":      # ROM/bootloader: 40 mA -> khoi tao flash/PSRAM -> cal RF burst 355 mA (GIA DINH thoi gian)
        p += [(0.0, 0.04)]; _pulse(p, 30e-3, 40e-3, 0.12); 
        for k in range(4): _pulse(p, 80e-3 + k * 12e-3, 4e-3, 0.355)
        _pulse(p, 140e-3, 1e-3, 0.355)
    pts = [(0.0, base)]
    for t, i in p:
        v = base if i is None else (i + 0.0)
        if kind == "boot" and i is None: v = 0.09
        if t >= tstop: break
        pts.append((t, v))
    if kind == "boot": pts[0] = (0.0, 0.04)
    # sap xep va loai trung thoi gian
    out = []; last = -1
    for t, v in pts:
        if t <= last: t = last + 1e-9
        out.append((t, v)); last = t
    out.append((tstop, out[-1][1]))
    return out
def avg(pts):
    s = 0
    for (t0, i0), (t1, i1) in zip(pts, pts[1:]): s += (t1 - t0) * (i0 + i1) / 2
    return s / (pts[-1][0] - pts[0][0])
if __name__ == "__main__":
    for k in ("ble_conn", "ble_adv", "ble_20dbm", "wifi_tx"): print(k, round(avg(profile(k, 0.2)) * 1e3, 1), "mA avg (0.2 s)")
