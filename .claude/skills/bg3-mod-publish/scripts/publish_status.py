#!/usr/bin/env python
"""List the user's published mods on mod.io and Nexus Mods, side by side with this repo's registry.

Read-only: it only sends GET requests. Keys come from ~/.config/bg3-data-mcp/modio.env and nexus.env
(MODIO_API_KEY, NEXUS_API_KEY), never from the command line, and are never printed.

  python .claude/skills/bg3-mod-publish/scripts/publish_status.py            both sites + registry check
  python .claude/skills/bg3-mod-publish/scripts/publish_status.py --site nexus
  python .claude/skills/bg3-mod-publish/scripts/publish_status.py --json

Facts (verified 2026-12-02):
  mod.io  https://g-6715.modapi.io/v1, game 6715; a real User-Agent is required (Cloudflare 1010 otherwise); reads take
          ?api_key=; the owner is found with GET /me and the access token, else from a registry mod's submitted_by.
  Nexus   https://api.nexusmods.com/v3/team-mods ("List my team mods", marked Experimental in the spec); header `apikey`.
"""
import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request

CFG = pathlib.Path.home() / ".config" / "bg3-data-mcp"
UA = "bg3-outfits-publish-status/1.0"
MODIO_HOST = "https://g-6715.modapi.io/v1"
NEXUS_API = "https://api.nexusmods.com/v3"
REGISTRY = pathlib.Path(__file__).resolve().parent.parent / "registry.json"


def env(name):
    f = CFG / name
    out = {}
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def get(url, headers=None, secrets=()):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:200]
        for s in secrets:
            body = body.replace(s, "<hidden>")
        raise SystemExit(f"GET {url.split('?')[0]}: HTTP {e.code} {body}") from None


def modio_list(registry):
    c = env("modio.env")
    key, tok = c.get("MODIO_API_KEY"), c.get("MODIO_ACCESS_TOKEN")
    if not key:
        raise SystemExit(f"no MODIO_API_KEY in {CFG / 'modio.env'}")
    owner = None
    if tok:
        owner = get(f"{MODIO_HOST}/me", {"Authorization": "Bearer " + tok}, (tok,)).get("id")
    if not owner:   # fall back to the owner of the first registry mod that has a mod.io id
        mid = next((m["modio"] for m in registry["mods"].values() if m.get("modio")), None)
        owner = get(f"{MODIO_HOST}/games/6715/mods/{mid}?api_key={key}", secrets=(key,))["submitted_by"]["id"]
    rows, off = [], 0
    while True:
        q = urllib.parse.urlencode({"api_key": key, "submitted_by": owner, "_limit": 100, "_offset": off})
        d = get(f"{MODIO_HOST}/games/6715/mods?{q}", secrets=(key,))
        rows += d["data"]
        off += 100
        if off >= d["result_total"]:
            break
    return [{"id": r["id"], "name": r["name"], "version": (r.get("modfile") or {}).get("version"),
             "visible": r["visible"], "downloads": r["stats"]["downloads_total"],
             "subscribers": r["stats"]["subscribers_total"]} for r in sorted(rows, key=lambda r: r["date_added"])]


def nexus_list():
    k = env("nexus.env").get("NEXUS_API_KEY")
    if not k:
        raise SystemExit(f"no NEXUS_API_KEY in {CFG / 'nexus.env'}")
    d = get(f"{NEXUS_API}/team-mods?sort=name", {"apikey": k}, (k,))["data"]["mods"]
    return [{"id": int(m["mod"]["game_scoped_id"]), "name": m["mod"]["name"], "game": m["mod"]["game"]["name"],
             "affiliation": m["affiliation"], "status": m["mod"]["status"], "downloads": m["stats"]["downloads"],
             "endorsements": m["stats"]["endorsements"], "files": m["file_count"], "updated": m["updated_at"][:10]}
            for m in d]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--site", choices=("modio", "nexus", "both"), default="both")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    out = {}
    if a.site in ("modio", "both"):
        out["modio"] = modio_list(reg)
    if a.site in ("nexus", "both"):
        out["nexus"] = nexus_list()
    if a.json:
        print(json.dumps(out, indent=2))
        return
    if "modio" in out:
        print(f"mod.io: {len(out['modio'])} mods")
        for m in out["modio"]:
            print(f"  {m['id']:>8}  {m['name'][:44]:<44} v{m['version']}  {'live' if m['visible'] else 'HIDDEN'}  dl {m['downloads']}")
    if "nexus" in out:
        print(f"Nexus Mods: {len(out['nexus'])} mods")
        for m in out["nexus"]:
            print(f"  {m['id']:>8}  {m['name'][:44]:<44} {m['status']}  dl {m['downloads']}  end {m['endorsements']}  files {m['files']}  upd {m['updated']}")
    # registry check: every id the registry holds must exist on the site; every registry gap is listed
    problems = []
    live_modio = {m["id"] for m in out.get("modio", [])}
    live_nexus = {m["id"] for m in out.get("nexus", [])}
    for slug, m in reg["mods"].items():
        if "modio" in out and m.get("modio") and m["modio"] not in live_modio:
            problems.append(f"{slug}: registry mod.io id {m['modio']} is not in the live list")
        if "nexus" in out and m.get("nexus") and m["nexus"] not in live_nexus:
            problems.append(f"{slug}: registry Nexus id {m['nexus']} is not in the live list")
    if "modio" in out:
        known = {m.get("modio") for m in reg["mods"].values()}
        for m in out["modio"]:
            if m["id"] not in known and "Outfit" in m["name"]:
                problems.append(f"mod.io {m['id']} {m['name']!r} is an outfit missing from registry.json")
    print("registry:", "ok" if not problems else "")
    for p in problems:
        print("  -", p)


if __name__ == "__main__":
    main()
