#!/usr/bin/env python3
"""Menyusun laporan: templat markdown + angka dari out/summary.json -> PDF/DOCX.

Semua angka di laporan berasal dari keluaran BehaviorSpace; tidak ada angka
yang ditulis manual.
"""

import json
import re
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report"
TMPL = REPORT / "laporan.md.tmpl"
MD = REPORT / "laporan.md"

summary = json.loads((ROOT / "out" / "summary.json").read_text())


def angka(x, n=3):
    if x is None:
        return "—"
    return f"{x:.{n}f}".replace(".", ",")


# ---------------- nilai turunan dari tabel mentah ----------------
base = pd.read_csv(ROOT / "out" / "01-baseline.csv", skiprows=6)
g = base.groupby("[step]")["spatial-order"].mean()
ambang = 0.9 * float(g.iloc[-50:].mean())     # 90% dari nilai jenuh
konvergen = int(g[g >= ambang].index[0]) if (g >= ambang).any() else None
radius_awal = float(base.groupby("[step]")["radius-gyr"].mean().iloc[0])

vals = {
    "n_replikasi": str(summary["baseline"]["n_replikasi"]),
    "baseline.polarisasi_awal": angka(summary["baseline"]["polarisasi_awal"]),
    "baseline.waktu_konvergen": str(konvergen),
    "baseline.polarisasi_akhir": angka(summary["baseline"]["polarisasi_akhir"]),
    "baseline.radius_awal": angka(radius_awal, 1),
    "baseline.radius_akhir": angka(summary["baseline"]["radius_akhir"], 1),
    "baseline.nnd_akhir": angka(summary["baseline"]["nnd_akhir"], 2),
    "baseline.global_akhir": angka(summary["baseline"]["global_akhir"]),
    "topologis.k1": angka(summary["topologis"]["k1"]),
    "topologis.k3": angka(summary["topologis"]["k3"]),
    "topologis.k7": angka(summary["topologis"]["k7"]),
    "topologis.k15": angka(summary["topologis"]["k15"]),
    "topologis.rerata_k7_ke_atas": angka(summary["topologis"]["rerata_k7_ke_atas"]),
    "derau.pada_0": angka(summary["derau"]["pada_0"]),
    "derau.pada_12": angka(summary["derau"]["pada_12"]),
    "derau.pada_30": angka(summary["derau"]["pada_30"]),
    "derau.noise_melemah": angka(summary["derau"]["noise_melemah"], 0),
    "alignment.pada_0": angka(summary["alignment"]["pada_0"]),
    "alignment.pada_0_25": angka(summary["alignment"]["pada_0_25"]),
    "alignment.pada_0_5": angka(summary["alignment"]["pada_0_5"]),
    "alignment.pada_1": angka(summary["alignment"]["pada_1"]),
    "alignment.pada_3": angka(summary["alignment"]["pada_3"]),
    "predator.tertangkap_100": angka(summary["predator"]["tertangkap"]["100"], 1),
    "predator.tertangkap_300": angka(summary["predator"]["tertangkap"]["300"], 1),
    "predator.tertangkap_600": angka(summary["predator"]["tertangkap"]["600"], 1),
}


verif_path = ROOT / "out" / "verify-summary.json"
if verif_path.exists():
    baris = json.loads(verif_path.read_text())
    tabel = "| Uji | Hasil | Keterangan |\n|---|---|---|\n" + "\n".join(
        f"| {b['uji']} | {'lulus' if b['lulus'] else 'gagal'} | {b['pesan']} |"
        for b in baris)
else:
    tabel = "*(belum dijalankan)*"
vals["tabel_verifikasi"] = tabel


def dari_summary(jalur, n):
    """{{a.b.c:n}} -> summary["a"]["b"]["c"] dengan n desimal (koma)."""
    x = summary
    for bagian in jalur.split("."):
        if isinstance(x, dict) and bagian in x:
            x = x[bagian]
        else:
            raise KeyError(f"placeholder tidak dikenal: {jalur}")
    if isinstance(x, (int, float)):
        return angka(float(x), n)
    return str(x)


def ganti(m):
    kunci, n = m.group(1), m.group(2)
    if n is None and kunci in vals:
        return vals[kunci]
    return dari_summary(kunci, int(n) if n is not None else 3)


teks = TMPL.read_text()
teks = re.sub(r"\{\{([a-zA-Z0-9_.]+)(?::(\d))?\}\}", ganti, teks)
MD.write_text(teks)
print("markdown:", MD)

subprocess.run([
    "pandoc", MD.name, "-o", "laporan.pdf",
    "--pdf-engine=xelatex",
    "--template=default-template.tex",
    "-V", "geometry:margin=2.5cm",
    "-V", "papersize=a4",
    "-V", "mainfont=Helvetica Neue",
    "-V", "monofont=Menlo",
    "-V", "fontsize=11pt",
    "-V", "linestretch=1.15",
    "-V", "colorlinks=true",
    "-V", "linkcolor=blue",
    "-V", "lang=id",
    "--toc", "-V", "toc-title=Daftar Isi",
    "--number-sections",
    "-N",
], check=True, cwd=REPORT)
print("pdf:", REPORT / "laporan.pdf")

subprocess.run(["pandoc", MD.name, "-o", "laporan.docx"], check=True, cwd=REPORT)
print("docx:", REPORT / "laporan.docx")
