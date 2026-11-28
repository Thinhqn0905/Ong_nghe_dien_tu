"""AB_DSP01-04: replay cùng nguồn ở 16 kHz, model và kiểm pipeline."""

import csv
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scipy
from scipy import signal
from scipy.io import wavfile

REPO = Path(__file__).resolve().parents[3]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
sys.path.insert(0, str(REPO))
from simulation.python.ana_dsp.model import apply_poles, hpf_db, transfer
from simulation.python.dsp02_03 import kauh_input
from dsp.stetho_dsp.filters import bandpass_sos, filter_block, initial_state

CFG = Path(__file__).with_name("config.json")
FIG = REPO / "docs/v2/dsp/ics40730_fig3.csv"
FS = 16000
BANDS = {"heart_low": (20, 60), "heart": (20, 500), "lung": (50, 2000)}
FREQS = (20, 30, 40, 60, 100, 500, 1000, 2000)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def power(x, band):
    x = np.asarray(x, dtype=float)
    f = np.fft.rfftfreq(len(x), 1/FS)
    z = np.fft.rfft(x)
    weight = np.full(len(z), 2.0); weight[0] = 1
    if len(x) % 2 == 0: weight[-1] = 1
    return float(np.sum(weight[(f >= band[0]) & (f < band[1])]*abs(z[(f >= band[0]) & (f < band[1])])**2)/len(x)**2)


def pcm16(x):
    return np.rint(np.clip(x, -1, 1)*32767).astype("<i2")


def dsp(x, mode):
    bands = {"heart": (20, 500), "lung": (50, 2000)}
    sos = bandpass_sos(mode, FS, bands)
    state = initial_state(sos)
    y = np.empty_like(x)
    for i in range(0, len(x), 257):
        y[i:i+257], state = filter_block(sos, x[i:i+257], state)
    reference = signal.sosfilt(sos, x)
    if len(y) != len(x) or np.max(np.abs(y-reference)) > 1e-10:
        raise AssertionError("DSP block sai so với toàn bản ghi")
    return y


def sources(inputs):
    p = MAIN / "references/samples/physionet_2016/a0001.wav"
    fs, x = wavfile.read(p)
    if fs != 2000 or x.dtype != np.int16 or x.ndim != 1:
        raise ValueError("a0001 khác WAV mono PCM16 2 kHz")
    inputs.append(p)
    yield "a0001", signal.resample_poly(x.astype(float)/32768, 8, 1), {"native_fs_hz": fs, "native_nyquist_hz": 1000, "category": "published_PCG", "path": str(p)}
    root = MAIN / "references/samples/kauh_lung_v3"
    paths = []
    for case, raw, pcm, info in kauh_input.records(root, paths, lambda q: {"sha256": sha(q)}):
        yield case, signal.resample_poly(pcm.astype(float)/32768, 4, 1), {"native_fs_hz": 4000, "native_nyquist_hz": 2000, "category": "published_KAUH", "path": str(root / "Audio_Files" / info["original_filename"]), "sha256": info["original_sha256"], "license": info["license"]}
    inputs.extend([root / kauh_input.ZIP_NAME, root / kauh_input.ANNOTATION])
    inputs.extend(Path(p["path"]) for p in paths[2:])


def branch(x, name, cfg, seed, factor=1):
    rng = np.random.default_rng(seed)
    if name == "digital":
        clean = apply_poles(x, FS, cfg["digital_mic_fc_hz"]) * 10**(-26/20)
        noise_d = cfg["noise_one_sided_density_fs_per_sqrt_hz"]["digital_output"]*factor
        noise = rng.normal(0, noise_d*np.sqrt(FS/2), len(x))
    else:
        mic_v_per_pa = 10**(-38/20)  # DS p.3, single-ended @94 dB SPL, 1 kHz.
        scale = mic_v_per_pa * cfg["analog_gain_v_per_v"] / cfg["adc_full_scale_vrms"]
        clean = apply_poles(x, FS, cfg["analog_mic_fc_hz"], cfg["analog_coupling_poles_hz"], cfg["analog_adc_hpf_hz"]) * scale
        ds = cfg["noise_one_sided_density_fs_per_sqrt_hz"]
        n1 = rng.normal(0, ds["analog_mic_output"]*factor*np.sqrt(FS/2), len(x))
        n2 = rng.normal(0, ds["analog_afe_adc_output"]*factor*np.sqrt(FS/2), len(x))
        noise = n1+n2
    raw = clean+noise
    clipped = np.clip(raw, -cfg["adc_clip_fs"], cfg["adc_clip_fs"])
    return clean, noise, clipped, int(np.count_nonzero(raw != clipped))


