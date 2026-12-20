"""
Minimal replacement for the unmaintained ``descartes`` package.

Builds matplotlib patches from Shapely 2.x polygons (with holes).
"""

import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path


def _ring_codes(n):
    codes = np.full(n, Path.LINETO, dtype=Path.code_type)
    codes[0] = Path.MOVETO
    return codes


def PolygonPath(polygon):
    """Compound matplotlib Path for a Shapely Polygon or MultiPolygon."""
    polys = getattr(polygon, 'geoms', [polygon])
    vertices = []
    codes = []
    for poly in polys:
        if poly.is_empty or poly.geom_type != 'Polygon':
            continue
        for ring in [poly.exterior, *poly.interiors]:
            xy = np.asarray(ring.coords)[:, :2]
            if len(xy) == 0:
                continue
            vertices.append(xy)
            codes.append(_ring_codes(len(xy)))
    if not vertices:
        return Path(np.zeros((0, 2)))
    return Path(np.concatenate(vertices), np.concatenate(codes))


def PolygonPatch(polygon, **kwargs):
    """matplotlib PathPatch for a Shapely (Multi)Polygon.

    ``kwargs`` are passed to :class:`matplotlib.patches.PathPatch`.
    """
    return PathPatch(PolygonPath(polygon), **kwargs)
