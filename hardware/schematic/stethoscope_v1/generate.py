"""Tạo source schematic KiCad V1; chỉ dùng để tái tạo bản vẽ, không tạo PCB."""
from __future__ import annotations

import json
import os
import re
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = str(uuid.uuid5(uuid.NAMESPACE_URL, "stethoscope_v1/root"))
PROJECT = "stethoscope_v1"
FONT = '(effects (font (size 1.27 1.27)))'
STANDARD_PINS: dict[str, list[tuple]] = {}


def balanced(text: str, start: int) -> str:
    depth, quoted, escaped = 0, False, False
    for end in range(start, len(text)):
        c = text[end]
        if quoted:
            if escaped:
                escaped = False
            elif c == '\\':
                escaped = True
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return text[start:end+1]
    raise ValueError('Unbalanced KiCad symbol')


def standard_symbol(lib: str, name: str) -> str:
    dirs = [Path(os.getenv('KICAD10_SYMBOL_DIR', '')),
            Path('C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/share/kicad/symbols'),
            Path('C:/Program Files/KiCad/10.0/share/kicad/symbols')]
    path = next((d / (lib + '.kicad_sym') for d in dirs
                 if (d / (lib + '.kicad_sym')).is_file()), None)
    if path is None:
        raise FileNotFoundError(f'KiCad 10 standard symbol: {lib}:{name}')
    source = path.read_text(encoding='utf-8')
    match = re.search(r'\(symbol\s+"' + re.escape(name) + r'"', source)
    if not match:
        raise ValueError(f'Missing standard symbol {lib}:{name}')
    block = balanced(source, match.start())
    if '(extends ' in block:
        raise ValueError(f'Symbol {lib}:{name} inherits another; use project symbol')
    pins = []
    for match in re.finditer(r'\(pin\s+(\w+)\s+\w+\s+\(at\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)\)', block):
        p = balanced(block, match.start())
        pm = re.search(r'\(name\s+"([^"]*)"', p)
        nm = re.search(r'\(number\s+"([^"]+)"', p)
        if pm and nm:
            number = int(nm.group(1)) if nm.group(1).isdigit() else nm.group(1)
            pins.append((pm.group(1), number, float(match.group(2)),
                         float(match.group(3)), int(match.group(4)), match.group(1)))
    STANDARD_PINS[f'{lib}:{name}'] = pins
    return block.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)


def uid(key: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "stethoscope_v1/" + key))


def q(value: object) -> str:
    return json.dumps(str(value), ensure_ascii=False)


def pin(name: str, number: int | str, x: float, y: float, angle: int, kind: str = "passive") -> str:
    return (f'(pin {kind} line (at {x:g} {y:g} {angle}) (length 5.08) '
            f'(name {q(name)} {FONT}) (number {q(number)} {FONT}))')


def lib_symbol(name: str, pins: list[tuple], width: float = 25.4, height: float | None = None,
               description: str = "") -> str:
    if height is None:
        height = max(15.24, 5.08 * (max(sum(p[2] < 0 for p in pins), sum(p[2] > 0 for p in pins)) + 1))
    half_w, half_h = width / 2, height / 2
    pin_lines = "\n".join(pin(*p) for p in pins)
    return f'''(symbol {q(name)}
      (pin_names (offset 0.508))
      (property "Reference" "U" (at 0 {half_h+2.54:g} 0) {FONT})
      (property "Value" {q(name.split(':')[-1])} (at 0 {-half_h-2.54:g} 0) {FONT})
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (property "Description" {q(description)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol {q(name.split(':')[-1] + '_0_1')} (rectangle (start {-half_w:g} {half_h:g}) (end {half_w:g} {-half_h:g}) (stroke (width 0.254) (type default)) (fill (type background))))
      (symbol {q(name.split(':')[-1] + '_1_1')} {pin_lines})
    )'''


def sides(items: list[tuple[str, int | str, str]], left: bool = True,
          x: float = 17.78, step: float = 5.08) -> list[tuple]:
    top = (len(items) - 1) * step / 2
    return [(n, num, -x if left else x, top - i * step,
             0 if left else 180, kind) for i, (n, num, kind) in enumerate(items)]


def twopin(name: str, ref: str) -> str:
    return lib_symbol(name, [('1', 1, -10.16, 0, 0, 'passive'),
                             ('2', 2, 10.16, 0, 180, 'passive')], 10.16, 7.62)


