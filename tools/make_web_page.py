"""Turns the Godot web export (build/web) into a single-folder page that the
Claude artifact host can serve (build/web_artifact). The host can't serve
.pck files, so the small game data pack is embedded inside index.html.

Run after exporting the "Web" preset:  python3 tools/make_web_page.py
"""
import base64
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build" / "web"
DST = ROOT / "build" / "web_artifact"

DST.mkdir(parents=True, exist_ok=True)
for f in SRC.iterdir():
    if f.suffix in (".js", ".wasm", ".png"):
        shutil.copy2(f, DST / f.name)

pck_b64 = base64.b64encode((SRC / "index.pck").read_bytes()).decode()
html = (SRC / "index.html").read_text()
hook = (
    "const engine = new Engine(GODOT_CONFIG);\n"
    f'const EMBEDDED_PCK = "{pck_b64}";\n'
    "{\n"
    "\tconst preload = engine.preloadFile.bind(engine);\n"
    "\tengine.preloadFile = function (file, path) {\n"
    "\t\tif (file !== 'index.pck') return preload(file, path);\n"
    "\t\tconst bin = atob(EMBEDDED_PCK);\n"
    "\t\tconst bytes = new Uint8Array(bin.length);\n"
    "\t\tfor (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);\n"
    "\t\treturn preload(bytes.buffer, path);\n"
    "\t};\n"
    "}\n"
)
assert "const engine = new Engine(GODOT_CONFIG);\n" in html
html = html.replace("const engine = new Engine(GODOT_CONFIG);\n", hook, 1)
(DST / "index.html").write_text(html)
print("wrote", DST)
