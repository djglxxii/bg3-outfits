from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from .model import PRESETS, RACES, SKIN_TWINS, new_manifest, create_project, project_path, load
from .tools import ROOT, BLENDER, DIVINE, TEXCONV, config, divine, run, blender_env, package_paths
from .reference import ROOT_TEMPLATE_FILES


def _pillow() -> tuple[bool, str]:
    try:
        import PIL
    except ImportError:
        return False, "custom icons need it; run: python -m pip install pillow"
    return True, PIL.__version__


def doctor(execute: bool) -> int:
    settings = config()
    checks = [("Python 3.12+", sys.version_info >= (3, 12), sys.version.split()[0]),
              ("Blender", BLENDER.is_file(), str(BLENDER)),
              ("Divine", DIVINE.is_file(), str(DIVINE)),
              ("Granny", (DIVINE.parent / "granny2.dll").is_file(), str(DIVINE.parent / "granny2.dll")),
              ("texconv", TEXCONV.is_file(), str(TEXCONV)),
              ("BG3 install", (Path(settings["game_dir"]) / "Data/Shared.pak").is_file(), settings["game_dir"]),
              ("Profile", (Path(settings["profile_dir"]) / "modsettings.lsx").is_file(), settings["profile_dir"]),
              *(("Root templates", path.is_file(), str(path) if path.is_file()
                 else f"{path} (custom meshes need it; run: python outfit.py reference --root-templates)")
                for path in ROOT_TEMPLATE_FILES),
              ("Pillow", *_pillow())]
    failures = 0
    for name, okay, detail in checks:
        print(f'{"OK" if okay else "MISSING":7} {name}: {detail}')
        failures += not okay
    if execute:
        for name, action in (("Divine --help", lambda: run([DIVINE, "--help"])),
                              ("texconv --help", lambda: run([TEXCONV, "--help"])),
                              ("Blender exporter", lambda: run([BLENDER, "--background", "--python-exit-code", "1",
                                  "--python", ROOT / "tools/check_blender.py"], env=blender_env())),
                              ("Local GustavX", lambda: _dependency_check(settings))):
            try:
                output = action()
                print(f"OK      {name}")
                for line in str(output).splitlines():
                    if line.startswith("OUTFITS_CHECK=") or name == "Local GustavX":
                        print("        " + line)
            except (ValueError, RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                print(f"FAIL    {name}: {exc}")
                failures += 1
    return int(bool(failures))


def _dependency_check(settings: dict) -> str:
    from .generate import installed_dependency
    dep = installed_dependency(settings)
    return f'GustavX UUID={dep["UUID"]} Version64={dep["Version64"]}'


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Native Windows workshop for BG3 armour and camp clothes")
    sub = cli.add_subparsers(dest="command", required=True)
    sub.add_parser("install", help="Download pinned tools, configure isolated Blender and discover game paths")
    health = sub.add_parser("doctor", help="Check the machine and optional live tool checks")
    health.add_argument("--run", action="store_true", help="Run Divine/texconv and inspect Blender's addon")
    new = sub.add_parser("new", help="Create a project with stable UUIDs and editable source art folders")
    new.add_argument("slug")
    new.add_argument("--name", required=True)
    new.add_argument("--kind", choices=PRESETS, default="camp")
    compile_cmd = sub.add_parser("build", help="Regenerate src/, convert art and resources, pack and verify a pak")
    compile_cmd.add_argument("project", help="Project slug or existing directory")
    compile_cmd.add_argument("--source-only", action="store_true", help="Generate src/ and convert art without packing")
    deploy = sub.add_parser("deploy", help="Install a verified build and enable it in the configured profile")
    deploy.add_argument("project")
    deploy.add_argument("--skip-audit", action="store_true",
                        help="Deploy without a current garment review (docs/garment-review.md); the user's word only")
    audit = sub.add_parser("audit", help="Report an item's garment review (review/audit.md), start it or stamp it")
    audit.add_argument("project", help="Item or bundle slug or directory")
    audit.add_argument("--new", action="store_true", help="Write the blank review form")
    audit.add_argument("--stamp", action="store_true", help="Record the meshes a finished review covers")
    audit.add_argument("--body", choices=sorted([*RACES, *SKIN_TWINS]),
                       help="One body's own review (review/audit-<BODY>.md), for an item with garments cut per body")
    toolkit = sub.add_parser("toolkit", help="Copy a verified build into its Larian Toolkit project (dry run without --apply)")
    toolkit.add_argument("project")
    toolkit.add_argument("--apply", action="store_true", help="Write into the game's Data folder")
    pack = sub.add_parser("pack-release", help="Put an outfit's released pak in a collection (adding the outfit if "
                                               "new); the collection ships exactly that pak's items")
    pack.add_argument("collection", help="Collection slug or directory, e.g. outfit-pack")
    pack.add_argument("bundle", help="The outfit's bundle slug, e.g. dragon-officer")
    pack.add_argument("version", help="The outfit's released build, e.g. 1.0.0.23")
    made = sub.add_parser("made-before", help="List the released builds whose pieces are not yet in the made-before "
                                              "table (exit 1 if any)")
    made.add_argument("collection", nargs="?", default="outfit-pack", help="Collection slug or directory")
    made.add_argument("--pieces", type=Path, help="Check every piece's route in this pieces.json against the table "
                                                  "instead (exit 1 on any fault)")
    pack.add_argument("--pak", type=Path, help="The released pak, if not the one installed in the game's Mods folder")
    meta = sub.add_parser("strip-metadata", help="Strip metadata (C2PA, generator text, EXIF, XMP) from PNG/JPEG "
                                                 "files or folders in place; pixels stay identical")
    meta.add_argument("paths", nargs="+", type=Path)
    meta.add_argument("--check", action="store_true", help="Only report; exit 1 if any file carries metadata")
    listing = sub.add_parser("list", help="List the paths in a pak")
    listing.add_argument("pak", type=Path)
    blender = sub.add_parser("blender", help="Launch portable Blender with repo-local configuration")
    blender.add_argument("args", nargs=argparse.REMAINDER)
    references = sub.add_parser("reference", help="Search installed vanilla paks or extract skinned body references")
    references.add_argument("--search", help="Substring to find in a package listing")
    references.add_argument("--package", default="Models", help="Installed package name, e.g. Models, Shared or Materials")
    references.add_argument("--bodies", nargs="+", choices=RACES,
                            help="Extract these bodies with skeletons as GR2 and Blender-readable glTF")
    references.add_argument("--root-templates", action="store_true",
                            help="Extract Shared's root templates to reference/game/RootTemplates.lsx; "
                                 "builds with custom meshes copy the parent's race map from it")
    references.add_argument("--refresh", action="store_true")
    references.add_argument("--blend", action="store_true", help="Also save Blender reference scenes (requires --bodies)")
    references.add_argument("--limit", type=int, default=50, help="Maximum search results (0 for all)")
    return cli


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "install":
            from .setup import install
            install()
        elif args.command == "doctor":
            return doctor(args.run)
        elif args.command == "new":
            settings = config()
            manifest = new_manifest(args.slug, args.name, args.kind, settings.get("author", "djgLXXII"))
            path = create_project(ROOT / "projects" / args.slug, manifest)
            print(path)
        elif args.command == "build":
            from .build import build
            print(build(project_path(args.project), source_only=args.source_only))
        elif args.command == "deploy":
            from .deploy import deploy
            print(deploy(project_path(args.project), skip_audit=args.skip_audit))
        elif args.command == "audit":
            from . import audit
            from .model import load
            project = project_path(args.project).resolve()
            if args.new:
                print(audit.new(project, load(project)["name"], args.body))
            elif args.stamp:
                print(audit.stamp(project, args.body))
            else:
                lines = audit.report(project)
                print("\n".join(lines) if lines else "Garment review is current")
                return 1 if lines else 0
        elif args.command == "toolkit":
            from .toolkit import sync
            print(sync(project_path(args.project), apply=args.apply))
        elif args.command == "pack-release":
            from .bundle import record_release
            record = record_release(project_path(args.collection), args.bundle, args.version, args.pak)
            print(f'{args.bundle} {record["version"]} recorded: {record["pak"]} ({record["sha256"][:12]})')
            from .madebefore import owed, notice
            pairs = owed(project_path(args.collection))
            if pairs:
                print(f"Next: {notice(pairs)}")
        elif args.command == "made-before":
            from .madebefore import owed, notice, route_faults
            if args.pieces:
                faults = route_faults(args.pieces)
                print("\n".join(faults) if faults else f"{args.pieces}: every piece has a route")
                return 1 if faults else 0
            pairs = owed(project_path(args.collection))
            if pairs:
                print(notice(pairs))
                return 1
            print("made-before.md covers every released build in the collection")
        elif args.command == "strip-metadata":
            from .imagemeta import images, strip_file
            found = 0
            for path in images(args.paths):
                dropped = strip_file(path, check=args.check)
                if dropped:
                    found += 1
                    what = ", ".join(f"{name} {size:,} B" for name, size in dropped)
                    print(f"{'has' if args.check else 'stripped'}: {path} ({what})")
            print(f"{found} file(s) {'carry' if args.check else 'stripped of'} metadata")
            return 1 if args.check and found else 0
        elif args.command == "list":
            print("\n".join(sorted(package_paths(args.pak))))
        elif args.command == "blender":
            subprocess.Popen([str(BLENDER), *args.args], env=blender_env())
            print("Started portable Blender with repository-local settings")
        elif args.command == "reference":
            from .reference import index, bodies, root_templates
            if args.blend and not args.bodies:
                raise ValueError("--blend requires --bodies")
            if args.root_templates:
                if args.refresh:
                    index("Shared", refresh=True)
                for path in root_templates():
                    print(path)
            if args.bodies:
                if args.refresh:
                    index("Models", refresh=True)
                for path in bodies(args.bodies):
                    print(path)
                if args.blend:
                    output = run([BLENDER, "--background", "--python-exit-code", "1", "--python",
                                  ROOT / "tools/prepare_reference_blends.py", "--", *args.bodies], env=blender_env())
                    for line in output.splitlines():
                        if line.startswith("OUTFITS_REFERENCE="):
                            print(line)
            elif not args.root_templates:
                listing = index(args.package, refresh=args.refresh)
                count = 0
                for path, size in listing.items():
                    if args.search is None or args.search.lower() in path.lower():
                        print(f"{path}\t{size}")
                        count += 1
                        if args.limit > 0 and count >= args.limit:
                            break
        return 0
    except (ValueError, RuntimeError, OSError, KeyError, json.JSONDecodeError,
            subprocess.TimeoutExpired) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