WROOM_PINS = [
    'GND', '3V3', 'EN', 'IO4', 'IO5', 'IO6', 'IO7', 'IO15', 'IO16', 'IO17',
    'IO18', 'IO8', 'IO19', 'IO20', 'IO3', 'IO46', 'IO9', 'IO10', 'IO11', 'IO12',
    'IO13', 'IO14', 'IO21', 'IO47', 'IO48', 'IO45', 'IO0', 'IO35', 'IO36',
    'IO37', 'IO38', 'IO39', 'IO40', 'IO41', 'IO42', 'RXD0', 'TXD0', 'IO2',
    'IO1', 'GND', 'EPAD',
]


def make_libraries() -> dict[str, str]:
    libs: dict[str, str] = {}
    for name in ['Device:R', 'Device:C', 'Switch:SW_Push', 'Connector:TestPoint',
                 'RF_Module:ESP32-S3-WROOM-1']:
        lib, symbol = name.split(':')
        libs[name] = standard_symbol(lib, symbol)
    libs['Stetho:PWR_FLAG'] = lib_symbol('Stetho:PWR_FLAG', [
        ('PWR', 1, -10.16, 0, 0, 'power_out')], 10.16, 7.62)
    libs['Stetho:SW_AA_OFF_USB'] = lib_symbol('Stetho:SW_AA_OFF_USB', [
        ('AA', 1, -17.78, 5.08, 0, 'passive'),
        ('USB', 3, -17.78, -5.08, 0, 'passive'),
        ('VIN', 2, 17.78, 0, 180, 'passive'),
    ], 25.4, 20.32, 'Công tắc SPDT center-off, break-before-make; MPN provisional')
    libs['Stetho:AP2112K-3.3'] = lib_symbol('Stetho:AP2112K-3.3', [
        ('VIN', 1, -17.78, 5.08, 0, 'power_in'),
        ('GND', 2, -17.78, 0, 0, 'power_in'),
        ('EN', 3, -17.78, -5.08, 0, 'input'),
        ('NC', 4, 17.78, -5.08, 180, 'no_connect'),
        ('VOUT', 5, 17.78, 5.08, 180, 'power_out'),
    ], 25.4, 20.32, 'Diodes AP2112 tr.2, pin SOT-23-5')
    libs['Stetho:MAX809T'] = lib_symbol('Stetho:MAX809T', [
        ('GND', 1, -17.78, -5.08, 0, 'power_in'),
        ('RESET_N', 2, 17.78, 0, 180, 'output'),
        ('VCC', 3, -17.78, 5.08, 0, 'power_in'),
    ], 25.4, 20.32, 'ADI 19-0344 Rev.11 tr.5: 1 GND, 2 RESET push-pull active-low, 3 VCC')
    libs['Stetho:INMP441'] = lib_symbol('Stetho:INMP441', [
        ('SCK', 1, -17.78, 15.24, 0, 'input'),
        ('SD', 2, 17.78, 15.24, 180, 'tri_state'),
        ('WS', 3, -17.78, 10.16, 0, 'input'),
        ('L/R', 4, -17.78, 5.08, 0, 'input'),
        ('GND', 5, -17.78, 0, 0, 'power_in'),
        ('GND', 6, -17.78, -5.08, 0, 'power_in'),
        ('VDD', 7, 17.78, 5.08, 180, 'power_in'),
        ('CHIPEN', 8, 17.78, -5.08, 180, 'input'),
        ('GND', 9, -17.78, -10.16, 0, 'power_in'),
    ], 25.4, 40.64, 'DS-INMP441-00 Rev1.1 tr.8, IC trần; breakout phải kiểm pin order')
    left = [(n, i + 1, 'power_in' if n in {'GND', '3V3', 'EPAD'} else 'bidirectional')
            for i, n in enumerate(WROOM_PINS[:21])]
    right = [(n, i + 22, 'power_in' if n in {'GND', '3V3', 'EPAD'} else 'bidirectional')
             for i, n in enumerate(WROOM_PINS[21:])]
    libs['Stetho:Conn_01x02'] = lib_symbol('Stetho:Conn_01x02', sides([
        ('1', 1, 'passive'), ('2', 2, 'passive')], True), 25.4, 15.24)
    libs['Stetho:Conn_01x04'] = lib_symbol('Stetho:Conn_01x04', sides([
        (str(i), i, 'passive') for i in range(1, 5)], True), 25.4, 25.4)
    libs['Stetho:Conn_01x06'] = lib_symbol('Stetho:Conn_01x06', sides([
        (str(i), i, 'passive') for i in range(1, 7)], True), 25.4, 35.56)
    usb_pins = [
        ('GND', 'A1'), ('VBUS', 'A4'), ('CC1', 'A5'), ('D+', 'A6'),
        ('D-', 'A7'), ('SBU1', 'A8'), ('VBUS', 'A9'), ('GND', 'A12'),
        ('GND', 'B1'), ('VBUS', 'B4'), ('CC2', 'B5'), ('D+', 'B6'),
        ('D-', 'B7'), ('SBU2', 'B8'), ('VBUS', 'B9'), ('GND', 'B12'),
        ('SHIELD', 'S1'),
    ]
    libs['Stetho:USB_C_USB2_Receptacle'] = lib_symbol('Stetho:USB_C_USB2_Receptacle',
        sides([(n, num, 'passive') for n, num in usb_pins], True), 40.64, 96.52,
        'USB-C USB2 receptacle, pad mapping; chọn MPN/footprint sau khi kiểm connector')
    return libs


