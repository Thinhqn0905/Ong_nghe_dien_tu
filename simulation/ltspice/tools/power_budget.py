"""D23–D25: tính ngân sách, đọc lại raw Rev.B; không chạy lại LTspice."""
import argparse
import itertools
import json
import math
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from run import MAIN, ROOT, csv_write, read_raw, read_measures, sha
from revb import power_metrics
import matplotlib.pyplot as plt
import numpy as np
import pymupdf

OLD = MAIN / 'runs/20261128T125736Z_SIM05_revb'
RT, RB, CF = 120000., 47000., 100e-9
K = RB / (RT + RB)
RTH = RT * RB / (RT + RB)
TAU = RTH * CF
TAU_MAX = TAU * 1.01 * 1.2  # C ±20% là giả định kế thừa Rev.B.


def current_limit(vin, ta, tj=125., vout=3.3, reserve=1., theta=184.):
    if vin <= vout or theta <= 0 or not 0 < reserve <= 1:
        raise ValueError('Đầu vào nhiệt không hợp lệ')
    return max(0., min(.6, ((tj-ta)/theta*reserve-vin*80e-6)/(vin-vout)))


def charge_error(vbat, cs, rate, cf=CF):
    if cs < 0 or rate <= 0 or cf <= 0:
        raise ValueError('Đầu vào lấy mẫu không hợp lệ')
    q = cf/(cf+cs)
    a = math.exp(-1/(rate*RTH*cf))
    return vbat*(1-q)/(1-a*q)


def adc_budget(vbat):
    errors = [vbat*((RB*b/(RT*a+RB*b))/K-1)
              for a, b in itertools.product((.99, 1.01), repeat=2)]
    over, under = max(errors), -min(errors)
    adc, leak = .01/K, 50e-9*RT*1.01
    startup = vbat*math.exp(-.02/TAU_MAX)
    return [vbat, over, under, vbat*(1-K)*.01*math.sqrt(2), adc, leak,
            vbat*math.exp(-.02/TAU), startup, over+adc+leak,
            max(over, under)+adc+leak+startup]


