from math import atan2, cos, pi, radians, sin, sqrt

from build123d import *
from caad import color
from params import (clamp_arm, clamp_bore_d, clamp_d, clamp_foam, clamp_hole_d, clamp_screw_l, clamp_t, clamp_w,
                    clamp_washer_t, clearance, insert_d, insert_depth, insert_m4_d, skin, terminal_slot_d,
                    terminal_slot_w, tweeter_cup_d, tweeter_cup_y, tweeter_depth, tweeter_motor_d,
                    tweeter_opening_d, tweeter_terminal_end, tweeter_terminal_w, wg_body_h, wg_body_w,
                    wg_clamp_hole, wg_clamp_x, wg_depth, wg_flange_t, wg_h, wg_screws, wg_w, woofer_basket_d,
                    woofer_bolt_circle, woofer_depth, woofer_flange_d, woofer_flange_t, woofer_magnet_d,
                    xo_h, xo_t, xo_w)

# "Vortex": an oval front that turns into a fluted shell, twisting back to a trumpet port.
# Width = X, depth = +Y (the front is at y = 0), up = Z (the table is z = 0).

# ---- Shape: play with these (sizes also change the air volume: 6.2 litres net as set here) ----
flutes = 14            # number of ridges
flute_depth = 5.0      # ridge to valley, mm
flute_lean = 0.55      # 0 = symmetric waves, up to 0.8 = leaning like turbine blades
twist = 75             # how far the flutes turn from front to tail, degrees (at most 80)
front_w = 200          # width of the front rim
belly = 8              # how much each side swells behind the front, mm
front_h = 252          # height of the front rim
oval_n = 2.55          # 2 = ellipse, higher = squarer
egg = 0.07             # narrower at the top than at the bottom
tail_lift = 22         # the tail sits this much higher than the middle
tail_r = 46            # outer radius of the tail, under the trumpet
taper_start = 142      # y where the body starts to close
body_end = 262         # y where the body ends (print height is body_end - baffle_t)
ground = 24            # gap under the belly

# ---- Construction ----
baffle_t = 15          # front panel
edge_side = 20         # soft edge of the front, at the sides
edge_top = 3           # and at the top and bottom
frame_t = 9            # solid ring behind the front panel
sand_min = 3.0         # sand gap under the valleys (ridges add flute_depth)
collar_r = 27          # opening in the tail that takes the port
port_bore = 36         # inner diameter of the port
port_wall = 2.4
port_len = 196         # from the inner end to the trumpet's lip
trumpet_len = 14       # how far the trumpet stands out behind the body
driver_gap = 2.0       # between the woofer and the waveguide

zc = ground + front_h / 2 + 1                      # height of the oval's centre
ends = front_h / 2 - edge_top - 3.2                # room for the drivers, up and down from the centre
z_woofer = zc - ends + woofer_flange_d / 2 + clearance
z_tweeter = z_woofer + woofer_flange_d / 2 + wg_h / 2 + 2 * clearance + driver_gap
z_port = zc + tail_lift


# ---- The shell's surface, in polar form round an axis that climbs to the tail ----
def oval(t, a, b):
    """Radius at angle t (radians) of an egg-shaped superellipse."""
    c, s, r = abs(cos(t)), sin(t), min(a, b)
    for _ in range(12):
        w = a * (1 - egg * r * s / b)
        f = (r * c / w) ** oval_n + (r * abs(s) / b) ** oval_n
        r *= f ** (-1 / oval_n)
    return r


def closing(y):
    """0 on the straight part, 1 at the tail; eases in and out."""
    ease_in, ease_out, u = 46, 16, y - taper_start
    run = body_end - taper_start
    k = 1 / (run - ease_in / 2 - ease_out / 2)
    if u <= 0:
        return 0.0
    if u < ease_in:
        return k * u * u / (2 * ease_in)
    if u < run - ease_out:
        return k * (u - ease_in / 2)
    return 1 - k * (run - u) ** 2 / (2 * ease_out)


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def turn(y):
    return radians(twist) * ((y - baffle_t) / (body_end - baffle_t)) ** 1.25


