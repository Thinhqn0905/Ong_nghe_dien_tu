"""SIM2-A: mo hinh DSP/mic (MODEL_SIM). Mic ICS-40730 Fig.3 (fit), A-weighting IEC 61672, bo loc decimation PCM1808 (SLES177B tr.6), tong hop nhieu."""
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import remez, freqz
# --- Fig.3 DS-000139 Rev1.1 trang 7, doc bang mat tu hinh (sai so doc ~ +-0.3 dB, +-1 dB o >12 kHz): (Hz, dB re 1 kHz)
FIG3 = np.array([(10,-5.5),(15,-4.0),(20,-3.0),(30,-1.9),(50,-1.0),(70,-0.6),(100,-0.35),(200,-0.1),(500,0),(1000,0),(2000,0.1),
                 (4000,0.3),(6000,0.9),(8000,1.4),(10000,2.0),(12000,3.2),(14000,5.0),(16000,7.0),(18000,10.0),(20000,13.0)])
def mic_model(f, p):
    fc, fh, q = p
    s = 1j * f / fc; hp = s / (1 + s)                       # HP bac 1
    x = f / fh; lp = 1 / (1 - x * x + 1j * x / q)           # cong huong 2 bac (Helmholtz/ASIC)
    return hp * lp
def _res(p):
    h = mic_model(FIG3[:, 0], p); h1 = mic_model(np.array([1000.0]), p)[0]
    return 20 * np.log10(np.abs(h / h1)) - FIG3[:, 1]
FIT = least_squares(_res, [20, 25e3, 2.0], bounds=([5, 15e3, 0.5], [40, 60e3, 10])); MIC_P = FIT.x
MIC_RMSE = float(np.sqrt(np.mean(FIT.fun ** 2)))
def mic_h(f): return mic_model(np.asarray(f, float), MIC_P) / mic_model(np.array([1000.0]), MIC_P)[0]
def a_weight(f):
    f = np.asarray(f, float); f2 = f * f
    ra = 12194.0 ** 2 * f2 * f2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194.0 ** 2))
    return ra * 10 ** (2.0 / 20)   # +2.00 dB ~ chuan hoa 0 dB @1 kHz
def _anorm():
    return 1 / a_weight(np.array([1000.0]))[0]
AW = lambda f: a_weight(f) * _anorm()
# --- bo loc decimation PCM1808: pass 0.454 fs (+-0.05 dB), stop 0.583 fs (-65 dB); thiet ke equiripple o toc do 2fs, ngoai 0.583 fs giu -65 dB phang (can tren bao thu)
def dec_filter(fs):
    n = 81; taps = remez(n, [0, 0.454 * fs, 0.583 * fs, fs], [1, 0], weight=[1.0, 8.0], fs=2 * fs)
    return taps
def dec_h(f, fs, taps=None):
    """|H| tong (cap 2fs FIR cho f<0.583fs; f>=0.583fs giu -65 dB phang = can tren bao thu theo datasheet, khong khai thac them rieng bang chan)."""
    taps = dec_filter(fs) if taps is None else taps
    f = np.asarray(f, float)
    w, h = freqz(taps, worN=2 * np.pi * np.clip(f, 0, fs) / (2 * fs))
    return np.where(f >= 0.583 * fs, 10 ** (-65 / 20), np.abs(h))
def fold_noise(fgrid, S, fs, fm, f_out, aa_fc=1.3e6, taps=None):
    """S: PSD (V^2/Hz) vao ADC tren fgrid (tang). Qua AA bac 1 (1.3 MHz), lay mau fm (gap), loc decimation, gap theo fs -> PSD ngo ra tai f_out."""
    df = 1.0; fr = np.arange(0, fm / 2 + df, df)
    Sl = lambda x: np.interp(x, fgrid, S, right=S[-1])
    Smod = np.zeros_like(fr)
    for m in range(0, int(fgrid[-1] // fm) + 2):
        for sgn in ((1,) if m == 0 else (1, -1)):
            x = np.abs(m * fm + sgn * fr); Smod += Sl(x) / (1 + (x / aa_fc) ** 2)
    H2 = dec_h(fr, fs, taps) ** 2; Sd = Smod * H2
    out = np.zeros_like(f_out, dtype=float)
    for k in range(0, int(fm / 2 // fs) + 1):
        for sgn in ((1,) if k == 0 else (1, -1)):
            x = np.abs(k * fs + sgn * f_out); ok = x <= fm / 2; out += np.where(ok, np.interp(x, fr, Sd), 0)
    return out
