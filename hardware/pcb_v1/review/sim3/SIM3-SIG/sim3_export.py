"""SIM3-SIG: xuat nguon/nhieu/ham truyen adapter tu SIM2-S (tai dung, khong viet lai) sang file f64 cho Simulink.
Dung: python -I sim3_export.py <RUN_DIR>"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0, 'E:/PROJECTS/ongnghe/ong_nghe_dien_tu/hardware/pcb_v1/review/sim2/SIM2-S')
import sim2s as S

run = Path(sys.argv[1]); run.mkdir(parents=True, exist_ok=True)
FS = S.FS; DUR = 40.0; N = int(DUR * FS)
rng = np.random.default_rng(20261216)
meta = dict(fs=FS, dur=DUR, LREF=S.LREF, PATH={k: {kk: (vv if not isinstance(vv, np.floating) else float(vv)) for kk, vv in v.items()} for k, v in S.PATH.items()})
def w(name, x): np.asarray(x, '<f8').tofile(run / name)

# --- ham truyen adapter (B2, V_cp 1 cm3, nhanh D cho so, A cho analog) -> FIR 2048 tap
NF = 1 << 15; f = np.fft.rfftfreq(NF, 1 / FS)
for p in ('dig', 'ana'):
    H = S.Hac(f, p); H[0] = H[1].real  # DC ~ gan phang
    h = np.fft.irfft(H, n=NF)
    K, L = 512, 2048                     # tre nhan qua K mau (32 ms) de giu phan phi nhan qua cua H
    hh = np.roll(h, K)[:L]
    tail = float(1 - np.sum(hh ** 2) / np.sum(h ** 2))
    Hf = np.fft.rfft(hh, NF) * np.exp(2j * np.pi * f * K / FS); m = (f >= 5) & (f <= 2000); mb = (f >= 20) & (f <= 500)
    err = float(np.max(np.abs(20 * np.log10(np.abs(Hf[m]) / np.abs(H[m])))))
    errb = float(np.max(np.abs(20 * np.log10(np.abs(Hf[mb]) / np.abs(H[mb]))))); w(f'hac_{p}.f64', hh); meta[f'hac_{p}'] = dict(taps=L, delay_samples=K, dropped_energy=tail, max_err_db_5_2000Hz=err, max_err_db_20_500Hz=errb)

# --- tin hieu
for bpm in (60, 72, 90, 105, 120): w(f'heart_{bpm}.f64', S.heart_synth(DUR, bpm))
hr = S.heart_real(); w('heart_real.f64', hr); meta['heart_real_len'] = len(hr)
lf = S.lung_files(); lu = [S.lung_unit(x) for _, x in lf]
for i, (nm, _) in enumerate(lf):
    w(f'lung_{i}.f64', lu[i]); meta.setdefault('lung', []).append(dict(name=nm, len=len(lu[i])))
# --- nhieu don vi (PSD da hieu chinh nhu SIM2-S: amb = A-weighted 94 dB = 1 Pa; con = 1 Pa rms 20-200 Hz)
w('noise_amb.f64', S.synth_noise(lambda f: S.calib_A(S.S_PINK, S.LREF) * S.S_PINK(f), N, rng))
w('noise_con.f64', S.synth_noise(lambda f: S.calib_band(S.S_CONT, S.LREF) * S.S_CONT(f), N, rng))
# nhieu dien tu: PSD kE*sens^2 (FS^2/Hz); 'el_hi' trang, 'el_lo' trang <200 Hz cung mat do (nhan sqrt(X-1))
for p in ('dig', 'ana'):
    d = S.PATH[p]; kE = S.calib_A(S.S_WHITE, d['ein']) * d['sens'] ** 2
    meta[f'kE_{p}'] = float(kE); meta[f'el_std_{p}'] = float(np.sqrt(kE * FS / 2))
w('noise_el_hi.f64', rng.standard_normal(N))
z = np.fft.rfft(rng.standard_normal(N)); ff = np.fft.rfftfreq(N, 1 / FS); z[ff >= 200] = 0
lo = np.fft.irfft(z, n=N)  # cung mat do pho voi trang (std = sqrt(200/8000))
w('noise_el_lo.f64', lo)
# --- qua do khoi dong kenh analog: dien ap tai chan ADC (SIM2-A, ngspice, R1=100k, C2=22u danh dinh), quy ve FS +-1.5 V
d = np.load('E:/PROJECTS/ongnghe/temp/runs/20261216T121909Z_HWV1_SIM2-A/wave_nom_R1=100k.npz')
tt = np.arange(N) / FS; w('startup_adc_fs.f64', np.interp(tt, d['t'], d['adc']) / 1.5)
meta['startup_src'] = dict(file='SIM2-A/wave_nom_R1=100k.npz', sha256=hashlib.sha256(Path('E:/PROJECTS/ongnghe/temp/runs/20261216T121909Z_HWV1_SIM2-A/wave_nom_R1=100k.npz').read_bytes()).hexdigest())
meta['sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(run.glob('*.f64'))}
(run / 'export_meta.json').write_text(json.dumps(meta, indent=1, default=float))
print(json.dumps({k: meta[k] for k in ('hac_dig', 'hac_ana', 'kE_dig', 'kE_ana', 'lung', 'heart_real_len')}, indent=1))
