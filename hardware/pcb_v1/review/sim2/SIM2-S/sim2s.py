"""SIM2-S: mo phong end-to-end PCB v1 (nguon am -> chestpiece/B2 -> mic -> ADC -> DSP firmware -> PCM16).
MODEL_SIM. Chay: python -I sim2s.py --out <run_dir>  (xem manifest.json)."""
import sys, json, re, hashlib, datetime, platform, argparse, glob, time
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

REPO = Path('E:/PROJECTS/ongnghe/ong_nghe_dien_tu')
DSPC = Path('E:/PROJECTS/ongnghe/ong_nghe_wt/firmware/firmware/capture_i2s/main/dsp_sos.c')
GEOM = REPO / 'mechanical/adapter/results.json'
HEART_WAV = REPO / 'references/samples/physionet_2016/a0001.wav'
KAUH = sorted(glob.glob(str(REPO / 'references/samples/kauh_lung_v3/Audio_Files/DP1*_N,N,*.wav')))[:4]
sys.path.insert(0, str(REPO / 'mechanical/adapter/acoustic_model'))
import model as am          # noqa: E402
import run as amrun         # noqa: E402

FS, P0 = 16000, 20e-6
LREF = 20 * np.log10(1 / P0)          # 93.979 dB: 1 Pa
BANDS = {'heart': (20, 200), 'lung': (100, 1000)}          # bang do SNR
DSPBAND = {'heart': (20, 500), 'lung': (50, 2000)}          # bang thong DSP firmware
# --- thong so duong dan (SOURCE_REPORTED, xem bao cao) ---
PATH = {
    'dig': dict(sens=10 ** (-26 / 20) / np.sqrt(2), ein=30.0, hp=60.0, branch='D'),   # ICS-43434: -26 dBFS/Pa, SNR 64 dBA LP mode
    'ana': dict(sens=10 ** (-38 / 20) * 9.97 / 1.5 / np.sqrt(2), ein=21.9, hp=20.0, branch='A'),  # ICS-40730 SE + AFE 9.97x, FS +-1.5 V (HV-C)
}
SEC = {}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def parse_sos():
    t = DSPC.read_text()
    for m in re.finditer(r'k_(\w+)\[2\]\s*=\s*\{(.*?)\n\};', t, re.S):
        v = [float(x) for x in re.findall(r'\.(?:b0|b1|b2|a1|a2)\s*=\s*(-?[\d.eE+-]+),', m.group(2))]
        v = np.array(v).reshape(2, 5)
        SEC[m.group(1)] = np.column_stack([v[:, 0:3], np.ones(2), v[:, 3:5]])
    ref = signal.butter(2, (20, 500), 'bandpass', fs=8000, output='sos')
    assert np.allclose(SEC['heart_8000'], ref, atol=1e-9), 'He so SOS heart_8000 lech scipy'
    ref = signal.butter(2, (50, 2000), 'bandpass', fs=8000, output='sos')
    assert np.allclose(SEC['lung_8000'], ref, atol=1e-9), 'He so SOS lung_8000 lech scipy'


def wA(f):
    f = np.asarray(f, float); f2 = f * f
    ra = 12194 ** 2 * f2 * f2 / ((f2 + 20.6 ** 2) * (f2 + 12194 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)))
    r1 = 12194 ** 2 * 1e12 / ((1e6 + 20.6 ** 2) * (1e6 + 12194 ** 2) * np.sqrt((1e6 + 107.7 ** 2) * (1e6 + 737.9 ** 2)))
    return ra / r1


_FH = np.linspace(1, 20000, 200000)
def calib_A(shape, dBA):
    """He so k de PSD=k*shape(f) co muc A-weighted dBA (20 Hz-20 kHz)."""
    m = (_FH >= 20)
    ip = np.sum(shape(_FH[m]) * wA(_FH[m]) ** 2) * (_FH[1] - _FH[0])
    return (P0 * 10 ** (dBA / 20)) ** 2 / ip


def calib_band(shape, dB, f1=20, f2=200):
    f = np.arange(f1, f2, 0.1)
    return (P0 * 10 ** (dB / 20)) ** 2 / (np.sum(shape(f)) * 0.1)


S_WHITE = lambda f: np.ones_like(f, float)
S_PINK = lambda f: np.where(f >= 10, 1 / np.maximum(f, 1e-9), 0.0)
S_CONT = lambda f: np.where(f >= 10, np.maximum(f, 1e-9) ** -1.5, 0.0) * (f <= 2000)

