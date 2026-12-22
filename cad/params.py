# Dimensions shared by both speaker designs, in mm.
# Bought parts are from their datasheets; the waveguide was measured from its STEP file.

# Woofer: SB Acoustics SB13PFCR25-8
woofer_flange_d = 150.5
woofer_flange_t = 4.9
woofer_basket_d = 122.0
woofer_bolt_circle = 140.0   # 4 holes at 45 degrees
woofer_bolt_hole_d = 5.0
woofer_magnet_d = 85.0
woofer_depth = 69.0          # behind the flange's rear face

# Tweeter: SB Acoustics SB26ADC-C000-4, its faceplate replaced by the waveguide.
# Depths are measured from the front of the waveguide; the sizes are scaled from the datasheet drawing.
tweeter_motor_d = 70.0
tweeter_opening_d = 73.0     # round part of the opening in the front
tweeter_terminal_w = 82.8    # across the two terminals, which sit midway between the faceplate screws
tweeter_terminal_end = 26.8
tweeter_cup_d = 60.0         # the plastic rear cup, simplified; its flat end is 56 across
tweeter_cup_y = 42.0         # where the cup gets narrower than the magnet
tweeter_depth = 48.0         # back of the cup
terminal_slot_d = 84.0       # slots in the opening that let the terminals pass, tip to tip
terminal_slot_w = 7.0

# Waveguide: Augerpro 4" for the SB26 (ellipse, long axis horizontal)
wg_w = 121.4
wg_h = 87.9
wg_flange_t = 6.4
wg_body_w = 102.5            # the part behind the flange
wg_body_h = 70.1
wg_depth = 15.9              # to the flat back that the tweeter sits against
wg_clamp_x = 44.45           # two 3.3 mm holes in the back, at x = +/- this, for tapping to M4
wg_clamp_hole = 10.2         # their depth
wg_screws = [(55.88, 0), (-55.88, 0), (32.09, 32.09), (-32.09, 32.09), (32.09, -32.09), (-32.09, -32.09)]

# Clamp: a bar across the back of the tweeter that pulls it onto the waveguide with two M4 x 50 screws
clamp_foam = 1.2             # 2 mm foam ring, squeezed to this
clamp_t = 8.0
clamp_d = 60.0
clamp_bore_d = 32.0          # leaves the middle of the plastic cup free
clamp_w = 100.0              # tip to tip
clamp_arm = 12.0             # width of the arms
clamp_hole_d = 4.5
clamp_screw_l = 50.0
clamp_washer_t = 0.8

# Fits and printing
clearance = 0.4              # per side, for parts that drop into a recess
skin = 1.6                   # plastic skin on each side of the sand
sand = 6.8                   # sand gap between the skins
wall = 2 * skin + sand
insert_d = 4.1               # hole for an M3 heat-set insert
insert_depth = 7.0
insert_m4_d = 5.6            # hole for an M4 heat-set insert (woofer)
bed = 256.0                  # usable print size, of 260

# Acoustics
net_volume_l = 6.3
port_d = 40.0
port_tuning_hz = 50.0

# Crossover board, with room for the parts on it
xo_w = 130.0
xo_h = 90.0
xo_t = 45.0
