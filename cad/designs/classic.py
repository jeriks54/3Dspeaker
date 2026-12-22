from math import pi

from build123d import *
from caad import color
from params import (woofer_flange_d, woofer_flange_t, woofer_basket_d, woofer_bolt_circle,
                    woofer_magnet_d, woofer_depth, tweeter_motor_d, tweeter_opening_d, tweeter_terminal_w,
                    tweeter_terminal_end, tweeter_cup_d, tweeter_cup_y, tweeter_depth,
                    terminal_slot_d, terminal_slot_w,
                    wg_w, wg_h, wg_flange_t, wg_body_w, wg_body_h, wg_depth, wg_screws,
                    wg_clamp_x, wg_clamp_hole, clamp_foam, clamp_t, clamp_d, clamp_bore_d, clamp_w,
                    clamp_arm, clamp_hole_d, clamp_screw_l, clamp_washer_t,
                    clearance, skin, wall, insert_d, insert_depth, insert_m4_d,
                    port_d, xo_w, xo_h, xo_t)

# Classic desktop speaker: X = width, front at y = 0, bottom at z = 0.
# Print: body with the front on the bed, back panel with its outside on the bed,
# port halves on their flat outer sides, port flare with the wide mouth up, tweeter clamp flat.

# Cabinet
width = 170
height = 255
depth = 235             # with the back panel
corner_r = 9            # long edges
front_chamfer = 4
baffle_t = 15           # solid front
panel_t = 10            # back panel
reveal = 0.8            # shadow line between body and back panel
groove_y = 9            # fine groove that sets off the front; change filament here for a two-tone cabinet
groove_w = 1.2
groove_t = 1

# Drivers, heights from the bottom
woofer_z = 81.2
tweeter_z = 205.1
woofer_insert_depth = 9
brace_z = 157.5         # shelf brace between the drivers
brace_t = 5
brace_len = 60

# Sand walls
rib_t = 2.4
rib_z = 63              # side ribs, above and below the middle
rib_x = 28              # ribs in the top and bottom
sand_start = 12         # the sand starts this far behind the front
rim_t = 3.2             # rear rim that closes the sand space
flow_gap = 17           # ribs stop this far from the rim, so sand can level out
fill_d = 6

# Back panel fixing (M3) and gasket
screw_z = 104           # side screws, above and below the middle
block_w = 12            # solid block around each insert
screw_hole_d = 3.4
screw_head_d = 6.6
lip = 5                 # inner lip that carries the gasket
lip_t = 4
gasket_w = 3
gasket_t = 2

# Port
port_z = 210
port_drop_y = 122       # where the port turns down
port_bend_r = 40
port_length = 214       # along the centre, both flares included
port_wall = 3
port_socket = 8         # collar on the back panel
port_mouth = 7          # rear flare
flare_r = 8             # inner flare
flare_socket = 5
glue_gap = 0.2

# Crossover board, on the inside of the back panel
xo_z = 63.5
standoff_h = 6
standoff_d = 9
xo_hole_inset = 5

# Terminals and feet
terminal_z = 137
terminal_pitch = 19
terminal_hole_d = 8
terminal_recess = 4
foot_d = 13
foot_recess = 1.5
foot_x = 55
foot_y0 = 28
foot_y1 = 185

# Derived
body_d = depth - panel_t
mid_z = height / 2
ring_x = width / 2 - wall / 2       # middle of the side wall
ring_z = height / 2 - wall / 2      # middle of the top and bottom, from the middle
rib_end = body_d - rim_t - flow_gap
port_tube = port_d + 2 * port_wall
port_end_z = port_z - port_bend_r - (port_length - (depth - port_drop_y - port_bend_r) - pi / 2 * port_bend_r)
board_y = body_d - standoff_h
clamp_y = tweeter_depth + clamp_foam                  # front of the tweeter clamp