# ---------------- ham truyen ----------------
_fg = np.geomspace(1, 8000, 3000)
_HAC = {}
def hac_grid(leak=0.0, Lf=30):
    key = (leak, Lf)
    if key not in _HAC:
        g, p = amrun.load_geometry(GEOM.parent)
        _, H = amrun.resp(g, p, 'B2', Lf, 1.0, '1', leak, None, f=_fg)
        ycp = am.cavity_Y(_fg, 1.0 * 1e-6)
        _HAC[key] = {s: H[s] * ycp for s in H}      # p_mic / p_cavity_khoa (chestpiece V_cp=1 cm3, nguon the tich)
    return _HAC[key]

def Hac(f, path, leak=0.0, Lf=30):
    h = hac_grid(leak, Lf)[PATH[path]['branch']]
    return np.interp(f, _fg, h.real) + 1j * np.interp(f, _fg, h.imag)

def Hmic(f, path):
    b, a = signal.butter(2, 2 * np.pi * PATH[path]['hp'], 'high', analog=True)
    h = signal.freqs(b, a, 2 * np.pi * np.maximum(f, 1e-3))[1]
    if path == 'ana':
        b, a = signal.butter(1, 2 * np.pi * 1.18, 'high', analog=True)
        h = h * signal.freqs(b, a, 2 * np.pi * np.maximum(f, 1e-3))[1]
    return h

def Hdsp2(f, mode):
    aa = signal.sosfreqz(SEC['aa_8k_from_16k'], worN=f, fs=16000)[1]
    bp = signal.sosfreqz(SEC[f'{mode}_8000'], worN=f, fs=8000)[1]
    return np.abs(aa * bp) ** 2

# ---------------- chuoi TD ----------------
def to_fs(p_cp, path, leak=0.0):
    N = len(p_cp); f = np.fft.rfftfreq(N, 1 / FS)
    return np.fft.irfft(np.fft.rfft(p_cp) * Hac(f, path, leak) * Hmic(f, path), n=N) * PATH[path]['sens']

def adc24(x):
    return np.round(np.clip(x, -1, 1 - 2 ** -23) * 2 ** 23) / 2 ** 23

def dsp(x, mode, gain_db, quant=True):
    aa = signal.sosfilt(SEC['aa_8k_from_16k'], x)[::2]
    y = signal.sosfilt(SEC[f'{mode}_8000'], aa) * 10 ** (gain_db / 20) * 32767
    if quant:
        y = np.sign(y) * np.floor(np.abs(y) + 0.5)
        y = np.clip(y, -32768, 32767)
    return y

def bandpow(y, fs, band):
    f, S = signal.welch(y, fs=fs, window='hann', nperseg=8192, noverlap=4096)
    m = (f >= band[0]) & (f < band[1])
    return float(np.sum(S[m]) * (f[1] - f[0]))

def synth_noise(S, N, rng):
    f = np.fft.rfftfreq(N, 1 / FS)
    return np.fft.irfft(np.fft.rfft(rng.standard_normal(N)) * np.sqrt(S(f) * FS / 2), n=N)

# ---------------- nguon ----------------
def heart_synth(dur=24.0, bpm=72):
    t = np.arange(int(dur * FS)) / FS; x = np.zeros_like(t); T = 60 / bpm
    def burst(t0, comps):
        tt = t - t0; m = tt >= 0
        env = np.where(m, np.exp(-np.where(m, tt, 0) / 0.03), 0) * (1 - np.exp(-np.where(m, tt, 0) / 0.004))
        return sum(a * np.sin(2 * np.pi * fr * np.where(m, tt, 0)) * env for a, fr in comps)
    for k in range(int(dur / T) - 1):
        x += burst(0.3 + k * T, [(1.0, 45), (0.7, 80)])               # S1 (gia dinh: 45/80 Hz, tau 30 ms)
        x += burst(0.3 + k * T + 0.32, [(0.7, 70), (0.5, 130)]) * 0.9  # S2 (70/130 Hz)
    return x / np.max(np.abs(x))                                      # dinh S1 = 1

