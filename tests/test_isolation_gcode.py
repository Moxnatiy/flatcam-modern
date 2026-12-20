"""
Gerber -> isolation -> CNC job -> G-code, without the GUI (camlib only).

Checks what matters for a pen/marker plotter on a 3D printer: metric output,
pen down/up moves on Z, and that the pen-down path is exactly the isolation
outline (Shapely 2.x port regression test).
"""
import math
import re
import unittest

from shapely.ops import unary_union

from flatcam.camlib import CNCjob, Geometry, Gerber

GERBER = 'tests/gerber_files/STM32F4-spindle.cmp'  # real 2-layer board, inches
TOOLDIA = 0.4  # mm, marker line width


def pen_down_length(gcode, z_cut):
    x = y = 0.0
    down = False
    length = 0.0
    for line in gcode.splitlines():
        m = re.match(r"G0([01])\s*(?:X([-\d.]+))?\s*(?:Y([-\d.]+))?\s*(?:Z([-\d.]+))?", line)
        if not m:
            continue
        if m.group(4) is not None:
            down = float(m.group(4)) <= z_cut + 1e-9
        if m.group(2) is not None:
            nx, ny = float(m.group(2)), float(m.group(3))
            if down and m.group(1) == '1':
                length += math.hypot(nx - x, ny - y)
            x, y = nx, ny
    return length


class IsolationGCodeTestCase(unittest.TestCase):

    def test_marker_gcode(self):
        gerber = Gerber()
        gerber.parse_file(GERBER)
        gerber.convert_units('MM')

        geo = Geometry()
        geo.solid_geometry = gerber.isolation_geometry(TOOLDIA / 2)
        self.assertFalse(geo.solid_geometry.is_empty)

        job = CNCjob(units='MM', z_cut=0.0, z_move=2.0, feedrate=1200, tooldia=TOOLDIA)
        job.generate_from_geometry_2(geo, tolerance=0.0005)
        gcode = job.gcode

        lines = gcode.splitlines()
        self.assertEqual(lines[0], 'G21')  # millimetres
        self.assertIn('G90', lines)  # absolute coordinates
        n_down = sum(1 for ln in lines if ln.startswith('G01 Z0.0000'))
        n_up = sum(1 for ln in lines if ln.startswith('G00 Z2.0000'))
        self.assertGreater(n_down, 10)
        self.assertGreaterEqual(n_up, n_down)  # every pen-down is followed by a pen-up

        expected = unary_union(gerber.solid_geometry).buffer(TOOLDIA / 2).boundary.length
        self.assertAlmostEqual(pen_down_length(gcode, 0.0), expected, delta=expected * 0.001)


if __name__ == '__main__':
    unittest.main()
