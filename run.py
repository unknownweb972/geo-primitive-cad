"""
run.py — Reads a JSON spec, validates it, builds a 3D model,
and exports STL / STEP / SVG.
"""
import sys
import json
import traceback
from pathlib import Path

from schema import validate
from builder import build


def run_spec(spec: dict, out_dir: Path = Path(".")):
    errors = validate(spec)
    if errors:
        return {"ok": False, "stage": "validate", "errors": errors}

    try:
        model = build(spec)
    except Exception as e:
        return {
            "ok": False,
            "stage": "build",
            "error": f"{type(e).__name__}: {e}",
            "traceback": traceback.format_exc(),
        }

    name = spec.get("name", "model")
    stl = out_dir / f"{name}.stl"
    step = out_dir / f"{name}.step"
    svg = out_dir / f"{name}.svg"

    try:
        import cadquery as cq
        cq.exporters.export(model, str(stl))
        cq.exporters.export(model, str(step))
        svg.write_text(model.toSvg(projectionDir=(1, -1, 0.5)), encoding="utf-8")
    except Exception as e:
        return {
            "ok": False,
            "stage": "export",
            "error": f"{type(e).__name__}: {e}",
            "traceback": traceback.format_exc(),
        }

    return {"ok": True, "stl": str(stl), "step": str(step), "svg": str(svg)}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run.py <spec.json>")
        sys.exit(1)
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    result = run_spec(spec)
    print(json.dumps(result, indent=2, ensure_ascii=False))
