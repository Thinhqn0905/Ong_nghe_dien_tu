"""Tạo source schematic KiCad V1; chỉ dùng để tái tạo bản vẽ, không tạo PCB."""
from __future__ import annotations

import argparse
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


def standard_library_path(lib: str) -> Path:
    dirs = [Path(os.getenv('KICAD10_SYMBOL_DIR', '')),
            Path('C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/share/kicad/symbols'),
            Path('C:/Program Files/KiCad/10.0/share/kicad/symbols')]
    path = next((d / (lib + '.kicad_sym') for d in dirs
                 if (d / (lib + '.kicad_sym')).is_file()), None)
    if path is None:
        raise FileNotFoundError(f"KiCad 10 standard library: {lib}")
    return path


def standard_symbol(lib: str, name: str) -> str:
    path = standard_library_path(lib)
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



GRID = 1.27
PINS = STANDARD_PINS
LIBS: dict[str, str] = {}
STANDARD = {
    "Device": ("R", "C", "R_Potentiometer_Trim"),
    "Diode": ("BAT54S",),
    "Switch": ("SW_Push",),
    "Connector": ("TestPoint",),
    "RF_Module": ("ESP32-S3-WROOM-1",),
    "power": ("GND", "+3V3", "PWR_FLAG"),
}
AP = "https://www.diodes.com/datasheet/download/AP2112.pdf"
ESP = "https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf"
MIC = "https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone"
USB = "https://gct.co/connector/usb4105"
TL431 = "https://www.ti.com/lit/ds/symlink/tl431.pdf"
LM393 = "https://www.ti.com/lit/ds/symlink/lm393.pdf"
BAT54S = "https://www.diodes.com/datasheet/download/BAT54S.pdf"
AO3401A = "https://www.aosmd.com/res/datasheets/AO3401A.pdf"
USBLC6 = "https://www.st.com/resource/en/datasheet/usblc6-2.pdf"
SOIC8 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"


DEFAULT_FP = {
    "Device:R": "Resistor_SMD:R_0603_1608Metric",
    "Connector:TestPoint": "TestPoint:TestPoint_Pad_D1.5mm",
    "Switch:SW_Push": "Button_Switch_THT:SW_PUSH_6mm",
    "Device:R_Potentiometer_Trim": "Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical",
    "Stetho:Battery": "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical",
    "Stetho:Selector_BBM": "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
    "Stetho:Breakout_6": "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
    "Stetho:UART0_3": "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
    "Stetho:UART1_2": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    "Stetho:USB_C_USB2": "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
}
# shortcut: SW1 is a panel toggle (MTS-103) wired to 3 pads; replace pads with the real switch footprint if PCB-mounted
DEFAULT_MPN = {"J1": "B2B-XH-A", "SW1": "MTS-103 (ON-OFF-ON)", "J3": "USB4105-GF-A",
               "SW2": "TS-6x6", "SW3": "TS-6x6", "RV1": "3296W-1-502"}


def default_footprint(lib, ref, value):
    if lib == "Device:C":
        big = any(v in value for v in ("10µF", "22µF", "4.7µF"))
        return "Capacitor_SMD:C_0805_2012Metric" if big else "Capacitor_SMD:C_0603_1608Metric"
    return DEFAULT_FP.get(lib, "")


def xy(x: int, y: int) -> str:
    return f"{x * GRID:.4f} {y * GRID:.4f}"


def custom(name, left, right, *, width, height):
    lib = f"Stetho:{name}"
    pins = []
    for side, angle, items in [(-1, 0, left), (1, 180, right)]:
        for number, signal, row, kind in items:
            pins.append((signal, number, side * (width + 4) * GRID, -row * GRID, angle, kind))

    body = "\n".join(
        f'(pin {kind} line (at {x:.4f} {y:.4f} {angle}) (length 5.08) '
        f'(name {q(signal)} {FONT}) (number {q(number)} {FONT}))'
        for signal, number, x, y, angle, kind in pins
    )
    PINS[lib] = pins
    LIBS[lib] = f'''(symbol {q(lib)}
      (pin_names (offset 0.508)) (in_bom yes) (on_board yes)
      (property "Reference" "U" (at 0 0 0) {FONT})
      (property "Value" {q(name)} (at 0 0 0) {FONT})
      (symbol {q(name + "_0_1")}
        (rectangle (start {xy(-width, height)}) (end {xy(width, -height)})
          (stroke (width 0.254) (type default)) (fill (type background))))
      (symbol {q(name + "_1_1")} {body}))'''


def connector(name, left, right=(), *, width=14, height=12):
    custom(name, [(*p, "passive") for p in left], [(*p, "passive") for p in right],
           width=width, height=height)


