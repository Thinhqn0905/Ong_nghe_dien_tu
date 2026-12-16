"""HV-B: trich bang chan->net tu Main_board.net (nguon su that). Usage: extract_pins.py Main_board.net outdir"""
import re,sys,json,hashlib,os,collections
net=sys.argv[1]; out=sys.argv[2]
t=open(net,encoding='utf8').read()
nets={}
for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]*)"\)(.*?)(?=\n    \(net |\n  \)\n)',t,re.S):
    nets[m.group(1)]=re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)(?: \(pinfunction "([^"]*)"\))?(?: \(pintype "([^"]*)"\))?',m.group(2))
pin={}  # (ref,pin)->(net,func)
for n,l in nets.items():
    for r,p,f,ty in l: pin[(r,p)]=(n,f,ty)
res={'nets':{n:[f"{r}.{p}" for r,p,_,_ in l] for n,l in nets.items()},
     'pins':{f"{r}.{p}":{'net':v[0],'func':v[1],'type':v[2]} for (r,p),v in pin.items()}}
os.makedirs(out,exist_ok=True)
json.dump(res,open(out+'/pins.json','w'),indent=1)
def dest(n,self_ref):
    return ', '.join(f"{r}.{p}" for r,p,_,_ in nets[n] if r!=self_ref)
with open(out+'/U2_pin_table.md','w',encoding='utf8') as f:
    for ref in ['U2','U3','USB1','D1','CN3','CN2','CN1']:
        f.write(f"\n## {ref}\n| pin | func | net | doi tac |\n|---|---|---|---|\n")
        ps=sorted([k for k in pin if k[0]==ref],key=lambda k:(len(k[1]),k[1]))
        for k in ps:
            n,fn,ty=pin[k]; f.write(f"| {k[1]} | {fn} | {n} | {dest(n,ref)} |\n")
print(open(out+'/U2_pin_table.md',encoding='utf8').read())
