import sys, os, json, hashlib, platform, datetime, glob
import numpy, scipy
RUN = sys.argv[1]; REPO = "E:/PROJECTS/ongnghe/ong_nghe_dien_tu"; SCR = "E:/PROJECTS/ongnghe/temp/scratch/SIM2-A/models"
h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
inp = [f"{REPO}/hardware/pcb_v1/Cartridge_board/Cartridge_board.net", f"{REPO}/hardware/pcb_v1/Cartridge_board/Cartridge_board.kicad_pcb", f"{REPO}/hardware/pcb_v1/Cartridge_board/Cartridge_board.csv",
       f"{REPO}/references/datasheets/ICS-40730_DS-000139_Rev1.1.pdf", f"{REPO}/references/datasheets/PCM1808_SLES177B.pdf", f"{REPO}/references/datasheets/MCP6022_DS20001685F.pdf",
       f"{REPO}/references/vendor_models/MCP6021_MM_B_Microchip.zip", f"{SCR}/MCP6021.txt", f"{SCR}/MCP6021_ltspice.lib", f"{SCR}/MCP6021_ngspice.lib", f"{REPO}/simulation/ltspice/analog/opamp_assumed.lib"]
d = f"{REPO}/hardware/pcb_v1/review/sim2/SIM2-A"
scripts = sorted(glob.glob(d + "/*.py"))
files = sorted(glob.glob(RUN + "/**/*", recursive=True))
m = dict(id="HWV1_SIM2-A", utc_run_dir=os.path.basename(RUN), created_utc=datetime.datetime.utcnow().isoformat() + "Z",
         tools=dict(ltspice="LTspice 24.0.12 for Windows (D:/Subject_ProjectClass/AnalogDesign/LTspice.exe, -b)", ngspice="ngspice-46 shared library (KiCad 10 ngspice.dll) qua hardware/pcb_v1/review/sim/ngspice_run.py",
                    python=platform.python_version(), numpy=numpy.__version__, scipy=scipy.__version__),
         inputs={p: h(p) for p in inp}, scripts={p: h(p) for p in scripts},
         commands=[f"python crosstalk_extract.py <RUN>/crosstalk_pcb.json", "python conv_model.py MCP6021.txt MCP6021_ltspice.lib ; python conv_model.py MCP6021.txt MCP6021_ngspice.lib ng",
                   "python run_mc_startup.py <RUN> 300", "python summarize_startup.py <RUN>", "python run_ac.py <RUN>", "python analyze_ac.py <RUN>", "python analyze_psrr.py <RUN>",
                   "python run_tran_ng.py <RUN>  (+ kich ban DOUT, xem report)", "python analyze_xtalk.py <RUN>", "python run_ac_ng.py <RUN>", "python run_lt_startup.py <RUN>"],
         model_patch="MCP6021_MM_B (Microchip Rev B, 27-Aug-06): sua 2 loi ngoac G35/G36; G..TABLE -> B..I=table() (LTspice, co them diem ngoai suy tuyen tinh vi LTspice giu gia tri cuoi, PSpice/ngspice noi suy); POLY bac 1 -> B tuyen tinh; ngspice: table->pwl. Khong doi tham so.",
         known_failures=["LTspice 24.0.12 + model hang: .op/.ac/.noise hoi tu (source stepping) nhung .tran khoi dong tu 0 V that bai/qua cham (ltspice_vendor_tran_FAIL/): Time step too small tai u2a:30 khi thoat clip; xem log. Vi vay tran/Monte Carlo dung ngspice-46 + model hang voi .options reltol=1e-2 abstol=1e-9 vntol=1e-4 gmin=1e-9 cshunt=1p method=gear (khoi dong) va tight tol cho crosstalk/headroom.",
                         "ngspice voi tolerance noi long (reltol 1e-2, vntol 1e-4) cho dao dong gia 10-200 mV o tran crosstalk -> da loai, dung reltol 1e-4 vntol 1e-9."],
         outputs={os.path.relpath(f, RUN).replace("\\", "/"): h(f) for f in files if os.path.isfile(f) and not f.endswith("manifest.json")})
json.dump(m, open(RUN + "/manifest.json", "w"), indent=1); print("manifest", len(m["outputs"]), "outputs")
