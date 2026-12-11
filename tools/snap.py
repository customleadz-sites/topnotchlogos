"""Retakes the pictures in logo-ideas/png/ from index.html.

    uv run --with opencv-python-headless --with numpy python3 "logo-ideas/tools/snap.py"
"""
import subprocess, tempfile
from pathlib import Path
import cv2, numpy as np

OUT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
NAMES = {1: "idea-1-three-bars", 2: "idea-2-tn-icon-and-name", 3: "idea-3-round-seal", 0: "all-three-ideas"}
html = (OUT / "index.html").read_text()
(OUT / "png").mkdir(exist_ok=True)
for old in (OUT / "png").glob("*.png"):
    old.unlink()
with tempfile.TemporaryDirectory() as tmp:
    for n, name in NAMES.items():
        css = "" if n == 0 else (f"<style>.idea:not(#idea-{n}),.wrap>.eyebrow,.wrap>h1,.intro,.jump,footer{{display:none}}"
                                 ".idea{margin-top:0;border-top:0;padding-top:0}.wrap{padding-top:44px;padding-bottom:0}</style>")
        page = Path(tmp) / f"{n}.html"
        page.write_text(html.replace("</head>", css + "</head>"))
        shot = Path(tmp) / f"{n}.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                        "--window-size=1200,6000", "--virtual-time-budget=4000", f"--screenshot={shot}", page.as_uri()],
                       check=True, capture_output=True)
        im = cv2.imread(str(shot))
        rows = np.where((np.abs(im.astype(int) - im[-1, 0].astype(int)).sum(axis=2) > 12).any(axis=1))[0]
        cv2.imwrite(str(OUT / "png" / f"{name}.png"), im[: min(len(im), rows[-1] + 90)])
        print(name, im[: rows[-1] + 90].shape)
