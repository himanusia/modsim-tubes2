#!/usr/bin/env python3
"""Membangun Markdown, PDF, dan DOCX dari templat, data, dan kode model."""

import json
import os
import re
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report"
TMPL = REPORT / "laporan.md.tmpl"
MD = REPORT / "laporan.md"

summary = json.loads((ROOT / "out" / "summary.json").read_text(encoding="utf-8"))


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
    "populasi.polarisasi_50": angka(summary["populasi"]["polarisasi"]["50"]),
    "populasi.polarisasi_800": angka(summary["populasi"]["polarisasi"]["800"]),
    "populasi.radius_50": angka(summary["populasi"]["radius"]["50"], 1),
    "populasi.radius_800": angka(summary["populasi"]["radius"]["800"], 1),
    "populasi.nnd_50": angka(summary["populasi"]["nnd"]["50"], 2),
    "populasi.nnd_800": angka(summary["populasi"]["nnd"]["800"], 2),
    "metrik.vision_radius_2": angka(summary["metrik"]["vision_radius"]["2.0"], 1),
    "metrik.vision_radius_15": angka(summary["metrik"]["vision_radius"]["15.0"], 1),
    "metrik.polarisasi_radius_8": angka(summary["metrik"]["polarisasi"]["8.0"]),
    "predator.tertangkap_100": angka(summary["predator"]["tertangkap"]["100"], 1),
    "predator.tertangkap_300": angka(summary["predator"]["tertangkap"]["300"], 1),
    "predator.tertangkap_600": angka(summary["predator"]["tertangkap"]["600"], 1),
}

for n in (100, 300, 600):
    tertangkap = summary["predator"]["tertangkap"][str(n)]
    vals[f"predator.persen_{n}"] = angka(100 * tertangkap / n, 1)

model = (ROOT / "murmuration.nlogo").read_text(encoding="utf-8")
kode_model = model.split("@#$#@#$#@", 1)[0].rstrip()
vals["kode_model"] = f"```netlogo\n{kode_model}\n```"

verif_path = ROOT / "out" / "verify-summary.json"
if verif_path.exists():
    baris = json.loads(verif_path.read_text(encoding="utf-8"))
    tabel = "| Uji | Hasil | Keterangan |\n|---|---|---|\n" + "\n".join(
        f"| {b['uji']} | {'lulus' if b['lulus'] else 'gagal'} | {b['pesan']} |"
        for b in baris)
else:
    tabel = "*(belum dijalankan)*"
vals["tabel_verifikasi"] = tabel


def ganti(m):
    kunci = m.group(1)
    if kunci not in vals:
        raise KeyError(f"placeholder tidak dikenal: {kunci}")
    return vals[kunci]


teks = TMPL.read_text(encoding="utf-8")
teks = re.sub(r"\{\{([a-zA-Z0-9_.]+)\}\}", ganti, teks)
MD.write_text(teks, encoding="utf-8", newline="\n")
print("markdown:", MD)

subprocess.run([
    os.environ.get("PANDOC", "pandoc"), MD.name, "-o", "laporan.pdf",
    "--pdf-engine=xelatex",
    "--template=default-template.tex",
    "-V", "geometry:margin=2.5cm",
    "-V", "papersize=a4",
    "-V", "mainfont=TeX Gyre Heros",
    "--listings",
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

metadata, separator, isi = teks.partition("\n---\n")
sampul_docx = """![](logo-itb.png){width=6cm}

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```
"""
subprocess.run([
    os.environ.get("PANDOC", "pandoc"), "-f", "markdown", "-o", "laporan.docx"
], input=f"{metadata}{separator}\n{sampul_docx}{isi}",
   encoding="utf-8", check=True, cwd=REPORT)
print("docx:", REPORT / "laporan.docx")
