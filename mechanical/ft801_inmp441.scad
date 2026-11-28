// r1 · mm · PROVISIONAL; thay bằng số đo trước khi chế tạo chính thức.
part = "body"; // body, clamp, gasket, plug_closed, plug_open, barb_coupon, assembly
free_tube_mm = 30; // 15, 30, 60; đoạn tự do giữa hai đầu cắm
ft_insert_mm = 7;
adapter_insert_mm = 7;
tube_id = 4;
barb_root_d = tube_id + 0.2;
barb_peak_d = tube_id + 0.6;
bore_d = 2.6;

pcb_x = 15;
pcb_y = 18;
pcb_t = 1.6;
port_x = 7.5; // Từ cạnh -X trên mặt lỗ hướng xuống thân.
port_y = 9;
pcb_port_d = 0.8;
port_alignment_margin = 0.45;
seal_clear_d = 3;
seal_od = 7;
seal_t = 1;
seal_gap = 0.8;
edge_bearing = 1.4;
locator_clear = 0.25;

body_h = 8;
edge_margin = 8;
screw_d = 3.3;
screw_pilot_d = 2.6; // Coupon xác nhận lỗ mồi để tarô M3.
vent_d = 1.2;
socket_outer_d = 4.6;
socket_inner_d = 3.4;
socket_depth = 5;
plug_fit = 0.08; // Bù đường kính; hiệu chỉnh coupon cho TPU.
plug_head_d = 6.6;
plug_head_h = 2;

$fn = 64;
e = 0.02;
body_x = pcb_x + 2 * edge_margin;
body_y = pcb_y + 8;
half_x = body_x / 2;
half_y = body_y / 2;
px = port_x - pcb_x / 2;
py = port_y - pcb_y / 2;
screw_x = pcb_x / 2 + edge_margin / 2;
pcb_bottom = body_h + seal_gap;
pcb_top = pcb_bottom + pcb_t;
vent_z = body_h - 3.1;
clamp_h = 3;
clamp_w = 7;
clamp_tip_x = pcb_x / 2 - edge_bearing;
locator_t = 1.2;
locator_h = 0.9;
locator_span = 3.5;

assert(free_tube_mm > 0 && ft_insert_mm > 0 && adapter_insert_mm >= 6);
assert(barb_root_d > bore_d + 1.2 && barb_peak_d > barb_root_d);
assert(seal_gap > 0 && seal_gap < seal_t && seal_od > seal_clear_d + 2);
assert(seal_clear_d >= pcb_port_d + 2 * port_alignment_margin && seal_clear_d >= bore_d);
assert(abs(px) + seal_od / 2 <= pcb_x / 2 - edge_bearing);
assert(abs(py) + seal_od / 2 <= pcb_y / 2);
assert(body_h > socket_outer_d / 2 + 1 && vent_z > socket_outer_d / 2);
assert(body_h - vent_z > socket_outer_d / 2 && vent_d < socket_inner_d);
assert(half_y + py > socket_depth + 1 && half_x - abs(px) > plug_head_d / 2);
assert(locator_h < pcb_t && edge_margin >= 8 && screw_pilot_d < screw_d);

module barb() {
    translate([0, 0, -e])
        cylinder(h = adapter_insert_mm - 3 + 2 * e, d = barb_root_d);
    translate([0, 0, adapter_insert_mm - 3])
        cylinder(h = 3, d1 = barb_peak_d, d2 = tube_id - 0.2);
}

module port_cut() {
    translate([px, py, -adapter_insert_mm - e])
        cylinder(h = adapter_insert_mm + body_h + 2 * e, d = bore_d);
}