def radius(t, y, fluted):
    """Radius of the shell's envelope (over the ridges), or with the flutes cut in."""
    g = closing(y)
    a = front_w / 2 + belly * smooth((y - baffle_t) / 80)
    r = (1 - g) * oval(t, a, front_h / 2 + 1.5 * smooth((y - baffle_t) / 80)) + g * tail_r
    if fluted:
        p = flutes * (t - turn(y))
        d = flute_depth * smooth((y - baffle_t) / 60) * (1 - 0.35 * g)
        r -= d * (0.5 - 0.5 * cos(p + flute_lean * sin(p)))
    return r


def ring_points(y, inset, fluted, count):
    """Points of the section at y, `inset` mm inside the surface (measured square to it)."""
    base, dt, dy = turn(y) if fluted else 0, 0.004, 0.5
    pts, g = [], closing(y)
    lift = tail_lift * (closing(y + dy) - closing(y - dy)) / (2 * dy)
    for i in range(count):
        t = base + 2 * pi * i / count
        r = radius(t, y, fluted)
        ry = (radius(t, min(y + dy, body_end), fluted) - radius(t, max(y - dy, baffle_t), fluted)) / (2 * dy)
        rt = (radius(t + dt, y, fluted) - radius(t - dt, y, fluted)) / (2 * dt) / r
        r -= inset * sqrt(1 + rt * rt + (ry - lift * sin(t)) ** 2) if inset else 0
        pts.append((r * cos(t), r * sin(t) + tail_lift * g))
    return pts


def outline(pts, y):
    """A closed smooth curve through points (x, z) at depth y."""
    return Wire([Edge.make_spline([Vector(x, y, zc + z) for x, z in pts], periodic=True)])


stations = [baffle_t, 24, 38, 56, 80, 108, 136, 156, 174, 192, 210, 228, 246, 255, body_end]


def shell(inset, fluted, count, start=baffle_t):
    rows = [y for y in stations if y > start + 4]
    wires = [outline(ring_points(y, inset, fluted, count), y) for y in [start] + rows]
    return Solid.make_loft(wires)


def hollow(solid, voids):
    """solid - voids, for voids that only reach the solid's flat front and tail.
    Joins the faces directly: the same result as a cut, but many times faster on these surfaces."""
    ends_y = (baffle_t, body_end)
    at_end = lambda f, y: f.geom_type == GeomType.PLANE and abs(f.center().Y - y) < 1e-3 and abs(f.normal_at().Y) > 0.99
    skins = [f for f in solid.faces() if not any(at_end(f, y) for y in ends_y)]
    for void in voids:
        skins += [f for f in void.faces() if not any(at_end(f, y) for y in ends_y)]
    for y in ends_y:
        cap = [f for f in solid.faces() if at_end(f, y)][0]
        skins += cap.cut(*[f for void in voids for f in void.faces() if at_end(f, y)]).faces()
    result = Solid(Shell(skins))
    return result if result.volume > 0 else Solid(Shell([-f for f in skins]))


