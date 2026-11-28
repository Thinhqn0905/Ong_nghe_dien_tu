"""SIM02/SIM05 Rev.B; tái sử dụng parser và quy cách artifact Wave 1."""
import argparse
import itertools
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import matplotlib
import scipy
import matplotlib.pyplot as plt
from scipy.optimize import brentq

from run import BASE, ROOT, MAIN, EXE, csv_write, read_raw, read_measures, read_text, sha


def edges(t, y, rising=True):
    ix = np.flatnonzero((y[:-1] <= 0) & (y[1:] > 0) if rising else
                        (y[:-1] >= 0) & (y[1:] < 0))
    return t[ix] - y[ix] * (t[ix+1]-t[ix]) / (y[ix+1]-y[ix])


def pwl(points):
    assert all(b[0] > a[0] for a, b in zip(points, points[1:]))
    return 'PWL(' + ' '.join(f'{t:.12g} {v:.12g}' for t, v in points) + ')'


def reset_cases():
    result = []
    # Eight paired corners, not an exhaustive Cartesian tolerance proof.
    for ramp, (vt, td, rc) in itertools.product((.0001, .001, .01, .05, .1, .5),
            itertools.product((3.08*.98, 3.08*1.02), (.13, .27), (-1, 1))):
        result.append(dict(kind='ramp', ramp=ramp, VT=vt, TD=td,
                           HYS=.009 if rc < 0 else .015, TP=30e-6 if rc < 0 else 50e-6,
                           RVAL=10000*(1+.01*rc), CVAL=1e-9*(1+.2*rc),
                           CRC=1e-6*(1+.2*rc), STOP=ramp+.32, STEP=20e-6))
    for kind in ('nonlinear', 'power_cycle', 'brownout', 'load_dip', 'short_glitch',
                 'noise_hysteresis', 'noise_crossing', 'manual', 'large_en_cap'):
        for corner in (-1, 0, 1):
            result.append(dict(kind=kind, ramp=.001, VT=3.08*(1+.02*corner),
                               TD=.2+.07*corner, HYS=.012+.003*corner,
                               TP=(30+20*max(corner, 0))*1e-6,
                               RVAL=10000*(1+.01*corner), CVAL=(1e-6 if kind=='large_en_cap' else 1e-9)*(1+.2*corner),
                               CRC=1e-6*(1+.2*corner), STOP=.85, STEP=2e-6 if kind in ('load_dip','short_glitch') else 20e-6))
    return result


def reset_stimulus(p):
    k = p['kind']
    points = [(0, 0), (p['ramp'], 3.3)]
    button = '0'
    if k == 'nonlinear':
        points = [(0,0),(.001,2.9),(.05,2.9),(.12,3.02),(.2,3.02),(.3,3.3)]
    elif k in ('power_cycle','brownout','load_dip','short_glitch','large_en_cap'):
        depth = 0 if k == 'power_cycle' else 2.9
        width = 5e-6 if k == 'short_glitch' else .0002 if k == 'load_dip' else .02
        points += [(.4,3.3),(.400001,depth),(.400001+width,depth),(.400002+width,3.3)]
    elif k in ('noise_hysteresis','noise_crossing'):
        mid = p['VT']*(1+p['HYS']/2)
        amp = p['VT']*p['HYS']*(.2 if k=='noise_hysteresis' else 2)
        points += [(.4,3.3)]
        points += [(.401+i*.0005, mid+amp*(-1 if i%2==0 else 1)) for i in range(40)]
        points += [(.422,3.3)]
    elif k == 'manual':
        button = pwl([(0,0),(.4,0),(.400001,1),(.405,1),(.405001,0)])
    return pwl(points), button


