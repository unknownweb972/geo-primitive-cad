
"""
geo-primitive-cad
JSON specification validation.
"""

import math
import re

SUPPORTED_SHAPES = {
    "box": ["width", "depth", "height"],
    "cylinder": ["radius", "height"],
    "sphere": ["radius"],
    "cone": ["radius1", "radius2", "height"],
    "torus": ["radius1", "radius2"],
}

SUPPORTED_OPERATIONS = {"add", "cut", "intersect"}


def is_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def validate_vector(value, field, index, errors):
    if not isinstance(value, list) or len(value) != 3:
        errors.append(
            f"part[{index}]: `{field}` must be a list of 3 numbers."
        )
        return

    if not all(is_number(v) for v in value):
        errors.append(
            f"part[{index}]: `{field}` must contain finite numbers."
        )


def validate(spec: dict) -> list[str]:
    errors = []

    if not isinstance(spec, dict):
        return ["Specification must be a JSON object."]

    name = spec.get("name", "model")

    if (
        not isinstance(name, str)
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name)
    ):
        errors.append(
            "`name` must contain only letters, numbers, dots, "
            "underscores and hyphens."
        )

    parts = spec.get("parts")

    if not isinstance(parts, list):
        errors.append("Field `parts` must be a list.")
        return errors

    if not parts:
        errors.append("`parts` is empty.")
        return errors

    for i, part in enumerate(parts):

        if not isinstance(part, dict):
            errors.append(f"part[{i}] must be an object.")
            continue

        shape = part.get("shape")

        if not isinstance(shape, str) or shape not in SUPPORTED_SHAPES:
            errors.append(f"part[{i}]: unsupported shape `{shape}`.")
            continue

        # Validate dimensions
        for parameter in SUPPORTED_SHAPES[shape]:

            if parameter not in part:
                errors.append(
                    f"part[{i}]: missing `{parameter}`."
                )
                continue

            value = part[parameter]

            if not is_number(value):
                errors.append(
                    f"part[{i}]: `{parameter}` must be a finite number."
                )
                continue

            if shape == "cone" and parameter in ("radius1", "radius2"):
                if value < 0:
                    errors.append(
                        f"part[{i}]: `{parameter}` cannot be negative."
                    )
            elif value <= 0:
                errors.append(
                    f"part[{i}]: `{parameter}` must be greater than zero."
                )

        # Validate position
        if "at" not in part:
            errors.append(f"part[{i}]: missing `at`.")
        else:
            validate_vector(part["at"], "at", i, errors)

        # Validate rotation
        if "rotate" in part:
            validate_vector(part["rotate"], "rotate", i, errors)

        # Validate operation
        operation = part.get("operation", "add")

        if (
            not isinstance(operation, str)
            or operation not in SUPPORTED_OPERATIONS
        ):
            errors.append(
                f"part[{i}]: invalid operation `{operation}`."
            )

        if i == 0 and operation != "add":
            errors.append(
                "The first part must use operation `add`."
            )

        # Cone validation
        if shape == "cone":
            r1 = part.get("radius1")
            r2 = part.get("radius2")

            if (
                is_number(r1)
                and is_number(r2)
                and r1 == 0
                and r2 == 0
            ):
                errors.append(
                    f"part[{i}]: both cone radii cannot be zero."
                )

        # Torus validation
        if shape == "torus":
            major = part.get("radius1")
            minor = part.get("radius2")

            if (
                is_number(major)
                and is_number(minor)
                and major <= minor
            ):
                errors.append(
                    f"part[{i}]: torus major radius must be "
                    "greater than minor radius."
                )

    return errors
                                           
