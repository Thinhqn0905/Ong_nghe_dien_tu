"""Tao manifest.json cho run HV-D: sha256 input, phien ban kicad-cli, lenh. Dung: python make_manifest.py <run_dir>"""
import hashlib, json, subprocess, sys, pathlib, datetime
run = pathlib.Path(sys.argv[1]); src = pathlib.Path(__file__).resolve().parents[3]
K = r"C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
inputs = {p.relative_to(src).as_posix(): sha(p) for b in ('Main_board', 'Cartridge_board') for p in sorted((src / b).rglob('*')) if p.is_file() and p.suffix in ('.kicad_pcb', '.kicad_sch', '.kicad_pro', '.net', '.csv', '.rpt', '.gbr', '.drl', '.gbrjob')}
outputs = {p.relative_to(run).as_posix(): sha(p) for p in sorted(run.rglob('*')) if p.is_file() and p.name != 'manifest.json'}
m = {'id': 'HWV1_HV-D', 'utc': run.name.split('_')[0], 'created': datetime.datetime.utcnow().isoformat() + 'Z',
     'kicad_cli': subprocess.run([K, '--version'], capture_output=True, text=True).stdout.strip(),
     'working_copy': 'E:/PROJECTS/ongnghe/temp/scratch/HV-D/<board>/ (ban sao tu hardware/pcb_v1, snapshot khong bi sua)',
     'commands': ['kicad-cli sch erc --severity-all --format json -o <run>/<board>/erc.json <board>.kicad_sch',
                  'kicad-cli pcb drc --schematic-parity --severity-all --format json --all-track-errors -o <run>/<board>/drc.json <board>.kicad_pcb',
                  'kicad-cli pcb export gerbers --no-protel-ext --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts (so voi Gerber designer)',
                  'kicad-cli pcb export drill --format excellon --excellon-separate-th',
                  'kicad python: pcb_dump.py, decoupling.py, antenna.py, analog_digital.py, narrow_power.py, gnd_pour.py, misc.py (hardware/pcb_v1/review/sim/HV-D/)'],
     'evidence_level': 'TOOL_CHECK', 'inputs_sha256': inputs, 'outputs_sha256': outputs}
(run / 'manifest.json').write_text(json.dumps(m, indent=1), encoding='utf8'); print(len(inputs), 'inputs', len(outputs), 'outputs')
