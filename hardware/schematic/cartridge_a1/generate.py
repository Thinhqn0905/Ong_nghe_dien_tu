"""Sinh schematic A1 KiCad 10; tái dùng Sheet/label/port V1, không tạo layout."""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import re
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location("v1_draw", HERE.parent / "main/generate.py")
draw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(draw)
draw.PROJECT = "cartridge_a1"
draw.ROOT = str(uuid.uuid5(uuid.NAMESPACE_URL, "analog_v2/root"))
draw.uid = lambda key: str(uuid.uuid5(uuid.NAMESPACE_URL, "analog_v2/" + key))
draw.DEFAULT_MPN = {}
draw.STANDARD = {"Device": ("R", "C", "C_Polarized"), "Connector": ("TestPoint",),
                 "power": ("PWR_FLAG",)}
Sheet, q, xy = draw.Sheet, draw.q, draw.xy
MIC = "https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf"
AMP = "https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf"
ADC = "https://www.ti.com/lit/ds/symlink/pcm1808.pdf"
JST = "https://www.jst-mfg.com/product/pdf/eng/eXH.pdf"
TDK_COUPLING = "C2012X7R1E225K125AB"
UWT_BYPASS = "UWT1C100MCL1GB"
CAP_MPN = {"C2": TDK_COUPLING, "C7": TDK_COUPLING,
           **dict.fromkeys(("C10", "C12", "C14"), UWT_BYPASS)}
CAP_DATASHEET = {
    TDK_COUPLING: "https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C2012X7R1E225K125AB",
    UWT_BYPASS: "https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uwt.pdf",
}
CAP_SOURCING = {
    TDK_COUPLING: ("https://www.lcsc.com/zh-TW/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_tdk-c2012x7r1e225k125ab_C2170308.html",
                   "Pad 0805 và stencil chờ kỹ sư duyệt. "
                   "Alternate CONDITIONAL cho A1.C2/C7: Samsung CL21B225KAFNNNE (LCSC C19110, NRND) "
                   "hoặc Yageo CC0805KKX7R8BB225 (LCSC C277470). "
                   "Ceff sàng lọc 1,515 µF hoặc 1,599 µF tương ứng. Nguồn mua và land chờ duyệt."),
    UWT_BYPASS: ("https://www.lcsc.com/fr/product-detail/C445074.html",
                 "Pad 1 (+) về nút dương, pad 2 (−) về GND."),
}
TP_NETS = ["VBIAS", "AMP_OUT", "ADC_VREF", "MCLK", "BCLK", "WS", "ADC_DOUT",
           "5V_ANA", "3V3_CART", "GND", "MIC_P", "AFE_IN", "VMID", "ADC_L"]


def libraries():
    for lib, names in draw.STANDARD.items():
        for name in names:
            draw.LIBS[f"{lib}:{name}"] = draw.standard_symbol(lib, name)
    draw.custom("ICS-40730", [(1, "VDD", -6, "power_in"), (4, "GND", 6, "power_in")],
                [(2, "OUT+", -6, "output"), (3, "OUT-", 6, "output")], width=12, height=11)
    draw.custom("MCP6022", [(3, "INA+", -16, "input"), (2, "INA-", -8, "input"),
                            (5, "INB+", 22, "input"), (6, "INB-", 30, "input"),
                            (8, "VDD", -42, "power_in")],
                [(1, "OUTA", -16, "output"), (7, "OUTB", 22, "output"),
                 (4, "VSS", 48, "power_in")], width=15, height=53)
    draw.custom("PCM1808", [(3, "VCC 5V", -48, "power_in"), (4, "VDD 3V3", -18, "power_in"),
                            (13, "VINL", 8, "input"), (14, "VINR", 24, "input"),
                            (1, "VREF", 42, "passive"), (2, "AGND", 56, "power_in"),
                            (5, "DGND", 64, "power_in")],
                [(6, "SCKI", -30, "input"), (8, "BCK", -22, "input"),
                 (7, "LRCK", -14, "input"), (9, "DOUT", -6, "output"),
                 (10, "MD0", 10, "input"), (11, "MD1", 18, "input"),
                 (12, "FMT", 26, "input")], width=18, height=69)
    draw.connector("J_CART_8", [], [(i, name, -21 + (i-1)*6) for i, name in enumerate(
        ["3V3", "GND_PWR", "BCLK", "WS", "GND_IO", "DIN", "MCLK", "5V_ANA"], 1)],
        width=13, height=26)


