
"""
geo-primitive-cad
JSON to STL / STEP / SVG exporter.
"""

import sys
import json
import traceback

from pathlib import Path

import cadquery as cq

from schema import validate
from builder import build


def run_spec(spec: dict, out_dir=Path("output")):

    # Validation
    try:
        errors = validate(spec)

    except Exception as e:
        return {
            "ok": False,
            "stage": "validate",
            "error": f"{type(e).__name__}: {e}"
        }

    if errors:
        return {
            "ok": False,
            "stage": "validate",
            "errors": errors
        }

    # Create output directory
    try:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

    except Exception as e:
        return {
            "ok": False,
            "stage": "output_directory",
            "error": f"{type(e).__name__}: {e}"
        }

    # Build geometry
    try:
        model = build(spec)

    except Exception as e:
        return {
            "ok": False,
            "stage": "build",
            "error": f"{type(e).__name__}: {e}",
            "traceback": traceback.format_exc()
        }

    # Prepare output files
    name = spec.get("name", "model")

    stl_path = out_dir / f"{name}.stl"
    step_path = out_dir / f"{name}.step"
    svg_path = out_dir / f"{name}.svg"

    # Export
    try:

        cq.exporters.export(
            model,
            str(stl_path)
        )

        cq.exporters.export(
            model,
            str(step_path)
        )

        svg_content = model.toSvg(
            projectionDir=(1, -1, 0.5)
        )

        svg_path.write_text(
            svg_content,
            encoding="utf-8"
        )

    except Exception as e:

        return {
            "ok": False,
            "stage": "export",
            "error": f"{type(e).__name__}: {e}",
            "traceback": traceback.format_exc()
        }

    return {
        "ok": True,
        "name": name,
        "files": {
            "stl": str(stl_path),
            "step": str(step_path),
            "svg": str(svg_path)
        }
    }


def main():

    if len(sys.argv) < 2:

        print(json.dumps({
            "ok": False,
            "stage": "input",
            "error": "Usage: python run.py <spec.json>"
        }, indent=2))

        sys.exit(1)

    input_path = Path(sys.argv[1])

    # Load JSON
    try:

        spec = json.loads(
            input_path.read_text(encoding="utf-8")
        )

    except Exception as e:

        print(json.dumps({
            "ok": False,
            "stage": "input",
            "error": f"{type(e).__name__}: {e}"
        }, indent=2, ensure_ascii=False))

        sys.exit(1)

    result = run_spec(spec)

    print(json.dumps(
        result,
        indent=2,
        ensure_ascii=False
    ))

    if not result["ok"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
            