with BuildPart() as body:
    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_outer:
        with Locations((0, mid_z)):
            RectangleRounded(width, height, corner_r)

    extrude(sk_outer.sketch, amount=-body_d)

    with BuildSketch(Plane.XZ.offset(-baffle_t), mode=Mode.PRIVATE) as sk_inner:
        with Locations((0, mid_z)):
            RectangleRounded(width - 2 * wall, height - 2 * wall, corner_r - 5)

    extrude(sk_inner.sketch, amount=-body_d, mode=Mode.SUBTRACT)

    # lip for the gasket, with a 45 degree underside so it prints without support
    with BuildSketch(Plane.XZ.offset(-(body_d - lip_t - lip)), mode=Mode.PRIVATE) as sk_lip:
        with Locations((0, mid_z)):
            RectangleRounded(width - 2 * wall + 1, height - 2 * wall + 1, corner_r - 5)
            RectangleRounded(width - 2 * wall - 2 * lip, height - 2 * wall - 2 * lip, 3, mode=Mode.SUBTRACT)

    extrude(sk_lip.sketch, amount=-(lip_t + lip))

    chamfer(body.faces().filter_by(Axis.Y).filter_by(lambda f: abs(f.center().Y - (body_d - lip_t - lip)) < 0.01)
            .sort_by(SortBy.AREA)[-1].inner_wires().edges(), length=lip - 0.1)

    # shelf brace between the drivers, ties the sides to the front
    with BuildSketch(Plane.XZ.offset(-(baffle_t - 1)), mode=Mode.PRIVATE) as sk_brace:
        with Locations((0, brace_z)):
            Rectangle(width - 2 * wall + 1, brace_t)

    extrude(sk_brace.sketch, amount=-(brace_len + 1))

    # sand space: ten cells between the ribs...
    with BuildSketch(Plane.XZ.offset(-sand_start), mode=Mode.PRIVATE) as sk_sand:
        with Locations((0, mid_z)):
            RectangleRounded(width - 2 * skin, height - 2 * skin, corner_r - skin)
            RectangleRounded(width - 2 * (wall - skin), height - 2 * (wall - skin), corner_r - 5 + skin, mode=Mode.SUBTRACT)
        with Locations((0, mid_z - rib_z), (0, mid_z), (0, mid_z + rib_z)):
            Rectangle(width, rib_t, mode=Mode.SUBTRACT)
        with Locations((-rib_x, mid_z), (rib_x, mid_z)):
            Rectangle(rib_t, height, mode=Mode.SUBTRACT)

    extrude(sk_sand.sketch, amount=-(rib_end - sand_start), mode=Mode.SUBTRACT)

    # ...joined behind the ribs, around solid blocks for the panel screws
    with BuildSketch(Plane.XZ.offset(-rib_end), mode=Mode.PRIVATE) as sk_flow:
        with Locations((0, mid_z)):
            RectangleRounded(width - 2 * skin, height - 2 * skin, corner_r - skin)
            RectangleRounded(width - 2 * (wall - skin), height - 2 * (wall - skin), corner_r - 5 + skin, mode=Mode.SUBTRACT)
        with Locations((0, mid_z - screw_z), (0, mid_z), (0, mid_z + screw_z)):
            Rectangle(width, block_w, mode=Mode.SUBTRACT)
        with Locations((0, mid_z)):
            Rectangle(block_w, height, mode=Mode.SUBTRACT)

    extrude(sk_flow.sketch, amount=-flow_gap, mode=Mode.SUBTRACT)

    # sand filling holes, one per cell, hidden behind the back panel
    with BuildSketch(Plane.XZ.offset(-body_d), mode=Mode.PRIVATE) as sk_fill:
        with Locations((ring_x, mid_z - 80), (ring_x, mid_z - 32), (ring_x, mid_z + 32), (ring_x, mid_z + 80),
                       (-ring_x, mid_z - 80), (-ring_x, mid_z - 32), (-ring_x, mid_z + 32), (-ring_x, mid_z + 80),
                       (15, mid_z - ring_z), (15, mid_z + ring_z)):
            Circle(fill_d / 2)

    extrude(sk_fill.sketch, amount=rim_t + 1, mode=Mode.SUBTRACT)

    # inserts for the back panel
    with BuildSketch(Plane.XZ.offset(-body_d), mode=Mode.PRIVATE) as sk_inserts:
        with Locations((ring_x, mid_z - screw_z), (ring_x, mid_z), (ring_x, mid_z + screw_z),
                       (-ring_x, mid_z - screw_z), (-ring_x, mid_z), (-ring_x, mid_z + screw_z),
                       (0, mid_z - ring_z), (0, mid_z + ring_z)):
            Circle(insert_d / 2)

    extrude(sk_inserts.sketch, amount=insert_depth, mode=Mode.SUBTRACT)

    # gasket groove, inside the screws and filling holes
    with BuildSketch(Plane.XZ.offset(-body_d), mode=Mode.PRIVATE) as sk_gasket:
        with Locations((0, mid_z)):
            RectangleRounded(width - 2 * wall - 1, height - 2 * wall - 1, corner_r - 5)
            RectangleRounded(width - 2 * wall - 1 - 2 * gasket_w, height - 2 * wall - 1 - 2 * gasket_w, 2, mode=Mode.SUBTRACT)

    extrude(sk_gasket.sketch, amount=gasket_t, mode=Mode.SUBTRACT)

    # groove around the front
    with BuildSketch(Plane.XZ.offset(-groove_y), mode=Mode.PRIVATE) as sk_groove:
        with Locations((0, mid_z)):
            Rectangle(width + 2, height + 2)
            RectangleRounded(width - 2 * groove_t, height - 2 * groove_t, corner_r - groove_t, mode=Mode.SUBTRACT)

    extrude(sk_groove.sketch, amount=-groove_w, mode=Mode.SUBTRACT)

    # woofer: flush recess, opening, M4 inserts
    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_woofer:
        with Locations((0, woofer_z)):
            Circle(woofer_flange_d / 2 + clearance)

    extrude(sk_woofer.sketch, amount=-woofer_flange_t, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_basket:
        with Locations((0, woofer_z)):
            Circle(woofer_basket_d / 2 + 1)

    extrude(sk_basket.sketch, amount=-(baffle_t + 1), mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_woofer_inserts:
        with Locations((0, woofer_z)):
            with PolarLocations(woofer_bolt_circle / 2, 4, start_angle=45):
                Circle(insert_m4_d / 2)

    extrude(sk_woofer_inserts.sketch, amount=-(woofer_flange_t + woofer_insert_depth), mode=Mode.SUBTRACT)

    # waveguide: flush recess, opening for its body and the tweeter motor, M3 inserts
    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_wg:
        with Locations((0, tweeter_z)):
            Ellipse(wg_w / 2 + clearance, wg_h / 2 + clearance)

    extrude(sk_wg.sketch, amount=-wg_flange_t, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_wg_body:
        with Locations((0, tweeter_z)):
            Ellipse(wg_body_w / 2 + clearance, wg_body_h / 2 + clearance)
            Circle(tweeter_opening_d / 2)
            SlotOverall(terminal_slot_d, terminal_slot_w, rotation=45)
            SlotOverall(terminal_slot_d, terminal_slot_w, rotation=-45)

    extrude(sk_wg_body.sketch, amount=-(baffle_t + 1), mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_wg_inserts:
        with Locations((0, tweeter_z)):
            with Locations(*wg_screws):
                Circle(insert_d / 2)

    extrude(sk_wg_inserts.sketch, amount=-(wg_flange_t + insert_depth), mode=Mode.SUBTRACT)

    # solid pads through the bottom wall, with recesses for rubber feet
    with BuildSketch(Plane.XY.offset(skin / 2), mode=Mode.PRIVATE) as sk_pads:
        with Locations((-foot_x, foot_y0), (foot_x, foot_y0), (-foot_x, foot_y1), (foot_x, foot_y1)):
            Circle(foot_d / 2 + 2)

    extrude(sk_pads.sketch, amount=wall - skin)

    with BuildSketch(Plane.XY, mode=Mode.PRIVATE) as sk_feet:
        with Locations((-foot_x, foot_y0), (foot_x, foot_y0), (-foot_x, foot_y1), (foot_x, foot_y1)):
            Circle(foot_d / 2)

    extrude(sk_feet.sketch, amount=foot_recess, mode=Mode.SUBTRACT)

    chamfer(body.faces().sort_by(Axis.Y)[0].outer_wire().edges(), length=front_chamfer)

    chamfer(body.faces().filter_by(Axis.Y).sort_by(Axis.Y)[-1].outer_wire().edges(), length=reveal)

color(body, "#ddd6c8")

with BuildPart() as back_panel:
    with BuildSketch(Plane.XZ.offset(-body_d), mode=Mode.PRIVATE) as sk_panel:
        with Locations((0, mid_z)):
            RectangleRounded(width, height, corner_r)

    extrude(sk_panel.sketch, amount=-panel_t)

    # collar that holds the port
    with BuildSketch(Plane.XZ.offset(-(body_d - port_socket)), mode=Mode.PRIVATE) as sk_collar:
        with Locations((0, port_z)):
            Circle(port_tube / 2 + 5)

    extrude(sk_collar.sketch, amount=-(port_socket + 1))

    with BuildSketch(Plane.XZ.offset(-(body_d - port_socket)), mode=Mode.PRIVATE) as sk_socket:
        with Locations((0, port_z)):
            RegularPolygon(port_tube / 2 + glue_gap, 8, major_radius=False, rotation=22.5)

    extrude(sk_socket.sketch, amount=-port_socket, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XZ.offset(-depth), mode=Mode.PRIVATE) as sk_port_hole:
        with Locations((0, port_z)):
            Circle(port_d / 2)

    extrude(sk_port_hole.sketch, amount=panel_t + 1, mode=Mode.SUBTRACT)

    # standoffs for the crossover board
    with BuildSketch(Plane.XZ.offset(-board_y), mode=Mode.PRIVATE) as sk_standoffs:
        with Locations((0, xo_z)):
            with GridLocations(xo_w - 2 * xo_hole_inset, xo_h - 2 * xo_hole_inset, 2, 2):
                Circle(standoff_d / 2)

    extrude(sk_standoffs.sketch, amount=-(standoff_h + 1))

    with BuildSketch(Plane.XZ.offset(-board_y), mode=Mode.PRIVATE) as sk_standoff_holes:
        with Locations((0, xo_z)):
            with GridLocations(xo_w - 2 * xo_hole_inset, xo_h - 2 * xo_hole_inset, 2, 2):
                Circle(insert_d / 2)

    extrude(sk_standoff_holes.sketch, amount=-(insert_depth + 1), mode=Mode.SUBTRACT)

    # binding posts in a shallow recess
    with BuildSketch(Plane.XZ.offset(-depth), mode=Mode.PRIVATE) as sk_terminal:
        with Locations((0, terminal_z)):
            SlotOverall(58, 30)

    extrude(sk_terminal.sketch, amount=terminal_recess, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XZ.offset(-depth), mode=Mode.PRIVATE) as sk_posts:
        with Locations((-terminal_pitch / 2, terminal_z), (terminal_pitch / 2, terminal_z)):
            Circle(terminal_hole_d / 2)

    extrude(sk_posts.sketch, amount=panel_t, mode=Mode.SUBTRACT)

    # countersunk M3 screws
    with Locations(Location((ring_x, depth, mid_z - screw_z), (-90, 0, 0)), Location((ring_x, depth, mid_z), (-90, 0, 0)),
                   Location((ring_x, depth, mid_z + screw_z), (-90, 0, 0)), Location((-ring_x, depth, mid_z - screw_z), (-90, 0, 0)),
                   Location((-ring_x, depth, mid_z), (-90, 0, 0)), Location((-ring_x, depth, mid_z + screw_z), (-90, 0, 0)),
                   Location((0, depth, mid_z - ring_z), (-90, 0, 0)), Location((0, depth, mid_z + ring_z), (-90, 0, 0))):
        CounterSinkHole(radius=screw_hole_d / 2, counter_sink_radius=screw_head_d / 2, depth=panel_t, counter_sink_angle=90)

    # rear flare of the port, a cone so it prints without support
    chamfer(back_panel.edges().filter_by(GeomType.CIRCLE).group_by(Axis.Y)[-1].sort_by(SortBy.RADIUS)[-1], length=port_mouth)

    chamfer(back_panel.faces().filter_by(Axis.Y).sort_by(Axis.Y)[-1].outer_wire().edges(), length=1.5)

    chamfer(back_panel.faces().filter_by(Axis.Y).filter_by(lambda f: abs(f.center().Y - body_d) < 0.01)
            .sort_by(SortBy.AREA)[-1].outer_wire().edges(), length=reveal)

color(back_panel, "#3b3f44")

# Port: two halves, octagonal outside so each prints lying on its flat side
with BuildPart() as port_left:
    with BuildLine(mode=Mode.PRIVATE) as port_path:
        Polyline((0, body_d - glue_gap, port_z), (0, port_drop_y, port_z), (0, port_drop_y, port_end_z + flare_r + 1))
        fillet(port_path.vertices().sort_by(Axis.Y)[0:2].sort_by(Axis.Z)[-1], radius=port_bend_r)

    with BuildSketch(Plane.XZ.offset(-(body_d - glue_gap)), mode=Mode.PRIVATE) as sk_tube:
        with Locations((0, port_z)):
            RegularPolygon(port_tube / 2, 8, major_radius=False, rotation=22.5)
            Circle(port_d / 2, mode=Mode.SUBTRACT)

    sweep(sk_tube.sketch, path=port_path.line)

    split(bisect_by=Plane.YZ, keep=Keep.BOTTOM)

color(port_left, "#7f868c")

with BuildPart() as port_right:
    mirror(port_left.part, about=Plane.YZ)

color(port_right, "#969da3")

with BuildPart() as port_flare:
    with BuildSketch(Plane.XY.offset(port_end_z), mode=Mode.PRIVATE) as sk_flare:
        with Locations((0, port_drop_y)):
            Circle(port_d / 2 + flare_r + 1)

    extrude(sk_flare.sketch, amount=flare_r + 1 + flare_socket)

    with BuildSketch(Plane.XY.offset(port_end_z + flare_r + 1), mode=Mode.PRIVATE) as sk_flare_socket:
        with Locations((0, port_drop_y)):
            RegularPolygon(port_tube / 2 + glue_gap, 8, major_radius=False, rotation=22.5)

    extrude(sk_flare_socket.sketch, amount=flare_socket, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XY.offset(port_end_z), mode=Mode.PRIVATE) as sk_flare_bore:
        with Locations((0, port_drop_y)):
            Circle(port_d / 2)

    extrude(sk_flare_bore.sketch, amount=flare_r + 1, mode=Mode.SUBTRACT)

    fillet(port_flare.edges().filter_by(GeomType.CIRCLE).group_by(Axis.Z)[0].sort_by(SortBy.RADIUS)[0], radius=flare_r)

color(port_flare, "#c9682d")

# Clamp that holds the tweeter against the waveguide, with a foam ring between it and the tweeter
with BuildPart() as tweeter_clamp:
    with BuildSketch(Plane.XZ.offset(-clamp_y), mode=Mode.PRIVATE) as sk_clamp:
        with Locations((0, tweeter_z)):
            Circle(clamp_d / 2)
            SlotOverall(clamp_w, clamp_arm)
            Circle(clamp_bore_d / 2, mode=Mode.SUBTRACT)
        with Locations((-wg_clamp_x, tweeter_z), (wg_clamp_x, tweeter_z)):
            Circle(clamp_hole_d / 2, mode=Mode.SUBTRACT)

    extrude(sk_clamp.sketch, amount=-clamp_t)

color(tweeter_clamp, "#c9682d")

# Bought parts, simplified: for looks and for checking that everything fits
with BuildPart() as woofer_dummy:
    with BuildSketch(Plane.XY.offset(woofer_z), mode=Mode.PRIVATE) as sk_w:
        with BuildLine() as w_outline:
            Polyline((0, 9), (9, 10.5), (17, 16), (19, 18), (52, 5), (55, 1), (60, -1), (65, 1), (66, 0),
                     (woofer_flange_d / 2, 0), (woofer_flange_d / 2, woofer_flange_t), (woofer_basket_d / 2, woofer_flange_t),
                     (woofer_basket_d / 2 - 3, 24), (woofer_magnet_d / 2, 42), (woofer_magnet_d / 2, woofer_flange_t + woofer_depth),
                     (0, woofer_flange_t + woofer_depth), close=True)
        make_face()
        with BuildLine() as w_air:                      # the air behind the cone belongs to the box
            Polyline((21, 22), (56, 8), (55, 23), (40, 39), (21, 39), close=True)
        make_face(mode=Mode.SUBTRACT)

    revolve(sk_w.sketch, axis=Axis((0, 0, woofer_z), (0, 1, 0)))

color(woofer_dummy, "#2b2b2d")

with BuildPart() as tweeter_dummy:
    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_t_flange:
        with Locations((0, tweeter_z)):
            Ellipse(wg_w / 2, wg_h / 2)

    extrude(sk_t_flange.sketch, amount=-wg_flange_t)

    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_t_body:
        with Locations((0, tweeter_z)):
            Ellipse(wg_body_w / 2, wg_body_h / 2)

    extrude(sk_t_body.sketch, amount=-wg_depth)

    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_t_motor:
        with Locations((0, tweeter_z)):
            Circle(tweeter_motor_d / 2)

    extrude(sk_t_motor.sketch, amount=-tweeter_cup_y)

    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_t_cup:
        with Locations((0, tweeter_z)):
            Circle(tweeter_cup_d / 2)

    extrude(sk_t_cup.sketch, amount=-tweeter_depth)

    with BuildSketch(Plane.XZ.offset(-(wg_depth + 0.5)), mode=Mode.PRIVATE) as sk_t_terminals:
        with Locations((0, tweeter_z)):
            Rectangle(tweeter_terminal_w, 3, rotation=45)

    extrude(sk_t_terminals.sketch, amount=-(tweeter_terminal_end - wg_depth - 0.5))

    with BuildSketch(Plane.XZ.offset(-(wg_depth - wg_clamp_hole)), mode=Mode.PRIVATE) as sk_t_holes:
        with Locations((-wg_clamp_x, tweeter_z), (wg_clamp_x, tweeter_z)):
            Circle(2)

    extrude(sk_t_holes.sketch, amount=-wg_clamp_hole, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_horn1:
        with Locations((0, tweeter_z)):
            Ellipse(52, 36)

    with BuildSketch(Plane.XZ.offset(-7), mode=Mode.PRIVATE) as sk_horn2:
        with Locations((0, tweeter_z)):
            Ellipse(28, 22)

    with BuildSketch(Plane.XZ.offset(-14), mode=Mode.PRIVATE) as sk_horn3:
        with Locations((0, tweeter_z)):
            Circle(15)

    loft([sk_horn1.sketch, sk_horn2.sketch, sk_horn3.sketch], mode=Mode.SUBTRACT)

    with Locations((0, 25, tweeter_z)):                 # the dome
        Sphere(13)

color(tweeter_dummy, "#3a3a3d")

with BuildPart() as clamp_screws_dummy:                 # M4 x 50 with washers
    with BuildSketch(Plane.XZ.offset(-(clamp_y + clamp_t + clamp_washer_t - clamp_screw_l)), mode=Mode.PRIVATE) as sk_c_shank:
        with Locations((-wg_clamp_x, tweeter_z), (wg_clamp_x, tweeter_z)):
            Circle(2)

    extrude(sk_c_shank.sketch, amount=-clamp_screw_l)

    with BuildSketch(Plane.XZ.offset(-(clamp_y + clamp_t)), mode=Mode.PRIVATE) as sk_c_washer:
        with Locations((-wg_clamp_x, tweeter_z), (wg_clamp_x, tweeter_z)):
            Circle(4.5)

    extrude(sk_c_washer.sketch, amount=-clamp_washer_t)

    with BuildSketch(Plane.XZ.offset(-(clamp_y + clamp_t + clamp_washer_t)), mode=Mode.PRIVATE) as sk_c_head:
        with Locations((-wg_clamp_x, tweeter_z), (wg_clamp_x, tweeter_z)):
            Circle(3.5)

    extrude(sk_c_head.sketch, amount=-4)

color(clamp_screws_dummy, "#b9bcc0")

with BuildPart() as crossover_dummy:
    with BuildSketch(Plane.XZ.offset(-board_y), mode=Mode.PRIVATE) as sk_board:
        with Locations((0, xo_z)):
            Rectangle(xo_w, xo_h)
            with GridLocations(xo_w - 2 * xo_hole_inset, xo_h - 2 * xo_hole_inset, 2, 2):
                Circle(1.6, mode=Mode.SUBTRACT)

    extrude(sk_board.sketch, amount=2)

    # a big coil, a small coil, two capacitors
    with BuildSketch(Plane.XZ.offset(-(board_y - 2)), mode=Mode.PRIVATE) as sk_coil:
        with Locations((-34, xo_z)):
            Circle(26)
            Circle(12, mode=Mode.SUBTRACT)

    extrude(sk_coil.sketch, amount=26)

    with BuildSketch(Plane.XZ.offset(-(board_y - 2)), mode=Mode.PRIVATE) as sk_coil2:
        with Locations((14, xo_z + 22)):
            Circle(16)
            Circle(7, mode=Mode.SUBTRACT)

    extrude(sk_coil2.sketch, amount=16)

    with Locations((42, board_y - 12.5, xo_z - 24), (42, board_y - 12.5, xo_z)):
        Cylinder(11, 38, rotation=(0, 90, 0))

color(crossover_dummy, "#2f7d5b")