def stub(s, net, point, dx=-18):
    end = (point[0]+dx, point[1])
    s.wire(point, end)
    s.label(net, end, left=dx < 0)


def port(s, net, point, dx=-18):
    s.port(net, point, (point[0]+dx, point[1]), left=dx < 0)


def passive(s, ref, value, x, y, *, horizontal=False, polarized=False, reverse=False):
    resistor = ref.startswith("R")
    lib = "Device:R" if resistor else "Device:C_Polarized" if polarized else "Device:C"
    size = "0603_1608" if resistor or value in {"100nF", "10nF C0G"} else "0805_2012"
    fp = f'{"Resistor" if resistor else "Capacitor"}_SMD:{"R" if resistor else "C"}_{size}Metric'
    if polarized:
        fp = "Capacitor_SMD:CP_Elec_5x5.4" if ref=="C3" else "Capacitor_SMD:CP_Elec_4x5.4"
    mpn = CAP_MPN.get(ref, "")
    note = "D-V2-21; PROVISIONAL; LCSC ngoại lệ chờ duyệt" if mpn else "PROVISIONAL; exact MPN chưa được sourcing xác nhận"
    pins = s.symbol(lib, ref, value, x, y, angle=(270 if reverse else 90) if horizontal else 0,
                    fields=((0,-9),(0,-6)) if horizontal else ((10,-1),(10,2)),
                    footprint=fp, mpn=mpn, datasheet=CAP_DATASHEET.get(mpn, ""), note=note)
    return pins


def microphone(s):
    u = s.symbol("Stetho:ICS-40730", "U1", "ICS-40730", 108,68,
                 fields=((0,-19),(0,-16)), mpn="ICS-40730", datasheet=MIC,
                 footprint="AnalogV2:ICS-40730_DS000139", note="DS-000139 Rev1.1 tr.6,11,13; bottom-port")
    c1=passive(s,"C1","100nF",74,68)
    s.wire(u[1],(74,62),c1[1]); port(s,"3V3_CART",(74,62),-25)
    s.wire(u[4],(74,74),c1[2]); port(s,"GND",(74,74),-25)
    s.junction((74,62)); s.junction((74,74)); s.nc(u[3])
    c2=passive(s,"C2","2.2uF 25V",159,62,horizontal=True)
    s.wire(u[2],(141,62),c2[1]); s.wire((141,62),(141,42)); port(s,"MIC_P",(141,42),12)
    s.junction((141,62))
    r1=passive(s,"R1","100k 1%",197,92)
    s.wire(c2[2],(197,62),(197,89),r1[1]); port(s,"AFE_IN",(197,62),35)
    s.junction((197,62)); s.wire(r1[2],(197,116)); port(s,"VBIAS",(197,116),35)
    s.note("A1: OUT- để hở theo DS-000139 tr.8. Không nối chân 3 xuống GND.",37,148)
    s.note("C1 sát chân 1/4. C2 không phân cực; Cin hiệu dụng >= 1,1 uF (D-V2-08).",37,157)
    s.note("Bottom-port: lỗ PCB khuyến nghị Ø2 mm, tối thiểu Ø1,5 mm (tr.11).\n"
           "Land 1:1: pad 1/2/3 Ø0,9; pitch 1,2; ring GND Ø2,9/2,3; tâm cách 2,34 mm.\n"
           "Không che lỗ bằng keo/paste. Package 4,72 x 3,76 x 3,50 mm (tr.13).\n"
           "Footprint PROVISIONAL; stencil và chiều pin 1 cần kỹ sư review trước layout.",37,169)


