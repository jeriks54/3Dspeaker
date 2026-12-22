from math import sqrt

from build123d import *
from caad import color

# Geyser: a small active speaker. X = width, front at y = 0, bottom at z = 0.
# The woofer fires up. Below it sit two closed pockets: the full-range driver's
# chamber in front and the amplifier bay behind. All other air belongs to the woofer.
# Print: body standing on its floor, cover standing on its lower edge.

# Woofer: Dayton Audio Epique E150HE-44 (datasheet; magnet diameter is a guess on the safe side)
sub_flange_d = 152.0
sub_flange_t = 5.5
sub_basket_d = 126.5
sub_bolt_circle = 140.0
sub_depth = 105.0            # behind the flange's rear face
sub_magnet_d = 122.0         # not in the datasheet text: measure before printing
sub_magnet_h = 52.0

# Full-range driver: Peerless TC9FD18-08
fr_frame_d = 98.0            # round frame with flats
fr_frame_h = 83.75
fr_frame_t = 4.0
fr_cutout_d = 80.0
fr_bolt_circle = 89.5
fr_magnet_d = 60.0
fr_depth = 43.0              # overall

# Amplifier: Wondom JAB6 (AA-JA33288). Hole pitch is from the same-size Dayton KABD-4100
amp_w = 121.9
amp_h = 91.4
amp_hole_x = 104.1
amp_hole_z = 81.3
amp_t = 50.0                 # allowance for heatsink and fan, not in the datasheet
amp_standoff = 6.0

# Shell
radius = 88.0
wall = 5.5
floor_t = 5.0
flutes = 60
flute_r = 3.2
flute_t = 1.2                # depth of each flute
flute_z0 = 5
rim_t = 9                    # plain band at the top

# Heights
bay_h = 94.0                 # inside height of the two pockets
roof_t = 5.0
magnet_gap = 8.0
clearance = 0.5

# Full-range driver chamber
fr_z = 57.0
fr_plane = 16.0              # its mounting face, measured from the front
fr_plate_t = 6.0
eye_r = 50.5
eye_rim = 4.5
chamber_w = 92.0
chamber_back = 72.0          # inside face of its back wall
part_wall = 4.0

# Amplifier bay
bay_y = 95.0                 # inside face of its front wall, which carries the board
bay_w = 130.0
cover_y = 130.0              # the cover's flat seat
cover_z0 = 2.5
cover_z1 = 102.5
cover_w = 154.0
cover_wall = 4.0
seat_block = 14.0            # depth of the blocks that hold the cover's screws
cover_screw_x = 71.0
cover_screw_z = (12.0, 52.5, 93.0)

insert_d = 4.1               # M3
insert_depth = 7.0
insert_m4_d = 5.6
insert_m4_depth = 9.0
foot_d = 16.0
foot_recess = 1.5
foot_r = 66.0

# Derived
inner_r = radius - wall
roof_z = floor_t + bay_h                                     # underside of the roof
flange_z = roof_z + roof_t + magnet_gap + sub_depth          # seat of the woofer flange
height = flange_z + sub_flange_t
ring_t = 5.0                                                 # thickness of the woofer ring at its opening
open_r = sub_basket_d / 2 + clearance
cone_z = flange_z - ring_t - (inner_r - open_r)              # the ring leans in at 45 degrees from here


def block(x0, x1, y0, y1, z0, z1, mode=Mode.ADD):
    with Locations(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)):
        Box(x1 - x0, y1 - y0, z1 - z0, mode=mode)