LIBS = make_libraries()


class Sheet:
    def __init__(self, name: str, uuid: str, page: int):
        self.name, self.uuid, self.page = name, uuid, page
        self.items: list[str] = []
        self.count = 0

    def symbol(self, lib: str, ref: str, value: str, x: float, y: float,
               nets: dict[int | str, str | None] | None, *, mpn: str = '', datasheet: str = '',
               footprint: str = '', note: str = '', dnp: bool = False, angle: int = 0,
               fields_dx: float = 0) -> None:
        x, y = round(x / 1.27) * 1.27, round(y / 1.27) * 1.27
        if mpn == 'PROVISIONAL' and not note:
            note = 'PROVISIONAL: gia tri/MPN/footprint can review'
        if mpn == 'PROVISIONAL' and not datasheet:
            datasheet = 'PROVISIONAL'
        self.count += 1
        sid = uid(f'{self.name}/{ref}')
        props = [('Reference', ref), ('Value', value), ('Footprint', footprint),
                 ('Datasheet', datasheet), ('MPN', mpn), ('Note', note)]
        prop_lines = []
        for j, (key, val) in enumerate(props):
            hide = '' if j < 2 else ' (hide yes)'
            prop_lines.append(f'(property {q(key)} {q(val)} (at {x+fields_dx:g} {y-3.81-j*2.54:g} {angle}) '
                              f'(effects (font (size 1.27 1.27)){hide}))')
        self.items.append(f'''(symbol (lib_id {q(lib)}) (at {x:g} {y:g} {angle}) (unit 1)
          (in_bom {'no' if dnp or ref.startswith('#') else 'yes'})
          (on_board {'no' if ref.startswith('#') else 'yes'})
          (dnp {'yes' if dnp else 'no'}) (fields_autoplaced yes) (uuid {q(sid)})
          {' '.join(prop_lines)}
          (instances (project {q(PROJECT)} (path {q('/' + ROOT + '/' + self.uuid)} (reference {q(ref)}) (unit 1)))))''')
        if nets is None:
            return  # Sheet đi dây trực tiếp.
        for p in PINS[lib]:
            pname, pnum, px, py, _, _ = p
            ax, ay = x + px, y - py
            net = nets.get(pnum, '__NC__')
            if net is None or net == '__NC__':
                self.items.append(f'(no_connect (at {ax:g} {ay:g}) (uuid {q(uid(f"{self.name}/{ref}/{pnum}/nc"))}))')
            else:
                self.items.append(f'''(global_label {q(net)} (shape bidirectional) (at {ax:g} {ay:g} 0)
                   (effects (font (size 1 1)) (justify left))
                   (uuid {q(uid(f'{self.name}/{ref}/{pnum}/net'))}))''')

    def wire(self, *points: tuple[float, float]) -> None:
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            coords = f'{x1:g} {y1:g}/{x2:g} {y2:g}'
            self.items.append(f'(wire (pts (xy {x1:g} {y1:g}) (xy {x2:g} {y2:g})) '
                              f'(stroke (width 0) (type default)) (uuid {q(uid(self.name + coords))}))')

    def junction(self, x: float, y: float) -> None:
        self.items.append(f'(junction (at {x:g} {y:g}) (diameter 0) (color 0 0 0 0) '
                          f'(uuid {q(uid(f"{self.name}/junction/{x:g}/{y:g}"))}))')

    def global_label(self, net: str, x: float, y: float, *, left: bool = False) -> None:
        angle, justify = (180, 'right') if left else (0, 'left')
        self.items.append(f'(global_label {q(net)} (shape bidirectional) (at {x:g} {y:g} {angle}) '
                          f'(effects (font (size 1 1)) (justify {justify})) '
                          f'(uuid {q(uid(f"{self.name}/{net}/{x:g}/{y:g}"))}))')

    def text(self, content: str, x: float, y: float):
        self.items.append(f'(text {q(content)} (at {x:g} {y:g} 0) '
                          f'(effects (font (size 1.27 1.27)) (justify left bottom)) '
                          f'(uuid {q(uid(self.name + content))}))')

    def render(self) -> str:
        return f'''(kicad_sch (version 20250114) (generator "codex")
          (uuid {q(self.uuid)}) (paper "A3")
          (title_block (title "Stethoscope V1 - {self.name}") (rev "PROVISIONAL")
            (comment 1 "Source schematic; dung truoc PCB"))
          (lib_symbols {' '.join(LIBS.values())})
          {' '.join(self.items)}
          (embedded_fonts no)
        )\n'''


