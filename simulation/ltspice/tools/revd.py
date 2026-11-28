"""SIM02 Rev.D: vendor TL431/BAT54S, LM393 sensitivity, preserved baselines."""
import argparse
import itertools
import json
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pymupdf

from run import BASE, ROOT, MAIN, EXE, csv_write, read_raw, read_text, read_measures, sha
from revb import edges, pwl

VENDOR = MAIN / 'references/vendor_models'
DEFAULT = dict(RBIAS=220, RA=2000, RB=1000, RT=8870, RBOT=3300, RH=1e6,
               RG=4700, RD=47000, RDIS=1200, CD=1e-6, RPU=10000, CEN=20e-12,
               VOSA=0, VOSB=0, IB=25e-9, LOW=1, VOL=.13, TP=1.3e-6,
               DELTA=0, TRACE=0, TEMPCASE=25, STOP=.32, STEP=20e-6)


def prepare_models(out):
    """Original bytes remain in references; only exact transformations below."""
    p = VENDOR / 'TI_TL431_SLVM071B.zip'
    with zipfile.ZipFile(p) as z:
        raw = z.read('TL431_PSPICE_AIO_30NOV2017/TL431_PSPICE/TL431.lib')
    text = raw.decode('cp1252').replace('\r', '')
    changes = []
    # E VALUE I(Vsense)*gain is exactly a current-controlled voltage source H.
    for n, op, on, sense, gain in [('23','2','N16955404','16','15.6'),
                                  ('24','4','N16955473','17','10'),
                                  ('25','3','N16955532','18','100')]:
        pattern = rf'^E_E{n}[^\n]*$'
        replacement = f'H_E{n} {op} {on} V_V{sense} {gain}'
        text, count = re.subn(pattern, replacement, text, flags=re.M)
        assert count == 1
        changes.append(dict(pattern=pattern, replacement=replacement))
    # LTspice itself clips N to 0.1; make this porting limit explicit.
    text, count = re.subn(r'(?m)^\+ n=0\.001\s*$', '+ n=0.1', text)
    assert count == 1
    changes.append(dict(original='DCLAMP n=0.001', port='n=0.1',
                        reason='LTspice minimum; not validated equivalent to PSpice'))
    (out/'TL431_original.lib').write_bytes(raw)
    (out/'TL431_LT.lib').write_text(text, encoding='cp1252')
    shutil.copy2(VENDOR/'Diodes_BAT54S.spice.txt', out/'BAT54S.lib')
    with zipfile.ZipFile(VENDOR/'TI_LM393_SLCJ016B.zip') as z:
        comparator = z.read('lm393.lib')
    assert b'.SUBCKT LM2903B ' in comparator and b'.SUBCKT LM393 ' not in comparator
    (out/'TI_LM393_download_original.lib').write_bytes(comparator)
    (out/'model_port.json').write_text(json.dumps(dict(changes=changes,
        comparator='REJECTED_WRONG_PART: TI download contains LM2903B, not LM393DR',
        backup='No model listed on TI LM385B-1.2 product page; engineering shunt only',
        diode='DI_BAT54S single-junction model; use pin1 anode to pin3 cathode, pin2 NC',
        temperature='TL431 reference source has no temperature drift; external DELTA budget only'),
        indent=2), encoding='utf-8')


