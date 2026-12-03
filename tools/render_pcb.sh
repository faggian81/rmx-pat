#!/usr/bin/env bash
# Anteprima PNG del PCB: tools/render_pcb.sh LAYERS out.png [px_per_mm]
set -euo pipefail
cd "$(dirname "$0")/.."
LAYERS=${1:-F.Cu,B.Cu,F.SilkS,Edge.Cuts}
OUT=${2:-build/pcb.png}
SCALE=${3:-10}
mkdir -p build
kicad-cli pcb export svg --layers "$LAYERS" --page-size-mode 2 --exclude-drawing-sheet -o build/_render.svg rmx-pat.kicad_pcb >/dev/null
node -e '
const {chromium}=require("playwright");
(async()=>{const fs=require("fs");const svg=fs.readFileSync("build/_render.svg","utf8");
const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1});
await p.setContent(`<html><body style="margin:0;background:#fff">${svg}</body></html>`);
const el=await p.$("svg");const w=parseFloat(await el.getAttribute("width"));const h=parseFloat(await el.getAttribute("height"));
await p.evaluate(([s,w,h])=>{const e=document.querySelector("svg");e.setAttribute("width",w*s);e.setAttribute("height",h*s);},['"$SCALE"',w,h]);
await (await p.$("svg")).screenshot({path:process.argv[1]});await b.close();})();' "$OUT"
echo "$OUT"
