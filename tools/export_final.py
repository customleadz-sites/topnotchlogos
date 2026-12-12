"""Turns logo-ideas/final/*.svg into 2000 x 2000 PNG files.

    uv run --with opencv-python-headless --with numpy python3 "logo-ideas/tools/export_final.py"
"""
import subprocess, tempfile
from pathlib import Path
import cv2

FINAL = Path(__file__).resolve().parent.parent / "final"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
with tempfile.TemporaryDirectory() as tmp:
    for svg in sorted(FINAL.glob("*.svg")):
        page = Path(tmp) / "p.html"
        page.write_text(f'<body style="margin:0"><img src="{svg.as_uri()}" style="display:block;width:1000px;height:1000px"></body>')
        shot = Path(tmp) / "s.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                        "--allow-file-access-from-files", "--window-size=1000,1000", f"--screenshot={shot}", page.as_uri()],
                       check=True, capture_output=True)
        im = cv2.imread(str(shot))[:2000, :2000]
        cv2.imwrite(str(svg.with_suffix(".png")), im)
        print(svg.stem, im.shape)
