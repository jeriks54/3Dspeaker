"""Stand-in for the part of CAAD's `caad` module the designs use, so they build outside the browser."""

COLORS = {}


def color(part, value):
    COLORS[id(part)] = value


def _no_op(*args, **kwargs):
    return None


fastened = revolute = slider = planar = place = _no_op
