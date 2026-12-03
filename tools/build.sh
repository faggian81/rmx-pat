#!/usr/bin/env bash
# Rigenera tutto da tools/netlist.py: schema, PCB sbrogliata, DRC e file di produzione in fab/.
# Requisiti: KiCad 7 o successivo (pcbnew in Python e kicad-cli), Java 21+ e Freerouting
# (FREEROUTING=/percorso/freerouting.jar, JAVA=/percorso/java se non è quello di sistema).
set -euo pipefail
cd "$(dirname "$0")/.."
JAVA=${JAVA:-java}
FREEROUTING=${FREEROUTING:?imposta FREEROUTING al percorso di freerouting.jar}
mkdir -p build fab/gerber

python3 tools/kicad7lib.py
python3 tools/netlist.py
python3 tools/gen_sch.py
kicad-cli sch export netlist -o build/rmx-pat.net rmx-pat.kicad_sch
python3 tools/verify_net.py build/rmx-pat.net

python3 tools/gen_pcb.py place
"$JAVA" -jar "$FREEROUTING" -de build/rmx-pat.dsn -do build/rmx-pat.ses -mp 100 --gui.enabled=false \
    > build/freerouting.log 2>&1
python3 tools/gen_pcb.py route
python3 tools/gen_pcb.py finish
python3 tools/gen_pcb.py silk
python3 tools/models3d.py
python3 tools/gen_pcb.py models
python3 tools/gen_pcb.py drc

L=F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts
rm -f fab/gerber/*
kicad-cli pcb export gerbers --layers "$L" --subtract-soldermask -o fab/gerber/ rmx-pat.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-separate-th -o fab/gerber/ rmx-pat.kicad_pcb
(cd fab/gerber && rm -f ../rmx-pat-gerber.zip && zip -q ../rmx-pat-gerber.zip ./*)
kicad-cli sch export pdf -o fab/rmx-pat-schema.pdf rmx-pat.kicad_sch
kicad-cli pcb export pdf --layers F.Cu,F.SilkS,Edge.Cuts -o fab/rmx-pat-pcb-top.pdf rmx-pat.kicad_pcb
kicad-cli pcb export pdf --layers B.Cu,B.SilkS,Edge.Cuts -o fab/rmx-pat-pcb-bottom.pdf rmx-pat.kicad_pcb
python3 tools/bom.py
echo "fatto: fab/"