def heart_real():
    fs, x = wavfile.read(HEART_WAV); x = signal.resample_poly(x.astype(float) / 32768, FS // fs, 1)
    x -= x.mean(); return x / np.max(np.abs(x))

def lung_files():
    out = []
    for fn in KAUH:
        fs, x = wavfile.read(fn); x = signal.resample_poly(x.astype(float) / 32768, FS // fs, 1); x -= x.mean()
        out.append((Path(fn).name, x))
    return out

def lung_unit(x):          # chuan hoa: rms 400-800 Hz = 1 Pa
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / FS); m = (f >= 400) & (f < 800)
    p = 2 * np.sum(np.abs(X[m]) ** 2) / len(x) ** 2
    return x / np.sqrt(p)

# ---------------- giai tich ----------------
FA = np.arange(0.5, 4000, 0.5); DF = 0.5
def ip(S, H2, band):
    m = (FA >= band[0]) & (FA < band[1]); return float(np.sum(S[m] * H2[m]) * DF)

def unit_noise(path, mode, leak=0.0):
    """Cong suat nhieu (FS^2, truoc gain) o dai BANDS va dai DSP, nhieu don vi."""
    d = PATH[path]; kA = calib_A(S_PINK, LREF); kC = calib_band(S_CONT, LREF)
    kE = calib_A(S_WHITE, d['ein'])
    H2 = Hdsp2(FA, mode); Hs2 = (np.abs(Hac(FA, path, leak) * Hmic(FA, path)) * d['sens']) ** 2 * H2
    amb, con = kA * S_PINK(FA), kC * S_CONT(FA); el = kE * S_WHITE(FA) * d['sens'] ** 2 * H2
    out = {}
    for tag, band in (('band', BANDS[mode]), ('dsp', DSPBAND[mode])):
        lo = (min(band[0], 200), min(band[1], 200)); hi = (max(band[0], 200), max(band[1], 200))
        out[tag] = dict(amb=ip(amb, Hs2, band), con=ip(con, Hs2, band),
                        e_lo=ip(kE * S_WHITE(FA) * d['sens'] ** 2, H2, lo) if lo[1] > lo[0] else 0.0,
                        e_hi=ip(kE * S_WHITE(FA) * d['sens'] ** 2, H2, hi) if hi[1] > hi[0] else 0.0)
    return out

def unit_signal(path, mode, x_unit, leak=0.0):
    x = to_fs(x_unit, path, leak); y = dsp(x, mode, 0, quant=False) / 32767
    out = dict(Ps=bandpow(y * 32767, 8000, BANDS[mode]) / 32767 ** 2, peak_pre=float(np.max(np.abs(x))),
               peak_out=float(np.max(np.abs(y))))
    if mode == 'heart':
        Y = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / 8000); Y[(f < 20) | (f > 200)] = 0
        out['peak_band'] = float(np.max(np.abs(np.fft.irfft(Y, n=len(y)))))
    return out


# ---------------- Monte Carlo ----------------
PRIOR = dict(LA=(40, 60), att=(10, 30), Lc=(30, 50), dsens=(-1, 1), eps=(-2, 2), lfx=(0, 6))
NOM = dict(LA=50, att=20, Lc=40, dsens=0.0, eps=0.0, lfx=3.0)       # gia tri danh dinh cho duong cong / tornado


def evaluate(U, L, LA, att, Lc, dsens, eps, lfx, mode):
    """U: dict don vi (mang hoac scalar). Tra SNR(gain toi uu, gain co dinh), PNR, clip..."""
    gs2 = 10 ** (dsens / 10); a = 10 ** ((L - LREF) / 20) * 10 ** (dsens / 20)
    X = 10 ** (lfx / 10); E = 10 ** (eps / 10)
    Ps = U['Ps'] * 10 ** ((L - LREF) / 10) * gs2
    def pn(tag):
        n = U[tag]
        return (n['amb'] * 10 ** ((LA - att - LREF) / 10) + n['con'] * 10 ** ((Lc - LREF) / 10)) * gs2 + (n['e_lo'] * X + n['e_hi']) * E
    Pb, Pd = pn('band_n'), pn('dsp_n')
    bw = BANDS[mode][1] - BANDS[mode][0]
    peak_tot = U['peak_out'] * a + 4 * np.sqrt(Pd)
    Gopt = np.clip(np.floor(20 * np.log10(10 ** (-3 / 20) / peak_tot)), -12, 24)
    def snr(G):
        Pq = (1 / 12) * (bw / 4000) / (10 ** (G / 20) * 32767) ** 2
        return 10 * np.log10(Ps / (Pb + Pq))
    r = dict(snr_opt=snr(Gopt), snr_g0=snr(0.0), snr_g12=snr(12.0), snr_g24=snr(24.0), snr_inf=10 * np.log10(Ps / Pb),
             Gopt=Gopt, adc_clip=(U['peak_pre'] * a >= 1.0),
             clip_g0=peak_tot * 1.0 > 1, clip_g12=peak_tot * 10 ** (12 / 20) > 1, clip_g24=peak_tot * 10 ** (24 / 20) > 1)
    if mode == 'heart':
        Pq = (1 / 12) * (bw / 4000) / (10 ** (Gopt / 20) * 32767) ** 2
        r['pnr'] = 20 * np.log10(U['peak_band'] * a / np.sqrt(Pb + Pq))
    return r