def cases():
    result = []
    def add(name, kind='ramp', **kw):
        p = dict(DEFAULT, name=name, kind=kind, ramp=.001, reference='TL431', diode=True)
        p.update(kw)
        if kind in ('dip','noise'): p['STOP']=max(p['STOP'],.75)
        p['STOP'] = max(p['STOP'], p['ramp']+.24)
        result.append(p)
    for ms, low in itertools.product((.1,1,10,50,100,500),(0,1)):
        add(f'ramp_{ms:g}ms_low{low}', ramp=ms/1000, LOW=low)
    add('nonlinear', 'nonlinear', STOP=.6)
    for v, low in itertools.product((2.2,2.5,2.8,2.99),(0,1)):
        add(f'plateau_{v:g}_low{low}', 'plateau', plateau=v, LOW=low, STOP=.5)
    for v, width in itertools.product((2.2,2.9,3.02),(5e-6,50e-6,200e-6,.002,.02)):
        add(f'dip_{v:g}_{width*1e6:g}us', 'dip', depth=v, width=width)
    for width in (20e-6,.001,.02):
        add(f'cycle_{width*1e6:g}us', 'dip', depth=0, width=width)
    add('load_dip','dip',depth=2.9,width=.0002)
    add('trace_drop','dip',depth=2.9,width=.002,TRACE=-.1)
    for center in (3.045,3.073):
        for amp in (.005,.05):
            add(f'noise_{center}_{amp}', 'noise', center=center, amp=amp)
    add('minimum_rail', 'minimum', plateau=3.135)
    for rt in (7500,12500):
        add(f'trim_{rt}', RT=rt)
    for a,b,c,d,e in itertools.product((-1,1),repeat=5):
        add('corner_'+''.join('p' if x>0 else 'm' for x in (a,b,c,d,e)),
            RA=2000*(1+.01*a), RB=1000*(1-.01*a),
            RT=8870*(1+.01*b), RBOT=3300*(1-.01*b),
            DELTA=.025*c, VOSA=.005*d, VOSB=-.005*d,
            CD=1e-6*(1+.2*e), RD=47000*(1+.01*e), RG=4700*(1-.01*e),
            RH=1e6*(1+.01*e), RPU=10000*(1+.01*e), RBIAS=220*(1-.01*e),
            RDIS=1200*(1+.01*e), IB=250e-9 if e>0 else 0)
    for temp, delta, offset in itertools.product((0,70),(-.055,.055),(-.009,.009)):
        add(f'temp_{temp}_{delta}_{offset}',TEMPCASE=temp,DELTA=delta,VOSA=offset,
            VOSB=offset,IB=400e-9)
    add('high_vol_tail','dip',depth=2.9,width=.02,VOL=.7)
    add('no_discharge_diode','dip',depth=2.9,width=.02,diode=False)
    add('en_cap_1n', CEN=1e-9)
    add('en_cap_1n_dip','dip',CEN=1e-9,depth=2.9,width=.0002)
    add('backup_LM385',reference='LM385',RBIAS=1500,RA=500,RT=9000)
    add('backup_LM385_dip','dip',reference='LM385',RBIAS=1500,RA=500,RT=9000,
        depth=2.9,width=.002)
    add('threshold_sweep','threshold',STOP=.8)
    return result


def stimulus(p):
    pts = [(p['ramp']*i/20,3.3*i/20) for i in range(21)]
    if p['kind']=='nonlinear':
        pts = [(0,0),(.001,2.2),(.1,2.99),(.25,2.99),(.3,3.135),(.35,3.3)]
    elif p['kind']=='plateau':
        pts = [(0,0),(.001,p['plateau']),(.2,p['plateau']),(.201,3.3)]
    elif p['kind']=='minimum':
        pts = [(0,0),(.001,p['plateau'])]
    elif p['kind']=='dip':
        pts += [(.4,3.3),(.400001,p['depth']),(.400001+p['width'],p['depth']),
                (.400002+p['width'],3.3)]
    elif p['kind']=='noise':
        pts += [(.4,3.3)]
        pts += [(.401+i*.0005,p['center']+p['amp']*(-1 if i%2==0 else 1))
                for i in range(60)]
        pts += [(.432,3.3)]
    elif p['kind']=='threshold':
        pts = [(0,0),(.001,2.9),(.051,2.9),(.251,3.2),(.301,3.2),(.501,2.9),(.551,2.9),(.552,3.3)]
    elif p['kind']=='boundary_threshold':
        pts = [(0,0),(.001,2.6),(.051,2.6),(.251,3.3),(.301,3.3),(.501,2.6),(.551,2.6),(.552,3.3)]
    return pwl(pts)


def boundary_cases():
    def threshold(p):
        s=((2.49589335242+p['DELTA'])/p['RA']+2*p['IB'])/(1/p['RA']+1/p['RB'])+p['VOSA']
        g=1/(p['RH']+p['RG'])
        return (s*(1/p['RT']+1/p['RBOT']+g)-p['IB'])/(1/p['RT']+g)
    nominal=cases()
    selected=[]
    for prefix in ('corner_','temp_'):
        group=sorted((p for p in nominal if p['name'].startswith(prefix)),key=threshold)
        for p in (group[0],group[-1]):
            for kind in ('boundary_threshold','minimum'):
                selected.append(dict(p,name='boundary_'+kind+'_'+p['name'],kind=kind,plateau=3.135,
                                     STOP=.8 if kind=='boundary_threshold' else .32))
    selected.append(dict(next(p for p in nominal if p['name']=='trim_7500'),
                         name='boundary_trim_low',kind='boundary_threshold',STOP=.8))
    selected.append(dict(next(p for p in nominal if p['name']=='trim_12500'),
                         name='boundary_trim_high',kind='minimum',plateau=3.135))
    return selected