# The outside, shared by the body and the cover so that the flutes run through both
with BuildPart() as outside:
    with BuildSketch(mode=Mode.PRIVATE) as sk_round:
        with Locations((0, radius)):
            Circle(radius)
    extrude(sk_round.sketch, amount=height)

    with BuildSketch(Plane.XY.offset(flute_z0), mode=Mode.PRIVATE) as sk_flutes:
        with Locations((0, radius)):
            with PolarLocations(radius + flute_r - flute_t, flutes, start_angle=180 / flutes):
                Circle(flute_r)
    extrude(sk_flutes.sketch, amount=height - rim_t - flute_z0, mode=Mode.SUBTRACT)

    chamfer(outside.edges().filter_by(GeomType.CIRCLE).group_by(Axis.Z)[0].sort_by(SortBy.RADIUS)[-1], length=1.2)
    fillet(outside.edges().filter_by(GeomType.CIRCLE).group_by(Axis.Z)[-1].sort_by(SortBy.RADIUS)[-1], radius=3)

with BuildPart() as inside:
    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_void:
        Polygon((0, floor_t), (inner_r, floor_t), (inner_r, cone_z), (open_r, flange_z - ring_t),
                (open_r, height + 1), (0, height + 1), align=None)
    revolve(sk_void.sketch, axis=Axis.Z)
inside_part = Pos(0, radius, 0) * inside.part

with BuildPart() as body:
    add(outside.part)
    add(inside_part, mode=Mode.SUBTRACT)

    # everything added inside is trimmed to the outside shape at the end of this block
    with BuildPart(mode=Mode.PRIVATE) as core:
        # solid blocks for the two pockets, hollowed out below
        block(-chamber_w / 2 - part_wall, chamber_w / 2 + part_wall, fr_plane, chamber_back + part_wall, 0, roof_z + roof_t)
        block(-bay_w / 2 - part_wall, bay_w / 2 + part_wall, bay_y - part_wall, 2 * radius, 0, roof_z + roof_t)
        # solid blocks for the cover screws
        for side in (-1, 1):
            block(*sorted((side * (bay_w / 2 - 1), side * 80)), cover_y - seat_block, cover_y, 0, roof_z + roof_t)
        # round tube and plate that carry the full-range driver
        with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_eye:
            with Locations((0, fr_z)):
                Circle(eye_r + eye_rim)
        extrude(sk_eye.sketch, amount=-(fr_plane + fr_plate_t))

        block(-chamber_w / 2, chamber_w / 2, fr_plane + fr_plate_t, chamber_back, floor_t, roof_z, mode=Mode.SUBTRACT)
        block(-bay_w / 2, bay_w / 2, bay_y, 2 * radius + 1, floor_t, roof_z, mode=Mode.SUBTRACT)
        add(outside.part, mode=Mode.INTERSECT)
    add(core.part)

    # the bay opens to the back, with a seat for the cover
    block(-bay_w / 2, bay_w / 2, cover_y - 10, 2 * radius + 1, floor_t, roof_z, mode=Mode.SUBTRACT)
    block(-cover_w / 2 - 10, cover_w / 2 + 10, cover_y, 2 * radius + 1, cover_z0 - 0.3, cover_z1 + 0.3, mode=Mode.SUBTRACT)

    # full-range driver: round recess, seat for the frame, opening, inserts
    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_recess:
        with Locations((0, fr_z)):
            Circle(eye_r)
    extrude(sk_recess.sketch, amount=-(fr_plane - fr_frame_t), mode=Mode.SUBTRACT)
    with BuildSketch(Plane.XZ, mode=Mode.PRIVATE) as sk_seat:          # the frame is round with two flats
        with Locations((0, fr_z)):
            Circle(fr_frame_d / 2 + clearance)
            Rectangle(fr_frame_d + 2, fr_frame_h + 2 * clearance, mode=Mode.INTERSECT)
    extrude(sk_seat.sketch, amount=-fr_plane, mode=Mode.SUBTRACT)
    with BuildSketch(Plane.XZ.offset(-fr_plane), mode=Mode.PRIVATE) as sk_fr_open:
        with Locations((0, fr_z)):
            Circle(fr_cutout_d / 2)
    extrude(sk_fr_open.sketch, amount=-(fr_plate_t + 0.5), mode=Mode.SUBTRACT)
    with BuildSketch(Plane.XZ.offset(-fr_plane), mode=Mode.PRIVATE) as sk_fr_ins:
        with Locations((0, fr_z)):
            with PolarLocations(fr_bolt_circle / 2, 4, start_angle=45):
                Circle(insert_d / 2)
    extrude(sk_fr_ins.sketch, amount=-(fr_plate_t - 0.8), mode=Mode.SUBTRACT)

    # woofer: flush recess and M4 inserts
    with BuildSketch(Plane.XY.offset(flange_z), mode=Mode.PRIVATE) as sk_sub:
        with Locations((0, radius)):
            Circle(sub_flange_d / 2 + clearance)
    extrude(sk_sub.sketch, amount=sub_flange_t + 1, mode=Mode.SUBTRACT)
    with BuildSketch(Plane.XY.offset(flange_z), mode=Mode.PRIVATE) as sk_sub_ins:
        with Locations((0, radius)):
            with PolarLocations(sub_bolt_circle / 2, 4, start_angle=45):
                Circle(insert_m4_d / 2)
    extrude(sk_sub_ins.sketch, amount=-insert_m4_depth, mode=Mode.SUBTRACT)

    # standoffs for the amplifier board, on the front wall of the bay
    with BuildSketch(Plane.XZ.offset(-bay_y), mode=Mode.PRIVATE) as sk_stand:
        with Locations((0, floor_t + bay_h / 2)):
            with GridLocations(amp_hole_x, amp_hole_z, 2, 2):
                Circle(4)
                Circle(insert_d / 2 - 0.8, mode=Mode.SUBTRACT)       # M3 screws straight into the plastic
    extrude(sk_stand.sketch, amount=-amp_standoff)

    # cover inserts
    with BuildSketch(Plane.XZ.offset(-cover_y), mode=Mode.PRIVATE) as sk_cov_ins:
        for z in cover_screw_z:
            with Locations((-cover_screw_x, z), (cover_screw_x, z)):
                Circle(insert_d / 2)
    extrude(sk_cov_ins.sketch, amount=insert_depth, mode=Mode.SUBTRACT)

    # wires: two pairs up to the woofer, one pair forward. Seal them with silicone
    with Locations((-50, 116, roof_z + roof_t / 2), (50, 116, roof_z + roof_t / 2)):
        Cylinder(2.5, roof_t + 2, mode=Mode.SUBTRACT)
    with Locations((0, bay_y - part_wall / 2, roof_z - 5), (0, chamber_back + part_wall / 2, roof_z - 5)):
        Cylinder(2.5, part_wall + 2, rotation=(90, 0, 0), mode=Mode.SUBTRACT)

    # rubber feet
    with BuildSketch(mode=Mode.PRIVATE) as sk_feet:
        with Locations((0, radius)):
            with PolarLocations(foot_r, 4, start_angle=45):
                Circle(foot_d / 2)
    extrude(sk_feet.sketch, amount=foot_recess, mode=Mode.SUBTRACT)

