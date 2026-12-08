#!/usr/bin/env python3
"""Mengolah keluaran BehaviorSpace menjadi gambar dan ringkasan angka.

Ukuran koherensi utama adalah **spatial-order**: rata-rata, atas semua burung,
dari panjang rata-rata vektor arah tetangga dalam radius pandang. Definisi
metrik sama pada kedua aturan interaksi dengan radius pengukuran yang sama.
Pada sweep radius pandang, radius interaksi dan radius pengukuran ikut berubah.

Polarisasi global (order-parameter) tetap dilaporkan, tetapi nilainya rendah
ketika kawanan berputar mengelilingi roost (vorteks), karena burung di sisi
berlawanan terbang ke arah berlawanan.

Masukan : out/*.csv  (tabel BehaviorSpace)
Keluaran: figures/*.png, out/summary.json
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 300,
    "font.size": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.6,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
})

BIRU = "#2b6cb0"
MERAH = "#c53030"
HIJAU = "#2f855a"
UNGU = "#6b46c1"

summary = {}


def baca(nama):
    p = OUT / nama
    if not p.exists():
        print("(belum ada)", nama)
        return None
    return pd.read_csv(p, skiprows=6)


def simpan(fig, nama):
    fig.tight_layout()
    fig.savefig(FIG / nama, bbox_inches="tight")
    plt.close(fig)
    print("gambar:", nama)


# ----------------------------------------------------------------------
# 1. Baseline
# ----------------------------------------------------------------------
df = baca("01-baseline.csv")
if df is not None:
    g = df.groupby("[step]")
    for kol in ["spatial-order", "order-parameter", "radius-gyr"]:
        assert kol in df.columns, kol

    m_sp, s_sp = g["spatial-order"].mean(), g["spatial-order"].std()
    m_gl, s_gl = g["order-parameter"].mean(), g["order-parameter"].std()
    m_r, s_r = g["radius-gyr"].mean(), g["radius-gyr"].std()

    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.1))
    ax[0].plot(m_sp.index, m_sp, color=BIRU, lw=1.6)
    ax[0].fill_between(m_sp.index, m_sp - s_sp, m_sp + s_sp, color=BIRU, alpha=0.2)
    ax[0].set_xlabel("tick")
    ax[0].set_ylabel("koherensi spasial")
    ax[0].set_ylim(0, 1.02)
    ax[0].set_title("(a) Koherensi lokal")

    ax[1].plot(m_gl.index, m_gl, color=MERAH, lw=1.6)
    ax[1].fill_between(m_gl.index, m_gl - s_gl, m_gl + s_gl, color=MERAH, alpha=0.2)
    ax[1].set_xlabel("tick")
    ax[1].set_ylabel("polarisasi global")
    ax[1].set_ylim(0, 1.02)
    ax[1].set_title("(b) Polarisasi global")

    ax[2].plot(m_r.index, m_r, color=HIJAU, lw=1.6)
    ax[2].fill_between(m_r.index, m_r - s_r, m_r + s_r, color=HIJAU, alpha=0.2)
    ax[2].set_xlabel("tick")
    ax[2].set_ylabel("radius girasi (patch)")
    ax[2].set_title("(c) Ukuran kawanan")
    simpan(fig, "fig01-baseline.png")

    ambang = 0.9 * float(m_sp.iloc[-50:].mean())
    konvergen = int(m_sp[m_sp >= ambang].index[0]) if (m_sp >= ambang).any() else None
    summary["baseline"] = {
        "polarisasi_awal": round(float(m_sp.iloc[0]), 3),
        "waktu_konvergen": konvergen,
        "polarisasi_akhir": round(float(m_sp.iloc[-1]), 3),
        "sd_akhir": round(float(s_sp.iloc[-1]), 3),
        "global_akhir": round(float(m_gl.iloc[-1]), 3),
        "radius_awal": round(float(m_r.iloc[0]), 2),
        "radius_akhir": round(float(m_r.iloc[-1]), 2),
        "nnd_akhir": round(float(g["mean-nnd"].mean().iloc[-1]), 2),
        "neighbors_akhir": round(float(g["mean-neighbors"].mean().iloc[-1]), 1),
        "dist_roost_akhir": round(float(g["mean-dist-roost"].mean().iloc[-1]), 2),
        "n_replikasi": int(df["run-seed"].nunique()),
    }

# ----------------------------------------------------------------------
# 2. Jumlah tetangga topologis
# ----------------------------------------------------------------------
df = baca("02-sweep-k.csv")
if df is not None:
    g = df.groupby("topological-k")["spatial-order"].agg(["mean", "std"])
    fig, ax = plt.subplots(figsize=(5.4, 3.5))
    ax.axvspan(6, 7, color="#f6ad55", alpha=0.25, lw=0,
               label="k empiris Ballerini et al. (6–7)")
    ax.errorbar(g.index, g["mean"], yerr=g["std"], marker="o", ms=4, lw=1.4,
                color=BIRU, capsize=2.5)
    ax.set_xlabel("jumlah tetangga topologis, k")
    ax.set_ylabel("koherensi spasial")
    ax.set_ylim(0, 1.02)
    ax.set_title("Koherensi vs jumlah tetangga topologis")
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")
    simpan(fig, "fig02-sweep-k.png")

    summary["topologis"] = {
        "k1": round(float(g["mean"].loc[1]), 3),
        "k3": round(float(g["mean"].loc[3]), 3) if 3 in g.index else None,
        "k6": round(float(g["mean"].loc[6]), 3) if 6 in g.index else None,
        "k7": round(float(g["mean"].loc[7]), 3) if 7 in g.index else None,
        "k15": round(float(g["mean"].loc[15]), 3) if 15 in g.index else None,
        "k_saturasi": int(g["mean"].idxmax()),
        "rerata_k7_ke_atas": round(float(g["mean"].loc[7:].mean()), 3),
    }

# ----------------------------------------------------------------------
# 3. Derau
# ----------------------------------------------------------------------
df = baca("03-sweep-noise.csv")
if df is not None:
    g = df.groupby("noise-deg")["spatial-order"].agg(["mean", "std"])
    fig, ax = plt.subplots(figsize=(5.4, 3.5))
    ax.errorbar(g.index, g["mean"], yerr=g["std"], marker="o", ms=4, lw=1.4,
                color=MERAH, capsize=2.5)
    ax.set_xlabel("derau, noise-deg (derajat per tick)")
    ax.set_ylabel("koherensi spasial")
    ax.set_ylim(0, 1.02)
    ax.set_title("Koherensi vs derau persepsi/motorik")
    simpan(fig, "fig03-sweep-noise.png")

    turun = g[g["mean"] < 0.85 * g["mean"].loc[0]]
    summary["derau"] = {
        "pada_0": round(float(g["mean"].loc[0]), 3),
        "pada_12": round(float(g["mean"].loc[12]), 3) if 12 in g.index else None,
        "pada_30": round(float(g["mean"].loc[30]), 3),
        "noise_melemah": float(turun.index[0]) if len(turun) else None,
    }

# ----------------------------------------------------------------------
# 4. Bobot alignment
# ----------------------------------------------------------------------
df = baca("04-sweep-alignment.csv")
if df is not None:
    g = df.groupby("weight-alignment")["spatial-order"].agg(["mean", "std"])
    fig, ax = plt.subplots(figsize=(5.4, 3.5))
    ax.errorbar(g.index, g["mean"], yerr=g["std"], marker="o", ms=4, lw=1.4,
                color=HIJAU, capsize=2.5)
    ax.set_xlabel("bobot alignment")
    ax.set_ylabel("koherensi spasial")
    ax.set_ylim(0, 1.02)
    ax.set_title("Pengaruh bobot alignment")
    simpan(fig, "fig04-sweep-alignment.png")
    summary["alignment"] = {
        "pada_0": round(float(g["mean"].loc[0.0]), 3),
        "pada_0_25": round(float(g["mean"].loc[0.25]), 3) if 0.25 in g.index else None,
        "pada_0_5": round(float(g["mean"].loc[0.5]), 3) if 0.5 in g.index else None,
        "pada_1": round(float(g["mean"].loc[1.0]), 3) if 1.0 in g.index else None,
        "pada_3": round(float(g["mean"].loc[3.0]), 3) if 3.0 in g.index else None,
    }

# ----------------------------------------------------------------------
# 5. Populasi
# ----------------------------------------------------------------------
df = baca("05-sweep-populasi.csv")
if df is not None:
    g = df.groupby("population").agg({
        "spatial-order": ["mean", "std"],
        "radius-gyr": "mean",
        "mean-nnd": "mean",
        "mean-neighbors": "mean",
    })
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.1))
    ax[0].errorbar(g.index, g[("spatial-order", "mean")],
                   yerr=g[("spatial-order", "std")], marker="o", ms=4, lw=1.4,
                   color=BIRU, capsize=2.5)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("populasi")
    ax[0].set_ylabel("koherensi spasial")
    ax[0].set_ylim(0, 1.02)
    ax[0].set_title("(a) Koherensi")

    ax[1].plot(g.index, g[("radius-gyr", "mean")], marker="o", ms=4, color=HIJAU)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("populasi")
    ax[1].set_ylabel("radius girasi (patch)")
    ax[1].set_title("(b) Ukuran kawanan")

    ax[2].plot(g.index, g[("mean-nnd", "mean")], marker="o", ms=4, color=MERAH)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("populasi")
    ax[2].set_ylabel("jarak tetangga terdekat")
    ax[2].set_title("(c) Kerapatan")
    simpan(fig, "fig05-sweep-populasi.png")

    summary["populasi"] = {
        "polarisasi": {str(int(k)): round(float(v), 3)
                       for k, v in g[("spatial-order", "mean")].items()},
        "radius": {str(int(k)): round(float(v), 2)
                   for k, v in g[("radius-gyr", "mean")].items()},
        "nnd": {str(int(k)): round(float(v), 2)
                for k, v in g[("mean-nnd", "mean")].items()},
        "neighbors": {str(int(k)): round(float(v), 1)
                      for k, v in g[("mean-neighbors", "mean")].items()},
    }

# ----------------------------------------------------------------------
# 6. Metrik vs topologis
# ----------------------------------------------------------------------
d_met = baca("06-sweep-radius.csv")
d_top = baca("02-sweep-k.csv")
if d_met is not None and d_top is not None:
    gm = d_met.groupby("vision-radius").agg({
        "spatial-order": ["mean", "std"], "mean-neighbors": "mean"})
    gt = d_top.groupby("topological-k")["spatial-order"].agg(["mean", "std"])

    fig, ax = plt.subplots(figsize=(5.8, 3.7))
    ax.errorbar(gm[("mean-neighbors", "mean")], gm[("spatial-order", "mean")],
                yerr=gm[("spatial-order", "std")], marker="s", ms=4, lw=1.4,
                color=MERAH, capsize=2.5, label="metrik (radius bervariasi)")
    ax.errorbar(gt.index, gt["mean"], yerr=gt["std"], marker="o", ms=4, lw=1.4,
                color=BIRU, capsize=2.5, label="aturan topologis (k terdekat)")
    ax.axvspan(6, 7, color="#f6ad55", alpha=0.25, lw=0)
    ax.set_xlabel("rata-rata tetangga (metrik) atau k (topologis)")
    ax.set_ylabel("koherensi spasial")
    ax.set_ylim(0, 1.02)
    ax.set_title("Uji radius metrik dan jumlah tetangga topologis")
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")
    simpan(fig, "fig06-metrik-vs-topologis.png")

    summary["metrik"] = {
        "vision_radius": {str(float(k)): round(float(v), 1)
                          for k, v in gm[("mean-neighbors", "mean")].items()},
        "polarisasi": {str(float(k)): round(float(v), 3)
                       for k, v in gm[("spatial-order", "mean")].items()},
    }

# ----------------------------------------------------------------------
# 7. Predator
# ----------------------------------------------------------------------
df = baca("07-predator.csv")
if df is not None:
    tanpa = df[df["predator?"] == False]      # noqa: E712
    dengan = df[df["predator?"] == True]      # noqa: E712
    pop = sorted(dengan["population"].unique())

    caught = [dengan[dengan["population"] == p]["caught"].mean() for p in pop]
    caught_sd = [dengan[dengan["population"] == p]["caught"].std() for p in pop]
    pol_t = [tanpa[tanpa["population"] == p]["spatial-order"].mean() for p in pop]
    pol_d = [dengan[dengan["population"] == p]["spatial-order"].mean() for p in pop]

    fig, ax = plt.subplots(1, 2, figsize=(9, 3.3))
    ax[0].bar([str(int(p)) for p in pop], caught, yerr=caught_sd, color=MERAH,
              alpha=0.85, capsize=3)
    ax[0].set_xlabel("populasi burung")
    ax[0].set_ylabel("burung tertangkap (250 tick)")
    ax[0].set_title("(a) Jumlah tangkapan")

    x = np.arange(len(pop))
    ax[1].bar(x - 0.2, pol_t, width=0.4, color=BIRU, alpha=0.85, label="tanpa predator")
    ax[1].bar(x + 0.2, pol_d, width=0.4, color=MERAH, alpha=0.85, label="dengan predator")
    ax[1].set_xticks(x, [str(int(p)) for p in pop])
    ax[1].set_xlabel("populasi burung")
    ax[1].set_ylabel("koherensi spasial")
    ax[1].set_ylim(0, 1.02)
    ax[1].set_title("(b) Koherensi kawanan")
    ax[1].legend(frameon=False, fontsize=7.5)
    simpan(fig, "fig07-predator.png")

    summary["predator"] = {
        "tertangkap": {str(int(p)): round(float(c), 2) for p, c in zip(pop, caught)},
        "polarisasi_dengan": {str(int(p)): round(float(v), 3) for p, v in zip(pop, pol_d)},
        "polarisasi_tanpa": {str(int(p)): round(float(v), 3) for p, v in zip(pop, pol_t)},
        "n_replikasi": int(dengan["run-seed"].nunique()),
    }

(OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
print("\nringkasan ditulis ke out/summary.json")
print(json.dumps(summary, indent=2, ensure_ascii=False))