# Tọa độ chân dùng chung với biểu diễn symbol.
PINS: dict[str, list[tuple]] = {
    'Device:R': [('1', 1, -10.16, 0, 0, 'passive'), ('2', 2, 10.16, 0, 180, 'passive')],
    'Device:C': [('1', 1, -10.16, 0, 0, 'passive'), ('2', 2, 10.16, 0, 180, 'passive')],
    'Switch:SW_Push': [('1', 1, -10.16, 0, 0, 'passive'), ('2', 2, 10.16, 0, 180, 'passive')],
    'Connector:TestPoint': [('1', 1, -10.16, 0, 0, 'passive')],
    'Stetho:PWR_FLAG': [('PWR', 1, -10.16, 0, 0, 'power_out')],
    'Stetho:SW_AA_OFF_USB': [('AA', 1, -17.78, 5.08, 0, 'passive'), ('USB', 3, -17.78, -5.08, 0, 'passive'), ('VIN', 2, 17.78, 0, 180, 'passive')],
    'Stetho:AP2112K-3.3': [('VIN', 1, -17.78, 5.08, 0, 'power_in'), ('GND', 2, -17.78, 0, 0, 'power_in'), ('EN', 3, -17.78, -5.08, 0, 'input'), ('NC', 4, 17.78, -5.08, 180, 'no_connect'), ('VOUT', 5, 17.78, 5.08, 180, 'power_out')],
    'Stetho:MAX809T': [('GND', 1, -17.78, -5.08, 0, 'power_in'), ('RESET_N', 2, 17.78, 0, 180, 'output'), ('VCC', 3, -17.78, 5.08, 0, 'power_in')],
    'Stetho:INMP441': [('SCK', 1, -17.78, 15.24, 0, 'input'), ('SD', 2, 17.78, 15.24, 180, 'tri_state'), ('WS', 3, -17.78, 10.16, 0, 'input'), ('L/R', 4, -17.78, 5.08, 0, 'input'), ('GND', 5, -17.78, 0, 0, 'power_in'), ('GND', 6, -17.78, -5.08, 0, 'power_in'), ('VDD', 7, 17.78, 5.08, 180, 'power_in'), ('CHIPEN', 8, 17.78, -5.08, 180, 'input'), ('GND', 9, -17.78, -10.16, 0, 'power_in')],
    'RF_Module:ESP32-S3-WROOM-1': sides([(n, i+1, 'power_in' if n in {'GND','3V3','EPAD'} else 'bidirectional') for i,n in enumerate(WROOM_PINS[:21])], True, 25.4) + sides([(n, i+22, 'power_in' if n in {'GND','3V3','EPAD'} else 'bidirectional') for i,n in enumerate(WROOM_PINS[21:])], False, 25.4),
    'Stetho:Conn_01x02': sides([(str(i), i, 'passive') for i in range(1,3)]),
    'Stetho:Conn_01x04': sides([(str(i), i, 'passive') for i in range(1,5)]),
    'Stetho:Conn_01x06': sides([(str(i), i, 'passive') for i in range(1,7)]),
    'Stetho:USB_C_USB2_Receptacle': sides([(n, num, 'passive') for n,num in [
        ('GND','A1'),('VBUS','A4'),('CC1','A5'),('D+','A6'),('D-','A7'),('SBU1','A8'),('VBUS','A9'),('GND','A12'),('GND','B1'),('VBUS','B4'),('CC2','B5'),('D+','B6'),('D-','B7'),('SBU2','B8'),('VBUS','B9'),('GND','B12'),('SHIELD','S1')]]),
}
PINS.update(STANDARD_PINS)


