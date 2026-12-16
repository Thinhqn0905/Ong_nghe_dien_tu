"""manifest.json cho run dir (sha256 input/model/script, phien ban cong cu, lenh, model BLOCKED)."""
import sys, json, hashlib, subprocess, platform
from pathlib import Path
d = Path(sys.argv[1]); R = Path("E:/PROJECTS/ongnghe/ong_nghe_dien_tu"); H = Path(__file__).parent
def sh(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
inputs = {str(p.relative_to(R)): sh(p) for p in [R/"hardware/pcb_v1/Main_board/Main_board.net", R/"hardware/pcb_v1/Main_board/Main_board.kicad_pcb", R/"hardware/pcb_v1/Main_board/Main_board.csv"]}
ds = {f"references/datasheets/{n}": sh(R/"references/datasheets"/n) for n in ("AP2112.pdf", "AO3401A.pdf", "USBLC6-2_ST.pdf", "ESP32-S3-WROOM-1.pdf", "ESP32-S3.pdf")}
scripts = {p.name: sh(p) for p in sorted(H.glob("*.py"))}
extra = {n: sh(Path("E:/PROJECTS/ongnghe/temp/scratch/SIM2-P")/n) for n in ("pcb_paths.json", "pcb_copper.json", "pcb_nets.json")}
lt = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Item 'D:/Subject_ProjectClass/AnalogDesign/LTspice.exe').VersionInfo.FileVersion"], capture_output=True, text=True).stdout.strip()
m = dict(run=d.name, created_utc=d.name[:16], repo_head="7163a0a", host=platform.platform(), python=platform.python_version(),
  tools=dict(LTspice=dict(path="D:/Subject_ProjectClass/AnalogDesign/LTspice.exe", file_version=lt, sha256=sh("D:/Subject_ProjectClass/AnalogDesign/LTspice.exe")),
             ngspice=dict(dll="C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll", version="ngspice-46 (KiCad 10.0 shared lib)", sha256=sh("C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll"))),
  inputs=inputs, datasheets=ds, derived_inputs=extra, scripts=scripts,
  commands=["python pcb_paths.py Main_board.kicad_pcb pcb_paths.json (KiCad python)", "python pcb_copper.py ...", "python sim2p.py nominal <rundir>", "python mc.py <rundir> 200", "python thermal.py <rundir>/thermal.csv",
            "LTspice.exe -b <deck>.cir  (moi case)", "ngspice.dll in-process (simlib.NG)"],
  models=dict(status="VENDOR SPICE MODELS BLOCKED -> behavioral calibrated to datasheet curves",
    attempts=[dict(part="AP2112K-3.3", url="https://www.diodes.com/assets/Spice-Models/AP2112K-3.3.spice.txt", result="HTTP 404 (curl)"),
              dict(part="AP2112", url="https://www.diodes.com/spice/AP2112.zip", result="HTTP 403 Cloudflare challenge (curl, WebFetch)"),
              dict(part="AP2112", url="https://www.diodes.com/design/tools/spice-models?Part=AP2112", result="HTTP 403 Cloudflare"),
              dict(part="AP2112", url="https://www.diodes.com/part/view/AP2112", result="HTTP 403 Cloudflare"),
              dict(part="AO3401A", url="https://www.aosmd.com/res/spice_models/AO3401A.lib", result="HTTP 404"),
              dict(part="AO3401A", url="https://www.aosmd.com/products/mosfets/p-channel/ao3401a", result="HTTP 200, trang JS khong co lien ket SPICE; WebSearch khong tim thay model"),
              dict(part="USBLC6-2SC6", url="https://www.st.com/resource/en/spice_model/usblc6-2.zip", result="timeout (curl 25 s) / khong co model cong khai tim thay"),
              dict(part="USBLC6-2", url="https://www.st.com/resource/en/datasheet/usblc6-2.pdf", result="HTTP 200, 575521 B, sha256 bc30154f310cd631043214ed52571daefe04270587ec55072d49a23bd18b9068 (trung ban repo USBLC6-2_ST.pdf)")],
    behavioral=dict(AP2112="netlist.py:ldo() - dropout 255 mV@600 mA, foldback 0.19-0.80 A, PSRR 65 dB, EN 0.4/1.5 V (DS39724 tr.8,10,11)", AO3401A="netlist.py level-1 PMOS fit Rds(on) 41/47/60 mohm @ -10/-4.5/-2.5 V, Vth -0.9 V, Ciss 645 pF (AOS DS)", USBLC6="netlist.py zener(): VBR 6.0-7.0 V, Rd 0.5 ohm (ST DS tr.2 + text)")),
  limits="Mo hinh behavioral khong thay bench; cac gia tri khong co trong datasheet duoc danh dau GIA DINH trong bao cao.")
timing = {}
for f in sorted(d.glob("*.json")):
    if f.name in ("manifest.json",) or f.name.endswith("_cfg.json"): continue
    try: J = json.load(open(f))
    except Exception: continue
    if not isinstance(J, dict) or "lt" not in J: continue
    for sim in ("lt", "ng"):
        r = J[sim]; ts = [x.get("_t", 0) for x in r.values()]
        timing[f"{f.stem}/{sim}"] = dict(n=len(r), wall_s_total=round(sum(ts), 1), wall_s_max=round(max(ts), 1) if ts else 0,
            FAIL_timeout_120s=[k for k, x in r.items() if x.get("_timeout")], flagged_log_errors=sum(1 for x in r.values() if x.get("_err")), per_case_wall_s="see <stage>.json field _t")
m["run_policy"] = dict(lt_timeout_s=120, retries=0, mc_samples=200, parallel_procs=4, reltol_default=0.002, reltol_check="reltol_check/reltol_check.json (1e-4)")
m["timing_and_failures"] = timing
(d / "manifest.json").write_text(json.dumps(m, indent=1)); print("manifest ok")