color(body, "#e4ded2")

with BuildPart() as cover:
    block(-cover_w / 2 - 5, cover_w / 2 + 5, cover_y, 2 * radius + 1, cover_z0, cover_z1)
    add(outside.part, mode=Mode.INTERSECT)

    # hollow, but solid at the sides where the screws are
    with BuildPart(mode=Mode.PRIVATE) as hollow:
        with Locations((0, radius, (floor_t + roof_z) / 2)):
            Cylinder(radius - flute_t - cover_wall, bay_h - 2)
        block(-63, 63, cover_y - 1, 2 * radius, 0, height, mode=Mode.INTERSECT)
    add(hollow.part, mode=Mode.SUBTRACT)

    # screws from behind, with their heads sunk in
    for z in cover_screw_z:
        for x in (-cover_screw_x, cover_screw_x):
            with Locations(Location((x, cover_y, z), (90, 0, 0))):
                Cylinder(1.7, 80, mode=Mode.SUBTRACT)
            with Locations(Location((x, cover_y + 3 + 20, z), (90, 0, 0))):
                Cylinder(3.2, 40, mode=Mode.SUBTRACT)

    # air slots in line with the heatsink and fan
    with BuildSketch(Plane.XZ.offset(-(cover_y - 1)), mode=Mode.PRIVATE) as sk_vents:
        with Locations((0, 66)):
            with GridLocations(9, 1, 11, 1):
                SlotOverall(48, 4, rotation=90)
    extrude(sk_vents.sketch, amount=-60, mode=Mode.SUBTRACT)

    # sockets: power, line in, pairing button, volume
    with BuildSketch(Plane.XZ.offset(-(cover_y - 1)), mode=Mode.PRIVATE) as sk_jacks:
        with Locations((-27, 23)):
            Circle(8.2)
        with Locations((-3, 23)):
            Circle(4)
        with Locations((15, 23)):
            Circle(6.1)
        with Locations((36, 23)):
            Circle(3.6)
    extrude(sk_jacks.sketch, amount=-60, mode=Mode.SUBTRACT)

