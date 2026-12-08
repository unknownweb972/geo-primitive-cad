
"""
geo-primitive-cad
CadQuery geometry builder.
"""

import cadquery as cq


def _make_primitive(part: dict):

    shape = part["shape"]

    if shape == "box":

        return cq.Workplane("XY").box(
            part["width"],
            part["depth"],
            part["height"]
        )

    elif shape == "cylinder":

        return cq.Workplane("XY").cylinder(
            part["height"],
            part["radius"]
        )

    elif shape == "sphere":

        return cq.Workplane("XY").sphere(
            part["radius"]
        )

    elif shape == "cone":

        height = part["height"]

        solid = cq.Solid.makeCone(
            part["radius1"],
            part["radius2"],
            height,
            pnt=(0, 0, -height / 2),
            dir=(0, 0, 1)
        )

        return cq.Workplane("XY").newObject([solid])

    elif shape == "torus":

        solid = cq.Solid.makeTorus(
            part["radius1"],
            part["radius2"],
            pnt=(0, 0, 0),
            dir=(0, 0, 1)
        )

        return cq.Workplane("XY").newObject([solid])

    raise ValueError(f"Unsupported shape: {shape}")


def _apply_transform(shape, part: dict):

    at = part.get("at", [0, 0, 0])
    rot = part.get("rotate", [0, 0, 0])

    # Rotation around global axes
    if rot[0] != 0:
        shape = shape.rotate(
            (0, 0, 0),
            (1, 0, 0),
            rot[0]
        )

    if rot[1] != 0:
        shape = shape.rotate(
            (0, 0, 0),
            (0, 1, 0),
            rot[1]
        )

    if rot[2] != 0:
        shape = shape.rotate(
            (0, 0, 0),
            (0, 0, 1),
            rot[2]
        )

    # Translation
    if at != [0, 0, 0]:
        shape = shape.translate(tuple(at))

    return shape


def build(spec: dict):

    result = None

    for index, part in enumerate(spec["parts"]):

        primitive = _make_primitive(part)
        primitive = _apply_transform(primitive, part)

        operation = part.get("operation", "add")

        if result is None:
            result = primitive
            continue

        if operation == "add":
            result = result.union(primitive)

        elif operation == "cut":
            result = result.cut(primitive)

        elif operation == "intersect":
            result = result.intersect(primitive)

        else:
            raise ValueError(
                f"Invalid operation in part[{index}]: {operation}"
            )

    if result is None:
        raise ValueError("No geometry was generated.")

    if not result.val().isValid():
        raise ValueError("Generated geometry is invalid.")

    return result
    