def add_parts() -> list[tuple[str, Sheet]]:
    titles = ['01_Power_Input', '02_Reset_Supervisor', '03_ESP32_S3',
              '04_INMP441', '05_USB_Programming', '06_Battery_Monitor',
              '07_Testpoints_Connectors']
    sheets = {t: Sheet(t, uid('sheet/' + t), i+2) for i,t in enumerate(titles)}
    power, reset, mcu, mic, usb, adc, test = (sheets[t] for t in titles)
    ap = 'https://www.diodes.com/datasheet/download/AP2112.pdf'
    inv = 'E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/INMP441.pdf'
    esp = 'E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/ESP32-S3-WROOM-1.pdf'
    power.symbol('Stetho:Conn_01x02','J1','3xAA alkaline',60,55,{1:'AA_PLUS',2:'GND'},
                 note='PROVISIONAL: holder/connector, polarity and protection',mpn='PROVISIONAL')
    power.symbol('Stetho:SW_AA_OFF_USB','SW1','AA-OFF-USB',140,58,{1:'AA_PLUS',2:'VIN',3:'USB_VBUS'},
                 note='PROVISIONAL: center-off BBM; khoi dong lai khi chuyen nguon',mpn='PROVISIONAL')
    power.symbol('Stetho:AP2112K-3.3','U2','AP2112K-3.3',230,58,
                 {1:'VIN',2:'GND',3:'VIN',4:None,5:'3V3_SYS'},
                 mpn='AP2112K-3.3TRG1',datasheet=ap,
                 footprint='Package_TO_SOT_SMD:SOT-23-5',note='PROVISIONAL: 10uF effective capacitance, thermal')
    power.symbol('Stetho:PWR_FLAG','#FLG01','VIN source',320,55,{1:'VIN'},
                 note='Dau vao qua switch duoc cap tu pin hoac USB')
    power.symbol('Stetho:PWR_FLAG','#FLG02','GND reference',320,75,{1:'GND'},
                 note='Moc GND nguon')
    for ref,val,x,y,a,b in [
        ('C1','10uF',80,105,'VIN','GND'),('C2','100nF',135,105,'VIN','GND'),
        ('C3','10uF',200,105,'3V3_SYS','GND'),('C4','100nF',260,105,'3V3_SYS','GND')]:
        power.symbol('Device:C',ref,val,x,y,{1:a,2:b},mpn='PROVISIONAL',
                     note='PROVISIONAL: voltage derating/ESR/footprint')
    power.text('AA va USB duoc chon doc quyen; VIN >=3.8 V khi tai la moc so bo.\nBao ve VBUS/inrush va nhiet LDO can review.',45,160)

    reset.symbol('Stetho:MAX809T','U3','MAX809T',127,66.04,None,mpn='MAX809TEUR+T',
                 datasheet='https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf',
                 footprint='Package_TO_SOT_SMD:SOT-23',note='PROVISIONAL: kiem ma lo va do T01')
    reset.symbol('Device:R','R1','8.2k',203.2,66.04,None,mpn='PROVISIONAL',angle=90,
                 note='1%: gioi han dong khi nut RESET keo EN thap')
    reset.symbol('Device:C','C5','100nF',86.36,80.01,None,mpn='PROVISIONAL',fields_dx=8.89)
    reset.symbol('Device:C','C6','DNP',228.6,91.44,None,mpn='PROVISIONAL',
                 note='DNP mac dinh; footprint de thu 1nF',dnp=True,fields_dx=8.89)
    reset.symbol('Device:R','R13','100k',172.72,91.44,None,mpn='PROVISIONAL',
                 note='1%: pulldown tai RESET_N theo ADI Fig. 2',fields_dx=8.89)
    reset.symbol('Switch:SW_Push','SW2','RESET',254,66.04,None,mpn='PROVISIONAL')
    reset.wire((73.66,60.96), (86.36,60.96), (109.22,60.96))
    reset.wire((86.36,60.96), (86.36,76.2))
    reset.junction(86.36,60.96)
    reset.global_label('3V3_SYS',73.66,60.96,left=True)
    reset.wire((109.22,71.12), (104.14,71.12), (104.14,104.14), (86.36,104.14), (86.36,83.82))
    reset.global_label('GND',86.36,104.14,left=True)
    reset.wire((144.78,66.04), (172.72,66.04), (199.39,66.04))
    reset.wire((172.72,66.04), (172.72,87.63))
    reset.wire((172.72,66.04), (172.72,57.15))
    reset.junction(172.72,66.04)
    reset.global_label('RESET_N',172.72,57.15)
    reset.wire((207.01,66.04), (228.6,66.04), (248.92,66.04))
    reset.wire((228.6,66.04), (228.6,87.63))
    reset.wire((228.6,66.04), (228.6,57.15))
    reset.junction(228.6,66.04)
    reset.global_label('EN',228.6,57.15)
    reset.wire((259.08,66.04), (269.24,66.04), (269.24,104.14), (228.6,104.14), (172.72,104.14), (172.72,95.25))
    reset.wire((228.6,104.14), (228.6,95.25))
    reset.junction(228.6,104.14)
    reset.global_label('GND',269.24,104.14)
    reset.text('MAX809T push-pull. R1 gioi han dong khi SW2 keo EN thap.\nC6 DNP mac dinh. Kiem bien ap va timing o T01.',73.66,132.08)

    used = {1:'GND',2:'3V3_SYS',3:'EN',4:'MCU_BCLK',5:'MCU_WS',6:'I2S_SD',
            10:'CAPTURE_TX',13:'USB_DM_MCU',14:'USB_DP_MCU',
            27:'BOOT_N',36:'UART0_RX',37:'UART0_TX',39:'VSENSE',40:'GND',41:'GND'}
    mcu.symbol('RF_Module:ESP32-S3-WROOM-1','U1','ESP32-S3-WROOM-1-N8R8',200,140,
               used,mpn='ESP32-S3-WROOM-1-N8R8',datasheet=esp,
               footprint='RF_Module:ESP32-S3-WROOM-1',
               note='PROVISIONAL: footprint/antenna clearance; IO35-37 octal PSRAM; IO0/3/45/46 strap')
    for ref,val,x,y,a,b in [('C7','10uF',55,65,'3V3_SYS','GND'),
                            ('C8','100nF',110,65,'3V3_SYS','GND')]:
        mcu.symbol('Device:C',ref,val,x,y,{1:a,2:b},mpn='PROVISIONAL')
    mcu.text('I2S GPIO4/5/6; UART1 TX GPIO17; USB GPIO19/20;\nUART0 GPIO44/43. Strap IO0/3/45/46; IO35-37 khong dung.',45,250)

    mic.symbol('Stetho:INMP441','U4','INMP441',150,85,
               {1:'I2S_BCLK',2:'I2S_SD',3:'I2S_WS',4:'GND',5:'GND',6:'GND',
                7:'3V3_MIC',8:'3V3_MIC',9:'GND'},
               mpn='INMP441ACEZ-R0',datasheet=inv,
               note='DNP: pin IC tran DS tr.8, thay bang breakout J2; pin order J2 PROVISIONAL',dnp=True)
    mic.symbol('Device:R','R2','0R',70,55,{1:'MCU_BCLK',2:'I2S_BCLK'},mpn='PROVISIONAL',
               note='PROVISIONAL: thu 22/33R neu ringing')
    mic.symbol('Device:R','R3','0R',70,85,{1:'MCU_WS',2:'I2S_WS'},mpn='PROVISIONAL',
               note='PROVISIONAL: thu 22/33R neu ringing')
    mic.symbol('Device:R','R4','100k',70,115,{1:'I2S_SD',2:'GND'},mpn='PROVISIONAL',
               note='Theo INMP441 DS tr.8; kiem breakout co san pulldown')
    mic.symbol('Device:R','R5','0R',70,145,{1:'3V3_SYS',2:'3V3_MIC'},mpn='PROVISIONAL',
               note='Jumper do dong/loc nguon neu can')
    mic.symbol('Stetho:PWR_FLAG','#FLG03','MIC rail',250,150,{1:'3V3_MIC'},
               note='Nguon mic qua R5 0R, can do rail')
    mic.symbol('Device:C','C9','100nF',150,145,{1:'3V3_MIC',2:'GND'},mpn='PROVISIONAL')
    mic.symbol('Stetho:Conn_01x06','J2','INMP441 breakout',255,90,
               {1:'3V3_MIC',2:'GND',3:'I2S_BCLK',4:'I2S_WS',5:'I2S_SD',6:'GND'},
               mpn='PROVISIONAL',note='PROVISIONAL: pin order 1..6 chi la de xuat; doi chieu breakout that')
    mic.text('L/R thap = slot trai; CHIPEN cao.\nKhong lap dong thoi U4 va J2: J2 la breakout thay the U4.',45,190)

    usb.symbol('Stetho:USB_C_USB2_Receptacle','J3','USB-C USB2',95,130,
               {'A1':'GND','A4':'USB_VBUS','A5':'CC1','A6':'USB_DP','A7':'USB_DM',
                'A8':None,'A9':'USB_VBUS','A12':'GND','B1':'GND','B4':'USB_VBUS',
                'B5':'CC2','B6':'USB_DP','B7':'USB_DM','B8':None,'B9':'USB_VBUS',
                'B12':'GND','S1':None},mpn='PROVISIONAL',
               note='PROVISIONAL: chon receptacle USB2 va xac minh pad/footprint')
    for ref,x,y,n in [('R6',175,70,'CC1'),('R7',230,70,'CC2')]:
        usb.symbol('Device:R',ref,'5.1k',x,y,{1:n,2:'GND'},mpn='PROVISIONAL')
    usb.symbol('Device:R','R8','0R',175,110,{1:'USB_DP',2:'USB_DP_MCU'},mpn='PROVISIONAL',
               note='PROVISIONAL: 0/22/33R sau do; dat gan WROOM')
    usb.symbol('Device:R','R9','0R',230,110,{1:'USB_DM',2:'USB_DM_MCU'},mpn='PROVISIONAL',
               note='PROVISIONAL: 0/22/33R sau do; dat gan WROOM')
    usb.symbol('Device:R','R10','10k',175,150,{1:'3V3_SYS',2:'BOOT_N'},mpn='PROVISIONAL')
    usb.symbol('Switch:SW_Push','SW3','BOOT',230,150,{1:'BOOT_N',2:'GND'},mpn='PROVISIONAL')
    usb.symbol('Stetho:Conn_01x04','J4','UART0 3V3 TTL',95,230,
               {1:'GND',2:'UART0_TX',3:'UART0_RX',4:'3V3_SYS'},mpn='PROVISIONAL',
               note='Nguon 3V3 chi la reference; adapter khong cap nguon nguoc')
    usb.symbol('Stetho:Conn_01x02','J5','UART1 raw TX',230,220,
               {1:'CAPTURE_TX',2:'GND'},mpn='PROVISIONAL')
    usb.text('USB native: GPIO20 D+, GPIO19 D-. CC1/CC2 rieng 5.1k.\nESD, VBUS protection va shield can review hardware; USB bench only.',45,285)

    adc.symbol('Device:R','R11','36k',85,75,{1:'VIN',2:'VSENSE'},mpn='PROVISIONAL',
               note='PROVISIONAL: dung sai 0.1%, do VIN sau selector')
    adc.symbol('Device:R','R12','10k',155,75,{1:'VSENSE',2:'GND'},mpn='PROVISIONAL',
               note='PROVISIONAL: dung sai 0.1%')
    adc.symbol('Device:C','C10','100nF',225,75,{1:'VSENSE',2:'GND'},mpn='PROVISIONAL',
               note='PROVISIONAL: do acquisition/settling ADC')
    adc.text('GPIO1 / ADC1_CH0; VADC = VIN*10/(36+10).\nCan xac minh startup injection, calibration, ngưỡng firmware.',45,140)

    for ref,val,net,x,y in [('TP1','TP_VBAT','AA_PLUS',70,65),
                            ('TP2','TP_3V3','3V3_SYS',140,65),
                            ('TP3','TP_EN','EN',210,65),
                            ('TP4','TP_GND','GND',280,65),
                            ('TP5','TP_BCLK','I2S_BCLK',70,115),
                            ('TP6','TP_WS','I2S_WS',140,115),
                            ('TP7','TP_SD','I2S_SD',210,115)]:
        test.symbol('Connector:TestPoint',ref,val,x,y,{1:net},mpn='PROVISIONAL',
                    note='Test point de xuat, vi tri/footprint do hardware chot')
    test.text('TP1 = TP_VBAT truoc selector, TP2 = TP_3V3, TP3 = TP_EN.\nTP5/6/7 nen dat gan dau nhan I2S. Toan bo TP la PROVISIONAL.',45,180)
    return [(t,sheets[t]) for t in titles]


