#!/usr/bin/env python3
"""Menyusun berkas model NetLogo (.nlogo) dari bagian-bagiannya.

Format .nlogo (NetLogo 6.x) adalah berkas teks dengan 12 bagian yang
dipisahkan oleh penanda '@#$#@#$#@':
  0 kode | 1 antarmuka | 2 info | 3 shapes | 4 versi | 5 perintah preview
  6 kosong | 7 eksperimen BehaviorSpace | 8 kosong | 9 link shapes | 10 '0' | 11 kosong
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "murmuration.nlogo"

SEP = "@#$#@#$#@"


def button(l, t, r, b, label, code, forever="NIL", extra="1"):
    return "\n".join(["BUTTON", str(l), str(t), str(r), str(b), label, code,
                      forever, "1", "T", "OBSERVER", "NIL", "NIL", "NIL", "NIL", extra])


def slider(l, t, r, b, display, var, lo, hi, value, inc, units):
    return "\n".join(["SLIDER", str(l), str(t), str(r), str(b), display, var,
                      str(lo), str(hi), str(value), str(inc), "1", units, "HORIZONTAL"])


def switch(l, t, r, b, display, var, on):
    # WidgetReader memakai InvertedBooleanLine: "0" berarti ON, "1" berarti OFF
    nilai = "0" if on else "1"
    return "\n".join(["SWITCH", str(l), str(t), str(r), str(b), display, var,
                      nilai, "1", "-1000"])


def monitor(l, t, r, b, display, reporter):
    return "\n".join(["MONITOR", str(l), str(t), str(r), str(b), display,
                      reporter, "3", "1", "11"])


def plot(l, t, r, b, name, xlabel, ylabel, xmin, xmax, ymin, ymax, pens):
    lines = ["PLOT", str(l), str(t), str(r), str(b), name, xlabel, ylabel,
             str(xmin), str(xmax), str(ymin), str(ymax), "true", "true", '"" ""', "PENS"]
    lines += pens
    return "\n".join(lines)


GRAPHICS = "\n".join([
    "GRAPHICS-WINDOW", "250", "10", "755", "516",
    "-1", "-1", "5.0", "1", "10", "1", "1", "1", "0", "1", "1", "1",
    "-50", "50", "-50", "50", "1", "1", "1", "ticks", "30.0",
])

WIDGETS = [
    button(5, 10, 78, 43, "NIL", "setup", extra="1"),
    button(83, 10, 156, 43, "NIL", "go", forever="T", extra="0"),

    slider(4, 50, 237, 83, "population", "population", 20, 1000, 300, 10, "burung"),
    slider(4, 84, 237, 117, "vision-radius", "vision-radius", 1, 15, 8, 0.5, "patch"),
    slider(4, 118, 237, 151, "topological-k", "topological-k", 1, 15, 7, 1, "tetangga"),
    slider(4, 152, 237, 185, "interaction-radius", "interaction-radius", 3, 25, 15, 0.5, "patch"),
    slider(4, 186, 237, 219, "separation-radius", "separation-radius", 0.5, 6, 2.5, 0.25, "patch"),
    slider(4, 220, 237, 253, "weight-separation", "weight-separation", 0, 3, 1.5, 0.1, "bobot"),
    slider(4, 254, 237, 287, "weight-alignment", "weight-alignment", 0, 3, 1, 0.1, "bobot"),
    slider(4, 288, 237, 321, "weight-cohesion", "weight-cohesion", 0, 3, 0.5, 0.1, "bobot"),
    slider(4, 322, 237, 355, "weight-roost", "weight-roost", 0, 2, 0.5, 0.05, "bobot"),
    slider(4, 356, 237, 389, "noise-deg", "noise-deg", 0, 30, 5, 0.5, "derajat"),
    slider(4, 390, 237, 423, "speed-birds", "speed-birds", 0.1, 1.5, 0.5, 0.05, "patch/tick"),
    slider(4, 424, 237, 457, "max-turn", "max-turn", 1, 45, 20, 1, "derajat"),
    slider(4, 458, 237, 491, "fear-radius", "fear-radius", 0, 20, 6, 0.5, "patch"),
    slider(4, 492, 237, 525, "weight-fear", "weight-fear", 0, 10, 3, 0.5, "bobot"),
    slider(4, 526, 237, 559, "falcon-speed", "falcon-speed", 0.1, 2, 0.7, 0.05, "patch/tick"),
    slider(4, 560, 237, 593, "catch-radius", "catch-radius", 0.1, 3, 0.6, 0.1, "patch"),
    slider(4, 594, 237, 627, "run-seed", "run-seed", 1, 1000, 42, 1, "seed"),

    switch(5, 632, 170, 665, "predator?", "predator?", 0),
    switch(5, 668, 170, 701, "topologis?", "topological-neighbors?", 1),

    monitor(176, 632, 245, 665, "polarisasi", "precision order-parameter 3"),
    monitor(176, 668, 245, 701, "NND", "precision mean-nnd 2"),

    plot(250, 525, 500, 700, "polarisasi kawanan", "waktu (tick)", "polarisasi",
         0, 400, 0, 1,
         ['"polarisasi" 1.0 0 -16777216 true "" "plot order-parameter"']),
    plot(505, 525, 755, 700, "ukuran kawanan", "waktu (tick)", "Rg (patch)",
         0, 400, 0, 50,
         ['"radius girasi" 1.0 0 -7500403 true "" "plot radius-gyr"']),
]

INTERFACE = "\n\n" + GRAPHICS + "\n\n" + "\n\n".join(WIDGETS) + "\n\n"


def experiment(name, setup_extra, metrics, variants, steps=300, every_step=False, go_cmd="go"):
    attrs = f'name="{name}" repetitions="1" runMetricsEveryStep="{"true" if every_step else "false"}"'
    body = [f"  <experiment {attrs}>",
            f"    <setup>{setup_extra}</setup>",
            f"    <go>{go_cmd}</go>",
            f'    <timeLimit steps="{steps}"/>']
    for m in metrics:
        body.append(f"    <metric>{m}</metric>")
    for var, values in variants:
        body.append(f'    <enumeratedValueSet variable="{var}">')
        for v in values:
            body.append(f'      <value value="{v}"/>')
        body.append("    </enumeratedValueSet>")
    body.append("  </experiment>")
    return "\n".join(body)


SEEDS = [str(i) for i in range(1, 11)]
SEEDS6 = [str(i) for i in range(1, 7)]

EXPERIMENTS = "<experiments>\n" + "\n".join([
    experiment("00 uji cepat", "setup", ["order-parameter"], [("run-seed", ["1", "2"])], steps=10),
    experiment("01 baseline", "setup",
               ["order-parameter", "spatial-order", "local-order", "mean-nnd",
                "radius-gyr", "mean-neighbors", "mean-dist-roost"],
               [("run-seed", SEEDS)], steps=400, every_step=True),
    experiment("02 sweep-k-topologis", "setup",
               ["spatial-order", "order-parameter", "mean-nnd", "radius-gyr", "mean-interacting"],
               [("topological-neighbors?", ["true"]), ("topological-k", [str(k) for k in range(1, 16)]),
                ("run-seed", SEEDS)], steps=250),
    experiment("03 sweep-derau", "setup",
               ["spatial-order", "order-parameter", "mean-nnd"],
               [("noise-deg", ["0", "2", "4", "6", "8", "10", "12", "15", "20", "25", "30"]),
                ("run-seed", SEEDS)], steps=250),
    experiment("04 sweep-bobot-alignment", "setup",
               ["spatial-order", "order-parameter"],
               [("weight-alignment", [str(round(x * 0.25, 2)) for x in range(0, 13)]),
                ("run-seed", SEEDS)], steps=250),
    experiment("05 sweep-populasi", "setup",
               ["spatial-order", "order-parameter", "mean-nnd", "radius-gyr", "mean-neighbors",
                "mean-interacting"],
               [("topological-neighbors?", ["true", "false"]),
                ("population", ["50", "100", "200", "300", "500", "800"]),
                ("run-seed", SEEDS6)], steps=250),
    experiment("05b sweep-populasi-metrik-r4", "setup",
               ["spatial-order", "order-parameter", "mean-nnd", "radius-gyr", "mean-neighbors",
                "mean-interacting"],
               [("topological-neighbors?", ["false"]), ("vision-radius", ["4"]),
                ("population", ["50", "100", "200", "300", "500", "800"]),
                ("run-seed", SEEDS6)], steps=250),
    experiment("06 sweep-radius-pandang", "setup",
               ["spatial-order", "order-parameter", "mean-neighbors", "mean-interacting"],
               [("topological-neighbors?", ["false"]),
                ("vision-radius", ["2", "3", "4", "5", "6", "8", "10", "12", "15"]),
                ("run-seed", SEEDS6)], steps=250),
    experiment("08 demo jejak", "setup start-trace \"out/jejak.csv\"", ["spatial-order"],
               [("population", ["600"]), ("predator?", ["true"]), ("run-seed", ["7"])],
               steps=420, every_step=True, go_cmd="go-trace"),
    # --- dua run untuk video demo: A vorteks tanpa predator, B dengan predator ---
    experiment("08a video vorteks", "setup start-trace \"out/jejak-a.csv\"", ["spatial-order"],
               [("population", ["600"]), ("predator?", ["false"]), ("run-seed", ["7"])],
               steps=400, every_step=True, go_cmd="go-trace-sampai 400"),
    experiment("08b video predator", "setup start-trace \"out/jejak-b.csv\"", ["spatial-order"],
               [("population", ["600"]), ("predator?", ["true"]), ("run-seed", ["7"])],
               steps=300, every_step=True, go_cmd="go-trace-sampai 300"),
    experiment("09 uji jalan", "setup",
               ["order-parameter", "spatial-order", "mean-nnd", "radius-gyr", "count birds"],
               [("run-seed", ["42"])], steps=150, every_step=True),
    # --- uji verifikasi (V1-V5) ---
    experiment("V1 burung tunggal", "setup-uji-satu-burung",
               ["[heading] of one-of birds", "[ycor] of one-of birds", "count birds"],
               [("weight-roost", ["0"]), ("noise-deg", ["0"]), ("run-seed", ["1"])],
               steps=20, every_step=True),
    experiment("V2 dua burung berpisah", "setup-uji-dua-dekat", ["mean-nnd"],
               [("weight-alignment", ["0"]), ("weight-cohesion", ["0"]),
                ("weight-roost", ["0"]), ("noise-deg", ["0"]), ("run-seed", ["1"])],
               steps=60, every_step=True),
    experiment("V3 dua burung sejajar", "setup-uji-dua-sejajar",
               ["[heading] of bird 0", "[heading] of bird 1"],
               [("weight-separation", ["0"]), ("weight-cohesion", ["0"]),
                ("weight-roost", ["0"]), ("noise-deg", ["0"]), ("run-seed", ["1"])],
               steps=80, every_step=True),
    experiment("V4 jumlah burung tetap", "setup", ["count birds"],
               [("predator?", ["false"]), ("population", ["300"]), ("run-seed", ["1"])],
               steps=30, every_step=True),
    experiment("V5 predator menangkap", "setup", ["count birds", "caught"],
               [("predator?", ["true"]), ("population", ["50"]), ("run-seed", ["1"])],
               steps=300, every_step=True),
    experiment("07 predator", "setup",
               ["spatial-order", "order-parameter", "radius-gyr", "caught", "min-pred-dist",
                "count birds"],
               [("predator?", ["false", "true"]),
                ("population", ["100", "300", "600"]),
                ("run-seed", SEEDS6)], steps=250, every_step=True),
]) + "\n</experiments>\n"


def main():
    code = (ROOT / "murmuration-code.txt").read_text()
    info = (ROOT / "report" / "info-tab.md").read_text() if (ROOT / "report" / "info-tab.md").exists() else "## WHAT IS IT?\n\n(diisi nanti)\n"
    flocking = open("/Volumes/NetLogo 6.4.0/NetLogo 6.4.0/models/Sample Models/Biology/Flocking.nlogo",
                    encoding="utf-8", errors="replace").read().split(SEP)
    shapes = flocking[3]
    link_shapes = flocking[9]

    body = [code.rstrip() + "\n"]
    for sec in [INTERFACE, info, shapes, "NetLogo 7.0.4", "", "", EXPERIMENTS, "",
                link_shapes, "0", ""]:
        body.append("\n" + sec.strip("\n") + "\n")
    text = SEP.join(body)
    MODEL.write_text(text)
    print("wrote", MODEL, len(text), "bytes")


if __name__ == "__main__":
    main()