def unit_pack(path, mode, x_unit, leak=0.0):
    n = unit_noise(path, mode, leak); s = unit_signal(path, mode, x_unit, leak)
    U = dict(s); U['band_n'] = n['band']; U['dsp_n'] = n['dsp']; return U


def stack(units):
    """Danh sach U (nhieu file) -> dict mang de chon theo chi so."""
    def col(f): return np.array([f(u) for u in units])
    U = {k: col(lambda u, k=k: u[k]) for k in ('Ps', 'peak_pre', 'peak_out')}
    if 'peak_band' in units[0]: U['peak_band'] = col(lambda u: u['peak_band'])
    for t in ('band_n', 'dsp_n'):
        U[t] = {k: col(lambda u, t=t, k=k: u[t][k]) for k in ('amb', 'con', 'e_lo', 'e_hi')}
    return U


def pick(U, idx):
    o = {}
    for k, v in U.items():
        o[k] = {kk: vv[idx] for kk, vv in v.items()} if isinstance(v, dict) else v[idx]
    return o


def mc(U, central, mode, N, rng):
    nf = len(U['Ps']); idx = rng.integers(0, nf, N); Up = pick(U, idx)
    u = lambda k: rng.uniform(*PRIOR[k], N)
    L = rng.uniform(central - 10, central + 10, N)
    return evaluate(Up, L, u('LA'), u('att'), u('Lc'), u('dsens'), u('eps'), u('lfx'), mode)


def q(a, ps=(5, 50, 95)):
    return [float(x) for x in np.percentile(a, ps)]


def summarize(r, mode):
    d = dict(snr_opt_p5_50_95=q(r['snr_opt']), snr_g0_p5_50_95=q(r['snr_g0']), snr_g24_p5_50_95=q(r['snr_g24']),
             P_snr_gt20=float(np.mean(r['snr_opt'] > 20)), P_snr_gt10=float(np.mean(r['snr_opt'] > 10)),
             P_snr_gt0=float(np.mean(r['snr_opt'] > 0)), Gopt_median=float(np.median(r['Gopt'])),
             Gopt_p5_95=[float(x) for x in np.percentile(r['Gopt'], [5, 95])],
             P_adc_clip=float(np.mean(r['adc_clip'])), P_clip_g0=float(np.mean(r['clip_g0'])),
             P_clip_g12=float(np.mean(r['clip_g12'])), P_clip_g24=float(np.mean(r['clip_g24'])),
             snr_inf_median=float(np.median(r['snr_inf'])))
    if mode == 'heart':
        d['pnr_p5_50_95'] = q(r['pnr']); d['P_pnr_gt10'] = float(np.mean(r['pnr'] > 10)); d['P_pnr_gt20'] = float(np.mean(r['pnr'] > 20))
    return d


