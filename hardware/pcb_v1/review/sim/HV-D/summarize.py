"""Tom tat ERC/DRC json theo loai vi pham. Dung: python summarize.py <run_dir> [-v] [-q]  (-q: bo qua canh bao thu vien/silk)"""
import json, sys, collections
SKIP = {'lib_footprint_issues', 'lib_symbol_issues', 'footprint_link_issues', 'silk_overlap', 'pin_to_pin'} if '-q' in sys.argv else set()
run = sys.argv[1]; verbose = '-v' in sys.argv
def desc(v):
    items = '; '.join(f"{i.get('description','')} @({i['pos']['x']:.2f},{i['pos']['y']:.2f})" for i in v.get('items', []))
    return f"  [{v['severity']}] {v['type']}: {v['description']} | {items}"
for b in ('Main_board', 'Cartridge_board'):
    for k in ('erc', 'drc'):
        d = json.load(open(f'{run}/{b}/{k}.json', encoding='utf8'))
        print('=====', b, k)
        lists = ([(s['path'], s['violations']) for s in d['sheets']] if k == 'erc'
                 else [(n, d.get(n, [])) for n in ('violations', 'unconnected_items', 'schematic_parity')])
        for n, l in lists:
            c = collections.Counter((v['type'], v['severity']) for v in l)
            print(n, dict(c))
            if verbose:
                for v in l:
                    if v['type'] not in SKIP: print(desc(v))