def amplifier(s):
    u = s.symbol("Stetho:MCP6022", "U2", "MCP6022-I/SN", 160,91,
                 fields=((0,-61),(0,-58)),mpn="MCP6022-I/SN",datasheet=AMP,
                 footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",note="DS20001685F tr.15 bảng3-1")
    c4=passive(s,"C4","100nF",105,59)
    c5=passive(s,"C5","1uF 10V",80,59)
    s.wire(u[8],(105,49),(80,49),(50,49)); port(s,"5V_ANA",(50,49),-20)
    for x,c in [(80,c5),(105,c4)]:
        s.wire((x,49),c[1]); s.junction((x,49))
        s.wire(c[2],(x,70),(35 if x==80 else 80,70)); s.junction((80,70))
    s.wire((35,70),(35,165),(70,165),(100,165),(245,165),(270,165))
    s.wire(u[4],(245,139),(245,165)); s.junction((245,165))
    port(s,"GND",(35,165),-5)
    port(s,"AFE_IN",u[3],-22)
    r2=passive(s,"R2","9k 0.1%",172,22,horizontal=True,reverse=True)
    r3=passive(s,"R3","1k 0.1%",128,94)
    s.wire(u[1],(215,75),(215,22),r2[1]); s.junction((215,75))
    s.wire(r2[2],(128,22),(128,83),u[2]); s.junction((128,83)); s.label("FB",(128,83),left=True)
    s.wire((128,83),r3[1]); s.wire(r3[2],(128,150),(215,150))
    # VBIAS cắt VMID không có junction; B hồi tiếp trực tiếp, R3 về VBIAS.
    s.wire(u[6],(137,121),(137,155),(215,155),(215,150),(215,113),u[7])
    s.junction((215,150)); s.junction((215,113)); port(s,"VBIAS",(215,113),22)
    r4=passive(s,"R4","10k 1%",70,93)
    r5=passive(s,"R5","10k 1%",70,132)
    c3=passive(s,"C3","47uF 10V",100,132,polarized=True)
    s.wire((50,49),(50,81),(70,81),r4[1]); s.junction((50,49))
    s.wire(r4[2],(70,113),(100,113),u[5]); s.junction((70,113)); s.junction((100,113))
    s.wire((70,113),r5[1]); s.wire((100,113),c3[1])
    for x,c in [(70,r5),(100,c3)]:
        s.wire(c[2],(x,165)); s.junction((x,165))
    port(s,"VMID",(70,113),-25)
    r6=passive(s,"R6","100R 1%",245,75,horizontal=True)
    c6=passive(s,"C6","10nF C0G",270,100)
    c7=passive(s,"C7","2.2uF 25V",300,75,horizontal=True)
    s.wire((215,75),(225,75),r6[1]); s.junction((225,75))
    s.wire((225,75),(225,90)); port(s,"AMP_OUT",(225,90),12)
    s.wire(r6[2],(270,75),c7[1]); s.junction((270,75)); s.label("AA",(270,75))
    s.wire((270,75),c6[1]); s.wire(c6[2],(270,165)); s.junction((270,165))
    port(s,"ADC_L",c7[2],5)
    s.note("G = 1 + 9k/1k = 10. Feedback lấy trước R6. Pin đối chiếu: DS20001685F tr.15.\n"
           "VMID = 5V/2, buffer B -> VBIAS. C3 (+) ở VMID; không gắn tụ lớn vào OUTB.\n"
           "C7 không phân cực, hiệu dụng >=1,1 uF. RC 100R/10nF ≈159 kHz; không là lọc Nyquist.\n"
           "Nguồn 5 V và noise/stability thật: PENDING_HARDWARE. Discard đề xuất >=3,5 s.",34,200,size=1.35)


def adc(s):
    u = s.symbol("Stetho:PCM1808", "U3", "PCM1808PWR",195,100,
                 fields=((0,-77),(0,-74)),mpn="PCM1808PWR",datasheet=ADC,
                 footprint="Package_SO:TSSOP-14_4.4x5mm_P0.65mm",note="SLES177B tr.3,16,17,19,21; slave")
    for pin,net,y,ceramic,bulk in [
        (3,"5V_ANA",52,"C9","C10"),
        (4,"3V3_CART",82,"C11","C12"),
        (1,"ADC_VREF",142,"C13","C14")]:
        s.wire(u[pin],(155,y),(125,y),(105,y)); port(s,net,(105,y),-22)
        for x,ref,value,polarized in [(155,ceramic,"100nF",False),(125,bulk,"10uF 16V",True)]:
            c=passive(s,ref,value,x,y+7,polarized=polarized)
            s.wire((x,y),c[1]); s.junction((x,y))
            s.wire(c[2],(x,y+16),(95 if x==125 else 125,y+16)); s.junction((125,y+16))
    c8=passive(s,"C8","2.2uF >=10V",145,131)
    s.wire(u[14],(145,124),c8[1]); s.label("ADC_R",(145,124),left=True)
    s.wire(c8[2],(145,138),(95,138)); s.junction((95,138))
    s.wire((95,68),(95,98),(95,138),(95,158),(95,174),(160,174),(255,174),(280,174),(305,174))
    s.wire(u[2],(160,156),(160,164),u[5]); s.junction((160,164))
    s.wire((160,164),(160,174)); s.junction((160,174)); port(s,"GND",(95,174),-12)
    port(s,"ADC_L",u[13],-28)
    for pin,net in [(6,"MCLK"),(8,"BCLK"),(7,"WS")]: port(s,net,u[pin],25)
    r = s.symbol("Device:R", "R28", "0Ω", 240,94, angle=90, fields=((0,-5),(0,-3)),
                 mpn=draw.SERIES_JUMPER_MPN, note=draw.SERIES_JUMPER_NOTE)
    s.wire(u[9], r[1])
    s.label("ADC_DOUT_SRC", (220,94))
    port(s,"ADC_DOUT",r[2],29)
    for pin,ref,net,x in [(10,"R7","MD0",255),(11,"R8","MD1",280),(12,"R9","FMT",305)]:
        r=passive(s,ref,"10k 1%",x,150)
        s.wire(u[pin],(x,u[pin][1]),r[1]); s.label(net,(x,u[pin][1]))
        s.wire(r[2],(x,174))
    s.junction((255,174)); s.junction((280,174))
    s.note("FMT/MD0/MD1 = 0/0/0 qua R9/R7/R8, mỗi chân 10 kΩ xuống DGND (SLES177B tr.20 §8.2.2.1).\n"
           "Slave, Philips I2S 24 bit / slot 32. MCLK GPIO8 =4,096 MHz; BCK GPIO4 =1,024 MHz; LRCK GPIO5 =16 kHz.\n"
           "DOUT -> A1.R28 (0 Ω) -> J1.6 -> MAIN.J7.6 -> GPIO21 (D-V3M-10), slot trái. 64 BCK/frame; SLES177B tr.14/16/17.\n"
           "VREF chỉ decouple C13/C14; không tải làm VBIAS. VCC 5 V, VDD 3,3 V (tr.19 Fig26).\n"
           "AGND/DGND cùng GND, nối dưới IC; tụ sát chân theo tr.21 §10.1.2.\n"
           "VINR ghép AC xuống GND bằng C8: DESIGN_ASSUMPTION, cần test A-B01; không short DC.",34,190,size=1.35)


def root(children):
    s = Sheet("01_Giao_dien_va_diem_do",1)
    for child,x in zip(children,[70,166,262]):
        y,w,h=40,53,73
        pins=[]
        for i,(net,kind) in enumerate(child.ports.items()):
            point=(x,48+i*7)
            s.pin_ends.add(point)
            pins.append(f'(pin {q(net)} {kind} (at {xy(*point)} 180) '
                        f'(effects (font (size 1.27 1.27)) (justify left)) (uuid {q(draw.uid(child.name+net))}))')
            stub(s,net,point,-12)
        s.items.append(f'''(sheet (at {xy(x,y)}) (size {xy(w,h)})
          (stroke (width 0.254) (type default)) (fill (color 0 0 0 0)) (uuid {q(child.uuid)})
          (property "Sheetname" {q(child.name)} (at {xy(x,y-6)} 0) (effects (font (size 1.1 1.1)) (justify left)))
          (property "Sheetfile" {q(child.name+'.kicad_sch')} (at {xy(x,y-3)} 0) (effects (font (size 1 1)) (justify left)))
          {' '.join(pins)}
          (instances (project "cartridge_a1" (path {q('/'+draw.ROOT)} (page {q(child.page)})))))''')
        s.note(["ICS-40730\nOUT+ / Cin","MCP6022\nBias / gain 10x","PCM1808\nSlave I2S"][children.index(child)],x+8,y+22,size=1.6)
    j=s.symbol("Stetho:J_CART_8","J1","B8B-XH-A(LF)(SN)",42,160,
               fields=((0,-34),(0,-31)),mpn="B8B-XH-A(LF)(SN)",datasheet=JST,
               footprint="Connector_JST:JST_XH_B8B-XH-A_1x08_P2.50mm_Vertical",
               note="PROVISIONAL fixture cartridge; câble XHP-8 1:1 vers J_CART main; ICD08")
    for pin,net in enumerate(["3V3_CART","GND","BCLK","WS","GND","ADC_DOUT","MCLK","5V_ANA"],1):
        stub(s,net,j[pin],17)
    for i,net in enumerate(TP_NETS,1):
        x=126+((i-1)%7)*28; y=145+((i-1)//7)*43
        p=s.symbol("Connector:TestPoint",f"TP{i}",net,x,y,fields=((0,-11),(0,-8)),
                   footprint="TestPoint:TestPoint_Pad_D1.5mm",note="PROVISIONAL, probe điện dung thấp")[1]
        s.wire(p,(x,y+9),(x+14,y+9)); s.label(net,(x+14,y+9),left=True)
    for net,x in [("3V3_CART",127),("5V_ANA",186),("GND",245)]:
        s.supply("PWR_FLAG",(x,123)); s.wire((x,123),(x+9,123)); s.label(net,(x+9,123))
    s.note("ICD 08: 1=3V3, 2=GND, 3=BCLK, 4=WS, 5=GND, 6=DIN, 7=MCLK GPIO8, 8=5V.\n"
           "J1: đầu fixture trên cartridge; nối 1:1 tới main bằng XHP-8/SXH-001T-P0.6, kiểm continuity.\n"
           "Chỉ thay cartridge khi tắt mọi nguồn; một DOUT. 5V_ANA chưa duyệt nguồn từ pin/USB thô.\n"
           "PROVISIONAL / CONDITIONAL: source tham chiếu, không layout; rail/noise/fit PENDING_HARDWARE.\n"
           "CẢNH BÁO: J1.3 = BCLK logic 3V3; 5 V chỉ ở J1.8. Không cắm theo header C1 cũ.",30,207,size=1.25)
    return s


def mic_footprint():
    # DS tr.6 (top view) xoay 90°: 1/2/3 bên trái từ trên xuống, ring bên phải.
    items=[]
    for pin,y in [(1,-1.2),(2,0),(3,1.2)]:
        items.append(f'(pad "{pin}" smd circle (at -1.68 {y}) (size 0.9 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (solder_paste_margin -0.125))')
    items.extend([
        '(pad "4" smd custom (at 1.96 0) (size 0.3 0.3) (layers "F.Cu" "F.Mask") (options (clearance outline) (anchor circle)) (primitives (gr_circle (center -1.3 0) (end 0 0) (width 0.3) (fill no))))',
        '(pad "" np_thru_hole circle (at 0.66 0) (size 2 2) (drill 2) (layers "*.Cu" "*.Mask"))',
        '(fp_rect (start -2.36 -1.88) (end 2.36 1.88) (stroke (width 0.1) (type default)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -2.61 -2.13) (end 2.61 2.13) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))',
        '(fp_circle (center -2.65 -1.2) (end -2.5 -1.2) (stroke (width 0.15) (type default)) (fill solid) (layer "F.SilkS"))',
    ])
    for a in [0,90,180,270]:
        def p(angle):
            rad=math.radians(angle)
            return f"{0.66+1.3*math.cos(rad):.6f} {1.3*math.sin(rad):.6f}"
        # Chừa khe ~0,15 mm sau khi tính hai đầu cung tròn dày 0,15 mm.
        items.append(f'(fp_arc (start {p(a+6.63)}) (mid {p(a+45)}) (end {p(a+83.37)}) (stroke (width 0.15) (type default)) (layer "F.Paste"))')
    return '''(footprint "ICS-40730_DS000139" (version 20241229) (generator "codex") (layer "F.Cu")
      (descr "PROVISIONAL DS-000139 Rev1.1 p6,11 Fig8/9,p13; port NPTH2mm; no layout/DFM approval") (attr smd)
      (property "Reference" "REF**" (at 0 -3 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))
      (property "Value" "ICS-40730" (at 0 3 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
      '''+'\n'.join(items)+'\n)\n'


def write_bom(output):
    """Lấy field từ source đã sinh; check_netlist đối chiếu lại export độc lập."""
    sourcing=list(csv.DictReader((REPO/'docs/design/sourcing/sourcing_v2.csv').open(encoding='utf-8-sig')))
    rows=[]
    for sch in output.glob('*.kicad_sch'):
        text=sch.read_text(encoding='utf-8')
        for match in re.finditer(r'\(symbol \(lib_id ',text):
            block=draw.balanced(text,match.start())
            fields={k:json.loads('"'+v+'"') for k,v in re.findall(r'\(property "(\w+)" "((?:[^"\\]|\\.)*)"',block)}
            ref=fields['Reference']
            if ref.startswith('#'): continue
            mpn=fields['MPN']
            sources=[r for r in sourcing if r['mpn']==mpn]
            urls=' | '.join(dict.fromkeys(r['url'] for r in sources))
            source_file = 'docs/design/sourcing/sourcing_v2.csv' if sources else ''
            note = 'Nguồn có trong sourcing; chưa xác nhận đặt hàng' if sources else 'Chưa có dòng sourcing; không suy đoán nguồn/giá'
            if mpn in CAP_SOURCING:
                urls, detail = CAP_SOURCING[mpn]
                source_file = 'docs/design/afe/cap_selection.md'
                note = f'D-V2-21. LCSC ngoại lệ chờ owner duyệt. {detail}'
            elif ref == 'R28':
                note = fields['Note']
            rows.append(dict(ref=ref,value=fields['Value'],mpn=mpn or 'PENDING_PROCUREMENT: chưa chốt MPN',
                package=fields['Footprint'].split(':')[-1],footprint=fields['Footprint'],footprint_status='PROVISIONAL',
                source_file=source_file,source_url=urls,
                procurement_status='PENDING_PROCUREMENT',
                note=note))
    rows.sort(key=lambda r:(r['ref'].rstrip('0123456789'),int(re.search(r'\d+',r['ref'])[0])))
    target=output/'bom_analog.csv'
    with target.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=HERE)
    output=parser.parse_args().output_dir.resolve(); output.mkdir(parents=True,exist_ok=True)
    libraries()
    children=[
        Sheet('02_Mic_coupling',2,dict.fromkeys(['3V3_CART','GND','MIC_P','AFE_IN','VBIAS'],'passive')),
        Sheet('03_Bias_gain',3,dict.fromkeys(['5V_ANA','GND','AFE_IN','VBIAS','AMP_OUT','ADC_L','VMID'],'passive')),
        Sheet('04_PCM1808',4,dict.fromkeys(['5V_ANA','3V3_CART','GND','ADC_L','ADC_VREF','MCLK','BCLK','WS','ADC_DOUT'],'passive')),
    ]
    for fn,s in zip([microphone,amplifier,adc],children): fn(s)
    for s in [root(children),*children]:
        name='cartridge_a1' if s.page==1 else s.name
        text=s.render().replace('Ống nghe điện tử V1 –','Cartridge analog V2 A1 –')
        (output/(name+'.kicad_sch')).write_text(text,encoding='utf-8')
    (output/'lib').mkdir(exist_ok=True)
    symbols=[v.replace(q(k),q(k.split(':')[1]),1) for k,v in draw.LIBS.items() if k.startswith('Stetho:')]
    (output/'lib/AnalogV2.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "codex")\n'+'\n'.join(symbols)+'\n)',encoding='utf-8')
    (output/'sym-lib-table').write_text('(sym_lib_table\n'+''.join(f'(lib (name "{lib}") (type "KiCad") (uri "${{KICAD10_SYMBOL_DIR}}/{lib}.kicad_sym") (options "") (descr "KiCad10"))\n' for lib in draw.STANDARD)+'(lib (name "Stetho") (type "KiCad") (uri "${KIPRJMOD}/lib/AnalogV2.kicad_sym") (options "") (descr "Analog V2 pin audit")))\n',encoding='utf-8')
    (output/'AnalogV2.pretty').mkdir(exist_ok=True)
    (output/'AnalogV2.pretty/ICS-40730_DS000139.kicad_mod').write_text(mic_footprint(),encoding='utf-8')
    (output/'fp-lib-table').write_text('(fp_lib_table (lib (name "AnalogV2") (type "KiCad") (uri "${KIPRJMOD}/AnalogV2.pretty") (options "") (descr "PROVISIONAL mic DS-000139")))\n',encoding='utf-8')
    (output/'cartridge_a1.kicad_pro').write_text('{}\n',encoding='utf-8')
    write_bom(output)
    print(f'Generated 4 sheets + symbol/footprint + BOM: {output}')


if __name__=='__main__': main()