def load_libraries():
    for library, names in STANDARD.items():
        for name in names:
            LIBS[f"{library}:{name}"] = standard_symbol(library, name)
    for template, name in [("GND", "GND_local"), ("+3V3", "Rail_local")]:
        orig, local = f"power:{template}", f"Stetho:{name}"
        LIBS[local] = (LIBS[orig].replace(q(orig), q(local), 1)
                        .replace("(power global)", "(power local)", 1)
                        .replace(f'"{template}_', f'"{name}_')
                        .replace(f'"Value" "{template}"', f'"Value" "{name}"'))
        PINS[local] = PINS[orig]
    connector("Battery", [], [(1, "+", -4), (2, "-", 4)], width=8, height=8)
    custom("Selector_BBM", [(1, "AA", -4, "passive"), (3, "USB", 8, "passive")],
           [(2, "COM", 0, "passive")], width=10, height=12)
    custom("AP2112K-3.3",
           [(1, "VIN", -4, "power_in"), (2, "GND", 4, "power_in"), (3, "EN", 10, "input")],
           [(5, "VOUT", -4, "power_out"), (4, "NC", 8, "no_connect")],
           width=12, height=14)
    custom("TL431ACDR", [(1, "K", -12, "passive"), (8, "REF", -5, "input")],
           [(pin, "A", row, "passive") for pin, row in [(2, -14), (3, -8), (6, -2), (7, 4)]]
           + [(4, "NC", 12, "no_connect"), (5, "NC", 17, "no_connect")], width=11, height=21)
    custom("LM393DR",
           [(3, "A IN+", -13, "input"), (2, "A IN−", -7, "input"),
            (5, "B IN+", 7, "input"), (6, "B IN−", 13, "input")],
           [(8, "VCC", -23, "power_in"), (1, "A OUT", -10, "open_collector"),
            (7, "B OUT", 10, "open_collector"), (4, "GND", 23, "power_in")],
           width=15, height=26)
    # AO3401A SOT-23: G=1 S=2 D=3 (AOS datasheet Rev 3.1 p.1); project symbol since KiCad's extends TP0610T
    custom("AO3401A", [(3, "D", 0, "passive"), (1, "G", 6, "input")],
           [(2, "S", 0, "passive")], width=5, height=9)
    # USBLC6-2SC6 SOT-23-6: 1/6 I/O1, 3/4 I/O2, 2 GND, 5 VBUS (ST USBLC6-2; KiCad Power_Protection pinout)
    custom("USBLC6-2SC6", [(1, "I/O1", -10, "passive"), (2, "GND", 0, "passive"), (3, "I/O2", 10, "passive")],
           [(6, "I/O1", -10, "passive"), (5, "VBUS", 0, "passive"), (4, "I/O2", 10, "passive")],
           width=6, height=13)
    connector("Breakout_6", [(1, "VDD", -14), (3, "SCK", -4), (4, "WS", 2), (5, "SD", 8)],
              [(2, "GND", 2), (6, "L/R", 8)], width=12, height=18)
    connector("UART0_3", [(1, "GND", -4), (2, "TX", 0), (3, "RX", 4)],
              width=9, height=10)
    connector("UART1_2", [(1, "TX", -3), (2, "GND", 3)], width=9, height=7)
    connector("USB_C_USB2",
              [(p, "GND", y) for p, y in zip(("A1", "A12", "B1", "B12"), (-12, -8, -4, 0))]
              + [("S1", "SHIELD", 10), ("A8", "SBU1", 18), ("B8", "SBU2", 22)],
              [(p, "VBUS", y) for p, y in zip(("A4", "A9", "B4", "B9"), (-28, -24, -20, -16))]
              + [("A6", "D+", -8), ("B6", "D+", -4), ("A7", "D-", 4), ("B7", "D-", 8),
                 ("A5", "CC1", 18), ("B5", "CC2", 26)], width=18, height=32)