module edge_stops() {
    for (side = [-1, 1]) {
        translate([side * (pcb_x / 2 - edge_bearing / 2), 0, body_h + (seal_gap - e) / 2])
            cube([edge_bearing, pcb_y, seal_gap + e], center = true);
        translate([side * (pcb_x / 2 + locator_clear + locator_t / 2), 0,
                   body_h + (seal_gap + locator_h - e) / 2])
            cube([locator_t, pcb_y, seal_gap + locator_h + e], center = true);
        for (end = [-1, 1])
            translate([side * (pcb_x / 2 - locator_span / 2),
                       end * (pcb_y / 2 + locator_clear + locator_t / 2),
                       body_h + (seal_gap + locator_h - e) / 2])
                cube([locator_span, locator_t, seal_gap + locator_h + e], center = true);
        translate([side * screw_x, 0, body_h - e])
            cylinder(h = pcb_top - body_h + e, d = screw_d + 2.8);
    }
}

module vent_socket() {
    translate([px, -half_y, vent_z]) rotate([-90, 0, 0]) {
        translate([0, 0, -e])
            cylinder(h = socket_depth + e, d1 = socket_outer_d, d2 = socket_inner_d);
        translate([0, 0, socket_depth - e])
            cylinder(h = half_y + py - socket_depth + 2 * e, d = vent_d);
    }
}

module body() {
    difference() {
        union() {
            translate([-half_x, -half_y, 0]) cube([body_x, body_y, body_h]);
            translate([px, py, 0]) rotate([180, 0, 0]) barb();
            edge_stops();
        }
        port_cut();
        vent_socket();
        for (side = [-1, 1])
            translate([side * screw_x, 0, 2])
                cylinder(h = pcb_top - 2 + e, d = screw_pilot_d);
    }
}

module clamp() {
    difference() {
        translate([clamp_tip_x - screw_x, -clamp_w / 2, 0])
            cube([half_x - clamp_tip_x, clamp_w, clamp_h]);
        translate([0, 0, -e]) cylinder(h = clamp_h + 2 * e, d = screw_d);
    }
}

module gasket() {
    difference() {
        cylinder(h = seal_t, d = seal_od);
        translate([0, 0, -e]) cylinder(h = seal_t + 2 * e, d = seal_clear_d);
    }
}

module plug(orifice) {
    difference() {
        union() {
            cylinder(h = plug_head_h + e, d = plug_head_d);
            translate([0, 0, plug_head_h])
                cylinder(h = socket_depth - 0.2, d1 = socket_outer_d + plug_fit,
                         d2 = socket_inner_d + plug_fit);
        }
        if (orifice > 0)
            translate([0, 0, -e])
                cylinder(h = plug_head_h + socket_depth + e, d = orifice);
    }
}

module barb_coupon() {
    difference() {
        union() {
            barb();
            translate([0, 0, -3]) cylinder(h = 3 + e, d = 12);
        }
        translate([0, 0, -3 - e])
            cylinder(h = 3 + adapter_insert_mm + 3 * e, d = bore_d);
    }
}

module assembly() {
    body();
    color("orange") translate([px, py, body_h]) scale([1, 1, seal_gap / seal_t]) gasket();
    color("green") difference() {
        translate([-pcb_x / 2, -pcb_y / 2, pcb_bottom]) cube([pcb_x, pcb_y, pcb_t]);
        translate([px, py, pcb_bottom - e]) cylinder(h = pcb_t + 2 * e, d = pcb_port_d);
    }
    color("gray") for (side = [-1, 1])
        translate([side * screw_x, 0, pcb_top]) rotate([0, 0, side < 0 ? 180 : 0]) clamp();
    color("orange") translate([px, -half_y - plug_head_h, vent_z])
        rotate([-90, 0, 0]) plug(0);
}

echo(free_tube_mm = free_tube_mm, cut_tube_mm = free_tube_mm + ft_insert_mm + adapter_insert_mm);
assert(len(search([part], ["body", "clamp", "gasket", "plug_closed", "plug_open",
                          "barb_coupon", "assembly"])) == 1, str("part không hợp lệ: ", part));
if (part == "body") body();
if (part == "clamp") clamp();
if (part == "gasket") gasket();
if (part == "plug_closed") plug(0);
if (part == "plug_open") plug(1);
if (part == "barb_coupon") barb_coupon();
if (part == "assembly") assembly();
