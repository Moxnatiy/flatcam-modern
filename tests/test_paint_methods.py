"""All three paint methods cover a polygon with a hole, with connected paths inside it."""
import pytest
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from flatcam.camlib import Geometry

TOOL = 0.5
POLY = box(0, 0, 20, 10).difference(box(8, 3, 12, 7))


@pytest.mark.parametrize("fn", [Geometry.clear_polygon, Geometry.clear_polygon2, Geometry.clear_polygon3])
def test_paint_covers_polygon(fn):
    paths = list(fn(POLY, TOOL, overlap=0.15, connect=True, contour=True).get_objects())
    assert paths
    swept = unary_union([p.buffer(TOOL / 2) for p in paths])
    # The tool never leaves the polygon (small tolerance for arc approximation) ...
    assert swept.difference(POLY.buffer(TOOL * 0.02)).area < 1e-6
    # ... and removes nearly all of it (corners a round tool cannot reach excepted).
    assert POLY.difference(swept).area / POLY.area < 0.02


def test_paint_connect_joins_paths():
    raw = list(Geometry.clear_polygon3(POLY, TOOL, connect=False, contour=False).get_objects())
    joined = list(Geometry.clear_polygon3(POLY, TOOL, connect=True, contour=False).get_objects())
    assert len(joined) < len(raw) / 3
    assert sum(len(p.coords) for p in joined) == sum(len(p.coords) for p in raw)
