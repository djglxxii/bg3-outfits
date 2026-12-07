"""Close Marvelous Designer's pop-up dialogs while a script drives it, so a run never waits on someone clicking OK.

MD 2025.2 opens modal dialogs from some API calls (docs/drape-tools.md): the UV tracer's "Could not recognize UV
borderline correctly", "must be in a T-pose or A-pose", and others. A modal holds the md-mcp bridge until it closes (600 s
timeout). The user, 2026-12-07: "Is there no way you can check for this pop up dialogs? I might be away and fear you'll
be stuck".

This watches MD's process for a new visible top-level window other than its main window; for each it saves a picture of
the window (to know which message it was: the text is drawn by Qt, not readable through Win32), logs its title, and
closes it with WM_CLOSE (the dialog's X: an information box's only effect is to be acknowledged). Windows only, plain
Python (ctypes, PIL for the picture).

  python .claude/skills/bg3-outfit-blender/scripts/md_dialog_watch.py [log=<folder>] [seconds=0]      # 0: until stopped
  python .claude/skills/bg3-outfit-blender/scripts/md_dialog_watch.py once                             # close what is open now and exit

From a script: `with md_dialog_watch.Watch(folder): ...` runs it in a thread around MD calls; `Watch.closed` lists what it
closed. `mdsew.md` does this on every call (its pictures and log go to MD_DIALOG_LOG, default the system temp folder),
so a dialog shows up in the call's reply as reply["dialogs"] instead of a 600 s hang.
"""
import ctypes
import ctypes.wintypes as wt
import datetime
import json
import sys
import threading
import time
from pathlib import Path

user32 = ctypes.windll.user32
try:
    user32.SetProcessDPIAware()         # window rectangles in real pixels (at 125% scaling a picture came out cropped)
except Exception:
    pass
WM_CLOSE = 0x0010
EXE = "MarvelousDesigner"


def md_pids():
    """The PIDs of running Marvelous Designer processes (by image name)."""
    import subprocess
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    pids = set()
    for line in out.splitlines():
        parts = [p.strip('"') for p in line.split('","')]
        if len(parts) > 1 and parts[0].startswith(EXE):
            pids.add(int(parts[1].strip('"')))
    return pids


def windows_of(pids):
    """Visible top-level windows of those processes: (hwnd, title, rect, owner)."""
    found = []
    proc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def cb(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        pid = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value not in pids:
            return True
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 1)
        user32.GetWindowTextW(hwnd, buf, n + 1)
        r = wt.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(r))
        owner = user32.GetWindow(hwnd, 4)          # GW_OWNER
        found.append((hwnd, buf.value, (r.left, r.top, r.right, r.bottom), owner))
        return True
    user32.EnumWindows(proc(cb), 0)
    return found


def is_dialog(w):
    """A pop-up: a visible window of at least 40 px owned by another of MD's windows. MD gives its message boxes the main
    window's title ("Marvelous Designer Enterprise ..."; the "Information" heading is drawn inside, by Qt), so the title
    tells nothing; the main window (minimised at -16000 while scripts run) has no owner. Found 2026-12-07 on the tracer's
    "Could not recognize UV borderline" box: Qt51516QWindow, owned by the main window, 394 x 177 px."""
    hwnd, title, (l, t, r, b), owner = w
    # MD's progress bars (600 x 48, titled "Dialog", a percentage drawn inside) are left alone: closing one may stop what
    # it reports (three closed during a jacket import and simulation, 2026-12-07)
    return bool(owner) and r - l >= 40 and b - t >= 40 and title != "Dialog"


def window_picture(hwnd, rect):
    """The window's own pixels (PrintWindow with PW_RENDERFULLCONTENT: Qt draws with the GPU, so a screen grab of the
    rectangle came out black)."""
    from PIL import Image
    gdi32 = ctypes.windll.gdi32
    w, h = rect[2] - rect[0], rect[3] - rect[1]
    hdc = user32.GetWindowDC(hwnd)
    mem = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mem, bmp)
    user32.PrintWindow(hwnd, mem, 2)

    class BMI(ctypes.Structure):
        _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG), ("biHeight", wt.LONG), ("biPlanes", wt.WORD),
                    ("biBitCount", wt.WORD), ("biCompression", wt.DWORD), ("biSizeImage", wt.DWORD),
                    ("biXPelsPerMeter", wt.LONG), ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD),
                    ("biClrImportant", wt.DWORD)]
    bi = BMI(ctypes.sizeof(BMI), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(bi), 0)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem)
    user32.ReleaseDC(hwnd, hdc)
    return Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")


class Watch:
    def __init__(self, folder=None, every=1.0):
        self.folder = Path(folder) if folder else None
        self.every = every
        self.closed = []
        self._stop = threading.Event()
        self._t = None

    def sweep(self):
        pids = md_pids()
        if not pids:
            return
        for w in windows_of(pids):
            if not is_dialog(w):
                continue
            hwnd, title, rect, _ = w
            stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            rec = dict(time=stamp, title=title, rect=list(rect))
            if self.folder:
                try:
                    self.folder.mkdir(parents=True, exist_ok=True)
                    path = self.folder / f"md-dialog-{stamp}-{hwnd}.png"
                    window_picture(hwnd, rect).save(path)
                    rec["picture"] = str(path)
                except Exception as e:       # a picture is a nicety; closing is the job
                    rec["picture_error"] = repr(e)
            user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
            self.closed.append(rec)
            print("MD DIALOG CLOSED", json.dumps(rec), flush=True)
            if self.folder:
                with open(self.folder / "md-dialogs.jsonl", "a", encoding="utf-8") as f:
                    f.write(json.dumps(rec) + "\n")

    def _run(self):
        while not self._stop.is_set():
            try:
                self.sweep()
            except Exception as e:
                print("md_dialog_watch:", repr(e), flush=True)
            self._stop.wait(self.every)

    def __enter__(self):
        self._t = threading.Thread(target=self._run, daemon=True)
        self._t.start()
        return self

    def __exit__(self, *a):
        self._stop.set()
        self._t.join(timeout=5)
        self.sweep()


if __name__ == "__main__":
    opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    w = Watch(opts.get("log"))
    if "once" in sys.argv[1:]:
        w.sweep()
        print(f"{len(w.closed)} closed")
    else:
        secs = float(opts.get("seconds", 0))
        t0 = time.time()
        with w:
            while not secs or time.time() - t0 < secs:
                time.sleep(1)