def axis_y(x, z, y, r, h):
    """A cylinder along +Y that starts at y."""
    return Solid.make_cylinder(r, h, Plane((x, y, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


def oval_y(z, y, w, h, t):
    """An elliptical disc in the front plane, from y to y + t."""
    rim = Edge.make_ellipse(w / 2, h / 2, Plane((0, y, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))
    return Solid.extrude(Face(Wire([rim])), Vector(0, t, 0))


def bar_y(z, y, w, h, t, angle=0):
    """A bar with round ends in the front plane, from y to y + t, turned by `angle` degrees."""
    a, u, r = radians(angle), (w - h) / 2, h / 2
    p1, p2, end1, p3, p4, end2 = [Vector(p * cos(a) - q * sin(a), y, z + p * sin(a) + q * cos(a))
                                  for p, q in ((-u, -r), (u, -r), (u + r, 0), (u, r), (-u, r), (-u - r, 0))]
    rim = Wire([Edge.make_line(p1, p2), Edge.make_three_point_arc(p2, end1, p3),
                Edge.make_line(p3, p4), Edge.make_three_point_arc(p4, end2, p1)])
    return Solid.extrude(Face(rim), Vector(0, t, 0))


# Screws that hold the front on. They sit under the drivers' flanges, so none show.
hidden_r = 68.0
front_screws = [(hidden_r * cos(radians(a)), z_woofer + hidden_r * sin(radians(a)), woofer_flange_t)
                for a in (8, 172, -67, -113)]
front_screws += [(sx * x, z_tweeter + z, wg_flange_t) for x, z in ((50.5, -17), (50.5, 17), (17.3, 37.6))
                 for sx in (1, -1)]
woofer_bolts = [(woofer_bolt_circle / 2 * cos(radians(a)), z_woofer + woofer_bolt_circle / 2 * sin(radians(a)))
                for a in (45, 135, 225, 315)]

inset_inner = flute_depth + 2 * skin + sand_min          # envelope to the inside of the box
samples = 6                                              # points per flute; more = finer but slower
rib_angles = (90, 30, -30)                               # three planes through the axis: six ribs
foot_screws = (58, 124)                                  # y of the two M4 screws up into the body
cable_y = 91                                             # the cable comes up between them

# Crossover: a board standing behind the woofer's magnet, its parts forward. Take the front off to reach it.
xo_y = 128                                               # front of the brackets = back of the board
xo_z = zc - 98
xo_holes = [(sx * (xo_w / 2 - 5), xo_z + z) for sx in (1, -1) for z in (9, xo_h - 9)]


# ---- Parts ----
# The sand gap: open at the tail for filling, closed later by the port. What stays in it:
# six thin ribs, and solid posts for the foot's screws and the cable.
stays = [Pos(0, 150, zc + tail_lift * 0.6) * Rot(0, -a, 0) * Solid.make_box(400, 400, 1.6, Plane((-200, -200, -0.8)))
         for a in rib_angles]
stays += [Solid.make_cylinder(9, 34, Plane((0, y, zc - front_h / 2 - 8))) for y in (*foot_screws, cable_y)]
sand_gap = Compound(shell(skin, True, flutes * samples, baffle_t + frame_t).cut(
    shell(flute_depth + skin + sand_min, False, 32, baffle_t + frame_t), *stays).solids())

# Lugs behind the front, for its hidden screws; the drivers pass between them.
lugs = []
for x, z, _ in front_screws:
    out = atan2(z - (z_woofer if z < z_tweeter - wg_h / 2 else z_tweeter), x)
    spot = Plane((x - 8 * cos(out) + 8 * sin(out), 0, z - 8 * sin(out) - 8 * cos(out)),
                 x_dir=(cos(out), 0, sin(out)), z_dir=(-sin(out), 0, cos(out)))
    lugs.append(Solid.make_box(50, baffle_t + frame_t, 16, spot).cut(
        axis_y(0, z_woofer, -1, woofer_basket_d / 2 + 1.2, 60),
        oval_y(z_tweeter, -1, wg_body_w + 2.4, wg_body_h + 2.4, 60),
        axis_y(0, z_tweeter, -1, tweeter_opening_d / 2 + 0.5, 60)))

# Brackets for the crossover board; their front edges slope so they print without support.
brackets = []
for x, z in xo_holes:
    sx = 1 if x > 0 else -1
    side = [(54, xo_y), (66, xo_y), (130, xo_y - 64), (130, xo_y + 30), (54, xo_y + 10)]
    face = Face(Wire.make_polygon([Vector(sx * u, v, z - 5) for u, v in side], close=True))
    brackets.append(Solid.extrude(face, Vector(0, 0, 10)))

# The air inside, less the lugs and brackets that stand in it.
chamber = Compound(shell(inset_inner, False, 32).cut(*lugs, *brackets).solids())
outer = shell(0, True, flutes * samples)

with BuildPart() as body:
    add(hollow(outer, [sand_gap, chamber]))

    # holes for M3 inserts (front screws, crossover board), M4 inserts (foot) and the cable
    holes = [axis_y(x, z, xo_y, insert_d / 2, insert_depth) for x, z in xo_holes]
    holes += [axis_y(x, z, baffle_t, insert_d / 2, insert_depth) for x, z, _ in front_screws]
    holes += [Solid.make_cylinder(insert_m4_d / 2, 11.5, Plane((0, y, zc - front_h / 2 - 3))) for y in foot_screws]
    holes += [Solid.make_cylinder(4, 40, Plane((0, cable_y, zc - front_h / 2 - 10)))]
    add(holes, mode=Mode.SUBTRACT, clean=False)

color(body, "#e9e1d0")


def front_outline(y):
    """The front's soft edge: a quarter ellipse from the flat face to the rim."""
    e = sqrt(1 - (1 - y / baffle_t) ** 2)
    a, b = front_w / 2 - edge_side * (1 - e), front_h / 2 - edge_top * (1 - e)
    ts = [2 * pi * i / 48 for i in range(48)]
    return outline([(oval(t, a, b) * cos(t), oval(t, a, b) * sin(t)) for t in ts], y)


with BuildPart() as baffle:
    add(Solid.make_loft([front_outline(y) for y in (0, 1, 3.5, 8, baffle_t)]))

    # woofer: recess for the flange, opening, and M4 inserts
    add(axis_y(0, z_woofer, 0, woofer_flange_d / 2 + clearance, woofer_flange_t), mode=Mode.SUBTRACT)

    add(axis_y(0, z_woofer, 0, woofer_basket_d / 2 + 1, baffle_t), mode=Mode.SUBTRACT)

    for x, z in woofer_bolts:
        add(axis_y(x, z, woofer_flange_t, insert_m4_d / 2, 8.5), mode=Mode.SUBTRACT)

    # tweeter: recess for the waveguide, opening, and M3 inserts
    add(oval_y(z_tweeter, 0, wg_w + 2 * clearance, wg_h + 2 * clearance, wg_flange_t), mode=Mode.SUBTRACT)

    add(oval_y(z_tweeter, 0, wg_body_w + 1.6, wg_body_h + 1.6, baffle_t), mode=Mode.SUBTRACT)

    add(axis_y(0, z_tweeter, 0, tweeter_opening_d / 2 + 0.2, baffle_t), mode=Mode.SUBTRACT)

    for a in (45, -45):                                  # slots that let the tweeter's terminals pass
        add(bar_y(z_tweeter, 0, terminal_slot_d, terminal_slot_w, baffle_t, a), mode=Mode.SUBTRACT)

    for x, z in wg_screws:
        add(axis_y(x, z_tweeter + z, wg_flange_t, insert_d / 2, insert_depth), mode=Mode.SUBTRACT)

    # hidden screws into the body: countersunk M3 under the drivers' flanges
    for x, z, y in front_screws:
        add(axis_y(x, z, y, 1.7, baffle_t), mode=Mode.SUBTRACT)
        add(Solid.make_cone(3.2, 1.7, 1.9, Plane((x, y, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))), mode=Mode.SUBTRACT)

    # groove for a 2 mm foam gasket cord
    groove = [Face(outline(ring_points(baffle_t, d, False, 32), baffle_t)) for d in (3.6, 6.2)]

    add(Solid.extrude(groove[0], Vector(0, -1.4, 0)) - Solid.extrude(groove[1], Vector(0, -1.4, 0)), mode=Mode.SUBTRACT)

color(baffle, "#e9e1d0")


port_axis = Axis((0, 0, z_port), (0, 1, 0))
port_plane = Plane((0, 0, z_port), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
port_in = body_end + trumpet_len - port_len              # y of the port's inner end
lip = body_end + trumpet_len
bore = port_bore / 2

with BuildPart() as port:
    with BuildSketch(port_plane) as sk_port:
        with BuildLine():
            Line((bore, port_in + 20), (bore, lip - 46))
            Spline((bore, lip - 46), (bore + 5, lip - 17), (tail_r - 1, lip - 1), tangents=((0, 1), (1, 0.25)))
            Spline((tail_r - 1, lip - 1), (tail_r + 3, lip - 3), (tail_r - 1, body_end), tangents=((1, 0.25), (-0.5, -1)))
            Polyline((tail_r - 1, body_end), (collar_r - clearance, body_end), (collar_r - clearance, body_end - 10),
                     (bore + port_wall, body_end - 15), (bore + port_wall, port_in + 20))
            Line((bore + port_wall, port_in + 20), (bore + port_wall + 4, port_in + 2))
            Spline((bore + port_wall + 4, port_in + 2), (bore + port_wall + 2.6, port_in), (bore + 4.6, port_in + 1.6))
            Spline((bore + 4.6, port_in + 1.6), (bore, port_in + 20), tangents=((-0.45, 1), (0, 1)))
        make_face()

    revolve(axis=port_axis)

color(port, "#b8652f")


foot_y, foot_l, foot_w, foot_h = 108, 168, 134, 52       # a flared plinth the shell rests in
post_y = 180                                             # flat pocket for the binding posts, at the back
cover_y, cover_l, cover_w = 113, 126, 46
cover_screws = [(x, y) for x in (-17, 17) for y in (74, 138)]

with BuildPart() as foot:
    slices = []
    for z, k in ((0, 0.985), (3, 1), (12, 0.93), (24, 0.86), (38, 0.84), (foot_h, 0.86)):
        ts = [2 * pi * i / 24 for i in range(24)]
        slices.append(Wire([Edge.make_spline([Vector(foot_w / 2 * k * cos(t), foot_y + foot_l / 2 * k * sin(t), z)
                                              for t in ts], periodic=True)]))
    add(Solid.make_loft(slices))

    add(Pos(0, 0, -0.3) * outer, mode=Mode.SUBTRACT)     # the shell's own flutes, as its cradle

    with Locations((0, cover_y, 0)):                     # recess for the cover
        Box(cover_w + 0.8, cover_l + 0.8, 2.6, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    with Locations((0, 107, 0)):                         # cable channel
        Box(18, 116, 12, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    with Locations((0, 162, 0)):                         # room behind the binding posts
        Box(42, 24, 21, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XZ.offset(-post_y)):          # pocket for the binding posts
        with Locations((0, 14)):
            RectangleRounded(46, 18, 8.5)

    extrude(amount=-60, mode=Mode.SUBTRACT)

    for x in (-9.5, 9.5):
        add(axis_y(x, 13.5, post_y - 20, 4, 40), mode=Mode.SUBTRACT)

    with Locations(*[(0, y, 0) for y in foot_screws]):
        Cylinder(2.25, 60, mode=Mode.SUBTRACT)
        Cylinder(4.6, 24, mode=Mode.SUBTRACT)

    with Locations((0, cable_y, 0)):
        Cylinder(4, 80, mode=Mode.SUBTRACT)

    with Locations(*cover_screws):
        Cylinder(insert_d / 2, 20, mode=Mode.SUBTRACT)

color(foot, "#2b2e33")


with BuildPart() as foot_cover:
    with Locations((0, cover_y, 0.2)):
        Box(cover_w, cover_l, 2.2, align=(Align.CENTER, Align.CENTER, Align.MIN))

    with Locations(*cover_screws):
        Cylinder(1.7, 10, mode=Mode.SUBTRACT)

color(foot_cover, "#2b2e33")


# Holds the tweeter against the waveguide, with a foam ring between it and the tweeter
clamp_y = tweeter_depth + clamp_foam

with BuildPart() as tweeter_clamp:
    add(axis_y(0, z_tweeter, clamp_y, clamp_d / 2, clamp_t))

    add(bar_y(z_tweeter, clamp_y, clamp_w, clamp_arm, clamp_t))

    add(axis_y(0, z_tweeter, clamp_y, clamp_bore_d / 2, clamp_t), mode=Mode.SUBTRACT)

    for x in (-wg_clamp_x, wg_clamp_x):
        add(axis_y(x, z_tweeter, clamp_y, clamp_hole_d / 2, clamp_t), mode=Mode.SUBTRACT)

color(tweeter_clamp, "#e9e1d0")


# ---- Bought parts, simplified, to check the fit ----
with BuildPart() as woofer_dummy:
    r1, r2, r3 = woofer_flange_d / 2, woofer_basket_d / 2, woofer_magnet_d / 2
    with BuildSketch(Plane((0, 0, z_woofer), x_dir=(1, 0, 0), z_dir=(0, 0, 1))):
        with BuildLine():
            Polyline((0, 24), (0, woofer_flange_t + woofer_depth), (r3, woofer_flange_t + woofer_depth),
                     (r3, woofer_flange_t + woofer_depth - 26), (r3 + 3, woofer_flange_t + woofer_depth - 26),
                     (r2, woofer_flange_t + 6), (r2, woofer_flange_t), (r1, woofer_flange_t), (r1, 0), (66, 0))
            ThreePointArc((66, 0), (59, -4), (52, 2))
            Line((52, 2), (17, 21))
            ThreePointArc((17, 21), (9, 14), (0, 12))
            Line((0, 12), (0, 24))
        make_face()

    revolve(axis=Axis((0, 0, z_woofer), (0, 1, 0)))

color(woofer_dummy, "#26282b")


with BuildPart() as tweeter_dummy:
    add(oval_y(z_tweeter, 0, wg_w, wg_h, wg_flange_t))

    add(oval_y(z_tweeter, 0, wg_body_w, wg_body_h, wg_depth))

    add(axis_y(0, z_tweeter, 0, tweeter_motor_d / 2, tweeter_cup_y))

    add(axis_y(0, z_tweeter, 0, tweeter_cup_d / 2, tweeter_depth))

    add(bar_y(z_tweeter, wg_depth + 0.5, tweeter_terminal_w, 3, tweeter_terminal_end - wg_depth - 0.5, 45))

    for x in (-wg_clamp_x, wg_clamp_x):
        add(axis_y(x, z_tweeter, wg_depth - wg_clamp_hole, 2, wg_clamp_hole), mode=Mode.SUBTRACT)

    horn = [Wire([Edge.make_ellipse(w / 2, h / 2, Plane((0, y, z_tweeter), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))])
            for w, h, y in ((110, 77, -0.01), (72, 55, 5), (42, 38, 11), (30, 30, 16))]

    add(Solid.make_loft(horn), mode=Mode.SUBTRACT)

    with Locations((0, 25, z_tweeter)):
        Sphere(16)

color(tweeter_dummy, "#b8652f")


with BuildPart() as clamp_screws_dummy:                  # M4 x 50 with washers
    for x in (-wg_clamp_x, wg_clamp_x):
        head = clamp_y + clamp_t + clamp_washer_t
        add(axis_y(x, z_tweeter, head - clamp_screw_l, 2, clamp_screw_l))
        add(axis_y(x, z_tweeter, clamp_y + clamp_t, 4.5, clamp_washer_t))
        add(axis_y(x, z_tweeter, head, 3.5, 4))

color(clamp_screws_dummy, "#b9bcc0")


with BuildPart() as crossover_dummy:
    with Locations((0, xo_y - xo_t / 2, xo_z + xo_h / 2)):
        Box(xo_w, xo_t, xo_h)

color(crossover_dummy, "#4f7a5b")
