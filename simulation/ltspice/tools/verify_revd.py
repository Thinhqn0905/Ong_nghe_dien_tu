"""Read-only hash/raw/metric audit; compare two clean Rev.D runs."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from run import read_raw, sha
from revd import metrics


def audit(folder):
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    assert manifest['outcome'].startswith('COMPLETED'),manifest['outcome']
    checked=0
    for entry in manifest['outputs']:
        assert sha(entry['path'])['sha256']==entry['sha256'],entry['path']
        checked+=1
    for i,entry in enumerate(manifest['inputs']):
        original=Path(entry['path'])
        snapshot=folder/'inputs'/f'{i:02d}_{original.name}'
        p=snapshot if snapshot.exists() else original
        assert sha(p)['sha256']==entry['sha256'],str(p)
        checked+=1
    saved=list(csv.DictReader((folder/'metrics.csv').open(encoding='utf-8')))
    expected=[]
    blocked={x['case'] for x in manifest.get('blocked_cases',[])}
    for i,p in enumerate(json.loads((folder/'cases.json').read_text()),1):
        label=f'case{i:03d}_{p["name"]}'
        if label in blocked:
            expected.append((label,'simulation_completed','','BLOCKED'))
            continue
        n,a=read_raw(folder/(label+'.raw'))
        for metric,v,u,lim,status in metrics(p,n,a):
            expected.append((label,metric,v,status))
    assert len(expected)==len(saved)
    for (case,metric,value,status),row in zip(expected,saved):
        assert (case,metric,status)==(row['case'],row['metric'],row['status'])
        assert value==row['value']=='' or np.isclose(float(value),float(row['value']),rtol=1e-10,atol=1e-12)
    # Independent static KCL: threshold overdrive s=VREF, includes input bias and output resistance.
    p=manifest['parameters']['cases'][-1]
    if manifest['parameters'].get('suite')=='boundary':
        return dict(run=folder.name,hashes=checked,metrics=len(saved),cases=len(manifest['parameters']['cases']),
                    blocked_cases=sorted(blocked)),saved
    assert p['name']=='threshold_sweep'
    values={r['metric']:float(r['value']) for r in saved if r['case'].endswith('threshold_sweep') and r['value']!=''}
    s=(values['vk_final']/p['RA']+2*p['IB'])/(1/p['RA']+1/p['RB'])+p['VOSA']
    g=1/(p['RH']+p['RG'])
    fall=(s*(1/p['RT']+1/p['RBOT']+g)-p['IB'])/(1/p['RT']+g)
    mat=[[1/p['RT'],1/p['RH']],[1/p['RG'],-(1/p['RG']+1/p['RH']+.1)]]
    rhs=[s*(1/p['RT']+1/p['RH']+1/p['RBOT'])-p['IB'],-s/p['RH']-p['IB']-.1*p['VOL']]
    rise=np.linalg.solve(mat,rhs)[0]
    error=max(abs(fall-values['vfall']),abs(rise-values['vrise']))
    assert error<.002,(fall,rise,values)
    return dict(run=folder.name,hashes=checked,metrics=len(saved),cases=len(manifest['parameters']['cases']),
                blocked_cases=sorted(blocked),
                threshold_static_kcl_vfall=fall,threshold_static_kcl_vrise=rise,
                threshold_max_error_v=error),saved


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('runs',nargs=2,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    assert not args.output.exists(),'Do not overwrite evidence'
    results=[audit(p) for p in args.runs]
    x,y=results[0][1],results[1][1]
    assert len(x)==len(y)
    delta=0
    for a,b in zip(x,y):
        assert (a['case'],a['metric'],a['status'])==(b['case'],b['metric'],b['status'])
        if a['value']!='':
            assert b['value']!=''
            d=abs(float(a['value'])-float(b['value']))
            assert np.isclose(float(a['value']),float(b['value']),rtol=1e-8,atol=1e-10),(a,b)
            delta=max(delta,d)
        else: assert b['value']==''
    args.output.write_text(json.dumps(dict(status='PASS',evidence_level='TOOL_CHECK',
        audits=[x[0] for x in results],replay_max_absolute_delta_SI=delta,
        rendered_pages_equal=all(sha(args.runs[0]/f'pdf_page_{i}.png')['sha256']==
            sha(args.runs[1]/f'pdf_page_{i}.png')['sha256'] for i in range(1,7))
            if (args.runs[0]/'pdf_page_1.png').exists() else None),indent=2),encoding='utf-8')
    print(args.output)