color(cover, "#3b3f44")

# Bought parts, simplified: for looks and for checking that everything fits
with BuildPart() as woofer_dummy:
    r_f, r_b, r_m = sub_flange_d / 2, sub_basket_d / 2, sub_magnet_d / 2
    low = -sub_depth
    sub_plane = Plane(origin=(0, radius, flange_z), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    with BuildSketch(sub_plane, mode=Mode.PRIVATE) as sk_w:
        Polygon((0, 0), (22, 1), (44, 5), (48, 6), (54, 9), (60, 6), (63, sub_flange_t), (r_f, sub_flange_t), (r_f, 0),
                (r_b, 0), (r_b, -10), (r_b - 4, -38), (r_m, -sub_depth + sub_magnet_h),
                (r_m, low), (0, low), align=None)
        # the air behind the cone belongs to the box
        Polygon((24, -6), (52, 1), (58, -10), (56, -36), (24, -46), align=None, mode=Mode.SUBTRACT)
    revolve(sk_w.sketch, axis=Axis((0, radius, 0), (0, 0, 1)))
color(woofer_dummy, "#26272a")

with BuildPart() as fullrange_dummy:
    with BuildSketch(Plane.XZ.offset(-fr_plane), mode=Mode.PRIVATE) as sk_frame:
        with Locations((0, fr_z)):
            Circle(fr_frame_d / 2)
            Rectangle(fr_frame_d, fr_frame_h, mode=Mode.INTERSECT)
    extrude(sk_frame.sketch, amount=fr_frame_t)
    with Locations(Location((0, fr_plane - fr_frame_t, fr_z), (-90, 0, 0))):
        Cone(38, 12, 14, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations(Location((0, fr_plane, fr_z), (-90, 0, 0))):
        Cone(38.5, 26, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))
        Cone(34, 12, 11, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        with Locations((0, 0, 18)):
            Cylinder(fr_magnet_d / 2, fr_depth - fr_frame_t - 18, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0, fr_plane + 12, fr_z)):
        Sphere(10)
color(fullrange_dummy, "#2f3033")

with BuildPart() as amp_dummy:
    board_y = bay_y + amp_standoff
    mid = floor_t + bay_h / 2
    block(-amp_w / 2, amp_w / 2, board_y, board_y + 1.6, mid - amp_h / 2, mid + amp_h / 2)
    block(-35, 35, board_y + 1.6, board_y + amp_t - 12, mid - 25, mid + 30)      # heatsink
    block(-20, 20, board_y + amp_t - 12, board_y + amp_t, mid - 18, mid + 22)    # fan
    for x in (-50, 48):
        with Locations(Location((x, board_y + 1.6, mid + 18), (-90, 0, 0))):
            Cylinder(9, 32, align=(Align.CENTER, Align.CENTER, Align.MIN))       # capacitors
    block(-54, 54, board_y + 1.6, board_y + 14, mid - 44, mid - 34)              # connectors
color(amp_dummy, "#2f7d5b")

del outside, inside, core, hollow     # helpers, not parts to print
