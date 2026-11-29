"""Budget và ANA_SIM01–07; dữ liệu gốc giữ trong run mới, không ghi đè."""
import argparse
import csv
import hashlib
import itertools
import json
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import scipy
from scipy.integrate import trapezoid

ROOT = Path(__file__).resolve().parents[3]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
EXE = Path("D:/Subject_ProjectClass/AnalogDesign/LTspice.exe")
sys.path.insert(0, str(ROOT / "simulation/ltspice/tools"))
from run import read_raw, read_text  # noqa: E402
import run as raw_reader

_read_text = read_text


def read_text(path):
    data = Path(path).read_bytes()
    if data[:2] == b'L\x00':
        return data.decode('utf-16-le').replace('\r\n', '\n')
    return _read_text(path)


raw_reader.read_text = read_text

BANDS = [(20, 60), (20, 500), (50, 2000)]
TONES = [20, 30, 40, 60, 100, 500, 1000, 2000]
GAINS = [1, 10, 20, 40]
FS = 16000
SENS = 10 ** (-38 / 20)
VFS = 3 / (2 * np.sqrt(2))
K = 1.380649e-23


def digest(path):
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def write_csv(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(columns)
        w.writerows(rows)


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def transfer(f, gain=10, cin=2.2e-6, cout=2.2e-6, rb=1e5, ra=6e4, cl=1e-8):
    s = 2j * np.pi * np.asarray(f)
    hi = rb / (rb + 180 + 1 / (s * cin))
    zbranch = ra + 1 / (s * cout)
    zload = 1 / (s * cl + 1 / zbranch)
    ho = zload / (100 + zload) * ra / zbranch
    aol = 1e5 / (1+s/(2*np.pi*100))
    feedback_r = 1e12 if gain==1 else gain*1000
    closed = aol/(1+aol/gain+50/feedback_r+50/(100+zload))
    hpf = s / (s + 2 * np.pi * .019 * FS / 1000)
    return closed * hi * ho, hpf


def a_weight(f):
    f2 = f * f
    return (12194**2 * f2**2 / ((f2+20.6**2) * np.sqrt((f2+107.7**2)*(f2+737.9**2))
            * (f2+12194**2))) ** 2 * 10**(2/10)


def budget(out):
    rows = []
    for spl, gain, freq, sens_db in itertools.product(range(30, 111, 5), GAINS, TONES, [-40, -38, -36]):
        pressure = 20e-6 * 10**(spl/20)
        # shortcut: HPF 20 Hz là sanity model mic, thay bằng curve của B khi tích hợp.
        mic = pressure * 10**(sens_db/20) * freq / np.hypot(freq, 20)
        h, hp = transfer(freq, gain)
        adc = mic * abs(h * hp)
        rows.append([spl, pressure, freq, sens_db, gain, mic, adc,
                     20*np.log10(VFS/adc), "FAIL" if adc>VFS else "PASS"])
    write_csv(out/"headroom.csv", ["spl_db_assumed", "pressure_pa_rms", "frequency_hz", "se_sensitivity_dbv_pa",
              "gain", "mic_vrms", "adc_vrms", "headroom_db", "adc_fullscale_status"], rows)
    f = np.unique(np.r_[np.geomspace(1, 1e5, 1600), TONES])
    h, hp = transfer(f)
    write_csv(out/"transfer.csv", ["frequency_hz", "afe_real_v_v", "afe_imag_v_v", "adc_hpf_real", "adc_hpf_imag",
              "electrical_db", "mic_hpf_db_assumed"], zip(f, h.real, h.imag, hp.real, hp.imag,
              20*np.log10(abs(h*hp)), 20*np.log10(f/np.hypot(f, 20))))
    tolerances=[]
    for ct, rt, rat, clt in itertools.product([.5, .8, 1.2], [.99,1.01], [.5,1,1.5], [.8,1.2]):
        ht, hpt=transfer(np.array([20,100,2000]), cin=2.2e-6*ct, cout=2.2e-6*ct,
                         rb=1e5*rt,ra=6e4*rat,cl=1e-8*clt)
        db=20*np.log10(abs(ht*hpt))
        tolerances.append([ct,rt,rat,clt,db[0]-db[1],db[2]-db[1],
                           "PASS" if db[0]-db[1]>=-1 and abs(db[2]-db[1])<=1 else "FAIL"])
    write_csv(out/"coupling_corners.csv", ["effective_c_factor", "r_factor", "adc_r_factor_assumed", "aa_c_factor",
              "db20_relative100", "db2000_relative100", "status"], tolerances)
    matching=[]
    for tol in [.01,.001]:
        for gain in GAINS:
            cm=[]
            for signs in itertools.product([-1,1],repeat=4):
                a,b,c,d=[1+tol*x for x in signs]
                k1=gain*b/a; k2=gain*d/c
                ap=(1+k1)*k2/(1+k2)
                cm.append(abs(ap-k1))
            matching.append([gain,tol,max(cm),20*np.log10(gain/max(cm))])
    write_csv(out/"a2_matching.csv", ["diff_gain", "individual_r_tolerance", "max_common_gain", "cmrr_db_resistor_only"],matching)
    noise=[]
    for gain, knee, adc_factor in itertools.product(GAINS,[0,100,1000],[1,3,10]):
        for lo,hi in BANDS:
            fn=np.geomspace(lo,hi,2001); s=2j*np.pi*fn
            h,hp=transfer(fn,gain); hi_in=1e5/(1e5+180+1/(s*2.2e-6))
            ho=h/(gain*hi_in); zsrc=180+1/(s*2.2e-6); zin=1/(1/1e5+1/zsrc)
            en2=(8.7e-9)**2*(1+knee/fn)
            rf=(gain-1)*1000; req=rf/gain if gain>1 else 0
            ref2=en2+4*K*298.15*5000/abs(1+s*5000*47e-6)**2
            psd={"opamp":en2*abs(gain*ho*hp)**2,
                 "feedback_r":4*K*298.15*req*abs(gain*ho*hp)**2,
                 "bias_r":4*K*298.15*1e5*abs(zsrc/(1e5+zsrc)*gain*ho*hp)**2,
                 "source_r_extra":4*K*298.15*180*abs(h*hp)**2,
                 "input_current":(3e-15)**2*abs(zin*gain*ho*hp)**2,
                 "reference_correlated":ref2*abs((1-gain*hi_in)*ho*hp)**2,
                 "aa_r":4*K*298.15*100*abs(hp)**2,
                 # shortcut: ADC PSD không có ở 16 kHz; sweep proxy, chờ A-B01.
                 "adc_proxy":np.ones_like(fn)*(adc_factor*VFS/10**(99/20))**2/20000}
            rms={k:np.sqrt(trapezoid(v,fn)) for k,v in psd.items()}
            for name,value in rms.items():
                noise.append([gain,knee,adc_factor,lo,hi,name,value*1e6,value/gain*1e6,"DESIGN_ASSUMPTION"])
            total=np.sqrt(sum(x*x for x in rms.values()))
            noise.append([gain,knee,adc_factor,lo,hi,"total_electronics",total*1e6,total/gain*1e6,"DESIGN_ASSUMPTION"])
            fa=np.geomspace(20,20000,12001)
            shape=1+knee/fa
            # SNR áp cho SE cũng là 74 dBA; shape chỉ là kịch bản, không suy ra PSD hãng.
            norm=(SENS*10**(-74/20))**2/trapezoid(shape*a_weight(fa),fa)
            mic=np.sqrt(trapezoid(norm*(1+knee/fn)*abs(h*hp)**2,fn))
            noise.append([gain,knee,adc_factor,lo,hi,"mic_scenario",mic*1e6,mic/gain*1e6,"DESIGN_ASSUMPTION"])
            noise.append([gain,knee,adc_factor,lo,hi,"electronics_mic_ratio",total/mic,total/mic,"DESIGN_ASSUMPTION"])
    write_csv(out/"noise_budget.csv", ["gain", "flicker_knee_hz_assumed", "adc_noise_factor_assumed", "band_lo_hz", "band_hi_hz",
              "contributor", "output_uvrms_or_ratio", "input_uvrms_or_ratio", "status"],noise)
    f1=plt.figure(figsize=(10,7)); ax=f1.subplots(2,1)
    for g in GAINS:
        hh,pp=transfer(f,g); ax[0].semilogx(f,20*np.log10(abs(hh*pp)),label=f"G={g}")
    ax[0].set(xlabel="Frequency (Hz)",ylabel="Electrical gain (dB)",xlim=(1,1e5));ax[0].legend()
    h,hp=transfer(f)
    ax[1].semilogx(f,20*np.log10(abs(h*hp)/(abs(transfer(100)[0]*transfer(100)[1]))),
                   color="C1", label="G = 10 · điện tử danh định")
    ax[1].set(xlabel="Frequency (Hz)",ylabel="Relative to 100 Hz (dB)",xlim=(10,3000),ylim=(-1.5,.2))
    ax[1].set_xticks([10, 20, 100, 1000], labels=["10", "20", "100", "1000"])
    ax[1].axhline(-1,color="r",ls="--",label="Tiêu chí tại 20 Hz: ≥ −1 dB")
    ax[1].axvline(20,color=".4",ls=":")
    ax[1].legend(loc="lower right")
    for a in ax:a.grid(True,which="both",alpha=.3)
    f1.suptitle("A1 electrical budget / MODEL_SIM / excludes microphone LF response")
    f1.tight_layout();f1.savefig(out/"budget.png",dpi=160);plt.close(f1)
    summary={"lf20_relative100_db":float(20*np.log10(abs(transfer(20)[0]*transfer(20)[1])/abs(transfer(100)[0]*transfer(100)[1]))),
             "corner_lf_worst_db":min(r[4] for r in tolerances),"adc_fullscale_vrms":VFS,
             "input_pole_hz":1/(2*np.pi*100180*2.2e-6),"adc_coupling_pole_hz_approx":1/(2*np.pi*60100*2.2e-6),
             "adc_internal_hpf_hz":.019*FS/1000,"aa_unloaded_hz":1/(2*np.pi*100*1e-8),
             "startup_reset_s":1024/(256*FS),"startup_valid_s":8960/FS,
             "fade20_s":48/20,"assumed_discard_s":3.5,
             "clipping_rows":sum(r[-1]=="FAIL" for r in rows)}
    dump(out/"budget_summary.json",summary)
    assert summary['lf20_relative100_db']>=-1
    assert summary['corner_lf_worst_db']>=-1
    assert abs(20*np.log10(10**(-32/20)/SENS)-6)<1e-12
    assert abs(20e-6*10**(94/20)-1)<.003
    assert summary['clipping_rows']>0
    assert 1/(2*FS*64) >= 1.5/(FS*256)
    return summary


def case(test, **kw):
    p=dict(GAIN=10,RF=9000,RG=1000,CIN=2.2e-6,COUT=2.2e-6,RB=100000,RA=60000,
           VCC=5,VMIC=.72,VOS=0,FREQ=1000,AMP=.001,CL=1e-8,RIPPLE=0,REFAMP=0,KIND=0)
    p.update(kw)
    return test,p


def cases():
    result=[]
    for v in [4.5,5,5.5]: result.append(case("ANA_SIM01",VCC=v))
    for g in GAINS: result.append(case("ANA_SIM02",GAIN=g,RF=max(.001,(g-1)*1000),RG=1e12 if g==1 else 1000))
    for g in [1,10,40]: result.append(case("ANA_SIM03",GAIN=g,RF=max(.001,(g-1)*1000),RG=1e12 if g==1 else 1000))
    for g,f in itertools.product(GAINS,TONES):
        result.append(case("ANA_SIM04",GAIN=g,RF=max(.001,(g-1)*1000),RG=1e12 if g==1 else 1000,FREQ=f))
    for g in GAINS:
        result.append(case("ANA_SIM04",GAIN=g,RF=max(.001,(g-1)*1000),RG=1e12 if g==1 else 1000,
                           AMP=np.sqrt(2)*20e-6*10**(110/20)*10**(-36/20)))
    result.append(case('ANA_SIM04',KIND=1))
    result.append(case('ANA_SIM04',KIND=2,AMP=0))
    for temp,ct,offset in itertools.product([-20,25,70],[.5,1.2],[-.0025,.0025]):
        result.append(case("ANA_SIM05",CIN=2.2e-6*ct,COUT=2.2e-6*ct,VOS=offset,TEMP=temp))
    for cl,ripple in itertools.product([1e-8,1e-7,1e-6],[0,.05]):
        result.append(case("ANA_SIM06",CL=cl,RIPPLE=ripple))
    result.append(case('ANA_SIM06',AMP=0,REFAMP=.001))
    for cl in [1e-8,1e-7,1e-6]:result.append(case('ANA_SIM06',CL=cl,KIND=3))
    for f in TONES: result.append(case("ANA_SIM07",FREQ=f))
    return result


def plot_settling(out, name, kind, time, signal, target, settle):
    fig, (full, zoom) = plt.subplots(2, 1, figsize=(10, 7), layout="constrained")
    description = "Phục hồi sau burst" if kind == 1 else "Nạp tụ khi cấp nguồn"
    fig.suptitle(f"{name} / MODEL_SIM / {description}")
    full.plot(time, signal)
    band = f"Dải ổn định: {target:g} V ± 10 mV"
    full.axhspan(target-.01, target+.01, color="tab:red", alpha=.2, label=band)
    full.set(xlabel="Thời gian (s)", ylabel="Đầu vào ADC AC (V)" if kind == 1 else "Ngõ ra op-amp (V)")
    full.legend(loc="lower left", bbox_to_anchor=(0, 1))
    zoom.plot(time, (signal-target)*1000)
    zoom.axhspan(-10, 10, color="tab:red", alpha=.2, label="Ngưỡng ±10 mV")
    for limit in (-10, 10):
        zoom.axhline(limit, color="tab:red", ls="--", lw=.8)
    zoom.axvline(settle, color=".3", ls=":", label=f"Mẫu cuối ngoài dải: {settle:.4f} s")
    window = time[-1]*.15
    zoom.set(xlabel="Thời gian (s)", ylabel="Sai lệch so với đích (mV)", ylim=(-35, 35),
             xlim=(max(0, settle-window), min(time[-1], settle+window)))
    zoom.legend(loc="lower left", bbox_to_anchor=(0, 1), ncols=2)
    for panel in (full, zoom):
        panel.grid(True, alpha=.3)
    fig.savefig(out/(name+'.png'), dpi=160)
    plt.close(fig)


def finish_case_axes(test, axes, parameters, overloads):
    a, b = axes
    if test == 'ANA_SIM01':
        for ax in axes:
            ax.set(xlabel="VCC (V)", xticks=[p['VCC'] for p in parameters])
    elif test == 'ANA_SIM05':
        labels = [f"{p['TEMP']:+g}\n{p['CIN']*1e6:g}\n{p['VOS']*1000:+g}" for p in parameters]
        for ax in axes:
            ax.set_xticks([collection.get_offsets()[0, 0] for collection in ax.collections], labels)
            ax.set_xlabel("Từ trên xuống: nhiệt độ (°C), Cin = Cout (µF), offset (mV)")
    elif test == 'ANA_SIM04':
        full_scale = .3*parameters[0]['VCC']
        for limit in (-full_scale, full_scale):
            a.axhline(limit, color=".3", ls=":", lw=1.3)
        b.axhline(full_scale, color=".3", ls=":", lw=1.3,
                  label="Full-scale danh định: 1,5 V đỉnh (VCC = 5 V)")
        for freq in sorted({freq for _, freq, _ in overloads}):
            at_freq = [(gain, peak) for gain, tone, peak in overloads if tone == freq]
            gains = ", ".join(str(gain) for gain, _ in at_freq)
            b.annotate(f"G = {gains} · 110 dB SPL · {freq:g} Hz",
                       (freq, max(peak for _, peak in at_freq)), (-10, 0), textcoords="offset points",
                       ha="right", va="center", fontsize=9)
        colors = [f'C{idx}' for idx in range(len(GAINS))]
        legend = [Line2D([], [], color=color, label=f"G={gain}") for gain, color in zip(GAINS, colors)]
        legend.extend([
            Line2D([], [], color=".25", marker="o", label="1 mV đỉnh tại mic · 20–2.000 Hz"),
            Line2D([], [], color=".25", ls="--", marker="D", label="110 dB SPL · 1 kHz · −36 dBV/Pa"),
        ])
        a.legend(handles=legend, loc="lower left", bbox_to_anchor=(0, 1), ncols=3, fontsize=9)
        b.legend(loc="lower left", bbox_to_anchor=(0, 1), fontsize=9)
        a.set_ylabel("Điện áp vào mô hình ADC\nso với 2,5 V (V)")
        b.set_ylabel("Đỉnh tuyệt đối (V)")
        b.set_xticks(TONES, [str(tone) for tone in TONES])
    elif test in ('ANA_SIM06', 'ANA_SIM07'):
        a.legend(loc='lower left', bbox_to_anchor=(0, 1), ncols=2 if test=='ANA_SIM06' else 4,
                 fontsize=8)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label",default="a1")
    parser.add_argument("--budget-only",action="store_true")
    parser.add_argument("--opamp",choices=['behavioral','vendor'],default='behavioral')
    args=parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+",args.label): parser.error("label không hợp lệ")
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out=MAIN/"runs"/f"{stamp}_ANA_SIM_{args.label}"
    out.mkdir(parents=True,exist_ok=False)
    manifest={"run_id":out.name,"test_id":"ANA_SIM01-07","evidence_level":"MODEL_SIM",
              "started_utc":datetime.now(timezone.utc).isoformat(),"command":[sys.executable,*sys.argv],
              "baseline_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
              "tools":{"python":sys.version,"numpy":np.__version__,"scipy":scipy.__version__,
                       "matplotlib":matplotlib.__version__},
              "opamp_model":args.opamp,
              "assumptions":["Mic LF 20 Hz first-order not a measured response", "ADC is loading+clip model; HPF applied in Python budget only",
                             "ADC noise PSD proxy not specified at Fs16k", "No switching regulator model; ripple is injected at 5 V"],
              "limitations":["No transistor-level ADC, RF/EMI, bench, acoustic validation, process corners or credible THD"],
              "inputs":[],"outcome":"BLOCKED","ltspice_commands":[]}
    results=[]; checks=[]; figures={};axes={};parameters={};overloads=[]
    try:
        sources=json.loads((ROOT/"docs/design/afe/sources.json").read_text(encoding="utf-8"))
        for row in sources:
            p=Path(row['absolute_path']); assert digest(p)['sha256']==row['sha256'],str(p)
            manifest['inputs'].append(row)
        source_dir=out/"source";source_dir.mkdir()
        for p in [Path(__file__), ROOT/"simulation/ltspice/analog/a1.cir",ROOT/"docs/design/afe/sources.json",
                  ROOT/"simulation/ltspice/tools/run.py",ROOT/"simulation/ltspice/analog/opamp_assumed.lib"]:
            manifest['inputs'].append(digest(p)); shutil.copy2(p,source_dir/("raw_reader.py" if p.name=='run.py' and p!=Path(__file__) else p.name))
        manifest['budget']=budget(out)
        if args.budget_only:
            manifest['outcome']='CONDITIONAL';return
        model=sources[-1];z=zipfile.ZipFile(model['absolute_path']);data=z.read(model['member'])
        assert hashlib.sha256(data).hexdigest()==model['member_sha256']
        (out/"MCP6021.txt").write_bytes(data)
        template=(ROOT/"simulation/ltspice/analog/a1.cir").read_text(encoding="ascii")
        if args.opamp=='behavioral':
            shutil.copy2(ROOT/'simulation/ltspice/analog/opamp_assumed.lib',out/'opamp_assumed.lib')
            template=template.replace('.include MCP6021.txt','.include opamp_assumed.lib').replace(' MCP6021',' AFE_ASSUMED')
        for idx,(test,p) in enumerate(cases(),1):
            name=f"{test}_{idx:03d}"
            cir=template
            for k,v in p.items():
                if k!='TEMP': cir=re.sub(rf"\b{k}=[^\s]+",f"{k}={v:.12g}",cir)
            if p['RIPPLE']==0:
                cir=cir.replace('V5 v5 0 SINE({VCC} {RIPPLE} 100000)','V5 v5 0 {VCC}')
            if p['REFAMP']==0:
                cir=cir.replace('Vref_error bias ref_out SINE(0 {REFAMP} 1000)','Vref_error bias ref_out 0')
            if p['AMP']==0:
                cir=cir.replace('Vsig sig 0 DC 0 AC 1 SINE(0 {AMP} {FREQ})','Vsig sig 0 DC 0 AC 1')
            if p['REFAMP']==0:
                cir=cir.replace('Vref_error bias ref_out SINE(0 {REFAMP} 1000)','Vref_error bias ref_out 0')
            if test in ['ANA_SIM01','ANA_SIM05']:
                analysis=f".temp {p.get('TEMP',25)}\n.tran 0 0.001 0 0.00001"
            elif test=='ANA_SIM03':analysis=".noise V(adc) Vsig dec 80 1 100k"
            elif test in ['ANA_SIM04','ANA_SIM06','ANA_SIM07']:
                duration=8/p['FREQ'] if test!='ANA_SIM06' else .003
                analysis=f".tran 0 {duration:.12g} 0 {min(1/p['FREQ']/120,1e-6) if test=='ANA_SIM06' else 1/p['FREQ']/120:.12g}"
            else:analysis=".ac dec 80 1 100k"
            if p['KIND']==1:
                cir=cir.replace('SINE(0 {AMP} {FREQ})','PWL(0 0 20m 0 20.01m 0.25 30m 0.25 30.01m 0 0.8 0)')
                analysis='.tran 0 0.8 0 0.0002'
            elif p['KIND']==2:
                cir=cir.replace('V5 v5 0 {VCC}','V5 v5 0 PWL(0 0.3 1m 0.3 2m 5)')
                analysis='.tran 0 3.5 0 0.001 startup'
            elif p['KIND']==3:
                cir=cir.replace('SINE(0 {AMP} {FREQ})','PULSE(0 .01 10u .1u .1u 100u 1m)')
                analysis='.tran 0 0.0001 0 0.0000001'
            if test=='ANA_SIM07':
                cir=cir.replace('Bmic mic0 0 V={VMIC}+V(sig)',
                     'Emic micac 0 LAPLACE {V(sig)}={s/(s+125.663706)}\nBmic mic0 0 V={VMIC}+V(micac)')
            cir=cir.replace('.ac dec 80 1 100k',analysis)
            path=out/(name+'.cir');path.write_text(cir,encoding='ascii')
            command=[str(EXE),'-b','-ascii',str(path)];manifest['ltspice_commands'].append(command)
            proc=subprocess.run(command,cwd=out,capture_output=True,timeout=55,creationflags=subprocess.CREATE_NO_WINDOW)
            (out/(name+'.console.txt')).write_bytes(proc.stdout+proc.stderr)
            log=read_text(path.with_suffix('.log'))
            manifest['tools']['ltspice']=log.splitlines()[0]
            if proc.returncode or re.search(r'^Error|Fatal|Time step too small',log,re.M|re.I):
                raise RuntimeError(f"{name}: LTspice error; preserved run {out}")
            names,d=read_raw(path.with_suffix('.raw'));x=d[:,0].real
            if np.iscomplexobj(d):
                columns=[names[0]]+[n+s for n in names[1:] for s in ['_real','_imag']]
                vals=np.column_stack([x]+[v for j in range(1,len(names)) for v in [d[:,j].real,d[:,j].imag]])
            else:columns=names;vals=d
            write_csv(out/(name+'.csv'),columns,vals)
            def metric(key,value,unit,limit='',status='CONDITIONAL'):
                results.append([test,name,key,float(value),unit,limit,status,path.with_suffix('.raw').name])
            def v(n):return d[:,names.index('V('+n+')')].real
            if test not in figures:
                fig,axs=plt.subplots(2,1,figsize=(10,7));figures[test]=fig;axes[test]=axs
                fig.suptitle(test+' / MODEL_SIM / A1 '+args.opamp+' op-amp + behavioral ADC')
            parameters.setdefault(test, []).append(p)
            a,b=axes[test]
            if test in ['ANA_SIM01','ANA_SIM05']:
                for n in ['bias','inp','out','adc']:
                    value=v(n)[-1];margin=min(value-.3,p['VCC']-.3-value)
                    metric(n+'_dc',value,'V','0.3..VCC-0.3 (design margin)','PASS' if margin>=0 else 'FAIL')
                case_x = p['VCC'] if test=='ANA_SIM01' else idx
                a.scatter(case_x,v('out')[-1],s=18,c='C0');b.scatter(case_x,v('bias')[-1],s=18,c='C0')
                a.set(ylabel='Output DC (V)');b.set(ylabel='Bias DC (V)')
                if test=='ANA_SIM05':b.set_ylim(2.45,2.55)
            elif test=='ANA_SIM02':
                h=d[:,names.index('V(adc)')]
                expected=transfer(x,p['GAIN'])[0]
                error=max(abs(h-expected)/abs(expected))
                # Python coi VBIAS lý tưởng; buffer hữu hạn gây sai khác <0,1%.
                checks.append([name,'analytic_ac_relative_error',error,.001,'PASS' if error<.001 else 'FAIL'])
                for target in [20,100,2000]:metric(f'gain_{target}hz',abs(np.interp(target,x,h.real)+1j*np.interp(target,x,h.imag)),'V/V')
                db=20*np.log10(abs(h));ref_db=np.interp(1000,x,db)
                low=x<1000
                metric('lf_3db_hz',np.interp(ref_db-3,db[low],x[low]),'Hz',status='MODEL_SIM')
                high=x>1000
                if db[-1]>ref_db-3:
                    metric('hf_3db_lower_bound',x[-1],'Hz','corner beyond sweep 100kHz')
                else:
                    metric('hf_3db_hz',np.interp(ref_db-3,db[high][::-1],x[high][::-1]),'Hz',status='MODEL_SIM')
                lf=np.interp(20,x,db)-np.interp(100,x,db)
                variation=np.ptp(db[(x>=100)&(x<=2000)])
                metric('lf20_relative100',lf,'dB','>=-1','PASS' if lf>=-1 else 'FAIL')
                metric('passband_100_2000_variation',variation,'dB','<=1','PASS' if variation<=1 else 'FAIL')
                a.semilogx(x,20*np.log10(abs(h)),label=f"G={p['GAIN']}");b.semilogx(x,np.angle(h,deg=True))
                a.set(xlabel='Frequency (Hz)',ylabel='Gain (dB)');b.set(xlabel='Frequency (Hz)',ylabel='Phase (deg)');a.legend()
            elif test=='ANA_SIM03':
                j=next(j for j,n in enumerate(names) if 'onoise' in n.lower())
                density=d[:,j].real
                for lo,hi in BANDS:
                    f=np.geomspace(lo,hi,2001);value=np.sqrt(trapezoid(np.interp(f,x,density)**2,f))
                    metric(f'noise_{lo}_{hi}_out',value*1e6,'uVrms',status='MODEL_SIM')
                    metric(f'noise_{lo}_{hi}_input',value/p['GAIN']*1e6,'uVrms',status='MODEL_SIM')
                    with (out/'noise_budget.csv').open(encoding='utf-8') as fbudget:
                        nr=list(csv.DictReader(fbudget))
                    nr=[r for r in nr if int(r['gain'])==p['GAIN'] and int(r['flicker_knee_hz_assumed'])==0
                        and int(r['adc_noise_factor_assumed'])==1 and int(r['band_lo_hz'])==lo and int(r['band_hi_hz'])==hi]
                    total=next(float(r['output_uvrms_or_ratio']) for r in nr if r['contributor']=='total_electronics')
                    adc=next(float(r['output_uvrms_or_ratio']) for r in nr if r['contributor']=='adc_proxy')
                    expected=np.sqrt(total**2-adc**2)*1e-6
                    error=abs(value/expected-1)
                    checks.append([name,f'white_noise_crosscheck_{lo}_{hi}',error,.02,'PASS' if error<.02 else 'FAIL'])
                a.loglog(x,density*1e9,label=f"G={p['GAIN']}");b.loglog(x,density/p['GAIN']*1e9)
                a.set(xlabel='Frequency (Hz)',ylabel='Output noise (nV/sqrtHz)');b.set(xlabel='Frequency (Hz)',ylabel='Input noise (nV/sqrtHz)');a.legend()
            else:
                y=v('adc')-p['VCC']/2
                end=x>max(x[-1]-.002,0) if test=='ANA_SIM06' else x>6/p['FREQ']
                if p['KIND'] in [1,2]:end=x>x[-1]-.01
                if p['KIND']==3:end=x>90e-6
                peak=max(abs(y[end]));clip=np.mean(abs(y[end])>.3*p['VCC'])
                metric('adc_peak',peak,'Vpk',f"<={.3*p['VCC']}",'PASS' if clip==0 else 'FAIL')
                metric('clipped_fraction',clip,'ratio','0','PASS' if clip==0 else 'FAIL')
                metric('out_min',min(v('out')),'V');metric('out_max',max(v('out')),'V')
                if p['KIND'] in [1,2]:
                    target=0 if p['KIND']==1 else 2.5
                    signal=y if p['KIND']==1 else v('out')
                    bad=np.flatnonzero(abs(signal-target)>.01)
                    settle=x[bad[-1]] if len(bad) else 0
                    metric('settle_10mv_absolute_time',settle,'s','<3.5','PASS' if settle<3.5-.01 else 'FAIL')
                if test=='ANA_SIM06':
                    ripple=np.ptp(y[end]);metric('ripple_plus_signal_pp',ripple,'Vpp')
                    if p['KIND']==3:
                        key='ANA_SIM06_step'
                        if key not in figures:
                            fig,axs=plt.subplots(2,1,figsize=(10,7));figures[key]=fig;axes[key]=axs
                            fig.suptitle('ANA_SIM06 / MODEL_SIM / assumed op-amp load step')
                        aa,bb=axes[key]
                        aa.plot(x*1e6,y,label=f"C={p['CL']:.0e} F")
                        bb.plot(x*1e6,v('out')-v('bias'))
                        aa.set(xlabel='Time (us)',ylabel='ADC AC (V)');bb.set(xlabel='Time (us)',ylabel='Op-amp AC (V)');aa.legend()
                    else:
                        capacitance = f"{p['CL']*1e9:g} nF" if p['CL']<1e-6 else f"{p['CL']*1e6:g} µF"
                        a.plot(x*1000,y,label=f"C={capacitance} · nguồn {p['RIPPLE']*1000:g} mVpk · Vref {p['REFAMP']*1000:g} mVpk")
                        b.plot(x*1000,v('out')-v('bias'))
                    a.set(xlabel='Time (ms)',ylabel='ADC AC (V)');b.set(xlabel='Time (ms)',ylabel='Op-amp AC (V)')
                else:
                    if p['KIND'] in [1,2]:
                        plot_settling(out, name, p['KIND'], x, signal, target, settle)
                    elif test=='ANA_SIM04':
                        color = f"C{GAINS.index(p['GAIN'])}"
                        overload = p['AMP'] != .001
                        a.plot(x*p['FREQ'],y,color=color,ls='--' if overload else '-',
                               alpha=.9 if overload else .45)
                        marker_size = 64 - 12*GAINS.index(p['GAIN']) if overload else 15
                        b.scatter(p['FREQ'],peak,s=marker_size,color=color,
                                  marker='D' if overload else 'o')
                        if overload and peak > .3*p['VCC']:
                            overloads.append((p['GAIN'], p['FREQ'], peak))
                    else:
                        a.plot(x*p['FREQ'],y,alpha=.5,label=f"{p['FREQ']} Hz, G{p['GAIN']}")
                        b.scatter(p['FREQ'],peak,s=12)
                    a.set(xlabel='Cycles',ylabel='ADC AC (V)')
                    b.set(xlabel='Tone frequency (Hz)',ylabel='Peak (V)');b.set_xscale('log')
                    if test=='ANA_SIM07':
                        ts=np.arange(0,x[-1],1/FS);sample=np.interp(ts,x,y)
                        # shortcut: clip/24-bit scale only; ADC decimator and I2S are not simulated.
                        code=np.clip(np.rint(sample/1.5*2**23),-2**23,2**23-1).astype(np.int32)
                        write_csv(out/(name+'_adc24.csv'),['time_s','adc_ac_v','signed24_code'],zip(ts,sample,code))
                        dump(out/(name+'_timing.json'),{'fs_hz':FS,'mclk_hz':FS*256,'bclk_hz':FS*64,
                             'format':'Philips I2S 24 significant bits / 32-bit slot / stereo',
                             'adc_hpf_applied':False,'mic_lf_applied':True,'quantization_only':True})
            print(name+' OK',flush=True)
        for test,fig in figures.items():
            finish_case_axes(test, axes[test], parameters.get(test, ()), overloads)
            for a in axes[test]:a.grid(True,which='both',alpha=.3)
            fig.tight_layout();fig.savefig(out/(test+'.png'),dpi=160);plt.close(fig)
        manifest['outcome']='CONDITIONAL' if all(r[-1]=='PASS' for r in checks) else 'FAIL'
    except Exception as exc:
        manifest['error']=str(exc)
        raise
    finally:
        write_csv(out/'metrics.csv',['test_id','case','metric','value','unit','limit','status','source_file'],results)
        write_csv(out/'checks.csv',['case','metric','actual','limit','status'],checks)
        dump(out/'cases.json',cases())
        manifest['finished_utc']=datetime.now(timezone.utc).isoformat()
        manifest['outputs']=[digest(p) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='manifest.json']
        dump(out/'manifest.json',manifest)
        print('RUN '+str(out)+' '+manifest['outcome'],flush=True)


if __name__=='__main__':
    main()