def make_netlist(p):
    text = (BASE/'sim02_en/revd.cir').read_text(encoding='utf-8')
    params = '.param '+' '.join(f'{k}={p[k]:.12g}' for k in DEFAULT)
    ref = ('Vshift k feedback {DELTA}\nXref k 0 feedback TL431' if p['reference']=='TL431'
           else '* Engineering LM385 approximation, NOT vendor\nBshunt k 0 I=max(0,(V(k)-1.235-DELTA)/1)')
    diode = 'Ddis da good DI_BAT54S' if p['diode'] else 'Ropen da good 1e12'
    return text.replace('@PARAMETERS@',params).replace('@SUPPLY@',stimulus(p)).replace(
        '@REFERENCE@',ref).replace('@DIODE@',diode)


def low_intervals(t, y):
    """Complete VIL intervals only: no invented width at a cropped boundary."""
    falls, rises = edges(t,y,False), edges(t,y)
    return [(f,rises[rises>f][0]) for f in falls if np.any(rises>f)]


def metrics(p, names, data):
    t=data[:,0]
    get=lambda n: data[:,names.index(n)]
    rail=get('V(vdd)')
    rows=[]
    def put(name,value,unit,limit,status):
        rows.append((name,value if np.isfinite(value) else '',unit,limit,status))
    valid=edges(t,rail-3)
    for label,node in [('rc_only','rc'),('revb','en_revb'),('discrete','en')]:
        y=get('V('+node+')')
        if p['kind'] in ('dip','noise'):
            assert np.interp(.399,t,y)>=.75*np.interp(.399,t,rail),'Baseline not armed before disturbance'
        high=(y>.25*rail)&(rail>=.7)
        first=t[np.flatnonzero(high)[0]] if high.any() else np.nan
        margin=first-valid[0] if len(valid) else np.nan
        put(label+'_startup_margin',margin,'s','>=50e-6','PASS' if margin>=50e-6 else 'FAIL')
        unsafe=high&(rail<3)&(t<valid[0]) if len(valid) else high&(rail<3)
        put(label+'_unsafe_en_max',float(np.max(y[unsafe])) if unsafe.any() else 0,
            'V','startup: no EN>0.25*VDD when 0.7<=VDD<3','FAIL' if unsafe.any() else 'PASS')
        releases=edges(t,y-.25*rail)
        releases=releases[np.interp(releases,t,rail)>=.7]
        margins=[]
        for r in releases:
            earlier=valid[valid<=r]
            margins.append(r-earlier[-1] if len(earlier) else r-valid[0] if len(valid) else np.nan)
        # Include startup already high before first sampled crossing.
        margins.append(margin)
        minimum=min(margins)
        put(label+'_all_release_margin',minimum,'s','>=50e-6',
            'PASS' if minimum>=50e-6 else 'FAIL')
        put(label+'_final_high',y[-1]/rail[-1],'V/V','>=0.75',
            'PASS' if y[-1]>=.75*rail[-1] else 'FAIL')
        put(label+'_en_min',float(np.min(y)),'V','>=-0.3',
            'PASS' if np.min(y)>=-.3 else 'FAIL')
        put(label+'_en_over_rail_max',float(np.max(y-rail)),'V','<=0.3',
            'PASS' if np.max(y-rail)<=.3 else 'FAIL')
        if p['kind']=='dip':
            intervals=[(f,r) for f,r in low_intervals(t,y-.25*rail) if f>.399]
            width=max((r-f for f,r in intervals),default=np.nan)
            required=p['depth']<3 and p['width']>=50e-6
            status=('PASS' if width>=50e-6 else 'FAIL') if required else 'RECORDED'
            put(label+'_reset_low_width',width,'s','>=50e-6 for below-3V dips >=50us',status)
            put(label+'_assert_latency',intervals[0][0]-.400001 if intervals else np.nan,
                's','recorded; includes TD discharge and comparator response','RECORDED')
        if p['kind']=='noise':
            count=sum((releases>.4)&(releases<.432))
            put(label+'_noise_releases',count,'count','recorded; inside hysteresis differs from crossing','RECORDED')
        steady=(t>p['STOP']-.001)&(rail>=3.135)
        put(label+'_operating_low_samples',int(np.sum((y<.75*rail)&steady)),
            'count','0 in final 1ms at operating rail, after timeout',
            'PASS' if not np.any((y<.75*rail)&steady) else 'FAIL')
    put('discrete_iq',get('I(Vrail)')[-1],'A','recorded; all discrete branches, no baselines','RECORDED')
    put('sink_en_peak',np.max(get('I(Rpu)')),'A','recorded','RECORDED')
    put('sink_a_load_peak',np.max(get('I(Rg)')+get('I(Rdis)')),'A','<=4e-3 scope budget',
        'PASS' if np.max(get('I(Rg)')+get('I(Rdis)'))<=.004 else 'FAIL')
    put('discharge_peak',np.max(get('I(Rdis)')),'A','recorded','RECORDED')
    put('vk_final',get('V(k)')[-1],'V','recorded; TL431 model port','RECORDED')
    if p['kind'] in ('threshold','boundary_threshold'):
        good=get('V(good)')-.5*rail
        up=edges(t,good); down=edges(t,good,False)
        up=up[(up>.051)&(up<.251)]; down=down[(down>.301)&(down<.501)]
        if len(up)!=1 or len(down)!=1: raise ValueError('Threshold sweep must have exactly one edge in each window')
        vr,vf=np.interp([up[0],down[0]],t,rail)
        put('vfall',vf,'V','3.000 < Vfall < 3.135','PASS' if 3<vf<3.135 else 'FAIL')
        put('vrise',vr,'V','Vrise < 3.135','PASS' if vr<3.135 else 'FAIL')
        put('hysteresis',vr-vf,'V','>0','PASS' if vr>vf else 'FAIL')
    return rows


