"""
Fast matplotlib artists for Shapely 2.x geometry.

Replaces the unmaintained ``descartes`` package. Every object is drawn as ONE
artist (a compound PathPatch for areas, a LineCollection for lines): one
matplotlib artist per polygon or per path makes redraws, pan and zoom very slow
on real boards.

Add patches with ``axes.add_artist()``, not ``add_patch()``: the latter walks
every path segment to update the data limits (seconds on a real board), and
FlatCAM computes view extents from the geometry bounds anyway.
"""

import numpy as np
import shapely
from matplotlib.collections import LineCollection
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from shapely.geometry.base import BaseGeometry, BaseMultipartGeometry


def iter_geoms(geom):
    """Yield the single-part geometries in geom (nested lists, multi-parts, collections)."""
    if geom is None:
        return
    if isinstance(geom, BaseMultipartGeometry):
        for g in geom.geoms:
            yield from iter_geoms(g)
    elif isinstance(geom, BaseGeometry):
        if not geom.is_empty:
            yield geom
    else:
        try:
            items = iter(geom)
        except TypeError:
            return
        for g in items:
            yield from iter_geoms(g)


def PolygonPath(polygon):
    """
    Compound matplotlib Path of all polygons in ``polygon`` (a Polygon,
    MultiPolygon, collection or (nested) list of them). Other geometry types are
    ignored.

    Exteriors are oriented counter-clockwise and holes clockwise, so with
    matplotlib's non-zero fill rule holes stay empty and overlapping polygons
    are filled as their union.
    """
    polys = [g for g in iter_geoms(polygon) if g.geom_type == 'Polygon']
    if not polys:
        return Path(np.zeros((0, 2)))
    polys = shapely.orient_polygons(np.array(polys, dtype=object), exterior_cw=False)
    rings = shapely.get_rings(polys)
    coords, ring_index = shapely.get_coordinates(rings, return_index=True)
    if len(coords) == 0:
        return Path(np.zeros((0, 2)))
    codes = np.full(len(coords), Path.LINETO, dtype=Path.code_type)
    starts = np.flatnonzero(np.r_[True, ring_index[1:] != ring_index[:-1]])
    codes[starts] = Path.MOVETO
    return Path(coords, codes)


def PolygonPatch(polygon, **kwargs):
    """
    One matplotlib PathPatch for all polygons in ``polygon``.

    ``kwargs`` are passed to :class:`matplotlib.patches.PathPatch`.
    """
    return PathPatch(PolygonPath(polygon), **kwargs)


def line_segments(geom):
    """
    List of (N, 2) coordinate arrays: polygon rings and line strings in geom.
    Points are ignored.
    """
    lines = []
    for g in iter_geoms(geom):
        if g.geom_type == 'Polygon':
            lines.append(np.asarray(g.exterior.coords)[:, :2])
            lines.extend(np.asarray(r.coords)[:, :2] for r in g.interiors)
        elif g.geom_type in ('LineString', 'LinearRing'):
            lines.append(np.asarray(g.coords)[:, :2])
    return lines


def GeometryLines(geom, **kwargs):
    """
    One LineCollection with the outlines of all polygons and all lines in geom.

    ``kwargs`` are passed to :class:`matplotlib.collections.LineCollection`.
    """
    return LineCollection(line_segments(geom), **kwargs)
