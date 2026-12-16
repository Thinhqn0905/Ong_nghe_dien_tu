"""HV-E: doi chieu netlist KiCad (s-expr), BOM CSV, CN3/U3/CN1/CN2/J1, TP, net treo.
Usage: python -I analyze_interboard.py <Main.net> <Cart.net> <Main.csv> <Cart.csv> <outdir>
Chi doc input, ghi ket qua JSON + manifest vao outdir.
"""
import re, sys, json, hashlib, os, platform, datetime, csv, collections

def tokenize(s):
    # Tokenizer s-expr: '(' ')' va chuoi "..." (co escape \"), con lai la atom
    toks, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c in ' \t\r\n':
            i += 1
        elif c in '()':
            toks.append(c); i += 1
        elif c == '"':
            j = i + 1; buf = []
            while j < n and s[j] != '"':
                if s[j] == '\\' and j + 1 < n:
                    buf.append(s[j + 1]); j += 2
                else:
                    buf.append(s[j]); j += 1
            toks.append(('STR', ''.join(buf))); i = j + 1
        else:
            j = i
            while j < n and s[j] not in ' \t\r\n()':
                j += 1
            toks.append(s[i:j]); i = j
    return toks

def parse(toks):
    stack = [[]]
    for t in toks:
        if t == '(':
            stack.append([])
        elif t == ')':
            node = stack.pop(); stack[-1].append(node)
        else:
            stack[-1].append(t[1] if isinstance(t, tuple) else t)
    return stack[0][0]

def find_all(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]

def first(node, key):
    r = find_all(node, key)
    return r[0] if r else None

def val(node, key):
    f = first(node, key)
    return f[1] if f and len(f) > 1 else None

def load_netlist(path):
    tree = parse(tokenize(open(path, encoding='utf8').read()))
    comps = {}
    for c in find_all(first(tree, 'components') or [], 'comp'):
        ref = val(c, 'ref')
        comps[ref] = {'value': val(c, 'value'), 'footprint': val(c, 'footprint')}
    nets = []
    for n in find_all(first(tree, 'nets') or [], 'net'):
        nodes = []
        for nd in find_all(n, 'node'):
            nodes.append({'ref': val(nd, 'ref'), 'pin': val(nd, 'pin'),
                          'pinfunction': val(nd, 'pinfunction'), 'pintype': val(nd, 'pintype')})
        nets.append({'code': val(n, 'code'), 'name': val(n, 'name'), 'nodes': nodes})
    return comps, nets

def short(name):
    return name.split('/')[-1] if name else name

def load_bom(path):
    rows = {}
    with open(path, encoding='utf8', newline='') as f:
        for r in csv.DictReader(f):
            for ref in [x.strip() for x in r['Reference'].split(',') if x.strip()]:
                rows[ref] = {'value': r['Value'], 'footprint': r['Footprint'], 'qty_row': r['Qty']}
    return rows

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(65536), b''):
            h.update(b)
    return h.hexdigest()

def pinmap(nets):
    m = {}
    for n in nets:
        for nd in n['nodes']:
            m[(nd['ref'], nd['pin'])] = n['name']
    return m

def main():
    main_net, cart_net, main_csv, cart_csv, outdir = sys.argv[1:6]
    os.makedirs(outdir, exist_ok=True)
    res = {}
    boards = {}
    for label, netp, csvp in [('Main', main_net, main_csv), ('Cart', cart_net, cart_csv)]:
        comps, nets = load_netlist(netp)
        bom = load_bom(csvp)
        boards[label] = (comps, nets)
        pm = pinmap(nets)
        # 1. BOM <-> netlist
        only_net = sorted(set(comps) - set(bom))
        only_bom = sorted(set(bom) - set(comps))
        mism = []
        for r in sorted(set(comps) & set(bom)):
            a, b = comps[r], bom[r]
            if a['value'] != b['value'] or a['footprint'] != b['footprint']:
                mism.append({'ref': r, 'net_value': a['value'], 'bom_value': b['value'],
                             'net_fp': a['footprint'], 'bom_fp': b['footprint']})
        res[label + '_bom'] = {'only_in_netlist': only_net, 'only_in_bom': only_bom, 'mismatch': mism,
                               'n_netlist': len(comps), 'n_bom': len(bom)}
        # 2. net treo (1 node)
        single = [{'net': n['name'], 'node': n['nodes'][0]} for n in nets
                  if len(n['nodes']) == 1]
        res[label + '_single_node_nets'] = single
        # 3. Pin tables cho cac connector / TP / U
        table = {}
        for ref in ['CN1', 'CN2', 'CN3', 'U3', 'J1', 'U2', 'USB1']:
            if ref in comps:
                pins = sorted({p for (r, p) in pm if r == ref}, key=lambda x: int(re.sub(r'\D', '', x) or 0))
                table[ref] = [{'pin': p, 'net': pm.get((ref, p))} for p in pins]
        res[label + '_pins'] = table
        # 4. TP -> net va so sanh voi value
        tps = []
        for ref in sorted([r for r in comps if r and r.startswith('TP')], key=lambda x: int(x[2:])):
            net = pm.get((ref, '1'))
            tps.append({'ref': ref, 'value': comps[ref]['value'], 'net': net,
                        'label_matches_net': (short(net) or '').upper() == (comps[ref]['value'] or '').upper()})
        res[label + '_testpoints'] = tps
        res[label + '_nets'] = {n['name']: [f"{nd['ref']}.{nd['pin']}" for nd in n['nodes']] for n in nets}
    # 5. Cross-board: ghep theo ten net ngan (sau dau '/')
    cross = {}
    for label, (comps, nets) in boards.items():
        pass
    mnets = {short(n['name']): n for n in boards['Main'][1]}
    cnets = {short(n['name']): n for n in boards['Cart'][1]}
    res['cn3_main_nodes'] = {}
    main_pm = pinmap(boards['Main'][1]); cart_pm = pinmap(boards['Cart'][1])
    for p in range(1, 9):
        res['cn3_main_nodes'][p] = {'main_net': main_pm.get(('CN3', str(p))),
                                    'cart_net': cart_pm.get(('CN3', str(p)))}
    res['u3_main_nodes'] = {}
    for p in range(1, 7):
        res['u3_main_nodes'][p] = main_pm.get(('U3', str(p)))
    res['cn1_cn2_j1'] = {}
    for ref in ['CN1', 'CN2', 'J1']:
        res['cn1_cn2_j1'][ref] = {str(p): main_pm.get((ref, str(p))) for p in range(1, 4 if ref == 'J1' else 3)}
    # Cart-side cap/rail info
    res['cart_caps'] = {r: boards['Cart'][0][r] for r in sorted(boards['Cart'][0]) if r.startswith('C')}
    res['main_caps'] = {r: boards['Main'][0][r] for r in sorted(boards['Main'][0]) if r.startswith('C')}
    # Ghi JSON
    with open(os.path.join(outdir, 'result.json'), 'w', encoding='utf8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    inputs = [main_net, cart_net, main_csv, cart_csv]
    manifest = {
        'id': 'HV-E', 'script': 'analyze_interboard.py',
        'command': ' '.join(['python', '-I', os.path.basename(__file__)] + sys.argv[1:]),
        'python': platform.python_version(), 'platform': platform.platform(),
        'utc': datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ'),
        'inputs': {os.path.basename(p): sha256(p) for p in inputs},
        'outputs': {'result.json': sha256(os.path.join(outdir, 'result.json'))},
    }
    with open(os.path.join(outdir, 'manifest.json'), 'w', encoding='utf8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ['Main_bom', 'Cart_bom']}, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