def self_check():
    assert abs(K-47/167) < 1e-15 and abs(TAU-.003377245508982036) < 1e-15
    assert abs(adc_budget(4.)[1]-.05773741504781427) < 1e-12
    assert adc_budget(4.)[-1] > .1 and adc_budget(4.)[-2] < .1
    assert current_limit(3.8, 25) == .6
    assert current_limit(4.95, 45, vout=3.135, reserve=.8) < .2
    assert current_limit(4.95, 45) < current_limit(4.8, 45)
    assert charge_error(4, 0, 100) == 0
    assert charge_error(4, 20e-12, 1000) > charge_error(4, 20e-12, 100)
    # Đối chứng truy hồi nạp/xả với nghiệm xác lập của charge sharing.
    cf, cs, rate, vbat = 80e-9, 100e-12, 1000, 4.
    q, a, voltage = cf/(cf+cs), math.exp(-1/(rate*RTH*cf)), vbat
    for _ in range(1000):
        voltage = q*(vbat+(voltage-vbat)*a)
    assert abs(vbat-voltage-charge_error(vbat, cs, rate, cf)) < 1e-12
    for bad in ((3.0, 25),):
        try:
            current_limit(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError('Phải từ chối VIN <= VOUT')


def run():
    self_check()
    now = datetime.now(timezone.utc)
    out = MAIN/'runs'/(now.strftime('%Y%m%dT%H%M%SZ')+'_SIM05_power_budget')
    out.mkdir(exist_ok=False)
    sources = [Path(__file__), Path(__file__).with_name('run.py'),
               Path(__file__).with_name('revb.py'), ROOT/'decisions/DECISIONS.md',
               ROOT/'flow/wave3/power-budget.md', ROOT/'flow/wave3/WAVE3_BRIEF.md',
               ROOT/'docs/02_output_contract.md', ROOT/'Instruction/Evidence_Integrity.md',
               ROOT/'reports/handoff/wave3_power-reset.md', OLD/'manifest.json']
    pages = {'AP2112.pdf': [3, 8], 'ESP32-S3.pdf': [65, 66, 67, 68],
             'ESP32-S3_TRM.pdf': [1467, 1468, 1469, 1470, 1471], 'E91NA0426.pdf': [1]}
    manifest = dict(run_id=out.name, test_id='SIM05', case='power_budget',
        evidence_level=['DERIVED', 'CIRCUIT_SIM'], started_utc=now.isoformat(),
        command=[sys.executable, *sys.argv],
        source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        tool={'python':sys.version,'numpy':np.__version__,
              'matplotlib':__import__('matplotlib').__version__, 'pymupdf':pymupdf.VersionBind,
              'ltspice':'NOT_RUN; đọc raw LTspice 24.0.12 của Rev.B'},
        parameters={'r_top_ohm':RT,'r_bottom_ohm':RB,'r_tolerance_fraction':.01,
                    'c_filter_f':CF,'c_tolerance_fraction_assumed':.2,'wait_s':.02,
                    'theta_ja_degC_per_W':184,'tj_target_degC':125,'tj_absolute_degC':150,
                    'iq_assumed_A':80e-6,'vout_conservative_V':3.135,'power_reserve_fraction':.2,
                    'fresh_ocv_assumed_V':4.95},
        assumptions=['Csample là sweep giả định, không phải thông số Espressif.',
                     '50 nA là rò digital pad ở 25°C, không bảo đảm rò ADC trên toàn nhiệt độ.',
                     '4.95 V là max khảo sát Rev.B, không phải giới hạn pack được hãng bảo đảm.',
                     'Source commit là parent; snapshot/hash nhận diện script lúc chạy.'],
        limitations=['BLOCKED bảo đảm tổng sai số <=0.1V: thiếu ADC acquisition, nhiệt độ, PCB và profile tải.',
                     'BLOCKED nghiệm thu nhiệt PCB: theta và IQ tại tải chưa đo; không có thermal transient.',
                     'Không chạy LTspice mới, firmware hoặc bench. Giữ nguyên bảy FAIL Rev.B.'],
        outcome='BLOCKED', inputs=[], outputs=[])
    metrics = []
    def metric(name, case, value, unit, limit, status, source, level='DERIVED'):
        metrics.append([name,case,value,unit,limit,status,source,level])
    try:
        old_manifest = json.loads((OLD/'manifest.json').read_text(encoding='utf-8'))
        old_records = {Path(r['path']).name:r['sha256'] for r in old_manifest['outputs']}
        def old_file(name):
            p = OLD/name
            assert sha(p)['sha256'] == old_records[name], f'Hash Rev.B sai: {p}'
            sources.append(p)
            return p
        summary = json.loads(old_file('summary.json').read_text(encoding='utf-8'))
        old_file('cases.json')
        selected = [c for c in summary if c['metrics']['case_classification']['status']=='FAIL_IN_ENVELOPE']
        assert [c['case'] for c in selected] == ['case179','case219','case221','case233','case235','case261','case262']
        thermal_rows = []
        for c in selected:
            case = c['case']
            for ext in ('.raw','.log','.cir'):
                p = old_file(case+ext)
                shutil.copy2(p,out/p.name)
            names, a = read_raw(out/(case+'.raw'))
            recalc = {r[0]:(r[1],r[4]) for r in power_metrics(c,names,a)}
            for name, saved in c['metrics'].items():
                assert abs(saved['value']-recalc[name][0]) <= 1e-12 and saved['status']==recalc[name][1]
            log = read_measures(out/(case+'.log'), ['rail_min','rail_max','vin_min','p_loss'])
            assert abs(log['vin_min']-recalc['vin_loaded_min'][0]) <= 5e-5
            assert abs(log['p_loss']-recalc['ldo_loss_average'][0]) <= 5e-5
            vin, vo, loss, tj = [recalc[n][0] for n in ('vin_loaded_min','rail_min','ldo_loss_average','tj_estimate')]
            limit40 = current_limit(vin,40,vout=vo)
            assert c['IHI'] > limit40 and tj > 125
            thermal_rows.append([case,c['OCV'],vin,vo,c['IHI'],loss,tj,125-tj,150-tj,
                                 limit40,current_limit(vin,45,vout=3.135,reserve=.8),'FAIL_IN_ENVELOPE'])
            metric('tj_recomputed',case,tj,'degC','<=125; absolute 150','FAIL',case+'.raw')
        shutil.copy2(old_file('ap2112_revb.lib'), out/'ap2112_revb.lib')
        csv_write(out/'revb_seven_failures.csv',
                  ['case','ocv_V','vin_loaded_V','vout_V','iout_A','loss_W','tj_TA40_degC',
                   'margin_to_125_degC','margin_to_150_degC','limit_TA40_actual_vout_A',
                   'recommended_TA45_A','original_status'],thermal_rows)
        thermal = [[vin,ta,current_limit(vin,ta),current_limit(vin,ta,tj=150),
                    current_limit(vin,ta,vout=3.135,reserve=.8)]
                   for vin,ta in itertools.product([round(3.8+i*.1,1) for i in range(11)]+[4.95],(25,35,45))]
        csv_write(out/'thermal_limits.csv',
                  ['vin_V','ta_degC','limit_target125_A','reference_absolute150_A','recommended_A'],thermal)
        adc = [adc_budget(v) for v in (3.9,4.)]
        csv_write(out/'adc_budget.csv', ['vbat_V','resistor_over_V','resistor_under_V',
                  'resistor_RSS_tolerance_V','adc_cal_V','pad_leak_sensitivity_V','startup_nominal20ms_V',
                  'startup_corner20ms_V','known_static_over_V','known_absolute20ms_bound_V'],adc)
        for r in adc:
            metric('known_absolute20ms_bound',str(r[0]),r[-1],'V','<=0.1','FAIL','adc_budget.csv')
            metric('full_adc_error',str(r[0]),None,'V','<=0.1','BLOCKED','source_excerpts.txt')
        charge = [[cs,rate,4*cs/(CF+cs),charge_error(4,cs,rate),charge_error(4,cs,rate,80e-9)]
                  for cs,rate in itertools.product((1e-12,5e-12,10e-12,20e-12,100e-12),(10,100,1000))]
        csv_write(out/'charge_sharing_sensitivity.csv',
                  ['assumed_effective_cs_F','rate_Hz','single_charge_V','periodic_nominal_V','periodic_Cmin_V'],charge)
        temperatures = [[v,delta,ppm,2*(1-K)*ppm*1e-6*delta*v]
                        for v,delta,ppm in itertools.product((3.9,4.),(20,40),(25,50,100))]
        csv_write(out/'resistor_temperature_sensitivity.csv',
                  ['vbat_V','delta_T_degC','assumed_each_TCR_ppm_per_degC','opposed_drift_V'],temperatures)
        # Nghiệm RC xung lặp: sai lệch lớn nhất ngay đầu xung, không cộng sag lần nữa.
        sag = []
        for resistance, step in itertools.product((.55,1.,3.1),(.15,.35,.45)):
            amplitude = resistance*step
            ah, al = math.exp(-.002/TAU), math.exp(-.008/TAU)
            lag_start = amplitude*(1-al)/(1-ah*al)
            sag.append([resistance,step,amplitude,lag_start,lag_start*ah,
                        amplitude*math.exp(-.002/TAU),amplitude*math.exp(-.020/TAU)])
        csv_write(out/'pulse_sag.csv', ['source_R_ohm','load_step_A','vin_sag_V',
                  'periodic_overread_start_V','periodic_overread_end2ms_V',
                  'isolated_overread_2ms_V','isolated_overread_20ms_V'],sag)
        # Một xung Rev.B còn trong envelope để đối chiếu RC với circuit simulation.
        pulse = next(c for c in summary if c['kind']=='pulse' and c['OCV']==4.5
                     and c['RI']==.45 and c['IHI']==.5)
        for ext in ('.raw','.log','.cir'):
            p=old_file(pulse['case']+ext)
            shutil.copy2(p,out/p.name)
        names,a=read_raw(out/(pulse['case']+'.raw'))
        t=a[:,0]; vin=a[:,names.index('V(in)')]; adc_v=a[:,names.index('V(adc)')]/K
        mask=t>=.020
        metric('rc_pulse_overread',pulse['case'],float(max((adc_v-vin)[mask])),
               'V','recorded; no SAR','RECORDED',pulse['case']+'.raw','CIRCUIT_SIM')
        metric('rc_pulse_vin_min',pulse['case'],float(min(vin[mask])),
               'V','>=3.8','RECORDED',pulse['case']+'.raw','CIRCUIT_SIM')
        snapshots=out/'source'; snapshots.mkdir()
        excerpts=[]
        for name, numbers in pages.items():
            p=MAIN/'references/datasheets'/name
            assert p.read_bytes().startswith(b'%PDF')
            sources.append(p)
            d=pymupdf.open(p)
            for number in numbers:
                excerpts.append(f'\n=== {name} trang {number} ===\n'+d[number-1].get_text())
            d.close()
        (out/'source_excerpts.txt').write_text(''.join(excerpts),encoding='utf-8')
        for p in sources:
            if p.suffix=='.py': shutil.copy2(p,snapshots/p.name)
        manifest['inputs']=[sha(p) for p in sources]
        manifest['original_run']=str(OLD)
        manifest['source_pages']=pages
        manifest['self_check']='PASS: công thức, truy hồi charge, 7 raw/log và status Rev.B'
        x=np.linspace(0,.04,801)
        csv_write(out/'settling.csv',['time_s','nominal_error_at4V_V','corner_error_at4V_V'],
                  zip(x,4*np.exp(-x/TAU),4*np.exp(-x/TAU_MAX)))
        fig,axs=plt.subplots(1,2,figsize=(11,4.4))
        for ta in (25,35,45):
            rows=[r for r in thermal if r[1]==ta]
            axs[0].plot([r[0] for r in rows],[r[4]*1000 for r in rows],marker='.',label=f'TA {ta} °C')
        axs[0].set(xlabel='VIN tại LDO (V)',ylabel='IOUT liên tục đề xuất (mA)',
                   title='DERIVED: Tj ≤125 °C, θJA=184 °C/W\nVOUT=3,135 V; dự phòng 20% công suất')
        axs[0].legend();axs[0].grid(alpha=.3)
        axs[1].bar([r[0].replace('case','') for r in thermal_rows],[r[6] for r in thermal_rows])
        for temp,color in ((125,'orange'),(150,'red')): axs[1].axhline(temp,color=color,label=f'{temp} °C')
        axs[1].set(xlabel='Case Rev.B — giữ nguyên FAIL',ylabel='Tj ước tính (°C)',title='7 FAIL, TA=40 °C\nPavg từ raw CIRCUIT_SIM; nhiệt DERIVED')
        axs[1].legend();fig.tight_layout()
        fig.savefig(out/'thermal_limits.png',dpi=300);fig.savefig(out/'thermal_limits.pdf');plt.close(fig)
        fig,axs=plt.subplots(1,2,figsize=(11,4.4))
        axs[0].semilogy(x*1000,4*np.exp(-x/TAU)*1000,label='R/C nominal')
        axs[0].semilogy(x*1000,4*np.exp(-x/TAU_MAX)*1000,label='R +1%, C +20%')
        axs[0].axvline(20,color='gray',linestyle='--');axs[0].legend();axs[0].grid(alpha=.3)
        axs[0].set(xlabel='Thời gian sau bước nguồn (ms)',ylabel='Sai lệch quy về VIN (mV)',
                   title='DERIVED: khởi động VIN=4,0 V\nKhông gồm ADC SAR, rò hoặc nhiệt')
        axs[1].plot(t[mask]*1000,vin[mask],label='VIN thực, model Rev.B')
        axs[1].plot(t[mask]*1000,adc_v[mask],label='VADC/k, chưa có SAR')
        axs[1].set(xlabel='Thời gian (ms)',ylabel='Điện áp (V)',
                   title=f'CIRCUIT_SIM {pulse["case"]}: 50→500 mA\nOCV 4,5 V; Rnguồn 0,55 Ω')
        axs[1].legend();axs[1].grid(alpha=.3);fig.tight_layout()
        fig.savefig(out/'adc_settling_sag.png',dpi=300);fig.savefig(out/'adc_settling_sag.pdf');plt.close(fig)
        for name in ('thermal_limits','adc_settling_sag'):
            with pymupdf.open(out/(name+'.pdf')) as document:
                assert len(document)==1
                document[0].get_pixmap(dpi=150).save(out/(name+'_pdf_render.png'))
        manifest['outcome']='COMPLETED_WITH_OPEN_ITEMS'
    except Exception as error:
        manifest['error']=f'{type(error).__name__}: {error}'
        raise
    finally:
        csv_write(out/'metrics.csv',['metric','case','value','unit','limit','status','source_file','evidence_level'],metrics)
        manifest['finished_utc']=datetime.now(timezone.utc).isoformat()
        manifest['outputs']=[sha(p) for p in sorted(out.rglob('*')) if p.is_file()]
        (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        print(out,manifest['outcome'],flush=True)
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-check',action='store_true')
    args=parser.parse_args()
    if args.self_check:
        self_check(); print('SELF_CHECK PASS')
    else:
        run()