# ---------------- kiem chung time-domain ----------------
def td_case(path, mode, x_unit, L, G, rng, leak=0.0, p=NOM):
    d = PATH[path]; N = len(x_unit)
    a = 10 ** ((L - LREF) / 20)
    xs = adc24(to_fs(x_unit * a, path, leak))
    pn = synth_noise(lambda f: calib_A(S_PINK, LREF) * 10 ** ((p['LA'] - p['att'] - LREF) / 10) * S_PINK(f), N, rng) \
        + synth_noise(lambda f: calib_band(S_CONT, LREF) * 10 ** ((p['Lc'] - LREF) / 10) * S_CONT(f), N, rng)
    kE = calib_A(S_WHITE, d['ein']) * d['sens'] ** 2
    el = synth_noise(lambda f: kE * np.where(f < 200, 10 ** (p['lfx'] / 10), 1.0), N, rng)
    xn = adc24(to_fs(pn, path, leak) + el)
    ys, yn = dsp(xs, mode, G), dsp(xn, mode, G)
    yt = dsp(adc24(xs + xn), mode, G)
    band = BANDS[mode]
    Ps, Pn = bandpow(ys, 8000, band), bandpow(yn, 8000, band)
    return dict(snr_td=10 * np.log10(Ps / Pn), Ps=Ps, Pn=Pn, ys=ys, yn=yn, yt=yt, xs=xs, xn=xn,
                clip=int(np.sum(np.abs(yt) >= 32767)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--n', type=int, default=20000)
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time(); parse_sos(); rng = np.random.default_rng(20261216)
    hs, hr, lungs = heart_synth(), heart_real(), [(n, lung_unit(x)) for n, x in lung_files()]
    srcs = {'heart_synth': ('heart', [hs]), 'heart_a0001': ('heart', [hr]), 'lung_kauh': ('lung', [x for _, x in lungs])}
    UN = {}
    for sname, (mode, xs) in srcs.items():
        for path in PATH:
            UN[(sname, path)] = stack([unit_pack(path, mode, x) for x in xs])
    res = {}; samples = {}
    scen = [('heart_synth', c) for c in (70, 90, 112)] + [('heart_a0001', 90), ('lung_kauh', 34.6), ('lung_kauh', 50)]
    for sname, c in scen:
        mode = srcs[sname][0]
        for path in PATH:
            r = mc(UN[(sname, path)], c, mode, a.n, rng); samples[(sname, c, path)] = r
            res[f'{sname}|{c}|{path}'] = summarize(r, mode)
    # duong cong SNR theo muc (danh dinh)
    curves = {}
    for sname, mode, Ls in (('heart_synth', 'heart', np.arange(40, 121, 2.0)), ('lung_kauh', 'lung', np.arange(10, 71, 2.0))):
        for path in PATH:
            U = UN[(sname, path)]; Up = pick(U, np.zeros(1, int)) if len(U['Ps']) == 1 else None
            vals = []
            for L in Ls:
                rr = [evaluate(pick(U, np.array([i])), L, **NOM, mode=mode) for i in range(len(U['Ps']))]
                vals.append([float(np.mean([x['snr_opt'] for x in rr])), float(rr[0].get('pnr', [np.nan])[0]) if mode == 'heart' else np.nan,
                             float(rr[0]['Gopt'][0])])
            curves[f'{sname}|{path}'] = dict(L=Ls.tolist(), snr=[v[0] for v in vals], pnr=[v[1] for v in vals], Gopt=[v[2] for v in vals])
    # tornado (heart 90, lung 34.6), 1 bien doi
    torn = {}
    for sname, c, mode in (('heart_synth', 90, 'heart'), ('lung_kauh', 34.6, 'lung')):
        for path in PATH:
            U = UN[(sname, path)]; row = {}
            base = dict(L=c, **NOM)
            rng_ = {'L': (c - 10, c + 10), **{k: PRIOR[k] for k in PRIOR}}
            for k, (lo, hi) in rng_.items():
                v = []
                for val in (lo, hi):
                    pr = dict(base); pr[k] = val; L = pr.pop('L')
                    v.append(float(np.mean([evaluate(pick(U, np.array([i])), L, **pr, mode=mode)['snr_opt'][0] for i in range(len(U['Ps']))])))
                row[k] = v
            row['_base'] = float(np.mean([evaluate(pick(U, np.array([i])), c, **NOM, mode=mode)['snr_opt'][0] for i in range(len(U['Ps']))]))
            torn[f'{sname}|{path}'] = row
    # ro khi (leak) - nhieu cung di qua leak -> chi nhieu dien tu khong bi giam
    leak = {}
    for lk in (0.0, 0.1, 0.2, 0.3):
        for sname, c, mode, x in (('heart_synth', 90, 'heart', hs), ('lung_kauh', 34.6, 'lung', lungs[0][1])):
            for path in PATH:
                U = stack([unit_pack(path, mode, x, lk)])
                r = evaluate(pick(U, np.zeros(1, int)), c, **NOM, mode=mode)
                leak[f'{sname}|{path}|{lk}'] = dict(snr=float(r['snr_opt'][0]), Gopt=float(r['Gopt'][0]), pnr=float(r['pnr'][0]) if mode == 'heart' else None)
    # TD kiem chung
    val = {}; wavs = {}
    for sname, mode, L, x in (('heart_synth', 'heart', 90.0, hs), ('lung_kauh', 'lung', 34.6, lungs[0][1])):
        for path in PATH:
            U = stack([unit_pack(path, mode, x)]); an = evaluate(pick(U, np.zeros(1, int)), L, **NOM, mode=mode)
            G = float(an['Gopt'][0]); rr = td_case(path, mode, x, L, G, np.random.default_rng(7))
            bw = BANDS[mode][1] - BANDS[mode][0]; Pq = (1 / 12) * (bw / 4000) / 32767 ** 2 * (10 ** (G / 20) * 32767) ** 2
            val[f'{sname}|{path}'] = dict(G=G, snr_analytic=float(an['snr_opt'][0]), snr_td=float(rr['snr_td']), clip_td=rr['clip'],
                                          diff_dB=float(rr['snr_td'] - an['snr_opt'][0]),
                                          Pn_lsb2_td=rr['Pn'], Ps_lsb2_td=rr['Ps'])
            wavs[f'{sname}_{path}'] = rr
            wavfile.write(out / f'{sname}_{path}_L{L:g}_G{int(G)}_pcm16_8k.wav', 8000, rr['yt'].astype(np.int16))
            wavfile.write(out / f'{sname}_{path}_clean_G{int(G)}_pcm16_8k.wav', 8000, rr['ys'].astype(np.int16))
            if sname == 'heart_synth' and path == 'dig':          # dua cho MATLAB doi chung
                rr['xs'].astype('<f8').tofile(out / 'xcheck_sig_pre_dsp.f64'); rr['xn'].astype('<f8').tofile(out / 'xcheck_noise_pre_dsp.f64')
                json.dump(dict(Ps_py=rr['Ps'], Pn_py=rr['Pn'], G=G, snr_py=float(rr['snr_td']), band=BANDS[mode],
                               sos_aa=SEC['aa_8k_from_16k'].tolist(), sos_bp=SEC['heart_8000'].tolist()), open(out / 'xcheck_params.json', 'w'))
    # ngan sach nhieu danh dinh (cong suat ra band, dB re 1 LSB^2 @G=0 va ty le)
    budget = {}
    for (sname, mode, c) in (('heart_synth', 'heart', 90), ('lung_kauh', 'lung', 34.6)):
        for path in PATH:
            n = UN[(sname, path)]['band_n']; X = 10 ** (NOM['lfx'] / 10)
            comp = dict(ambient=float(np.mean(n['amb'])) * 10 ** ((NOM['LA'] - NOM['att'] - LREF) / 10),
                        contact=float(np.mean(n['con'])) * 10 ** ((NOM['Lc'] - LREF) / 10),
                        electronic=float(np.mean(n['e_lo'])) * X + float(np.mean(n['e_hi'])))
            tot = sum(comp.values()); budget[f'{sname}|{path}'] = {k: v / tot for k, v in comp.items()}
            budget[f'{sname}|{path}']['total_noise_rms_lsb_G0'] = float(np.sqrt(tot) * 32767)
            budget[f'{sname}|{path}']['electronic_only_rms_lsb_G0'] = float(np.sqrt(comp['electronic']) * 32767)
    # muc thuc te + kich ban + diem hoa von SNR=20/10 dB
    extra = {}
    def snr_at(sname, path, mode, L, **ov):
        U = UN[(sname, path)]; pr = dict(NOM); pr.update(ov)
        return float(np.mean([evaluate(pick(U, np.array([i])), L, **pr, mode=mode)['snr_opt'][0] for i in range(len(U['Ps']))]))
    for sname, c, mode in (('heart_synth', 90, 'heart'), ('lung_kauh', 34.6, 'lung')):
        for path in PATH:
            k = f'{sname}|{path}'; n = UN[(sname, path)]['band_n']; Ps = float(np.mean(UN[(sname, path)]['Ps'])) * 10 ** ((c - LREF) / 10)
            X = 10 ** (NOM['lfx'] / 10)
            comp = dict(ambient=float(np.mean(n['amb'])) * 10 ** ((NOM['LA'] - NOM['att'] - LREF) / 10),
                        contact=float(np.mean(n['con'])) * 10 ** ((NOM['Lc'] - LREF) / 10),
                        electronic=float(np.mean(n['e_lo'])) * X + float(np.mean(n['e_hi'])))
            e = {f'snr_vs_{kk}_only': 10 * np.log10(Ps / v) for kk, v in comp.items()}
            Ls = np.arange(c - 40, c + 40, 0.25)
            curve = np.array([snr_at(sname, path, mode, L) for L in Ls])
            e['L_for_snr20'] = float(np.interp(20, curve, Ls)); e['L_for_snr10'] = float(np.interp(10, curve, Ls)); e['L_for_snr0'] = float(np.interp(0, curve, Ls))
            e['best_acoustic(LA40,att30,Lc30)'] = snr_at(sname, path, mode, c, LA=40, att=30, Lc=30)
            e['worst_acoustic(LA60,att10,Lc50)'] = snr_at(sname, path, mode, c, LA=60, att=10, Lc=50)
            e['airborne_unattenuated(att0,LA50)'] = snr_at(sname, path, mode, c, att=0)
            e['airborne_unattenuated(att0,LA60)'] = snr_at(sname, path, mode, c, att=0, LA=60)
            extra[k] = e
    # tong hop
    json.dump(dict(mc=res, tornado=torn, leak=leak, validation=val, budget=budget, extra=extra, prior=PRIOR, nominal=NOM, n=a.n,
                   curves=curves), open(out / 'results.json', 'w'), indent=1, default=float)
    plots(out, samples, curves, wavs, UN)
    inputs = [DSPC, GEOM, HEART_WAV, Path(__file__)] + [Path(k) for k in KAUH]
    man = dict(id='HWV1_SIM2-S', created_utc=datetime.datetime.utcnow().isoformat() + 'Z', level='MODEL_SIM',
               command=' '.join(sys.argv), python=platform.python_version(), numpy=np.__version__, scipy=__import__('scipy').__version__,
               seed=20261216, n_mc=a.n, elapsed_s=time.time() - t0,
               inputs={str(p): sha(p) for p in inputs})
    json.dump(man, open(out / 'manifest.json', 'w'), indent=1)
    print(json.dumps(dict(mc=res, validation=val, budget=budget), indent=1, default=float)[:200000])


def plots(out, samples, curves, wavs, UN):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    C = {'dig': '#0072B2', 'ana': '#D55E00'}; lab = {'dig': 'ICS-43434 (so)', 'ana': 'ICS-40730 (analog)'}
    fig, ax = plt.subplots(2, 3, figsize=(14, 7))
    for j, (sname, c, ttl) in enumerate((('heart_synth', 90, 'Tim S1 dinh 90±10 dB SPL'), ('heart_synth', 70, 'Tim 70±10'), ('lung_kauh', 34.6, 'Phoi 34.6±10 dB (400-800 Hz)'))):
        for path in PATH:
            ax[0, j].hist(samples[(sname, c, path)]['snr_opt'], bins=80, alpha=.55, color=C[path], label=lab[path])
        ax[0, j].axvline(20, color='k', ls='--'); ax[0, j].axvline(10, color='gray', ls=':'); ax[0, j].set_title(ttl); ax[0, j].set_xlabel('SNR dB (gain toi uu)')
    ax[0, 0].legend()
    for k, (sname, ttl) in enumerate((('heart_synth', 'Tim: SNR theo muc dinh S1 (danh dinh)'), ('lung_kauh', 'Phoi: SNR theo muc 400-800 Hz'))):
        for path in PATH:
            c = curves[f'{sname}|{path}']; ax[1, k].plot(c['L'], c['snr'], color=C[path], label=lab[path])
        ax[1, k].axhline(20, color='k', ls='--'); ax[1, k].axhline(10, color='gray', ls=':'); ax[1, k].set_title(ttl); ax[1, k].set_xlabel('dB SPL'); ax[1, k].set_ylabel('SNR dB'); ax[1, k].grid(alpha=.3)
    f = np.geomspace(10, 3500, 600)
    for path in PATH:
        for br, ls in (('D', '-'),):
            pass
        h = np.abs(Hac(f, path) * Hmic(f, path)) * 1.0
        ax[1, 2].semilogx(f, 20 * np.log10(h), color=C[path], label=lab[path] + ' (B2 + HP mic)')
    ax[1, 2].set_title('Truyen am B2 (p_mic/p_khoang) x HP mic'); ax[1, 2].set_xlabel('Hz'); ax[1, 2].set_ylabel('dB'); ax[1, 2].grid(alpha=.3); ax[1, 2].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(out / 'sim2s_overview.png', dpi=130); plt.close(fig)


if __name__ == '__main__':
    main()
