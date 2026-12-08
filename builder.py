"""
builder.py — Converts the JSON description into a CadQuery model.
"""
import cadquery as cq


def _make_primitive(part: dict):
    shape = part["shape"]
    if shape == "box":
        return cq.Workplane("XY").box(
            part["width"], part["depth"], part["height"]
        )
    if shape == "cylinder":
        return cq.Workplane("XY").cylinder(part["radius"], part["height"])
    if shape == "sphere":
        return cq.Workplane("XY").sphere(part["radius"])
    if shape == "cone":
        return cq.Workplane("XY").cone(
            part["radius1"], part["radius2"], part["height"]
        )
    if shape == "torus":
        return cq.Workplane("XY").torus(part["radius1"], part["radius2"])
    raise ValueError(f"Unknown shape: {shape}")


def _apply_transform(shape, part: dict):
    at = part.get("at", [0, 0, 0])
    rot = part.get("rotate", [0, 0, 0])
    if rot != [0, 0, 0]:
        shape = shape.rotate((0, 0, 0), (1, 0, 0), rot[0])
        shape = shape.rotate((0, 0, 0), (0, 1, 0), rot[1])
        shape = shape.rotate((0, 0, 0), (0, 0, 1), rot[2])
    if at != [0, 0, 0]:
        shape = shape.translate(tuple(at))
    return shape


def build(spec: dict):
    parts = spec["parts"]
    result = None
    for part in parts:
        prim = _make_primitive(part)
        prim = _apply_transform(prim, part)
        op = part.get("operation", "add")
        if result is None:
            result = prim
        elif op == "add":
            result = result.union(prim)
        elif op == "cut":
            result = result.cut(prim)
        elif op == "intersect":
            result = result.intersect(prim)
        else:
            raise ValueError(f"Unknown operation: {op}")
    return result