def plot(out, traces):
    selections=[['ramp_500ms_low0','ramp_500ms_low1'],
                ['load_dip','dip_2.9_2000us'],
                ['high_vol_tail','no_discharge_diode'],
                ['threshold_sweep','minimum_rail'],
                ['noise_3.073_0.005','noise_3.045_0.05'],
                ['trim_7500','trim_12500']]
    for page,labels in enumerate(selections,1):
        fig,axes=plt.subplots(2,2,figsize=(12,7))
        fig.subplots_adjust(left=.075,right=.985,bottom=.085,top=.89,hspace=.3,wspace=.22)
        for col,label in enumerate(labels):
            names,a=traces[label]; t=a[:,0]*1000
            for node in ['vdd','k','vref','s','good','td']:
                axes[0,col].plot(t,a[:,names.index('V('+node+')')],label=node,linewidth=.9)
            for node in ['vdd','en','rc','en_revb']:
                axes[1,col].plot(t,a[:,names.index('V('+node+')')],label=node,linewidth=1)
            rail=a[:,names.index('V(vdd)')]
            axes[1,col].plot(t,.25*rail,':',label='0.25 VDD')
            axes[1,col].plot(t,.75*rail,':',label='0.75 VDD')
            if 'dip' in label or label in ('load_dip','high_vol_tail','no_discharge_diode'):
                for ax in axes[:,col]: ax.set_xlim(398,435)
            for ax in axes[:,col]:
                ax.grid(); ax.set(xlabel='Time (ms)',ylabel='Voltage (V)'); ax.legend(fontsize=7,ncol=3)
            axes[0,col].set_title(label)
        fig.suptitle('SIM02 Rev.D — CIRCUIT_SIM / behavioral LM393; no hardware validation')
        fig.savefig(out/f'waveforms_{page}.png',dpi=300)
        fig.savefig(out/f'waveforms_{page}.pdf')
        plt.close(fig)
        with pymupdf.open(out/f'waveforms_{page}.pdf') as doc:
            assert len(doc)==1
            doc[0].get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(out/f'pdf_page_{page}.png')