def reset_metrics(p, names, a):
    t = a[:,0]
    rail, en, rc, ready = (a[:,names.index(n)] for n in ('V(vdd)','V(en)','V(rc)','V(ready)'))
    rows = []
    def add(n,v,u,limit,status): rows.append((n,float(v),u,limit,status))
    valid = edges(t,rail-3.0)
    for label, y in [('supervisor', en), ('rc_only', rc)]:
        releases = edges(t, y-.25*rail)
        releases = releases[releases>1e-9]
        if label == 'supervisor':
            releases = releases[np.interp(releases,t,rail)>=.7]
        first = releases[0] if len(releases) else np.nan
        margin = first-valid[0] if len(valid) else np.nan
        add(label+'_startup_margin',margin,'s','>=50e-6','PASS' if margin>=50e-6 else 'FAIL')
        if label == 'supervisor':
            margins=[r-valid[valid<=r][-1] if np.any(valid<=r) else -1 for r in releases]
            add('all_release_stabilization_min',min(margins),'s','>=50e-6',
                'PASS' if min(margins)>=50e-6 else 'FAIL')
    released = edges(t,ready-.5)
    asserted = edges(t,ready-.5,False)
    add('release_count',len(released),'count','see scenario','RECORDED')
    add('assert_count',len(asserted),'count','see scenario','RECORDED')
    k = p['kind']
    expected = 2 if k in ('power_cycle','brownout','load_dip','large_en_cap','noise_crossing') else 1
    add('event_count',len(released),'count',str(expected),'PASS' if len(released)==expected else 'FAIL')
    mask = (ready<.5)&(rail>=1.7)&(t>p['ramp']+.001)
    # Exclude capacitor discharge immediately after assertion; measure settled VOL.
    for event in asserted: mask &= ~((t>=event)&(t<event+.005))
    if not mask.any(): raise ValueError('Không có cửa sổ đo VIL ổn định')
    worst = float(np.max(en[mask]-.25*rail[mask]))
    add('settled_vil_margin',worst,'V','<=0','PASS' if worst<=0 else 'FAIL')
    if k in ('brownout','load_dip','large_en_cap'):
        falls = edges(t,en-.25*rail,False)
        rises = edges(t,en-.25*rail)
        falls = falls[falls>.39]
        rises = rises[rises>.41] if k != 'load_dip' else rises[rises>.401]
        width = rises[0]-falls[0] if len(falls) and len(rises) else np.nan
        add('reset_low_width',width,'s','>=50e-6','PASS' if width>=50e-6 else 'FAIL')
        latency = falls[0]-.400001 if len(falls) else np.nan
        add('assert_to_vil_latency',latency,'s','recorded, includes capacitor discharge','RECORDED')
    if k == 'manual':
        mask = (t>=.401)&(t<=.404)
        add('manual_low_max',max(en[mask]),'V','<=0.25*3.3','PASS' if max(en[mask])<=.825 else 'FAIL')
        falls, rises = edges(t,en-.825,False), edges(t,en-.825)
        width = rises[rises>.4][0]-falls[falls>.4][0]
        add('manual_low_width',width,'s','>=50e-6','PASS' if width>=50e-6 else 'FAIL')
    if k == 'ramp':
        upper_time = p['ramp']*p['VT']*(1+p['HYS'])/3.3
        expected_time = max(upper_time,1.7*p['ramp']/3.3)+p['TD']
        error = abs(released[0]-expected_time)
        add('timeout_equation_error',error,'s','<=2*STEP','PASS' if error<=2*p['STEP'] else 'FAIL')
    return rows


def power_cases():
    result=[]
    for ocv,ri,current,kind in itertools.product((3.3,3.8,3.9,4.2,4.5,4.95),(.45,.9,3.),
                                               (.05,.1,.2,.3,.4,.5,.6),('dc','pulse')):
        result.append(dict(kind=kind,OCV=ocv,RI=ri,REXT=.1,IHI=current,
                           ILO=current if kind=='dc' else .05,WIDTH=.002,
                           CIN=10e-6,COUT=32e-6,ESR=.03,VREF=3.3,
                           RTOP=120000,RBOT=47000,CADC=100e-9,
                           TA=40,THETA=184,STOP=.04,STEP=5e-6))
    for ocv,kind,corner in itertools.product((3.9,4.5,4.95),('dc','pulse'),(-1,1)):
        p=dict(result[0])
        p.update(kind=kind,OCV=ocv,RI=.9,REXT=.05 if corner<0 else .2,IHI=.5,
                 ILO=.5 if kind=='dc' else .05,CIN=10e-6*(.4 if corner<0 else 1.2),
                 COUT=32e-6*(.4 if corner<0 else 1.2),ESR=.1 if corner<0 else .02,
                 VREF=3.3*(1+.015*corner),RTOP=120000*(1-.01*corner),
                 RBOT=47000*(1+.01*corner),CADC=100e-9*(1+.2*corner))
        result.append(p)
    return result


def power_classification(vin,peak,rail_min,rail_max,tj):
    if vin<3.8-1e-6 or peak>.5: return 'OUT_OF_ENVELOPE'
    return 'PASS_IN_ENVELOPE' if rail_min>=3.135 and rail_max<=3.465 and tj<=125 else 'FAIL_IN_ENVELOPE'


