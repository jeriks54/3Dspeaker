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

# Tweeter: SB Acoustics SB26ADC-C000-4, its faceplate replaced by the waveguide
tweeter_motor_d = 72.0
tweeter_terminal_w = 83.0    # across the terminals
tweeter_depth = 53.0         # from the front of the waveguide to the back of the motor

# Waveguide: Augerpro 4" for the SB26 (ellipse, long axis horizontal)
wg_w = 121.4
wg_h = 87.9
wg_flange_t = 6.4
wg_body_w = 102.5            # the part behind the flange
wg_body_h = 70.1
wg_depth = 17.9
wg_screws = [(55.88, 0), (-55.88, 0), (32.09, 32.09), (-32.09, 32.09), (32.09, -32.09), (-32.09, -32.09)]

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
