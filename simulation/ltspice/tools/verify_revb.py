"""Hậu kiểm chỉ đọc run: hash, .meas/raw và EN high cuối test."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np

from run import read_raw, read_measures, sha
from revb import reset_metrics, power_metrics


def verify(directory):
    out=Path(directory).resolve()
    manifest=json.loads((out/'manifest.json').read_text(encoding='utf-8'))
    assert manifest['outcome'].startswith('COMPLETED'), manifest['outcome']
    checked=0;fallbacks=[]
    for category in ('inputs','outputs'):
        for record in manifest[category]:
            original=Path(record['path'])
            candidates=[original]
            if category=='inputs':
                candidates.append(out/('model_notes.md' if original.name=='REVB.md' else original.name))
            matched=next((p for p in candidates if p.is_file() and
                         hashlib.sha256(p.read_bytes()).hexdigest()==record['sha256']),None)
            assert matched is not None, record
            checked+=1
            if matched!=original: fallbacks.append(dict(original=str(original),snapshot=str(matched)))
    cases=json.loads((out/'cases.json').read_text(encoding='utf-8'))
    summary=json.loads((out/'summary.json').read_text(encoding='utf-8'))
    expected=75 if manifest['test_id']=='SIM02' else 28 if manifest['parameters'].get('suite')=='boundary' else 264
    assert len(cases)==len(summary)==expected
    worst_log_error=0.;lowest_high_ratio=1.;boundary_error=0.
    for i,p in enumerate(cases,1):
        case=f'case{i:03d}'
        net=(out/(case+'.cir')).read_text(encoding='ascii')
        values=read_measures(out/(case+'.log'),re.findall(r'^\.meas\s+\w+\s+(\w+)',net,re.M|re.I))
        names,a=read_raw(out/(case+'.raw'));t=a[:,0]
        if manifest['test_id']=='SIM02':
            en=a[:,names.index('V(en)')];rail=a[:,names.index('V(vdd)')]
            actual={'en_min':float(min(en)),'en_max':float(max(en))}
            ratio=float(min(en[t>t[-1]-.01]/rail[t>t[-1]-.01]))
            assert ratio>=.75, (case,ratio)
            lowest_high_ratio=min(lowest_high_ratio,ratio)
        else:
            rail=a[:,names.index('V(out)')];vin=a[:,names.index('V(in)')]
            mask=t>=.005
            actual={'rail_min':float(min(rail[mask])),'rail_max':float(max(rail[mask])),
                    'vin_min':float(min(vin[mask]))}
            if 'VIN_TARGET' in p:
                delta=abs(actual['vin_min']-p['VIN_TARGET'])
                assert delta<=5e-5,(case,delta)
                boundary_error=max(boundary_error,delta)
        error=max(abs(values[k]-v) for k,v in actual.items())
        assert error<=5e-5,(case,error)
        worst_log_error=max(worst_log_error,error)
        assert summary[i-1]['case']==case
        recomputed=reset_metrics(p,names,a) if manifest['test_id']=='SIM02' else power_metrics(p,names,a)
        assert set(summary[i-1]['metrics'])=={r[0] for r in recomputed}
        for metric,value,unit,limit,status in recomputed:
            saved=summary[i-1]['metrics'][metric]
            assert abs(saved['value']-value)<=1e-12 and saved['status']==status,(case,metric)
        if i%25==0: print(out.name,case,'verified',flush=True)
    return dict(run=out.name,manifest=sha(out/'manifest.json'),hashes_verified=checked,
                snapshot_fallbacks=fallbacks,cases_verified=len(cases),
                log_raw_max_delta_v=worst_log_error,log_raw_tolerance_v=5e-5,
                en_final_high_ratio_min=lowest_high_ratio if manifest['test_id']=='SIM02' else None,
                boundary_vin_max_delta_v=boundary_error if manifest['parameters'].get('suite')=='boundary' else None,
                status='TOOL_CHECK_PASS',scope='Integrity and extraction, not hardware acceptance')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('runs',nargs='+')
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    results=[verify(p) for p in args.runs]
    target=Path(args.output)
    if target.exists(): raise FileExistsError(target)
    target.write_text(json.dumps(dict(checker=sha(__file__),analysis=sha(Path(__file__).with_name('revb.py')),
                                     parser=sha(Path(__file__).with_name('run.py')),results=results),
                                ensure_ascii=False,indent=2),encoding='utf-8')
    print('VERIFICATION PASS',target)
