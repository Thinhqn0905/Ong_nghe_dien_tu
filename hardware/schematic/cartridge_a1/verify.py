"""Run mới: tái sinh source, ERC/netlist/BOM, thử lỗi cố ý, PDF/PNG 150 dpi."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

from check_netlist import CAP_SYMBOLS, EXPECTED, VALUES, read_netlist

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
KICAD = Path("C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe")
LIBROOT = KICAD.parents[1] / "share/kicad"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes(directory):
    return {p.relative_to(directory).as_posix(): digest(p) for p in sorted(directory.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


def run(repeat_of):
    started = datetime.now(timezone.utc)
    directory = MAIN/'runs'/f'{started:%Y%m%dT%H%M%SZ}_V2-W2C_schematic'
    directory.mkdir(parents=True)
    print(directory, flush=True)
    manifest = dict(run_id=directory.name, test_id='V2-W2C', evidence_level='DESIGN_ASSUMPTION',
                    started_utc=started.isoformat(), command=[], tools={'Python':sys.version}, inputs={},
                    parameters={'render_dpi':150,'pages':4,'gain_v_v':10,'MCLK_hz':4096000},
                    assumptions=['A1/D-V2-08/09/20/21; strap 000 qua 3 x 10k; ICD08',
                                 'Footprint và J1 fixture cartridge PROVISIONAL'],
                    limitations=['ERC/netlist là kiểm CAD, không đo điện/noise/fit',
                                 'Nguồn 5 V, procurement và VINR termination cần bench'],outcome='FAIL')
    metrics=[]

    def command(log,*argv,expected_failure=False):
        argv=list(map(str,argv)); manifest['command'].append(argv)
        result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=directory,timeout=180)
        (directory/log).write_bytes(result.stdout)
        if expected_failure:
            assert result.returncode != 0, log
        else:
            result.check_returncode()
        return result.stdout.decode('utf-8',errors='replace').strip()

    try:
        manifest['tools']['KiCad']=command('kicad.log',KICAD,'version')
        manifest['baseline_commit']=command('baseline.log','git','-C',REPO,'rev-parse','HEAD')
        inputs=directory/'inputs'
        paths=[*(HERE/p for p in ['generate.py','check_netlist.py','verify.py','pin_audit.json','cartridge_a1.net','bom_analog.csv']),
               HERE.parent/'main/generate.py', REPO/'docs/design/sourcing/sourcing_v2.csv',
               REPO/'docs/design/afe/sources.json', REPO/'docs/design/afe/reference_netlist.md', REPO/'decisions/DECISIONS.md',
               REPO/'docs/design/afe/bom_analog.csv', REPO/'docs/design/afe/cap_selection.md', REPO/'hardware/handoff/07_bom.csv',
               REPO/'hardware/handoff/08_pin_map_icd.md',REPO/'hardware/handoff/11_connector_mechanical.md']
        for path in paths:
            target=inputs/path.relative_to(REPO); target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(path,target)
        manifest['inputs'].update({str(p.relative_to(directory)):digest(p) for p in inputs.rglob('*') if p.is_file()})
        for source in json.loads((REPO/'docs/design/afe/sources.json').read_text(encoding='utf-8')):
            if source.get('revision') not in {'DS-000139 / 1.1','DS20001685F','SLES177B'}: continue
            path=Path(source['absolute_path']); assert path.read_bytes().startswith(b'%PDF')
            assert digest(path)==source['sha256'], path
            manifest['inputs'][str(path)]={'sha256':digest(path),'url':source['urls'],
                                          'accessed_utc':source['accessed_utc']}
        for path in [KICAD,*(LIBROOT/'symbols'/f'{lib}.kicad_sym' for lib in ['Device','Connector','power'])]:
            manifest['inputs'][str(path)]=digest(path)
        jst=MAIN/'references/datasheets/JST_XH_eXH.pdf'
        assert jst.read_bytes().startswith(b'%PDF')
        manifest['inputs'][str(jst)]={'sha256':digest(jst),'url':'https://www.jst-mfg.com/product/pdf/eng/eXH.pdf',
                                     'accessed_utc':started.isoformat(),'reuse':'ICD08 source local'}
        scripts=inputs/'hardware/schematic/cartridge_a1'; source=directory/'source'
        command('generate.log',sys.executable,scripts/'generate.py','--output-dir',source)
        sch=source/'cartridge_a1.kicad_sch'; net=directory/'cartridge_a1.net'
        command('erc.log',KICAD,'sch','erc','--exit-code-violations',sch,'-o',directory/'erc.rpt')
        assert re.search(r'Errors\s+0\s+Warnings\s+0',(directory/'erc.rpt').read_text(encoding='utf-8'))
        command('netlist.log',KICAD,'sch','export','netlist','--format','kicadxml',sch,'-o',net)
        command('check.log',sys.executable,scripts/'check_netlist.py',net,'--bom',source/'bom_analog.csv')
        command('check_versioned.log',sys.executable,scripts/'check_netlist.py',scripts/'cartridge_a1.net')
        assert (source/'bom_analog.csv').read_text(encoding='utf-8') == (scripts/'bom_analog.csv').read_text(encoding='utf-8'), 'BOM lưu trong repo khác BOM sinh lại'
        assert read_netlist(net)==read_netlist(scripts/'cartridge_a1.net'),'Netlist sinh lại khác bản lưu trong repo'
        cap_rows = {row['ref']: row for row in csv.DictReader((source/'bom_analog.csv').read_text(encoding='utf-8').splitlines())
                    if row['ref'] in CAP_SYMBOLS}
        afe_rows = csv.DictReader((inputs/'docs/design/afe/bom_analog.csv').read_text(encoding='utf-8-sig').splitlines())
        assert {row['ref']: row for row in afe_rows if row['ref'] in CAP_SYMBOLS} == cap_rows
        handoff = csv.DictReader((inputs/'hardware/handoff/07_bom.csv').read_text(encoding='utf-8-sig').splitlines())
        handoff_caps = {}
        for row in handoff:
            if row['branch'] != 'ANALOG_ICS40730':
                continue
            refs = [ref.removeprefix('A1.') for ref in row['reference'].split('/')]
            for ref in refs:
                if ref in cap_rows:
                    assert ref not in handoff_caps and int(row['qty_per_set']) == len(refs), ref
                    handoff_caps[ref] = (row['mpn'], row['status'], row['supplier_url'])
        assert handoff_caps == {ref: (row['mpn'], row['procurement_status'], row['source_url'])
                                for ref, row in cap_rows.items()}
        reference=(inputs/'docs/design/afe/reference_netlist.md').read_text(encoding='utf-8')
        icd=(inputs/'hardware/handoff/08_pin_map_icd.md').read_text(encoding='utf-8')
        header=dict(re.findall(r'^\| ([1-8]) \| `([A-Z0-9_]+)` \|',reference,re.M))
        assert len(header)==8 and header==dict(re.findall(r'^\| ([1-8]) \| ([A-Z0-9_]+)',icd,re.M))
        nets,_=read_netlist(net)
        for pin,name in header.items():
            name={'GND_PWR':'GND','GND_IO':'GND','DIN':'ADC_DOUT'}.get(name,name)
            assert f'J1:{pin}' in nets[name],(pin,name)
        # Kỳ vọng pin độc lập; đọc symbol thực, không lấy mapping từ bộ sinh.
        audit=json.loads((scripts/'pin_audit.json').read_text(encoding='utf-8'))
        sys.path.insert(0,str(scripts))
        from generate import draw
        symbol_text=(source/'lib/AnalogV2.kicad_sym').read_text(encoding='utf-8')
        for symbol,entry in audit.items():
            match=re.search(r'\(symbol "'+re.escape(symbol)+'"',symbol_text)
            block=draw.balanced(symbol_text,match.start()); actual={}
            for pin in re.finditer(r'\(pin \w+ line ',block):
                pb=draw.balanced(block,pin.start())
                actual[re.search(r'\(number "([^"]+)"',pb)[1]]=re.search(r'\(name "([^"]+)"',pb)[1]
            assert actual==entry['pins'],symbol
        fp=(source/'AnalogV2.pretty/ICS-40730_DS000139.kicad_mod').read_text(encoding='utf-8')
        assert [(m[1],m[2],m[3]) for m in re.finditer(r'\(pad "([123])" smd circle \(at ([\d.-]+) ([\d.-]+)\)',fp)] == [('1','-1.68','-1.2'),('2','-1.68','0'),('3','-1.68','1.2')]
        assert '(at 0.66 0) (size 2 2) (drill 2)' in fp
        assert '(end 0 0) (width 0.3)' in fp and '(size 0.9 0.9)' in fp
        assert set(re.findall(r'\(pad "([^"]*)"',fp)) == {'1','2','3','4',''}
        # Khe paste tối thiểu tính cả đầu cung tròn, không chỉ khoảng cách tâm nét.
        paste_start=re.search(r'\(fp_arc \(start ([\d.-]+) ([\d.-]+)\)',fp)
        assert 0.149 <= 2*float(paste_start[2])-0.15 <= 0.151
        # Kiểm mọi footprint có thật, gồm thư viện local; ghi hash để nhận diện đúng phiên bản.
        for row in csv.DictReader((source/'bom_analog.csv').open(encoding='utf-8')):
            lib,name=row['footprint'].split(':')
            path=(source/'AnalogV2.pretty' if lib=='AnalogV2' else LIBROOT/'footprints'/f'{lib}.pretty')/(name+'.kicad_mod')
            assert path.is_file(), path
            manifest['inputs'][str(path)]=digest(path)
        negative_cases = ['swap_connector_1_8','swap_connector_3_8','wrong_gain','ground_out_minus',
                          'hard_strap_md0','wrong_strap_value','reverse_c10','wrong_c2_mpn','wrong_c14_footprint']
        for case in negative_cases:
            tree=ET.parse(net)
            if case.startswith('swap_connector_'):
                first=case.split('_')[-2]
                for node in tree.findall('nets/net/node'):
                    if node.attrib['ref']=='J1' and node.attrib['pin'] in {first,'8'}:
                        node.set('pin',{first:'8','8':first}[node.attrib['pin']])
            elif case=='wrong_gain':
                next(c for c in tree.findall('components/comp') if c.attrib['ref']=='R2').find('value').text='19k 0.1%'
            elif case=='wrong_strap_value':
                next(c for c in tree.findall('components/comp') if c.attrib['ref']=='R7').find('value').text='0R'
            elif case=='reverse_c10':
                for node in tree.findall('nets/net/node[@ref="C10"]'):
                    node.set('pin', {'1': '2', '2': '1'}[node.attrib['pin']])
            elif case=='wrong_c2_mpn':
                tree.find('components/comp[@ref="C2"]/fields/field[@name="MPN"]').text = 'UWT1C100MCL1GB'
            elif case=='wrong_c14_footprint':
                tree.find('components/comp[@ref="C14"]/footprint').text = 'Capacitor_SMD:CP_Elec_5x5.4'
            elif case=='hard_strap_md0':
                nets=tree.find('nets')
                md0=next(n for n in nets if n.attrib['name'].rsplit('/',1)[-1]=='MD0')
                gnd=next(n for n in nets if n.attrib['name'].rsplit('/',1)[-1]=='GND')
                node=next(n for n in md0.findall('node') if n.attrib['ref']=='U3')
                md0.remove(node); gnd.append(node)
            else:
                nets=tree.find('nets'); nc=next(n for n in nets if n.attrib['name'].startswith('unconnected-'))
                gnd=next(n for n in nets if n.attrib['name'].rsplit('/',1)[-1]=='GND')
                gnd.append(nc.find('node')); nets.remove(nc)
            bad=directory/(case+'.net'); tree.write(bad,encoding='utf-8')
            command(case+'.log',sys.executable,scripts/'check_netlist.py',bad,'--bom',source/'bom_analog.csv',expected_failure=True)
        pdf=directory/'cartridge_a1.pdf'
        command('pdf.log',KICAD,'sch','export','pdf',sch,'-o',pdf)
        document=pymupdf.open(pdf); assert len(document)==4
        for i,page in enumerate(document,1): page.get_pixmap(dpi=150).save(directory/f'page-{i}.png')
        (directory/'footprint').mkdir()
        command('footprint.log',KICAD,'fp','export','svg',source/'AnalogV2.pretty','-o',directory/'footprint',
                '--layers','F.Cu,F.Paste,F.Fab,F.SilkS,Edge.Cuts','--sp')
        svg=next((directory/'footprint').glob('*.svg'))
        svgdoc=pymupdf.open(svg); pix=svgdoc[0].get_pixmap(matrix=pymupdf.Matrix(16,16))
        pix.save(directory/'mic-footprint.png')
        if repeat_of:
            assert hashes(source)==hashes(repeat_of/'source'),'Source khác lần trước'
            assert read_netlist(net)==read_netlist(repeat_of/'cartridge_a1.net')
            for page in directory.glob('page-*.png'): assert digest(page)==digest(repeat_of/page.name), page
            assert digest(directory/'mic-footprint.png')==digest(repeat_of/'mic-footprint.png')
            manifest['repeat_of']=str(repeat_of)
        for name,value,unit in [('erc_errors',0,'lỗi'),('erc_warnings',0,'cảnh báo'),('nets',len(EXPECTED),'net'),
                                ('parts_bom_footprints',len(VALUES),'linh kiện'),('NC',1,'chân'),('pin_audit',34,'chân'),
                                ('negative_controls',len(negative_cases),'case'),('header_icd_schematic',8,'chân'),
                                ('versioned_nets_match',len(EXPECTED),'net'),('pdf_pages',4,'trang'),('render_dpi',150,'dpi')]:
            metrics.append([name,'A1',value,unit,value,'PASS','erc.rpt / check.log / pin_audit.json'])
        manifest['outcome']='PASS'
        manifest['visual_review']='PENDING: cần xem page-1..4.png và mic-footprint.png, ghi handoff'
    except Exception as error:
        manifest['error']=str(error)
        raise
    finally:
        with (directory/'metrics.csv').open('w',encoding='utf-8',newline='') as stream:
            writer=csv.writer(stream); writer.writerow(['metric','case','value','unit','limit','status','source_file']); writer.writerows(metrics)
        manifest['outputs']={p.relative_to(directory).as_posix():digest(p) for p in directory.rglob('*')
                             if p.is_file() and 'inputs' not in p.relative_to(directory).parts and '__pycache__' not in p.parts}
        (directory/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return directory


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--repeat-of',type=Path)
    run(parser.parse_args().repeat_of)