def run(limit=None, boundary=False):
    now=datetime.now(timezone.utc)
    out=MAIN/'runs'/(now.strftime('%Y%m%dT%H%M%SZ')+'_SIM02_revd_discrete')
    out.mkdir(exist_ok=False)
    params=(boundary_cases() if boundary else cases())[:limit]
    sources=[Path(__file__),BASE/'tools/run.py',BASE/'tools/revb.py',BASE/'sim02_en/revd.cir',
             BASE/'models/lm393_revd_behavioral.lib',BASE/'models/tlv803e_behavioral.lib',
             ROOT/'hardware/handoff/reset_alt_model_params.md',ROOT/'hardware/handoff/reset_alt_selection.md',
             ROOT/'flow/wave3/WAVE3_BRIEF.md',ROOT/'docs/02_output_contract.md',
             ROOT/'Instruction/Evidence_Integrity.md',EXE]
    sources += [VENDOR/n for n in ['TI_TL431_SLVM071B.zip','TI_LM393_SLCJ016B.zip',
                'Diodes_BAT54S.spice.txt','TL431_product_20261128.html',
                'LM393_product_20261128.html','LM385B-1.2_product_20261128.html']]
    sources += [MAIN/'references/datasheets'/n for n in ['TL431_TI.pdf','LM393_TI.pdf',
                'LM385B-1.2_TI.pdf','BAT54S_Diodes.pdf','ESP32-S3-WROOM-1.pdf']]
    manifest=dict(run_id=out.name,test_id='SIM02',revision='D',evidence_level='CIRCUIT_SIM',
        started_utc=now.isoformat(),command=[sys.executable,*sys.argv],
        source_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        tool=dict(python=sys.version,ltspice=str(EXE),ltspice_version='24.0.12',
                  numpy=np.__version__,matplotlib=plt.matplotlib.__version__,pymupdf=pymupdf.__version__),
        parameters=dict(cases=params,units='SI except TEMPCASE degC',suite='boundary' if boundary else 'main'),
        inputs=[sha(p) for p in sources],outputs=[],
        assumptions=['LM393 engineering model; TI file is wrong part LM2903B.',
                     'TL431 vendor port has diode N changed to LTspice minimum 0.1.',
                     'LOW=0/1 bounds uncontrolled output; not guaranteed device behavior.',
                     'Temperature sweep has external reference/offset budget, not full vendor drift.',
                     '20 pF EN parasitic assumed; ideal imposed rail, not regulator/load transient model.',
                     'Paired resistor corners, not exhaustive independent tolerance proof.'],
        limitations=['PROVISIONAL; no PCB/bench and no guaranteed low-VCC/reset envelope.',
                     'Short-glitch propagation at 3V3 and TL431 port not validated against PSpice.'],
        outcome='BLOCKED',ltspice_commands=[])
    rows=[]; summaries=[]; traces={}
    try:
        snap=out/'inputs'; snap.mkdir()
        for i,p in enumerate(sources):
            if p!=EXE: shutil.copy2(p,snap/f'{i:02d}_{p.name}')
        prepare_models(out)
        for p in sources:
            if p.suffix=='.lib': shutil.copy2(p,out/p.name)
        (out/'cases.json').write_text(json.dumps(params,indent=2),encoding='utf-8')
        for i,p in enumerate(params,1):
            label=f'case{i:03d}_{p["name"]}'
            cir=out/(label+'.cir'); cir.write_text(make_netlist(p),encoding='ascii')
            cmd=[str(EXE),'-b','-ascii',str(cir)]; manifest['ltspice_commands'].append(cmd)
            try:
                result=subprocess.run(cmd,capture_output=True,timeout=15 if p['TEMPCASE']==70 else 90)
            except subprocess.TimeoutExpired as exc:
                reason=f'LTspice timeout; TEMPCASE={p["TEMPCASE"]}; incomplete raw is not evidence'
                manifest.setdefault('blocked_cases',[]).append(dict(case=label,reason=reason))
                (out/(label+'_process.txt')).write_text(reason,encoding='utf-8')
                rows.append(('simulation_completed',label,'','bool','complete transient','BLOCKED',label+'.log'))
                summaries.append(dict(case=label,name=p['name'],failures=[],blocked=reason))
                print(f'{i}/{len(params)} {p["name"]}: BLOCKED timeout',flush=True)
                continue
            (out/(label+'_process.txt')).write_bytes(result.stdout+result.stderr)
            if result.returncode: raise RuntimeError(f'{label}: process {result.returncode}')
            measured=read_measures(cir.with_suffix('.log'),{'en_final','iq_final'})
            if 'Error:' in read_text(cir.with_suffix('.log')): raise RuntimeError(f'{label}: model parse error')
            names,a=read_raw(cir.with_suffix('.raw'))
            m=metrics(p,names,a)
            for metric,node in [('en_final','V(en)'),('iq_final','I(Vrail)')]:
                actual=np.interp(p['STOP']-p['STEP'],a[:,0],a[:,names.index(node)])
                assert abs(actual-measured[metric])<5e-5
            csv_write(cir.with_suffix('.csv'),['time_s']+names[1:],a)
            rows.extend((metric,label,v,u,lim,status,cir.with_suffix('.raw').name)
                        for metric,v,u,lim,status in m)
            summaries.append(dict(case=label,name=p['name'],failures=[x[0] for x in m if x[4]=='FAIL']))
            if p['name'] in {x for pair in [['ramp_500ms_low0','ramp_500ms_low1'],
                ['load_dip','dip_2.9_2000us'],['high_vol_tail','no_discharge_diode'],
                ['threshold_sweep','minimum_rail'],['noise_3.073_0.005','noise_3.045_0.05'],
                ['trim_7500','trim_12500']] for x in pair}:
                traces[p['name']]=(names,a)
            print(f'{i}/{len(params)} {p["name"]}: {len(summaries[-1]["failures"])} FAIL',flush=True)
        csv_write(out/'metrics.csv',['metric','case','value','unit','limit','status','source_file'],rows)
        (out/'summary.json').write_text(json.dumps(summaries,indent=2),encoding='utf-8')
        if limit is None and not boundary: plot(out,traces)
        manifest['outcome']=('COMPLETED_WITH_FAILURES_AND_BLOCKED_CASES' if manifest.get('blocked_cases')
                             else 'COMPLETED_WITH_FAILURES' if any(x['failures'] for x in summaries) else 'COMPLETED')
    except Exception as exc:
        manifest['error']=repr(exc)
        raise
    finally:
        manifest['outputs']=[sha(p) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='manifest.json']
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        print(out,flush=True)