def power_boundary_cases():
    result=[]
    for target,current,kind in itertools.product((3.8,3.9),(.05,.1,.2,.3,.4,.5,.6),('dc','pulse')):
        p=dict(power_cases()[0])
        p.update(kind=kind,RI=.9,IHI=current,ILO=current if kind=='dc' else .05,
                 CIN=4e-6,COUT=12.8e-6,ESR=.1,VREF=3.3*.985)
        p['OCV']=target+(p['RI']+p['REXT'])*(current+80e-6+target/(p['RTOP']+p['RBOT']))
        p['VIN_TARGET']=target
        result.append(p)
    return result


def power_metrics(p,names,a):
    t=a[:,0];mask=t>=.005;period=t>=.020
    vin,rail,load,adc=(a[:,names.index(n)] for n in ('V(in)','V(out)','I(Bload)','V(adc)'))
    loss=(vin-rail)*load+80e-6*vin
    average=float(np.trapezoid(loss[period],t[period])/(t[period][-1]-t[period][0]))
    tj=p['TA']+p['THETA']*average
    vmin,vmax=float(min(rail[mask])),float(max(rail[mask]))
    vinmin=float(min(vin[mask]))
    status=power_classification(vinmin,p['IHI'],vmin,vmax,tj)
    ratio=47000/167000
    rows=[('case_classification',vmin,'V','VIN>=3.8,I<=0.5,rail=3.135..3.465,Tj<=125',status),
            ('rail_min',vmin,'V','>=3.135','RECORDED'),
            ('rail_max',vmax,'V','<=3.465','RECORDED'),
            ('vin_loaded_min',vinmin,'V','>=3.8','RECORDED'),
            ('load_actual_max',float(max(load[mask])),'A',str(p['IHI']),'RECORDED'),
            ('ldo_loss_average',average,'W','steady periodic, excludes startup','RECORDED'),
            ('ldo_loss_peak',float(max(loss[mask])),'W','no transient thermal model','RECORDED'),
            ('tj_estimate',tj,'degC','<=125 design; absolute max 150','RECORDED'),
            ('thermal_theta300_tj',p['TA']+300*average,'degC','sensitivity only','RECORDED'),
            ('thermal_ta60_tj',60+p['THETA']*average,'degC','sensitivity only','RECORDED'),
            ('supervisor_threshold_margin',vmin-3.08*1.02*1.015,'V','>0 for worst release threshold','RECORDED'),
            ('adc_max',float(max(adc[mask])),'V','<=1.6, ATTEN2','PASS' if max(adc[mask])<=1.6 else 'FAIL'),
            ('adc_divider_error_max',float(max(abs(adc[mask]/ratio-vin[mask]))),'V','includes analog RC lag','RECORDED')]
    if p['kind']=='dc':
        def steady_equation(vout):
            current=p['IHI']*min(vout/2.5,1)
            vi=(p['OCV']-(p['RI']+p['REXT'])*(current+80e-6))/(1+(p['RI']+p['REXT'])/(p['RTOP']+p['RBOT']))
            return vout-min(p['VREF']-.033*current,vi-.002-(.4/.6)*current)
        expected=brentq(steady_equation,0,p['VREF'])
        error=abs(float(np.interp(.009,t,rail))-expected)
        rows.append(('static_equation_error',error,'V','<=50e-6','PASS' if error<=50e-6 else 'FAIL'))
    return rows


def battery_policy(t,voltage):
    """Contract khảo sát: dừng chốt tới cuối phiên; không phải firmware đã tích hợp."""
    state='RUN';below_warn=below_stop=0;rows=[]
    for time,value in zip(t,voltage):
        below_warn=below_warn+1 if value<3.9 else 0
        below_stop=below_stop+1 if value<3.8 else 0
        if below_stop>=2: state='STOP_LATCHED'
        elif below_warn>=3 and state=='RUN': state='WARN'
        elif value>=4.0 and state=='WARN': state='RUN'
        rows.append((float(time),float(value),state))
    return rows


