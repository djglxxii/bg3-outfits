"""Raking-light glossy close-ups of workbench pieces, for the fresh-eyes review (docs/garment-review.md section 4;
the method and its numbers are in .claude/skills/bg3-outfit-blender/scripts/rakelib.py).

  tools\\bin\\blender.cmd --background <blend> --python tools/render_raking.py -- objects=A,B out=<folder>
      [views=front,back,left,right] [lights=above,side]
  tools\\bin\\blender.cmd --background <blend> --python tools/render_raking.py -- objects=A out=<folder> at=x,y,z view=front
      one tile round a point (world, metres), both lights

Reads the workbench; saves nothing. Strip the PNGs afterwards: python outfit.py strip-metadata <folder>."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import rakelib  # noqa: E402

args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
objects = args["objects"].split(",")
out = Path(args["out"])
out = out if out.is_absolute() else ROOT / out     # Blender's own working folder is not the repository
lights = tuple(args["lights"].split(",")) if "lights" in args else rakelib.LIGHTS
if "at" in args:
    at = tuple(float(x) for x in args["at"].split(","))
    for light in lights:
        rakelib.render_tile(objects, at, args.get("view", "front"), light, out / f"{'+'.join(objects)}_{args.get('view', 'front')}_{light}.png")
else:
    rakelib.render_raking(objects, out, tuple(args["views"].split(",")) if "views" in args else tuple(rakelib.VIEWS), lights)
