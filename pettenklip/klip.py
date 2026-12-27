"""Cap clip in mm: one flat outline, printed as drawn. X runs along the bar, Y points up, brims enter from below."""

import cadquery as cq

THICKNESS, CHAMFER = 12, 0.5
CLAMPS, PITCH = 5, 50
BAR = 12
FINGER, ROOT, TIP = 55, 4.0, 2.7      # length to the bump, thickness at the root and at the bump
POCKET, GRIP = 5.3, 0.65              # open width above the bump and at the bump; rounding the bump adds 0.35
INSERTION, LEAD_IN = 14, 7            # brim edge above the bump, mouth below it
JAW = 8
RAIL_RADIUS, HOOK = 16, 8
HOOK_X, RAIL_Y, HOOK_TIP = 131, 62, 14


def plate(*points):
    return cq.Workplane("XY").polyline(points).close().extrude(THICKNESS)


def block(x0, x1, y0, y1):
    return plate((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def round_at(shape, x, y, radius):
    return shape.edges(cq.selectors.BoxSelector((x - .1, y - .1, -1), (x + .1, y + .1, THICKNESS + 1), True)).fillet(radius)


def clamp(x, grip=GRIP):
    """The crown hangs on the +X side, so its weight pulls the brim against the stiff jaw."""
    bend, end = FINGER - 10, FINGER + LEAD_IN
    finger = plate((-POCKET, 1), (-POCKET, -bend), (-grip, -FINGER), (-grip - 4, -end), (-grip - 4 - TIP, -end),
                   (-grip - TIP, -FINGER), (-POCKET - TIP - .3, -bend), (-POCKET - ROOT, 0), (-POCKET - ROOT, 1))
    finger = round_at(finger, -grip, -FINGER, 3)
    stop = -FINGER + INSERTION
    jaw = plate((0, 1), (0, stop + 6), (-3.6, stop + 3), (-3.6, stop), (0, stop), (0, -FINGER - 2),
                (2.5, -end), (5.5, -end), (JAW, 0), (JAW, 1))
    return finger.union(jaw).translate((x, 0, 0))


def finish(shape, positions):
    for x in positions:
        shape = round_at(shape, x, 0, 2)
        shape = round_at(shape, x - POCKET, 0, 2)
    shape = shape.edges("|Z").fillet(1)
    return shape.faces("<Z or >Z").edges().chamfer(CHAMFER).val()


def clip(grip=GRIP):
    positions = [i * PITCH for i in range(CLAMPS)]
    shape = block(-POCKET - ROOT, positions[-1] + JAW, 0, BAR)
    for x in positions:
        shape = shape.union(clamp(x, grip))
    inner, outer = RAIL_RADIUS, RAIL_RADIUS + HOOK
    arch = cq.Workplane("XY").center(HOOK_X, RAIL_Y).circle(outer).circle(inner).extrude(THICKNESS)
    arch = arch.intersect(block(HOOK_X - outer, HOOK_X + outer, RAIL_Y, RAIL_Y + outer))
    shape = (shape.union(arch).union(block(HOOK_X + inner, HOOK_X + outer, BAR - 1, RAIL_Y))
             .union(block(HOOK_X - outer, HOOK_X - inner, RAIL_Y - HOOK_TIP, RAIL_Y)))
    for x in (HOOK_X + inner, HOOK_X + outer):
        shape = round_at(shape, x, BAR, 4)
    for x in (HOOK_X - inner, HOOK_X - outer):
        shape = round_at(shape, x, RAIL_Y - HOOK_TIP, 3)
    return finish(shape, positions)


def test_piece():
    return finish(block(-POCKET - ROOT, JAW, 0, BAR).union(clamp(0)), [0])


PARTS = {"pettenklip": clip, "proefstuk": test_piece}