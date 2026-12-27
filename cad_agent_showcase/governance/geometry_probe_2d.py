# -*- coding: utf-8 -*-
"""Clean-room 2D Euclidean plate, hole, and slot clearance probe."""

import math

from ..contracts import (CODE_CUT_OVERLAP, CODE_EDGE_CLEARANCE_VIOLATION,
                         CODE_OK, ENGINEERING_FLAGS)

EPS, MAX_CUTS, MAX_COORD = 1e-9, 128, 1e6


class GeometryInputError(ValueError):
    """Invalid plate or cut geometry specification; maps to CLI exit 2."""


def _num(value, label, *, positive=False, non_negative=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise GeometryInputError("%s must be a finite number" % label)
    if isinstance(value, int) and abs(value) > MAX_COORD:
        raise GeometryInputError("%s exceeds bound 1e6" % label)
    num = float(value)
    if not math.isfinite(num) or abs(num) > MAX_COORD:
        raise GeometryInputError("%s must be finite within [-1e6, 1e6]" % label)
    if (positive and num <= 0.0) or (non_negative and num < 0.0):
        raise GeometryInputError("%s fails sign constraint" % label)
    return num


def _pt_seg_dist(pt, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    if l2 <= 0.0:
        return math.hypot(pt[0] - a[0], pt[1] - a[1])
    t = max(0.0, min(1.0, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / l2))
    return math.hypot(pt[0] - (a[0] + t * dx), pt[1] - (a[1] + t * dy))


def _seg_seg_dist(a, b, c, d):
    if not (max(a[0], b[0]) < min(c[0], d[0]) - EPS or max(c[0], d[0]) < min(a[0], b[0]) - EPS
            or max(a[1], b[1]) < min(c[1], d[1]) - EPS or max(c[1], d[1]) < min(a[1], b[1]) - EPS):
        cross = lambda o, u, v: (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0])
        o1, o2, o3, o4 = cross(a, b, c), cross(a, b, d), cross(c, d, a), cross(c, d, b)
        if (((o1 > EPS and o2 < -EPS) or (o1 < -EPS and o2 > EPS))
                and ((o3 > EPS and o4 < -EPS) or (o3 < -EPS and o4 > EPS))):
            return 0.0
    return min(_pt_seg_dist(a, c, d), _pt_seg_dist(b, c, d), _pt_seg_dist(c, a, b), _pt_seg_dist(d, a, b))


def _parse_cuts(cuts):
    if not isinstance(cuts, list) or len(cuts) > MAX_CUTS:
        raise GeometryInputError("cuts must be a list of at most %d items" % MAX_CUTS)
    parsed, seen = [], set()
    for idx, item in enumerate(cuts):
        if not isinstance(item, dict):
            raise GeometryInputError("cuts[%d] must be an object" % idx)
        cid, kind = item.get("id"), item.get("kind")
        if not isinstance(cid, str) or not cid.strip() or cid in seen:
            raise GeometryInputError("Invalid or duplicate cut id at index %d" % idx)
        seen.add(cid)
        if kind == "hole":
            pt = (_num(item.get("x"), "%s.x" % cid), _num(item.get("y"), "%s.y" % cid))
            parsed.append((cid, kind, pt, pt, _num(item.get("diameter_mm"), "%s.diameter_mm" % cid, positive=True) / 2.0))
        elif kind == "slot":
            p1 = (_num(item.get("x1"), "%s.x1" % cid), _num(item.get("y1"), "%s.y1" % cid))
            p2 = (_num(item.get("x2"), "%s.x2" % cid), _num(item.get("y2"), "%s.y2" % cid))
            parsed.append((cid, kind, p1, p2, _num(item.get("width_mm"), "%s.width_mm" % cid, positive=True) / 2.0))
        else:
            raise GeometryInputError("Unsupported cut kind %r on %s" % (kind, cid))
    return parsed


def evaluate_geometry_2d(geometry):
    """Evaluate 2D pairwise wall clearance and plate-edge clearance."""
    if not isinstance(geometry, dict) or not isinstance(geometry.get("plate"), dict):
        raise GeometryInputError("geometry_2d and geometry_2d.plate must be objects")
    plate = geometry["plate"]
    W = _num(plate.get("width_mm"), "plate.width_mm", positive=True)
    H = _num(plate.get("height_mm"), "plate.height_mm", positive=True)
    C = _num(plate.get("chamfer_mm", 0.0), "plate.chamfer_mm", non_negative=True)
    if C >= min(W, H):
        raise GeometryInputError("plate.chamfer_mm must be < min(width_mm, height_mm)")
    min_edge = _num(plate.get("min_edge_clearance_mm", 2.0), "plate.min_edge_clearance_mm", non_negative=True)
    min_wall = _num(plate.get("min_wall_mm", 0.0), "plate.min_wall_mm", non_negative=True)
    cuts = _parse_cuts(geometry.get("cuts"))
    verts = ((0.0, 0.0), (W, 0.0), (W, H - C), (W - C, H), (0.0, H)) if C > 0.0 else ((0.0, 0.0), (W, 0.0), (W, H), (0.0, H))
    edges = tuple((verts[i], verts[(i + 1) % len(verts)]) for i in range(len(verts)))

    overlaps, cut_gaps, ov_gaps = [], [], []
    for i in range(len(cuts)):
        id1, _, a1, b1, r1 = cuts[i]
        for j in range(i + 1, len(cuts)):
            id2, _, a2, b2, r2 = cuts[j]
            gap = _seg_seg_dist(a1, b1, a2, b2) - (r1 + r2)
            cut_gaps.append(gap)
            if gap < min_wall - EPS:
                ov_gaps.append(gap)
                overlaps.append({"pair": [id1, id2], "clearance_mm": round(gap, 6), "min_wall_mm": round(min_wall, 6)})

    edge_viols, edge_gaps = [], []
    for cid, kind, p1, p2, r in cuts:
        pts = (p1,) if kind == "hole" else (p1, p2)
        outside, best = False, None
        for pt in pts:
            dist = min(_pt_seg_dist(pt, e0, e1) for e0, e1 in edges)
            inside = (-EPS <= pt[0] <= W + EPS and -EPS <= pt[1] <= H + EPS
                      and (C <= 0.0 or pt[0] + pt[1] <= W + H - C + EPS))
            outside = outside or (not inside)
            g = (dist if inside else -dist) - r
            best = g if best is None or g < best else best
        edge_gaps.append(best)
        if outside or best < min_edge - EPS:
            edge_viols.append({"cut_id": cid, "clearance_mm": round(best, 6),
                               "min_edge_clearance_mm": round(min_edge, 6), "outside_plate": outside})

    code = CODE_CUT_OVERLAP if overlaps else (CODE_EDGE_CLEARANCE_VIOLATION if edge_viols else CODE_OK)
    return {
        "allowed": code == CODE_OK, "code": code, "cut_count": len(cuts),
        "min_cut_clearance_mm": round(min(cut_gaps), 6) if cut_gaps else None,
        "min_edge_clearance_mm": round(min(edge_gaps), 6) if edge_gaps else None,
        "worst_overlap_mm": round(min(ov_gaps), 6) if ov_gaps else None,
        "overlaps": overlaps, "edge_violations": edge_viols, **ENGINEERING_FLAGS,
    }