class Sheet:
    def __init__(self, name: str, page: int, ports=None):
        self.name, self.page = name, page
        self.uuid = ROOT if page == 1 else uid(f"sheet/{name}")
        self.ports = ports or {}
        self.items = []
        self.libs = {}
        self.wires = set()
        self.junctions = set()
        self.power_count = 0
        self.pin_ends = set()
        self.no_connects = set()
        self.label_anchors = set()

    def add(self, item: str, key: str, end: str = ""):
        self.items.append(f'{item} (uuid {q(uid(self.name + "/" + key))}){end})')

    def symbol(self, lib, ref, value, x, y, *, angle=0, fields=None, dnp=False,
               mpn="", datasheet="", footprint="", note=""):
        if not ref.startswith("#"):
            footprint = footprint or default_footprint(lib, ref, value)
            mpn = mpn or DEFAULT_MPN.get(ref, "")
        self.libs[lib] = LIBS[lib]
        if fields is None:
            fields = ((0, -5), (0, -3))
        power = ref.startswith("#")
        props = []
        for i, (key, val) in enumerate([
            ("Reference", ref), ("Value", value), ("Footprint", footprint),
            ("Datasheet", datasheet), ("MPN", mpn), ("Note", note)
        ]):
            fx, fy = fields[i] if i < 2 else (0, 0)
            hide = " (hide yes)" if i >= 2 or (i == 0 and power) else ""
            props.append(f'(property {q(key)} {q(val)} (at {xy(x + fx, y + fy)} {angle % 180}) '
                         f'(effects (font (size 1.27 1.27)){hide}))')
        path = ROOT if self.page == 1 else f"{ROOT}/{self.uuid}"
        instance = (f'(instances (project {q(PROJECT)} '
                    f'(path {q("/" + path)} (reference {q(ref)}) (unit 1))))')
        self.add(f'(symbol (lib_id {q(lib)}) (at {xy(x, y)} {angle}) (unit 1) '
                 f'(in_bom {"no" if dnp or power else "yes"}) '
                 f'(on_board {"no" if power else "yes"}) (dnp {"yes" if dnp else "no"}) '
                 + " ".join(props), ref, " " + instance)
        pins = {}
        for _, number, px, py, _, _ in PINS[lib]:
            dx, dy = round(px / GRID), -round(py / GRID)
            for _ in range(angle // 90):
                dx, dy = dy, -dx
            pins[number] = (x + dx, y + dy)
        self.pin_ends.update(pins.values())
        return pins

    def wire(self, *points):
        for first, last in zip(points, points[1:]):
            if first == last:
                continue
            if first[0] != last[0] and first[1] != last[1]:
                raise ValueError(f"{self.name}: dây chéo {first} {last}")
            segment = tuple(sorted((first, last)))
            if segment not in self.wires:
                self.wires.add(segment)
                self.add(f'(wire (pts (xy {xy(*first)}) (xy {xy(*last)})) '
                         '(stroke (width 0) (type default))', f"wire/{segment}")

    def junction(self, point):
        if point not in self.junctions:
            self.junctions.add(point)
            self.add(f'(junction (at {xy(*point)}) (diameter 0) (color 0 0 0 0)', f"dot/{point}")

    def nc(self, point):
        self.no_connects.add(point)
        self.add(f'(no_connect (at {xy(*point)})', f"nc/{point}")

    def label(self, name, point, *, left=False):
        self.label_anchors.add(point)
        side = "right" if left else "left"
        self.add(f'(label {q(name)} (at {xy(*point)} {180 if left else 0}) '
                 f'(effects (font (size 1.27 1.27)) (justify {side} bottom))', f"label/{name}/{point}")

    def port(self, name, *points, left=False):
        self.wire(*points)
        point = points[-1]
        self.label_anchors.add(point)
        side = "right" if left else "left"
        self.add(f'(hierarchical_label {q(name)} (shape {self.ports[name]}) '
                 f'(at {xy(*point)} {180 if left else 0}) '
                 f'(effects (font (size 1.27 1.27)) (justify {side}))', f"port/{name}")

    def supply(self, value, point):
        self.power_count += 1
        if value == "PWR_FLAG":
            lib, dy = "power:PWR_FLAG", -5
        elif value == "GND":
            lib, dy = "Stetho:GND_local", 5
        else:
            lib, dy = "Stetho:Rail_local", -6
        self.symbol(lib, f"#PWR{self.page:02d}{self.power_count:02d}", value, *point,
                    fields=((0, 0), (0, dy)))

    def note(self, content, x, y, *, size=1.6):
        self.add(f'(text {q(content)} (at {xy(x, y)} 0) '
                 f'(effects (font (size {size} {size})) (justify left top))', f"text/{x}/{y}")

    def panel(self, x, y, w, h, text):
        self.add(f'(polyline (pts (xy {xy(x,y)}) (xy {xy(x+w,y)}) (xy {xy(x+w,y+h)}) '
                 f'(xy {xy(x,y+h)}) (xy {xy(x,y)})) (stroke (width 0.254) (type default)) '
                 '(fill (type none))', f"panel/{x}/{y}")
        self.note(text, x+4, y+4)

    def check_drawing(self):
        ends = {point for segment in self.wires for point in segment}
        missing = self.pin_ends - ends - self.no_connects
        on_pin = self.pin_ends & self.label_anchors
        extra_nc = (self.no_connects - self.pin_ends) | (self.no_connects & ends)
        if missing or on_pin or extra_nc:
            raise ValueError(f"{self.name}: chân hở {missing}, nhãn trên chân {on_pin}, cờ NC sai {extra_nc}")

        tracks = {}
        for (x1,y1), (x2,y2) in self.wires:
            key, span = (("H",y1), (x1,x2)) if y1 == y2 else (("V",x1), (y1,y2))
            tracks.setdefault(key, []).append(span)
        for track, spans in tracks.items():
            ordered = sorted(spans)
            for (_, end), (start, _) in zip(ordered, ordered[1:]):
                if start < end:
                    raise ValueError(f"{self.name}: dây chồng đoạn tại {track}, từ {start} đến {end}")

    def render(self):
        self.check_drawing()
        return f'''(kicad_sch (version 20250114) (generator "codex")
  (uuid {q(self.uuid)}) (paper "A3")
  (title_block (title {q("Ống nghe điện tử V1 – " + self.name)}) (rev "PROVISIONAL")
    (comment 1 "Schematic tham chiếu | Chuẩn bị review phần cứng"))
  (lib_symbols {" ".join(self.libs.values())})
  {chr(10).join(self.items)}
  (embedded_fonts no)
)\n'''


def cap(sheet, ref, value, x, y):
    return sheet.symbol("Device:C", ref, value, x, y, fields=((8, -1), (8, 1)))


def resistance(sheet, ref, value, x, y, *, angle=0, note=""):
    fields = ((8, -1), (8, 1)) if angle == 0 else None
    return sheet.symbol("Device:R", ref, value, x, y, angle=angle, fields=fields, note=note)


def ground(sheet, *points):
    sheet.wire(*points)
    sheet.supply("GND", points[-1])


def probe(sheet, ref, value, x, y):
    return sheet.symbol("Connector:TestPoint", ref, value, x, y, fields=((0,-11),(0,-8)),
                        note="PROVISIONAL: chọn footprint và vị trí probe")[1]


def power_input(s):
    battery = s.symbol("Stetho:Battery", "J1", "3 × AA alkaline", 30, 71,
                       fields=((0,-13),(0,-10)), note="PROVISIONAL: đầu cắm và phân cực")
    selector = s.symbol("Stetho:Selector_BBM", "SW1", "AA–OFF–USB", 103, 71,
                        fields=((0,-17),(0,-14)), note="PROVISIONAL: SPDT center-off, break-before-make")
    ldo = s.symbol("Stetho:AP2112K-3.3", "U2", "AP2112K-3.3", 192, 71,
                   fields=((0,-19),(0,-16)), mpn="AP2112K-3.3TRG1", datasheet=AP,
                   footprint="Package_TO_SOT_SMD:SOT-23-5")
    # Reverse-battery protection: P-MOSFET, drain to pack +, source to load, gate to GND via R25
    q1 = s.symbol("Stetho:AO3401A", "Q1", "AO3401A", 62, 67, fields=((0,-13),(0,-10)),
                  mpn="AO3401A", datasheet=AO3401A, footprint="Package_TO_SOT_SMD:SOT-23",
                  note="Chống lắp ngược pin; VGS max ±12 V > 4,95 V pack")
    s.wire(battery[1], q1[3])
    s.label("BAT_RAW", (43, 67))
    s.wire(q1[2], selector[1])
    s.label("AA_PLUS", (73, 67))
    r25 = resistance(s, "R25", "10k", 53, 88, note="Giữ cổng Q1 ở GND")
    s.wire(q1[1], r25[1])
    s.label("Q1_GATE", (53, 81), left=True)
    ground(s, r25[2], (53,95))
    ground(s, battery[2], (42,83))
    s.port("USB_VBUS", selector[3], (74,79), left=True)
    s.wire(selector[2], (132,71), (150,71), (161,71), (161,67), ldo[1])
    s.wire((161,71), (161,81), ldo[3])
    s.junction((161,71))
    s.nc(ldo[4])

    for ref, value, x in [("C1","10µF",132), ("C2","100nF",150)]:
        c = cap(s, ref, value, x, 100)
        s.wire((x,71), c[1])
        s.junction((x,71))
        ground(s, c[2], (x,114))
    s.wire((150,71), (150,54))
    s.supply("PWR_FLAG", (150,54))
    s.port("VBAT", (132,71), (132,54), (119,54), left=True)

    s.wire(ldo[5], (227,67), (249,67), (269,67))
    s.port("3V3_SYS", (269,67), (279,67))
    for ref, value, x in [("C3","100nF",227), ("C4","10µF",249)]:
        c = cap(s, ref, value, x, 95)
        s.wire((x,67), c[1])
        s.junction((x,67))
        ground(s, c[2], (x,112))
    s.wire((269,67), (269,55))
    s.supply("3V3_SYS", (269,55))
    s.junction((269,67))
    s.wire(ldo[2], (169,75), (169,115), (188,115), (199,115))
    s.port("GND", (199,115), (216,115))
    s.supply("GND", (188,119))
    s.wire((188,115), (188,119))
    s.junction((188,115))
    s.supply("PWR_FLAG", (199,108))
    s.wire((199,115), (199,108))
    s.junction((199,115))

    s.panel(35, 139, 245, 21, "Nguồn 3,3 V | AP2112 DS tr. 2 và mạch ứng dụng tr. 1\n"
            "VBAT là VIN sau SW1, kể cả khi chọn USB. SW1 phải ngắt nguồn cũ trước khi đóng nguồn mới.\n"
            "D33: Q1 AO3401A chống lắp ngược pin (cổng qua R25 xuống GND). SW1 break-before-make chặn backfeed USB↔pin.\n"
            "PROVISIONAL: mã SW1 và điện dung hiệu dụng.\n"
            "D25: AP2112 CONDITIONAL, chỉ BLE. Kiểm VIN khi tải ≥ 3,8 V, dòng xung và nhiệt trên bench.")


def reset(s):
    s.note("Chuẩn áp shunt", 15, 30)
    s.note("Ngưỡng và hysteresis", 112, 30)
    s.note("Timer và ngõ EN", 221, 30)

    ref = s.symbol("Stetho:TL431ACDR", "U3", "TL431ACDR", 49, 82,
                   fields=((0,-28),(0,-25)), mpn="TL431ACDR", datasheet=TL431, footprint=SOIC8)
    bias = resistance(s, "R15", "220R 1%", 22, 51, note="Rbias")
    s.port("3V3_SYS", bias[1], (22,44), (20,44), left=True)
    s.wire(bias[2], (22,70), ref[1])
    s.wire((22,70), (22,77), ref[8])
    s.junction((22,70))
    s.wire(probe(s, "TP8", "TP_K", 14, 66), (14,77), (22,77))
    s.junction((22,77))
    s.label("K", (24,77))

    anodes = [(75, ref[pin][1]) for pin in (2, 3, 6, 7)]
    for pin, tap in zip((2, 3, 6, 7), anodes):
        s.wire(ref[pin], tap)
    s.wire(*anodes)
    s.port("GND", anodes[-1], (89,86))
    ground(s, anodes[-1], (75,96))
    for tap in anodes[1:]:
        s.junction(tap)
    s.nc(ref[4])
    s.nc(ref[5])

    ra1 = resistance(s, "R16", "1k 1%", 34, 117, angle=90, note="RA, phần 1")
    ra2 = resistance(s, "R17", "1k 1%", 60, 117, angle=90, note="RA, phần 2")
    rb = resistance(s, "R18", "1k 1%", 79, 137, note="RB")
    s.wire((20,117), ra1[1])
    s.label("K", (20,117))
    s.wire(ra1[2], ra2[1])
    s.label("RA_MID", (40,117))
    s.wire(ra2[2], (79,117), (94,117), probe(s, "TP9", "TP_VREF", 94, 105))
    s.wire((79,117), rb[1])
    s.label("VREF", (80,117))
    s.junction((79,117))
    ground(s, rb[2], (79,148))

    rt = resistance(s, "R19", "7.5k 1%", 121, 59, note="RT cố định")
    trim = s.symbol("Device:R_Potentiometer_Trim", "RV1", "5k", 121, 74,
                    fields=((-8,-2),(-8,1)), note="RT: wiper 2 nối đầu 3")
    rbot = resistance(s, "R20", "3.30k 1%", 121, 119, note="Rbot")
    rh = resistance(s, "R22", "1.00M 1%", 165, 45, angle=90, note="Rh")
    s.supply("3V3_SYS", (121,52))
    s.wire((121,52), rt[1])
    s.wire(rt[2], (121,66), trim[1])
    s.label("RT_TRIM", (121,66))
    s.wire(trim[2], (131,74), (131,78))
    s.wire(trim[3], (121,78), (131,78))
    s.wire((121,78), (121,103), rbot[1])
    ground(s, rbot[2], (121,131))
    s.wire(probe(s, "TP10", "TP_S", 130, 96), (130,103), (121,103))
    s.label("S", (122,103))
    s.junction((121,78))
    s.junction((121,103))
    s.junction((131,78))
    s.wire((147,45), rh[1])
    s.label("GOOD", (147,45))
    s.wire(rh[2], (179,45))
    s.label("S", (179,45), left=True)

    comp = s.symbol("Stetho:LM393DR", "U4", "LM393DR", 169, 91,
                    fields=((0,-34),(0,-31)), mpn="LM393DR", datasheet=LM393, footprint=SOIC8)
    s.wire((131,78), comp[3])
    for pin, net, x in [(2, "VREF", 138), (5, "TD", 138), (6, "VREF", 138)]:
        point = (x, comp[pin][1])
        s.wire(point, comp[pin])
        s.label(net, point)
    for pin, net in [(1, "GOOD"), (7, "EN")]:
        point = (202, comp[pin][1])
        s.wire(comp[pin], point)
        s.label(net, point, left=True)
    c5 = cap(s, "C5", "100nF", 204, 62)
    s.wire(comp[8], (192,68), (192,53), (204,53), c5[1])
    s.supply("3V3_SYS", (192,49))
    s.wire((192,49), (192,53))
    s.junction((192,53))
    ground(s, c5[2], (204,71))
    ground(s, comp[4], (194,114), (194,125))
    s.note("C5 sát chân 8/4 của U4 trên PCB.", 148, 139, size=1.35)

    rg = resistance(s, "R21", "4.70k 1%", 222, 87, note="Rg")
    rtime = resistance(s, "R23", "47k 1%", 255, 100, angle=90)
    rd = resistance(s, "R24", "1.2k 1%", 270, 117, angle=270, note="Xả TD")
    ctime = cap(s, "C12", "1µF", 288, 126)
    diode = s.symbol("Diode:BAT54S", "D1", "BAT54S", 248, 117, angle=180,
                     fields=((0,4),(0,7)), mpn="BAT54S-7-F", datasheet=BAT54S,
                     footprint="Package_TO_SOT_SMD:SOT-23")
    s.supply("3V3_SYS", (222,78))
    s.wire((222,78), rg[1])
    s.wire(rg[2], (222,100), (240,100), rtime[1])
    s.wire(probe(s, "TP11", "TP_GOOD", 240, 91), (240,100))
    s.label("GOOD", (223,100))
    s.junction((222,100))
    s.junction((240,100))
    s.wire((222,100), (222,111), (248,111), diode[3])
    s.wire(diode[1], rd[2])
    s.label("TD_DISCH", (255,117))
    s.nc(diode[2])
    s.wire(rtime[2], (288,100), (288,117), ctime[1])
    s.wire(probe(s, "TP12", "TP_TD", 288, 91), (288,100))
    s.label("TD", (275,100))
    s.wire(rd[1], (288,117))
    s.junction((288,100))
    s.junction((288,117))
    ground(s, ctime[2], (288,133))

    pull = resistance(s, "R14", "10k 1%", 222, 141)
    button = s.symbol("Switch:SW_Push", "SW2", "RESET", 292, 149)
    c_en = s.symbol("Device:C", "C6", "1nF DNP", 267, 161,
                    fields=((8,-1),(8,1)), dnp=True, note="C_EN, khảo sát timing T01")
    s.supply("3V3_SYS", (222,134))
    s.wire((222,134), pull[1])
    s.wire(pull[2], (222,149), (244,149), (267,149), (278,149), button[1])
    s.wire((267,149), c_en[1])
    s.port("EN", (278,149), (278,140), (305,140))
    for x in (267, 278):
        s.junction((x,149))
    ground(s, c_en[2], (267,170))
    ground(s, button[2], (305,149), (305,170))

    s.panel(15, 177, 290, 19, "PROVISIONAL | D30 · Giá trị chờ SIM02 Rev.D và T01. BAT54S dẫn xả TD về GOOD khi GOOD xuống thấp.\n"
            "Chỉnh tại 25 °C: cấp 3,3 V, hạ rail chậm, chỉnh RV1 để GOOD rơi tại 3,045 V đo ở WROOM.\n"
            "Tăng RV1 làm tăng ngưỡng rơi. Lặp quét xuống/lên, ghi Vrise, độ trễ TD–EN và mức EN thấp.\n"
            "Nút RESET kéo trực tiếp EN xuống GND. Khi nhả nút, EN có thể lên ngay nếu U4B đã nhả.")


def mcu(s):
    u = s.symbol("RF_Module:ESP32-S3-WROOM-1", "U1", "ESP32-S3-WROOM-1-N8R8", 145,102,
                 fields=((21,-28),(25,-25)), mpn="ESP32-S3-WROOM-1-N8R8",
                 datasheet=ESP, footprint="RF_Module:ESP32-S3-WROOM-1")
    supply = (145,61)
    s.port("3V3_SYS", (105,61), (89,61), left=True)
    s.wire((105,61), (123,61), supply, u[2])
    for ref, val, x in [("C7","22µF",105), ("C8","100nF",123)]:
        c = cap(s, ref, val, x, 70)
        s.wire((x,61), c[1])
        s.junction((x,61))
        ground(s, c[2], (x,77))
    s.wire(u[1], (145,135), (145,141))
    s.port("GND", (145,135), (164,135))
    s.supply("GND", (145,141))
    s.junction((145,135))
    s.port("EN", u[3], (111,84), left=True)

    boot = resistance(s, "R10", "10k", 78, 72)
    sw = s.symbol("Switch:SW_Push", "SW3", "BOOT", 59,88, angle=180)
    s.wire(boot[1], (78,63))
    s.supply("3V3_SYS", (78,63))
    s.wire(u[27], (78,88), sw[1])
    # SW3 là nút đối xứng; xoay để pad 1 hướng về GPIO0.
    ground(s, sw[2], (47,88), (47,98))
    s.wire(boot[2], (78,88))
    s.junction((78,88))
    s.label("BOOT_N", (86,88))
    s.port("VBAT_ADC", u[39], (128,90), (128,93), (113,93), left=True)

    for pad, ref, y, bend, source, target in [
        (4,"R2",96,130,"I2S_SCK_MCU","I2S_SCK"),
        (5,"R3",103,127,"I2S_WS_MCU","I2S_WS")
    ]:
        r = resistance(s, ref, "0Ω", 91,y, angle=270, note="PROVISIONAL: thử 22–33 Ω nếu ringing")
        p = u[pad]
        s.wire(p, (bend,p[1]), (bend,y), r[1])
        s.label(source, (106,y))
        s.port(target, r[2], (71,y), left=True)
    s.port("I2S_SD", u[6], (130,100), (130,110), (105,110), left=True)

    for pad, ref, y, bend, target, source in [
        (13,"R9",105,180,"USB_DM","USB_DM_MCU"),
        (14,"R8",112,170,"USB_DP","USB_DP_MCU")
    ]:
        r = resistance(s, ref, "0Ω", 220,y, angle=270, note="PROVISIONAL: 0/22/33 Ω")
        p = u[pad]
        s.wire(p, (bend,p[1]), (bend,y), r[2])
        s.label(source, (192,y))
        s.port(target, r[1], (246,y))

    for pad, name, x, y in [(37,"UART0_TX",190,81), (36,"UART0_RX",183,86), (10,"UART1_TX",176,89)]:
        p = u[pad]
        s.wire(p, (x,p[1]), (x,y), (x+5,y))
        s.label(name, (x+5,y))

    debug = s.symbol("Stetho:UART0_3", "J4", "UART0 TTL 3,3 V", 270,74,
                     fields=((0,-15),(0,-12)), note="Không có chân 3V3: tránh cấp ngược từ USB-TTL")
    stream = s.symbol("Stetho:UART1_2", "J5", "UART1 raw", 270,135,
                      fields=((0,-12),(0,-9)))
    for header, pin, name in [(debug,2,"UART0_TX"), (debug,3,"UART0_RX"), (stream,1,"UART1_TX")]:
        x, y = header[pin]
        s.wire(header[pin], (x-21,y))
        s.label(name, (x-21,y))
    for header, pin, rail in [(debug,1,"GND"), (stream,2,"GND")]:
        x, y = header[pin]
        # Dời power port ra ngoài vùng nhãn UART.
        tip = (x-33,y)
        s.wire(header[pin], tip)
        s.supply(rail, tip)

    used = {1,2,3,4,5,6,10,13,14,27,36,37,39,40,41}
    for pad, point in u.items():
        if pad not in used:
            s.nc(point)

    s.panel(35, 165, 247, 21, "ESP32-S3-WROOM-1-N8R8 | Datasheet v1.8 tr. 11–13, sơ đồ module và hướng dẫn layout\n"
            "I²S GPIO4/5/6; USB D−/D+ GPIO19/20; UART0 TX/RX GPIO43/44; UART1 TX GPIO17.\n"
            "BOOT GPIO0: giữ BOOT, nhấn rồi thả RESET, sau đó thả BOOT. J4 chỉ GND/TX/RX mức 3,3 V, không nối VCC của USB-TTL.\n"
            "PROVISIONAL: R nối tiếp, tụ bias hiệu dụng, keep-out anten và footprint. GPIO35–37 dành cho PSRAM.")


def microphone(s):
    j = s.symbol("Stetho:Breakout_6", "J2", "INMP441 HS1271V", 185,85, fields=((0,-23),(0,-20)),
                 datasheet=MIC, note="PROVISIONAL: thứ tự chân chờ đo mẫu thật")
    filt = resistance(s, "R5", "0Ω", 91,71, angle=90)
    s.port("3V3_SYS", filt[1], (59,71), left=True)
    s.wire(filt[2], (115,71), (140,71), j[1])
    s.label("3V3_MIC", (97,71))
    for ref, val, x in [("C11","4.7µF",115), ("C9","100nF",140)]:
        c = cap(s, ref, val, x, 81)
        s.wire((x,71), c[1])
        s.junction((x,71))
        ground(s, c[2], (x,90))
    s.port("I2S_SCK", j[3], (152,81), (152,100), (86,100), left=True)
    s.port("I2S_WS", j[4], (158,87), (158,107), (86,107), left=True)
    s.port("I2S_SD", j[5], (164,93), (164,114), (120,114), (86,114), left=True)
    r = resistance(s, "R4", "100k", 120,129, note="Kiểm tra breakout đã có pulldown SD")
    s.wire((120,114), r[1])
    s.junction((120,114))
    ground(s, r[2], (120,140))
    s.wire(j[2], (222,87), (222,93), (222,106))
    s.wire(j[6], (222,93))
    s.junction((222,93))
    s.port("GND", (222,106), (242,106))
    ground(s, (222,106), (222,116))
    s.junction((222,106))
    s.panel(35, 155, 252, 21, "Mic số INMP441 | DS-INMP441-00 Rev. 1.1 tr. 8 và hình 7 | Hshop HS1271V\n"
            "J2 dùng cho breakout 6 chân, L/R = GND chọn slot trái. PROVISIONAL: thứ tự pad 1–6, đo mẫu thật.\n"
            "C9/C11 đặt sát đầu cắm VDD. Xác minh tụ trên breakout và R4 kéo SD thấp lúc tri-state.\n"
            "I²S Philips 16 kHz, hai slot 32 bit, BCLK 1,024 MHz. Kiểm T02/T03 bằng logic analyzer.")


def usb_programming(s):
    j = s.symbol("Stetho:USB_C_USB2", "J3", "USB-C USB 2.0", 105, 91,
                 fields=((0,-37),(0,-34)), datasheet=USB,
                 note="PROVISIONAL: pinout USB4105, chốt receptacle/footprint và shield")
    s.wire(j["A1"], (61,79), (61,83), (61,87), (61,91), (61,110))
    for pad in ("A12", "B1", "B12"):
        _, y = j[pad]
        s.wire(j[pad], (61,y))
        s.junction((61,y))
    s.wire(j["S1"], (61, j["S1"][1]))
    s.junction((61, j["S1"][1]))
    s.port("GND", (61,110), (46,110), left=True)
    ground(s, (61,110), (61,119))
    s.junction((61,110))
    for pad in ("A8", "B8"):
        s.nc(j[pad])

    for i, pad in enumerate(("A4","A9","B4","B9")):
        _, y = j[pad]
        s.wire(j[pad], (150,y))
        if i:
            previous_y = j[("A4","A9","B4","B9")[i-1]][1]
            s.wire((150,previous_y), (150,y))
            if i < 3:
                s.junction((150,y))
    s.port("USB_VBUS", (150,63), (178,63))
    s.junction((150,63))

    for name, pads, y in [("USB_DP",("A6","B6"),83), ("USB_DM",("A7","B7"),99)]:
        x = 160
        s.wire(j[pads[0]], (x, j[pads[0]][1]), (x, j[pads[1]][1]), j[pads[1]])
        s.port(name, (x,y), (191,y))
        s.junction((x,y))

    for pad, ref, net, y in [("A5","R6","CC1",109), ("B5","R7","CC2",117)]:
        r = resistance(s, ref, "5.1k", 168,y, angle=90, note="1%, Rd USB-C sink")
        s.wire(j[pad], r[1])
        s.label(net, (135,y))
        s.wire(r[2], (195,y))
    ground(s, (195,109), (195,117), (195,128))
    s.junction((195,117))

    # ESD: both I/O1 pins on D+, both I/O2 pins on D−, VBUS pin on USB_VBUS (place close to J3 on PCB)
    esd = s.symbol("Stetho:USBLC6-2SC6", "U5", "USBLC6-2SC6", 250, 125, fields=((0,-17),(0,-15)),
                   mpn="USBLC6-2SC6", datasheet=USBLC6, footprint="Package_TO_SOT_SMD:SOT-23-6",
                   note="ESD USB; đặt sát J3")
    for pin, end, net in [(1, (228,115), "USB_DP"), (3, (228,135), "USB_DM"),
                          (6, (272,115), "USB_DP"), (4, (272,135), "USB_DM"), (5, (272,125), "USB_VBUS")]:
        s.wire(esd[pin], end)
        s.label(net, end, left=end[0] < 250)
    ground(s, esd[2], (234,125), (234,128))

    s.panel(35, 146, 250, 23, "USB-C thiết bị USB 2.0 | Pad theo GCT USB4105, bản vẽ tr. 1\n"
            "CC1 và CC2 mỗi chân có Rd 5,1 kΩ riêng. Nối các pad D+ với nhau, và các pad D− với nhau.\n"
            "D33: U5 USBLC6-2SC6 bảo vệ ESD D+/D−/VBUS; đặt sát J3, đi dây ngắn tới GND. Có ở icdayroi/thegioiic.\n"
            "Shield chờ review layout. Backfeed USB↔pin do SW1 break-before-make chặn.\n"
            "Nạp native USB hoặc BOOT/RESET tay. Dùng USB trên bench; header UART ở sheet 03_ESP32_S3 (trang PDF 4).")


def battery_monitor(s):
    high = resistance(s, "R11", "160k 1%", 133,77, note="D32, R trên")
    low = resistance(s, "R12", "51k 1%", 133,120, note="D32, R dưới")
    cap_adc = cap(s, "C10", "100nF", 172,120)
    s.port("VBAT", high[1], (133,58), (106,58), left=True)
    s.wire((133,58), (133,48))
    s.supply("VBAT", (133,48))
    s.junction((133,58))
    s.wire(high[2], (133,99), low[1])
    s.wire((133,99), (172,99), cap_adc[1])
    s.port("VBAT_ADC", (172,99), (208,99))
    s.junction((133,99))
    s.junction((172,99))
    s.wire(low[2], (133,137), (151,137), (172,137), cap_adc[2])
    s.port("GND", (172,137), (193,137), (193,145), (208,145))
    s.junction((172,137))
    ground(s, (151,137), (151,145))
    s.junction((151,137))
    s.panel(35, 158, 246, 27, "Đo nguồn sau SW1 | D32 | ESP32-S3-WROOM-1 tr. 12, GPIO1 / ADC1_CH0\n"
            "VADC = VBAT × 51/211. Tại VBAT = 5,5 V, biên R ±1% cho VADC tối đa ≈ 1,35 V.\n"
            "Espressif ADC: VADC ≤ 1,4 V trong 5 ms đầu sau khi EN đạt 0,75 × VDD ở mỗi lần khởi động.\n"
            "D31: < 4,0 V dừng thu; 4,0–4,1 V cảnh báo; > 4,1 V bình thường. D26: không tự thu lại.\n"
            "ADC 6 dB, curve fitting; chờ ≥ 20 ms (tạm). T01/C07: kiểm settling, sai số và dòng chích.")


def testpoints(s):
    rows = [
        ("VBAT","TP_VBAT"), ("3V3_SYS","TP_3V3"), ("EN","TP_EN"), ("GND","TP_GND"),
        ("I2S_SCK","TP_BCLK"), ("I2S_WS","TP_WS"), ("I2S_SD","TP_SD")
    ]
    for n, (net, value) in enumerate(rows, 1):
        x = 66 + ((n - 1) % 4) * 61
        y = 75 + ((n - 1) // 4) * 52
        s.port(net, probe(s, f"TP{n}", value, x, y), (x,y+10), (x-13,y+10), left=True)
    s.panel(35, 158, 249, 22, "Test points T01–T03 | Nguồn theo AP2112 DS tr. 2, I²S theo INMP441 hình 7\n"
            "TP_VBAT tại VIN sau SW1. TP_BCLK/WS/SD tại phía breakout. Dùng TP_GND làm tham chiếu.\n"
            "Sheet 02_Reset_Supervisor: TP8 K, TP9 VREF, TP10 S, TP11 GOOD, TP12 TD. Dùng probe trở kháng cao.\n"
            "PROVISIONAL: footprint, khoảng trống cho đầu probe và vị trí gần tải trên PCB.")


TITLES = [
    "01_Power_Input", "02_Reset_Supervisor", "03_ESP32_S3", "04_INMP441",
    "05_USB_Programming", "06_Battery_Monitor", "07_Testpoints_Connectors"
]


def root_sheet(children):
    top = Sheet("Hệ thống và đấu nối giữa các khối", 1)
    endpoints = {}
    maps = [
        (24,45,58,34, {}, {52:"USB_VBUS",58:"3V3_SYS",64:"GND",70:"VBAT"}),
        (24,94,58,31, {}, {102:"3V3_SYS",108:"GND",114:"EN"}),
        (127,75,62,86, {82:"3V3_SYS",88:"GND",118:"EN",156:"VBAT_ADC"},
         {90:"I2S_SCK",96:"I2S_WS",102:"I2S_SD",118:"USB_DP",124:"USB_DM"}),
        (241,35,65,37, {41:"3V3_SYS",47:"GND",53:"I2S_SCK",59:"I2S_WS",65:"I2S_SD"}, {}),
        (241,105,65,32, {112:"USB_VBUS",118:"USB_DP",124:"USB_DM",130:"GND"}, {}),
        (24,142,58,28, {}, {149:"VBAT",155:"GND",162:"VBAT_ADC"}),
        (241,144,65,51, {151:"VBAT",157:"3V3_SYS",163:"EN",169:"GND",
                          175:"I2S_SCK",181:"I2S_WS",187:"I2S_SD"}, {})
    ]
    for i, (s, (x,y,w,h,left,right)) in enumerate(zip(children, maps)):
        pins = []
        for px, angle, justify, edge in [(x,180,"left",left), (x+w,0,"right",right)]:
            for py, name in edge.items():
                endpoints[i,name] = (px,py)
                top.pin_ends.add((px,py))
                pins.append(f'(pin {q(name)} {s.ports[name]} (at {xy(px,py)} {angle}) '
                            f'(effects (font (size 1.27 1.27)) (justify {justify})) '
                            f'(uuid {q(uid("sheetpin/" + s.name + "/" + name))}))')
        assert set(left.values()) | set(right.values()) == s.ports.keys()
        top.items.append(f'''(sheet (at {xy(x,y)}) (size {xy(w,h)})
          (stroke (width 0.254) (type default)) (fill (color 0 0 0 0))
          (uuid {q(s.uuid)})
          (property "Sheetname" {q(s.name)} (at {xy(x,y-2)} 0)
             (effects (font (size 1.55 1.55)) (justify left bottom)))
          (property "Sheetfile" {q(s.name + ".kicad_sch")} (at {xy(x,y+h+2)} 0)
             (effects (font (size 1.0 1.0)) (justify left top)))
          {" ".join(pins)}
          (instances (project {q(PROJECT)} (path {q("/" + ROOT)} (page {q(s.page)})))))''')

    for x, y, content in [
        (29,53,"Chọn AA / USB\nLDO AP2112"),
        (29,103,"Supervisor + EN\nNút RESET"),
        (143,100,"ESP32-S3-WROOM\nI²S, USB, UART\nBOOT tay"),
        (263,47,"Mic I²S\nHS1271V"),
        (262,113,"USB Type-C\nNạp / bench"),
        (29,149,"Chia áp VIN\nADC1_CH0"),
        (264,159,"TP1–TP7\nTP8–TP12: sheet 02"),
    ]:
        top.note(content, x, y)

    def track(net, x, indexes, bridge=None):
        taps = {}
        for i in indexes:
            terminal = endpoints[i,net]
            y = terminal[1]
            top.wire(terminal, (x,y))
            taps[y] = taps.get(y, 0) + 1
        if bridge is not None:
            taps[bridge] = taps.get(bridge, 0) + 1
        rows = sorted(taps)
        top.wire(*[(x,y) for y in rows])
        for i, y in enumerate(rows):
            if 0 < i < len(rows)-1 or taps[y] > 1:
                top.junction((x,y))

    for name, xl, il, xr, ir, y in [
        ("USB_VBUS",89,[0],237,[4],15),
        ("3V3_SYS",95,[0,1,2],231,[3,6],28),
        ("GND",102,[0,1,2,5],234,[3,4,6],35),
        ("VBAT",109,[0,5],226,[6],198),
        ("EN",116,[1,2],222,[6],207),
    ]:
        track(name,xl,il,y)
        track(name,xr,ir,y)
        if name in {"3V3_SYS","VBAT","GND"}:
            top.wire((xl,y), (175,y), (xr,y))
            tip = (175,y+4 if name == "GND" else y-4)
            top.wire((175,y), tip)
            top.junction((175,y))
            top.supply(name, tip)
        else:
            top.wire((xl,y), (xr,y))
            top.label(name, (136,y))
    for net, x in [("I2S_SCK",203), ("I2S_WS",209), ("I2S_SD",215)]:
        track(net,x,[2,3,6])
        top.label(net, (192, endpoints[2,net][1]))
    for net in ("USB_DP", "USB_DM"):
        top.wire(endpoints[2,net], endpoints[4,net])
        top.label(net, (220, endpoints[2,net][1]))
    a, b = endpoints[5,"VBAT_ADC"], endpoints[2,"VBAT_ADC"]
    top.wire(a, (122,a[1]), (122,b[1]), b)
    top.label("VBAT_ADC", (94,a[1]))
    top.panel(130, 47, 56, 20, "ỐNG NGHE ĐIỆN TỬ V1\nNguồn → ESP32-S3 ↔ mic I²S\nUSB bench | Pin 3 × AA")
    top.panel(24, 178, 57, 20, "PROVISIONAL\nVBAT = VIN sau SW1.\nCác chấm biểu thị nút nối.")
    return top


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=HERE)
    output = parser.parse_args().output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    (output / "lib").mkdir(exist_ok=True)
    load_libraries()
    port_sets = [
        dict(USB_VBUS="input", VBAT="output", GND="passive", **{"3V3_SYS":"output"}),
        dict(EN="output", GND="passive", **{"3V3_SYS":"input"}),
        dict(EN="input", GND="passive", VBAT_ADC="input", I2S_SCK="output", I2S_WS="output",
             I2S_SD="input", USB_DP="bidirectional", USB_DM="bidirectional", **{"3V3_SYS":"input"}),
        dict(GND="passive", I2S_SCK="input", I2S_WS="input", I2S_SD="output", **{"3V3_SYS":"input"}),
        dict(GND="passive", USB_VBUS="output", USB_DP="bidirectional", USB_DM="bidirectional"),
        dict(GND="passive", VBAT="input", VBAT_ADC="output"),
        dict(GND="passive", EN="input", VBAT="input", I2S_SCK="input", I2S_WS="input",
             I2S_SD="input", **{"3V3_SYS":"input"}),
    ]
    sheets = [Sheet(title, i, ports) for i, (title, ports) in enumerate(zip(TITLES, port_sets), 2)]
    power_input(sheets[0])
    reset(sheets[1])
    mcu(sheets[2])
    microphone(sheets[3])
    usb_programming(sheets[4])
    battery_monitor(sheets[5])
    testpoints(sheets[6])

    for s in [*sheets, root_sheet(sheets)]:
        filename = PROJECT if s.page == 1 else s.name
        (output / f"{filename}.kicad_sch").write_text(s.render(), encoding="utf-8")

    project_libs = [symbol.replace(q(key), q(key.split(":")[1]), 1)
                    for key, symbol in LIBS.items() if key.startswith("Stetho:")]
    (output / "lib" / "Stetho.kicad_sym").write_text(
        '(kicad_symbol_lib (version 20241209) (generator "codex")\n'
        + "\n".join(project_libs) + "\n)\n", encoding="utf-8")
    (output / "sym-lib-table").write_text(
        "(sym_lib_table\n"
        + "".join(f'  (lib (name "{name}") (type "KiCad") '
                  f'(uri "${{KICAD10_SYMBOL_DIR}}/{name}.kicad_sym") (options "") (descr "KiCad standard"))\n'
                  for name in STANDARD)
        + '  (lib (name "Stetho") (type "KiCad") '
          '(uri "${KIPRJMOD}/lib/Stetho.kicad_sym") (options "") (descr "Stethoscope V1"))\n)\n',
        encoding="utf-8")
    for name in ("fp-lib-table", f"{PROJECT}.kicad_pro"):
        target = output / name
        if output != HERE and not target.exists():
            target.write_bytes((HERE / name).read_bytes())
    print(f"Generated {len(sheets) + 1} sheets in {output}; pin stubs and wire overlap checked")


if __name__ == "__main__":
    main()
