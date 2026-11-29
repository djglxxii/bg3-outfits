"""One image-edit call for the reference-pack workflow (docs/reference-pack-workflow.md).

  python tools/refpack_call.py --pack=reference/game/mosh-pit/refpack --name=front-a --model=gpt-image-2.6-sunburst
      --size=1024x1536 --quality=medium [--complexity=high] --prompt-file=<txt> --image=<first.png> [--image=<more>]
      [--markup=<transparent.png>] [--mask=<png, transparent where the edit goes>] [--n=1] [--cap=10]
      [--background=transparent]

The key is read from the Windows user variable OPENAI_API_KEY and is never printed or written. Each call is
logged to <pack>/calls.jsonl (model, size, prompt file, token usage, cost at $5 text in, $8 image in, $30
image out per million); the call is refused when the log's total has reached --cap. The result is written to
<pack>/out/<name>.png and its metadata stripped.
"""
import base64
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
import winreg
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
args = [a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a]
opts = dict(args)
images = [Path(v) for k, v in args if k == "image"]
pack = (ROOT / opts["pack"]).resolve()
(pack / "out").mkdir(parents=True, exist_ok=True)
log = pack / "calls.jsonl"
spent = sum(json.loads(l).get("cost", 0) for l in log.read_text(encoding="utf-8").splitlines()) if log.exists() else 0.0
cap = float(opts.get("cap", "10"))
if spent >= cap:
    sys.exit(f"refused: ${spent:.2f} spent, cap ${cap:.2f}")
with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
    key = winreg.QueryValueEx(k, "OPENAI_API_KEY")[0]
prompt = Path(opts["prompt-file"]).read_text(encoding="utf-8").strip()
fields = {"model": opts["model"], "prompt": prompt, "size": opts.get("size", "1024x1536"),
          "quality": opts.get("quality", "medium"), "n": opts.get("n", "1")}
if "complexity" in opts:
    fields["complexity"] = opts["complexity"]
if "background" in opts:                                         # transparent | opaque | auto [API]
    fields["background"] = opts["background"]
    fields["output_format"] = "png"
boundary = uuid.uuid4().hex
body = b""
for name, value in fields.items():
    body += f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()
files = [("image[]", p) for p in images] + ([("markup", Path(opts["markup"]))] if "markup" in opts else []) + ([("mask", Path(opts["mask"]))] if "mask" in opts else [])
for name, p in files:
    body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{p.name}"\r\n'
             f'Content-Type: image/{"jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "png"}\r\n\r\n').encode()
    body += p.read_bytes() + b"\r\n"
body += f"--{boundary}--\r\n".encode()
req = urllib.request.Request("https://api.openai.com/v1/images/edits", data=body, method="POST", headers={
    "Authorization": "Bearer " + key, "Content-Type": "multipart/form-data; boundary=" + boundary})
t = time.time()
try:
    with urllib.request.urlopen(req, timeout=900) as r:
        res = json.loads(r.read())
except urllib.error.HTTPError as e:
    msg = e.read().decode("utf-8", "replace").replace(key, "[key]")
    sys.exit(f"HTTP {e.code}: {msg[:1500]}")
u = res.get("usage", {})
d = u.get("input_tokens_details", {})
cost = (d.get("text_tokens", 0) * 5 + d.get("image_tokens", 0) * 8 + u.get("output_tokens", 0) * 30) / 1e6
outs = []
for i, item in enumerate(res["data"]):
    out = pack / "out" / (opts["name"] + (f"-{i + 1}" if len(res["data"]) > 1 else "") + ".png")
    out.write_bytes(base64.b64decode(item["b64_json"]))
    subprocess.run([sys.executable, str(ROOT / "outfit.py"), "strip-metadata", str(out)], check=True, capture_output=True)
    outs.append(out.name)
entry = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "name": opts["name"], "files": outs, "model": opts["model"], "size": fields["size"],
         "returned_size": res.get("size"), "quality": fields["quality"], "complexity": opts.get("complexity"),
         "prompt_file": opts["prompt-file"], "images": [p.name for p in images], "markup": opts.get("markup"), "mask": opts.get("mask"),
         "usage": u, "cost": round(cost, 4), "seconds": round(time.time() - t, 1)}
with log.open("a", encoding="utf-8") as f:
    f.write(json.dumps(entry) + "\n")
print(f"OUT {outs} size {res.get('size')} cost ${cost:.3f} total ${spent + cost:.2f} of ${cap:.2f} in {entry['seconds']} s")
