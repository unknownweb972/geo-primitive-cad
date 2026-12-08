"""
schema.py — The intermediate JSON language that the Agent produces.
"""

SUPPORTED_SHAPES = {
    "box":      ["width", "depth", "height"],
    "cylinder": ["radius", "height"],
    "sphere":   ["radius"],
    "cone":     ["radius1", "radius2", "height"],
    "torus":    ["radius1", "radius2"],
}


def validate(spec: dict) -> list[str]:
    """Return a list of errors. Empty list means valid."""
    errors = []
    if "parts" not in spec or not isinstance(spec["parts"], list):
        errors.append("Field `parts` must be a list.")
        return errors
    if len(spec["parts"]) == 0:
        errors.append("`parts` is empty.")
    for i, part in enumerate(spec["parts"]):
        if "shape" not in part:
            errors.append(f"part[{i}]: missing `shape` field.")
            continue
        shape = part["shape"]
        if shape not in SUPPORTED_SHAPES:
            errors.append(
                f"part[{i}]: shape `{shape}` not supported. "
                f"Allowed: {list(SUPPORTED_SHAPES)}"
            )
            continue
        for p in SUPPORTED_SHAPES[shape]:
            if p not in part:
                errors.append(f"part[{i}] ({shape}): missing parameter `{p}`.")
        if "at" not in part or len(part["at"]) != 3:
            errors.append(f"part[{i}]: `at` must be [x, y, z].")
    return errors