def power_auxiliary(out):
    t=np.arange(0,1,.01)
    v=np.where(t<.2,4.1,np.where(t<.5,3.75,4.05))
    rows=battery_policy(t,v)
    assert rows[-1][2]=='STOP_LATCHED'
    csv_write(out/'battery_policy.csv',['time_s','synthetic_vin_v','state'],rows)
    # Quasistatic states establish a possible reset loop, not its frequency.
    rebound=[]
    for name,current in [('boot',.4),('after_reset',.005)]:
        vin=3.9-(3.+.1)*(current+80e-6)
        rail=min(3.3-.033*current,vin-.002-(.4/.6)*current)
        rebound.append((name,3.9,3.1,current,vin,rail,'MODEL_SIM'))
    assert rebound[0][5]<3.08*.98 and rebound[1][5]>3.08*1.02*1.015
    csv_write(out/'rebound_analysis.csv',['state','ocv_v','total_r_ohm','load_a','vin_v','rail_v','evidence_level'],rebound)


def run(test):
    boundary=test=='SIM05-boundary'
    test='SIM05' if boundary else test
    now = datetime.now(timezone.utc)
    out = MAIN/'runs'/(now.strftime('%Y%m%dT%H%M%SZ')+f'_{test}_revb'+('_boundary' if boundary else ''))
    out.mkdir(parents=True,exist_ok=False)
    cases = reset_cases() if test=='SIM02' else power_boundary_cases() if boundary else power_cases()
    template = BASE/('sim02_en' if test=='SIM02' else 'sim05_sources')/'revb.cir'
    sources = [Path(__file__),BASE/'tools/run.py',template,BASE/'REVB.md',
               ROOT/'flow/wave3/WAVE3_BRIEF.md',ROOT/'Instruction/Evidence_Integrity.md',
               ROOT/'docs/02_output_contract.md',ROOT/'configs/phase1.json',EXE,
               MAIN/'references/datasheets/TLV803E.pdf',MAIN/'references/datasheets/AP2112.pdf',
               MAIN/'references/datasheets/ESP32-S3-WROOM-1.pdf',
               MAIN/'references/datasheets/INMP441.pdf',MAIN/'references/datasheets/E91NA0426.pdf',
               MAIN/'references/datasheets/ESP32-S3.pdf']
    sources += sorted((BASE/'models').glob('*.lib'))
    manifest = dict(run_id=out.name,test_id=test,revision='B',evidence_level='CIRCUIT_SIM',
        started_utc=now.isoformat(),command=[sys.executable,*sys.argv],
        source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        tool={'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,
              'matplotlib':matplotlib.__version__,'ltspice':str(EXE)},inputs=[],outputs=[],
        parameters={'cases':cases,'units':'SI; see REVB.md','suite':'boundary' if boundary else 'main'},ltspice_commands=[],
        assumptions=['Behavioral engineering models, not vendor SPICE models. See model_notes.md.',
                     'Source commit is parent; hashed snapshots identify uncommitted implementation.'],
        limitations=['PROVISIONAL: no PCB measurement, thermal copper area, or vendor dynamic model.',
                     'PASS applies only to the stated model metric; never HW_PASS.'],outcome='BLOCKED')
    metrics, summaries = [], []
    try:
        manifest['inputs']=[sha(s) for s in sources]
        for s in sources:
            if s.suffix=='.lib' or s.name in ('revb.py','run.py','REVB.md'):
                shutil.copy2(s,out/('model_notes.md' if s.name=='REVB.md' else s.name))
        for i,p in enumerate(cases,1):
            label=f'case{i:03d}'
            params={k:v for k,v in p.items() if k.isupper()}
            net=template.read_text(encoding='utf-8')
            net=re.sub(r'^\.param .*$', '.param '+' '.join(f'{k}={v:.12g}' for k,v in params.items()),net,count=1,flags=re.M)
            if test=='SIM02':
                supply,button=reset_stimulus(p)
                net=net.replace('@SUPPLY@',supply).replace('@BUTTON@',button)
            cir=out/(label+'.cir')
            cir.write_text(net,encoding='ascii')
            command=[str(EXE),'-b','-ascii',str(cir)]
            manifest['ltspice_commands'].append(command)
            proc=subprocess.run(command,cwd=out,capture_output=True,timeout=120,creationflags=subprocess.CREATE_NO_WINDOW)
            (out/(label+'.console.txt')).write_bytes(proc.stdout+proc.stderr)
            if proc.returncode: raise RuntimeError(f'{label}: exit {proc.returncode}')
            log,raw=cir.with_suffix('.log'),cir.with_suffix('.raw')
            manifest['tool']['ltspice_version']=read_text(log).splitlines()[0]
            read_measures(log,re.findall(r'^\.meas\s+\w+\s+(\w+)',net,re.M|re.I))
            names,a=read_raw(raw)
            csv_write(out/(label+'.csv'),names,a)
            rows=reset_metrics(p,names,a) if test=='SIM02' else power_metrics(p,names,a)
            for n,v,u,limit,status in rows:
                if not np.isfinite(v): raise ValueError(f'{label} {n}: nonfinite metric')
                metrics.append([n,label,v,u,limit,status,raw.name,'DERIVED' if n.startswith(('tj_','thermal_')) else 'CIRCUIT_SIM'])
            summaries.append(dict(case=label,**p,metrics={r[0]:dict(value=r[1],status=r[4]) for r in rows}))
            plot_case=(p['kind']!='ramp' or p.get('ramp') in (.0001,.5)) if test=='SIM02' else (i%28==0 or i>252 or boundary and i%7==0)
            if plot_case:
                fig,ax=plt.subplots(figsize=(9,4))
                for n in (('V(vdd)','V(en)','V(rc)') if test=='SIM02' else ('V(ocv)','V(in)','V(out)','V(adc)')):
                    ax.plot(a[:,0]*1e3,a[:,names.index(n)],label=n)
                ax.set(xlabel='Time (ms)',ylabel='Voltage (V)',title=f'{test} Rev.B {label} / CIRCUIT_SIM / assumed model')
                ax.legend();ax.grid(alpha=.3);fig.tight_layout()
                fig.savefig(out/(label+'.png'),dpi=300);fig.savefig(out/(label+'.pdf'));plt.close(fig)
            print(f'{test} {label}/{len(cases)} {p["kind"]}: parsed',flush=True)
        if test=='SIM05': power_auxiliary(out)
        manifest['outcome']='COMPLETED_WITH_FAILURES' if any('FAIL' in r[5] for r in metrics) else 'COMPLETED'
    except Exception as e:
        manifest['error']=f'{type(e).__name__}: {e}'
        raise
    finally:
        csv_write(out/'metrics.csv',['metric','case','value','unit','limit','status','source_file','evidence_level'],metrics)
        (out/'cases.json').write_text(json.dumps(cases,indent=2),encoding='utf-8')
        (out/'summary.json').write_text(json.dumps(summaries,indent=2),encoding='utf-8')
        manifest['finished_utc']=datetime.now(timezone.utc).isoformat()
        manifest['outputs']=[sha(s) for s in sorted(out.iterdir()) if s.is_file()]
        (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        print('RUN',out,manifest['outcome'],flush=True)
    return out


def self_check():
    assert np.allclose(edges(np.array([0.,1.,2.]),np.array([-1.,1.,-1.])),[.5])
    assert np.allclose(edges(np.array([0.,1.,2.]),np.array([-1.,1.,-1.]),False),[1.5])
    assert len(reset_cases())==75
    for p in reset_cases(): reset_stimulus(p)
    try:
        reset_metrics(reset_cases()[0],['time','V(vdd)','V(en)','V(rc)','V(ready)'],
                      np.array([[0,1,0,0,1],[.0001,3.3,0,0,1],[.2,3.3,3.3,3.3,1]]))
    except ValueError as error:
        assert 'VIL' in str(error)
    else: raise AssertionError('Thiếu cửa sổ VIL phải bị từ chối')
    assert len(power_cases())==264
    assert len(power_boundary_cases())==28
    for p in power_boundary_cases():
        vi=(p['OCV']-(p['RI']+p['REXT'])*(p['IHI']+80e-6))/(1+(p['RI']+p['REXT'])/(p['RTOP']+p['RBOT']))
        assert abs(vi-p['VIN_TARGET'])<1e-12 and p['OCV']<=4.95
    assert power_classification(3.8,.5,3.2,3.35,125)=='PASS_IN_ENVELOPE'
    assert power_classification(3.8,.5,3.2,3.35,151)=='FAIL_IN_ENVELOPE'
    assert power_classification(3.79,.5,3.2,3.35,50)=='OUT_OF_ENVELOPE'
    assert power_classification(4.5,.6,3.2,3.35,50)=='OUT_OF_ENVELOPE'
    states=battery_policy([0,.01,.02,.03,.04,.05],[3.85,3.85,3.85,3.7,3.7,4.2])
    assert states[2][2]=='WARN' and states[-1][2]=='STOP_LATCHED'
    print('REVB SELF_CHECK PASS: crossings, 75+264+28 cases, PWL order, missing VIL, classification, stop/rebound latch')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('test',choices=['SIM02','SIM05','SIM05-boundary','self-check'])
    args=parser.parse_args()
    self_check() if args.test=='self-check' else run(args.test)