def self_check():
    assert len({p['name'] for p in cases()})==len(cases())
    for p in cases(): assert '@' not in make_netlist(p)
    for p in boundary_cases(): assert '@' not in make_netlist(p)
    assert low_intervals(np.array([0.,1.,2.,3.]),np.array([1.,-1.,-1.,1.]))==[(.5,2.5)]
    assert low_intervals(np.array([0.,1.]),np.array([1.,-1.]))==[]
    names=['time']+['V('+n+')' for n in ['vdd','en','en_revb','rc','k','good']]+[
        'I(Vrail)','I(Rpu)','I(Rg)','I(Rdis)']
    a=np.zeros((6,len(names))); a[:,0]=[0,.001,.002,.01,.02,.3]
    a[:,1]=[0,.7,2,3,3.3,3.3]
    a[:,2:5]=a[:,1,None]  # Early release must fail independently of circuit implementation.
    m=metrics(dict(DEFAULT,kind='ramp'),names,a)
    assert next(r for r in m if r[0]=='discrete_startup_margin')[-1]=='FAIL'
    a[-1,2]=-1
    m=metrics(dict(DEFAULT,kind='ramp'),names,a)
    assert next(r for r in m if r[0]=='discrete_en_min')[-1]=='FAIL'
    a[:,0]=[0,.001,.002,.01,.399,.75]
    a[:,2:5]=0
    a[-2,2:5]=3.3  # Armed before dip, then no complete low interval at the recording boundary.
    m=metrics(dict(DEFAULT,kind='dip',depth=2.9,width=.002),names,a)
    assert next(r for r in m if r[0]=='discrete_reset_low_width')[-1]=='FAIL'
    print('self-check PASS',len(cases()),'cases')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['run','self-check'])
    parser.add_argument('--limit',type=int)
    parser.add_argument('--boundary',action='store_true')
    args=parser.parse_args()
    self_check() if args.action=='self-check' else run(args.limit,args.boundary)