def main():
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    if cfg["sample_rate_hz"] != FS: raise ValueError("Fs cần 16 kHz")
    started = datetime.now(timezone.utc)
    run = MAIN / "runs" / f"{started:%Y%m%dT%H%M%SZ}_AB_DSP01-04_replay"
    run.mkdir(parents=True, exist_ok=False)
    inputs = [CFG, FIG, Path(__file__), REPO/"simulation/python/ana_dsp/model.py", REPO/"dsp/stetho_dsp/filters.py", REPO/"simulation/python/dsp02_03/kauh_input.py"]
    # Checkpoint analytic và hiện thực số (đã đủ thời gian bỏ quá độ).
    tone_rows = []
    for f in FREQS:
        t = np.arange(2*FS)/FS
        x = cfg["tone_peak_pa_surrogate"]*np.sin(2*np.pi*f*t)
        for name, fc, poles in (("digital", 60, ()), ("analog", 20, (2,))):
            y = apply_poles(x, FS, fc, poles)
            measured = 20*np.log10(np.std(y[FS:])/np.std(x[FS:]))
            expected = 20*np.log10(abs(transfer(np.array([f]), fc, poles)[0]))
            tone_rows.append((name, f, measured, expected, measured-expected))
    write_csv(run/"tone_response.csv", ["branch","frequency_hz","implemented_gain_db","analytic_gain_db","delta_db"], tone_rows)
    if max(abs(row[-1]) for row in tone_rows) > .15: raise AssertionError("Tone vượt sai số bilinear")
    energy_rows, snr_rows, pipeline_rows, records = [], [], [], []
    all_sources = [("tone", cfg["tone_peak_pa_surrogate"]*np.sin(2*np.pi*100*np.arange(2*FS)/FS), {"native_fs_hz": FS, "native_nyquist_hz": FS/2, "category": "SYNTHETIC_TEST"})]
    all_sources.extend(sources(inputs))
    if len(all_sources) != 10 or {c for c, _, _ in all_sources if c.startswith("kauh_")} != set(kauh_input.CASES):
        raise AssertionError("Thiếu nguồn replay đã chọn")
    for ix, (case, x, source) in enumerate(all_sources):
        mode = "lung" if case.startswith("kauh") else "heart"
        source["frames_16khz"] = len(x)
        records.append({"case": case, **source})
        for name in ("digital", "analog"):
            clean, noise, raw, clips = branch(x, name, cfg, cfg["noise_seed"]+ix)
            processed = dsp(raw, mode)
            if len(raw) != len(x) or len(processed) != len(x): raise AssertionError("Mất mẫu")
            prefix = f"{case}_{name}"
            wavfile.write(run/f"{prefix}_raw_float32.wav", FS, raw.astype("<f4"))
            wavfile.write(run/f"{prefix}_processed_pcm16.wav", FS, pcm16(processed))
            # WAV chỉ để nghe: cùng đỉnh 0.5 FS sau DSP, không dùng cho metric absolute.
            listen_gain = .5/max(np.max(abs(processed)), 1e-12)
            wavfile.write(run/f"{prefix}_listening_pcm16.wav", FS, pcm16(processed*listen_gain))
            (run/f"{prefix}_metadata.json").write_text(json.dumps({"case":case,"branch":name,"source":source,
                "sample_rate_hz":FS,"sample_count":len(x),"raw_encoding":"IEEE_FLOAT32_LE mono",
                "processed_encoding":"PCM16_LE mono","same_absolute_scale_for_raw_and_processed":True,
                "listening_gain_only":listen_gain,"mic_response":"HPF first order",
                "adc_clip_samples":clips,"noise_seed":cfg["noise_seed"]+ix,
                "evidence_level":"MODEL_SIM"},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
            fs2, readback = wavfile.read(run/f"{prefix}_processed_pcm16.wav")
            if fs2 != FS or readback.ndim != 1 or len(readback) != len(x) or readback.dtype != np.int16:
                raise AssertionError("WAV header/sample count sai")
            for label, band in BANDS.items():
                if band[1] > source["native_nyquist_hz"]: continue
                # Chuẩn hóa ở 100 Hz chỉ cho metric đáp tuyến, không cho WAV absolute.
                if name == "digital":
                    scale_100 = 10**(-26/20)*abs(transfer(np.array([100]), 60)[0])
                else:
                    scale_100 = 10**(-38/20)*cfg["analog_gain_v_per_v"]/cfg["adc_full_scale_vrms"]*abs(transfer(np.array([100]), 20, (2,))[0])
                p0 = power(x, band); p1 = power(clean/scale_100, band)
                remain = 100*p1/p0 if p0 > 0 else float("nan")
                energy_rows.append((case,name,label,*band,source["native_nyquist_hz"],p0,p1,remain,100-remain))
                ps = power(clean, band); pn = power(noise, band)
                snr_rows.append((case,name,label,10*np.log10(ps/pn) if ps > 0 and pn > 0 else float("nan"),np.sqrt(pn),cfg["noise_seed"]+ix))
            qerr = float(np.sqrt(np.mean((processed - readback.astype(float)/32767)**2)))
            pipeline_rows.append((case,name,len(x),FS,clips,int(np.count_nonzero(abs(processed)>1)),qerr,listen_gain))
            if case in ("a0001", "kauh_DP102"):
                fig, axes = plt.subplots(3,1,figsize=(10,8))
                n = min(len(x),2*FS); t = np.arange(n)/FS
                axes[0].plot(t,raw[:n],lw=.5,label="raw float32"); axes[0].plot(t,processed[:n],lw=.5,label="DSP")
                axes[0].set(xlabel="Thời gian (s)",ylabel="FS",title=f"{case} / {name} / {mode}"); axes[0].legend()
                for y,label in ((raw,"raw"),(processed,"DSP")):
                    ff,psd=signal.welch(y,FS,nperseg=4096,noverlap=2048)
                    axes[1].semilogx(ff[1:],10*np.log10(np.maximum(psd[1:],1e-20)),label=label)
                axes[1].set(xlim=(20,2000),xlabel="Tần số (Hz)",ylabel="PSD (dB FS²/Hz)"); axes[1].legend()
                ff,tt,z=signal.stft(processed,FS,nperseg=1024,noverlap=768)
                axes[2].pcolormesh(tt,ff,20*np.log10(np.maximum(abs(z),1e-8)),shading="auto",vmin=-100,vmax=-20)
                axes[2].set(ylim=(0,min(2000,source["native_nyquist_hz"])),xlabel="Thời gian (s)",ylabel="Tần số (Hz)")
                fig.tight_layout();fig.savefig(run/f"{prefix}_wave_psd_stft.png",dpi=300);plt.close(fig)
    write_csv(run/"band_energy.csv", ["case","branch","band","lo_hz","hi_hz_exclusive","native_nyquist_hz","source_power_pa_surrogate2","output_power_normalized_100hz","remaining_percent","lost_percent"], energy_rows)
    write_csv(run/"noise_snr.csv", ["case","branch","band","snr_db","noise_rms_fs","seed"], snr_rows)
    write_csv(run/"pipeline.csv", ["case","branch","samples","fs_hz","adc_clip_samples","dsp_overshoot_samples","pcm16_quant_error_rms_fs","listening_gain_only"], pipeline_rows)
    sweep = []
    tone = all_sources[0][1]
    for name in ("digital","analog"):
        for factor in cfg["noise_density_sweep_factors"]:
            clean, noise, _, _ = branch(tone, name, cfg, cfg["noise_seed"], factor)
            sweep.append((name,factor,10*np.log10(power(clean,BANDS["heart"])/power(noise,BANDS["heart"]))))
    write_csv(run/"noise_sensitivity.csv", ["branch","noise_density_factor","heart_snr_db"], sweep)
    fig, ax = plt.subplots(figsize=(9,4.5))
    f = np.geomspace(10, 2000, 500)
    for name, fc, poles in (("digital",60,()),("analog",20,(2,))):
        h = transfer(f,fc,poles); ref=transfer(np.array([100]),fc,poles)[0]
        ax.semilogx(f,20*np.log10(abs(h/ref)),label=name)
    ax.axvspan(20,60,alpha=.08); ax.set(xlabel="Tần số (Hz)",ylabel="dB so với 100 Hz",title="A/B: HPF mic + coupling giả định")
    ax.grid(True,which="both",alpha=.3); ax.legend(); fig.tight_layout(); fig.savefig(run/"ab_response.png",dpi=300); fig.savefig(run/"ab_response.pdf"); plt.close(fig)
    outputs = [{"path":p.name,"sha256":sha(p)} for p in sorted(run.iterdir()) if p.is_file()]
    manifest = {"run_id":run.name,"test_id":"AB_DSP01-04","started_utc":started.isoformat(),"evidence_level":"MODEL_SIM", "source_data_level":"SYNTHETIC_TEST + published WAV replay", "branch_model":"single first-order mic HPF per branch; analog coupling 2 Hz; no ADC HPF", "command":"py -3.10 simulation/python/ab_dsp/run.py", "tools":{"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__}, "inputs":[{"path":str(p),"sha256":sha(p)} for p in dict.fromkeys(inputs)], "parameters":cfg, "records":records, "band_method":"one-sided rectangular rFFT Parseval, [lo,hi), whole record including initial transient", "outputs":outputs,"outcome":{"status":"PASS","cases":len(all_sources),"tone_max_delta_db":max(abs(r[-1]) for r in tone_rows)}, "limitations":["WAV nguồn chưa có áp suất âm chuẩn; FS nguồn = Pa chỉ là surrogate.","PSD trắng và gain AFE/ADC là DESIGN_ASSUMPTION; chờ Codex-C và đo.","a0001 native Nyquist 1 kHz; KAUH native Nyquist 2 kHz; nội suy không tạo thông tin mới.","Các WAV KAUH đã qua chuỗi thu Littmann, không phải raw mic ICS/INMP."]}
    (run/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(run, "cases",len(all_sources),"tone_delta",manifest["outcome"]["tone_max_delta_db"])


if __name__ == "__main__":
    main()