def main() -> None:
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / 'lib').mkdir(exist_ok=True)
    sheets = add_parts()
    for title, sheet in sheets:
        (HERE / (title + '.kicad_sch')).write_text(sheet.render(), encoding='utf-8')
    project_libs = [LIBS[k].replace(f'(symbol {q(k)}', f'(symbol {q(k.split(":")[-1])}', 1)
                    for k in LIBS if k.startswith('Stetho:')]
    (HERE / 'lib' / 'Stetho.kicad_sym').write_text(
        '(kicad_symbol_lib (version 20231120) (generator "codex")\n' +
        '\n'.join(project_libs) + '\n)\n', encoding='utf-8')
    (HERE / 'sym-lib-table').write_text(
        '(sym_lib_table\n' +
        ''.join(f'  (lib (name "{name}") (type "KiCad") '
                f'(uri "${{KICAD10_SYMBOL_DIR}}/{name}.kicad_sym") (options "") (descr "KiCad standard"))\n'
                for name in ['Device', 'Switch', 'Connector', 'Regulator_Linear', 'RF_Module']) +
        '  (lib (name "Stetho") (type "KiCad") '
        '(uri "${KIPRJMOD}/lib/Stetho.kicad_sym") (options "") (descr "Stethoscope V1"))\n)\n',
        encoding='utf-8')
    (HERE / 'fp-lib-table').write_text(
        '(fp_lib_table\n' +
        ''.join(f'  (lib (name "{name}") (type "KiCad") '
                f'(uri "${{KICAD10_FOOTPRINT_DIR}}/{name}.pretty") (options "") (descr "KiCad standard"))\n'
                for name in ['Package_TO_SOT_SMD', 'RF_Module']) + ')\n', encoding='utf-8')
    (HERE / (PROJECT + '.kicad_pro')).write_text('{}\n', encoding='utf-8')
    root = f'''(kicad_sch (version 20250114) (generator "codex")
      (uuid {q(ROOT)}) (paper "A3")
      (title_block (title "Electronic Stethoscope V1 - Source Schematic") (rev "PROVISIONAL")
       (comment 1 "7 hierarchical sheets; dung truoc PCB"))
      (lib_symbols)
    '''
    for i,(title,sheet) in enumerate(sheets):
        x = 30 + (i % 3) * 125
        y = 40 + (i // 3) * 75
        root += f'''(sheet (at {x:g} {y:g}) (size 95 45)
          (stroke (width 0.1524) (type default)) (fill (color 0 0 0 0.0000))
          (uuid {q(sheet.uuid)})
          (property "Sheetname" {q(title)} (at {x+2.54:g} {y+2.54:g} 0) {FONT})
          (property "Sheetfile" {q(title + '.kicad_sch')} (at {x+2.54:g} {y+40:g} 0) {FONT})
          (instances (project {q(PROJECT)} (path {q('/' + ROOT)} (page {q(i+2)})))))\n'''
    root += '(embedded_fonts no)\n)\n'
    (HERE / (PROJECT + '.kicad_sch')).write_text(root, encoding='utf-8')
    print(f'Generated {len(sheets)} child sheets and root; {sum(s.count for _,s in sheets)} symbols')


if __name__ == '__main__':
    main()
