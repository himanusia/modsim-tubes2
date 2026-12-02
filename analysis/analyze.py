#!/usr/bin/env python3
"""Mengolah keluaran BehaviorSpace menjadi gambar dan ringkasan angka.

Ukuran koherensi utama adalah **spatial-order**: rata-rata, atas semua burung,
dari seberapa searah burung itu dengan burung-burung lain dalam radius ukur
TETAP 8 patch (measure-radius di model). Radius ini tidak ikut berubah dengan
slider vision-radius maupun aturan interaksi, sehingga adil untuk
membandingkan aturan metrik dan topologis.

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
    ax[0].set_title("(a) Koherensi spasial")

    ax[1].plot(m_gl.index, m_gl, color=MERAH, lw=1.6)
    ax[1].fill_between(m_gl.index, m_gl - s_gl, m_gl + s_gl, color=MERAH, alpha=0.2)
    ax[1].set_xlabel("tick")
    ax[1].set_ylabel("polarisasi global")
    ax[1].set_ylim(0, 1.02)
    ax[1].set_title("(b) Polarisasi global (vorteks)")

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

    n_k = int(df.groupby("topological-k")["run-seed"].nunique().min())
    summary["topologis"] = {
        "per_k": {str(int(k)): round(float(v), 3) for k, v in g["mean"].items()},
        "sd_tipikal": round(float(g["std"].median()), 3),
        "se_tipikal": round(float(g["std"].median() / np.sqrt(n_k)), 3),
        "k5": round(float(g["mean"].loc[5]), 3),
        "k14": round(float(g["mean"].loc[14]), 3),
        "rerata_k5_ke_atas": round(float(g["mean"].loc[5:].mean()), 3),
        "min_k5_ke_atas": round(float(g["mean"].loc[5:].min()), 3),
        "max_k5_ke_atas": round(float(g["mean"].loc[5:].max()), 3),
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

    # Ambang statistik: tingkat derau pertama yang rata-ratanya lebih rendah
    # dari dataran (derau 0-10) lebih dari 2 galat baku.
    n_r = int(df.groupby("noise-deg")["run-seed"].nunique().min())
    datar = g.loc[:10]
    se = float(datar["std"].mean()) / np.sqrt(n_r)
    batas = float(datar["mean"].mean()) - 2 * se
    turun = g[(g.index > 10) & (g["mean"] < batas)]
    summary["derau"] = {
        "datar": round(float(datar["mean"].mean()), 3),
        "pada_15": round(float(g["mean"].loc[15]), 3),
        "pada_20": round(float(g["mean"].loc[20]), 3),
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
# 5. Populasi: aturan topologis vs metrik
# ----------------------------------------------------------------------
df = baca("05-sweep-populasi.csv")
df_r4 = baca("05b-sweep-populasi-metrik-r4.csv")
if df is not None:
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.1))
    summary["populasi"] = {}
    arm = [("topologis", df[df["topological-neighbors?"] == True], BIRU, "topologis (k = 7)", "o"),   # noqa: E712
           ("metrik", df[df["topological-neighbors?"] == False], MERAH, "metrik (radius 8)", "s")]  # noqa: E712
    if df_r4 is not None:
        arm.append(("metrik_r4", df_r4, "#dd6b20", "metrik (radius 4)", "^"))
    for nama, sub, warna, label, mk in arm:
        g = sub.groupby("population").agg({
            "spatial-order": ["mean", "std"], "radius-gyr": "mean",
            "mean-nnd": "mean", "mean-interacting": "mean"})
        ax[0].errorbar(g.index, g[("spatial-order", "mean")],
                       yerr=g[("spatial-order", "std")], marker=mk, ms=4, lw=1.4,
                       color=warna, capsize=2.5, label=label)
        ax[1].plot(g.index, g[("mean-interacting", "mean")], marker=mk, ms=4,
                   color=warna, label=label)
        ax[2].plot(g.index, g[("mean-nnd", "mean")], marker=mk, ms=4, color=warna,
                   label=label)
        ko = g[("spatial-order", "mean")]
        it = g[("mean-interacting", "mean")]
        summary["populasi"][nama] = {
            "koherensi": {str(int(k)): round(float(v), 3) for k, v in ko.items()},
            "sd": {str(int(k)): round(float(v), 3)
                   for k, v in g[("spatial-order", "std")].items()},
            "tetangga_dipakai": {str(int(k)): round(float(v), 1) for k, v in it.items()},
            "radius": {str(int(k)): round(float(v), 2)
                       for k, v in g[("radius-gyr", "mean")].items()},
            "nnd": {str(int(k)): round(float(v), 2)
                    for k, v in g[("mean-nnd", "mean")].items()},
            "rentang_koherensi": round(float(ko.max() - ko.min()), 3),
            "rasio_tetangga": round(float(it.max() / max(it.min(), 1e-9)), 1),
        }
    from matplotlib.ticker import NullFormatter, NullLocator, ScalarFormatter
    for a in ax:
        a.set_xscale("log")
        a.set_xticks([50, 100, 200, 300, 500, 800])
        a.xaxis.set_major_formatter(ScalarFormatter())
        a.xaxis.set_minor_locator(NullLocator())
        a.xaxis.set_minor_formatter(NullFormatter())
        a.set_xlabel("populasi")
    ax[0].set_ylabel("koherensi spasial")
    ax[0].set_ylim(0, 1.02)
    ax[0].set_title("(a) Koherensi")
    ax[0].legend(frameon=False, fontsize=7.5, loc="lower left")
    ax[1].set_yscale("log")
    ax[1].set_yticks([5, 7, 10, 20, 40, 80])
    ax[1].yaxis.set_major_formatter(ScalarFormatter())
    ax[1].yaxis.set_minor_formatter(NullFormatter())
    ax[1].set_ylabel("tetangga yang dipakai")
    ax[1].set_title("(b) Jumlah tetangga interaksi")
    ax[2].set_ylabel("jarak tetangga terdekat")
    ax[2].set_title("(c) Kerapatan")
    simpan(fig, "fig05-sweep-populasi.png")

# ----------------------------------------------------------------------
# 6. Metrik vs topologis pada jumlah tetangga setara
# ----------------------------------------------------------------------
d_met = baca("06-sweep-radius.csv")
d_top = baca("02-sweep-k.csv")
if d_met is not None and d_top is not None:
    gm = d_met.groupby("vision-radius").agg({
        "spatial-order": ["mean", "std"], "mean-interacting": "mean"})
    gt = d_top.groupby("topological-k").agg({
        "spatial-order": ["mean", "std"], "mean-interacting": "mean"})

    fig, ax = plt.subplots(figsize=(5.8, 3.7))
    ax.errorbar(gm[("mean-interacting", "mean")], gm[("spatial-order", "mean")],
                yerr=gm[("spatial-order", "std")], marker="s", ms=4, lw=1.4,
                color=MERAH, capsize=2.5, label="aturan metrik (vision-radius 2–15)")
    ax.errorbar(gt[("mean-interacting", "mean")], gt[("spatial-order", "mean")],
                yerr=gt[("spatial-order", "std")], marker="o", ms=4, lw=1.4,
                color=BIRU, capsize=2.5, label="aturan topologis (k 1–15)")
    ax.axvspan(6, 7, color="#f6ad55", alpha=0.25, lw=0)
    ax.set_xscale("log")
    ax.set_xlabel("jumlah tetangga yang benar-benar dipakai (skala log)")
    ax.set_ylabel("koherensi spasial (radius ukur 8)")
    ax.set_ylim(0, 1.02)
    ax.set_title("Metrik vs topologis")
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")
    simpan(fig, "fig06-metrik-vs-topologis.png")

    ko = gm[("spatial-order", "mean")]
    summary["metrik"] = {
        "tetangga": {f"{k:g}": round(float(v), 1)
                     for k, v in gm[("mean-interacting", "mean")].items()},
        "koherensi": {f"{k:g}": round(float(v), 3) for k, v in ko.items()},
        "maks": round(float(ko.max()), 3),
        "radius_maks": float(ko.idxmax()),
        "rentang_r3_ke_atas": [round(float(ko.loc[3:].min()), 3),
                               round(float(ko.loc[3:].max()), 3)],
    }

# ----------------------------------------------------------------------
# 7. Predator (direkam tiap tick)
# ----------------------------------------------------------------------
df = baca("07-predator.csv")
d_pop = baca("05-sweep-populasi.csv")
if df is not None:
    akhir = df[df["[step]"] == df["[step]"].max()]
    tanpa = akhir[akhir["predator?"] == False]      # noqa: E712
    dengan = akhir[akhir["predator?"] == True]      # noqa: E712
    pop = sorted(dengan["population"].unique())

    caught = np.array([dengan[dengan["population"] == p]["caught"].mean() for p in pop])
    caught_sd = np.array([dengan[dengan["population"] == p]["caught"].std() for p in pop])
    prop = caught / np.array(pop)

    # deret waktu koherensi: dengan - tanpa predator, per populasi.
    # spatial-order diperbarui tiap 5 tick, jadi hanya tick kelipatan 5 dipakai.
    ts = df[df["[step]"] % 5 == 0]
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.3))
    b = ax[0].bar([str(int(p)) for p in pop], prop * 100, yerr=caught_sd / np.array(pop) * 100,
                  color=MERAH, alpha=0.85, capsize=3)
    for rect, c in zip(b, caught):
        ax[0].text(rect.get_x() + rect.get_width() * 0.04, rect.get_height() / 2,
                   f"{c:.0f} ekor", ha="left", va="center", fontsize=7.5, color="white")
    ax[0].set_xlabel("populasi burung")
    ax[0].set_ylabel("% populasi tertangkap (250 tick)")
    ax[0].set_title("(a) Efek pengenceran")

    warna = {100: HIJAU, 300: BIRU, 600: UNGU}
    selisih = {}
    for p in pop:
        mt = ts[(ts["predator?"] == False) & (ts["population"] == p)].groupby("[step]")["spatial-order"].mean()  # noqa: E712
        md = ts[(ts["predator?"] == True) & (ts["population"] == p)].groupby("[step]")["spatial-order"].mean()   # noqa: E712
        ds = (md - mt).loc[50:]
        selisih[p] = ds
        ax[1].plot(ds.index, ds, color=warna.get(int(p), "k"), lw=1.3, label=f"N = {int(p)}")
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].set_xlabel("tick")
    ax[1].set_ylabel("Δ koherensi (dengan − tanpa)")
    ax[1].set_title("(b) Selisih koherensi per tick")
    ax[1].legend(frameon=False, fontsize=7.5)

    # koreksi faktor pengganggu: kawanan yang diserang kehilangan burung,
    # dan kawanan kecil memang lebih koheren. Bandingkan koherensi akhir
    # dengan koherensi tanpa predator pada UKURAN KAWANAN YANG SAMA
    # (interpolasi log dari sweep populasi topologis).
    koreksi = {}
    if d_pop is not None:
        ref = d_pop[d_pop["topological-neighbors?"] == True].groupby("population")["spatial-order"].mean()  # noqa: E712
        for p in pop:
            sub = dengan[dengan["population"] == p]
            harap = np.interp(np.log(sub["count birds"]), np.log(ref.index.values), ref.values)
            beda = sub["spatial-order"] - harap
            koreksi[p] = float(beda.mean())
            koreksi_se = koreksi.setdefault("_se", {})
            koreksi_se[p] = float(beda.std() / np.sqrt(len(beda)))
        se_k = koreksi.pop("_se")
        x = np.arange(len(pop))
        ax[2].bar(x, [koreksi[p] for p in pop], yerr=[se_k[p] for p in pop],
                  color=UNGU, alpha=0.85, capsize=3)
        ax[2].axhline(0, color="k", lw=0.8)
        ax[2].set_xticks(x, [str(int(p)) for p in pop])
        ax[2].set_xlabel("populasi awal")
        ax[2].set_ylabel("Δ koherensi terkoreksi ukuran")
        ax[2].set_title("(c) Dibanding kawanan tanpa\npredator berukuran sama")
    simpan(fig, "fig07-predator.png")

    summary["predator"] = {
        "tertangkap": {str(int(p)): round(float(c), 2) for p, c in zip(pop, caught)},
        "persen": {str(int(p)): round(float(v) * 100, 1) for p, v in zip(pop, prop)},
        "sisa": {str(int(p)): round(float(dengan[dengan["population"] == p]["count birds"].mean()), 1)
                 for p in pop},
        "koherensi_dengan": {str(int(p)): round(float(dengan[dengan["population"] == p]["spatial-order"].mean()), 3)
                             for p in pop},
        "koherensi_tanpa": {str(int(p)): round(float(tanpa[tanpa["population"] == p]["spatial-order"].mean()), 3)
                            for p in pop},
        "selisih_rerata_t50_250": {str(int(p)): round(float(s.mean()), 3) for p, s in selisih.items()},
        "persen_tick_lebih_rendah": {str(int(p)): round(float((s < 0).mean() * 100), 0)
                                     for p, s in selisih.items()},
        "selisih_terkoreksi": {str(int(p)): round(v, 3) for p, v in koreksi.items()},
        "selisih_terkoreksi_se": {str(int(p)): round(v, 3) for p, v in se_k.items()} if koreksi else {},
        "n_replikasi": int(dengan["run-seed"].nunique()),
    }

# ----------------------------------------------------------------------
# 8. Memecah dan menyatu: jumlah sub-kawanan dari jejak posisi (demo 600 burung)
# ----------------------------------------------------------------------
JEJAK = OUT / "jejak.csv"
if JEJAK.exists():
    jj = pd.read_csv(JEJAK, low_memory=False)
    for kol in ["tick", "x", "y"]:
        jj[kol] = pd.to_numeric(jj[kol], errors="coerce")
    # baris terakhir bisa terpotong karena berkas jejak ditutup saat run berhenti
    jj = jj.dropna(subset=["tick", "x", "y", "jenis"])
    jb = jj[jj["jenis"] == "burung"]
    AMBANG_JARAK = 3.0      # patch; sekitar 1,7 x NND baseline
    MIN_ANGGOTA = 30        # sub-kawanan dihitung bila >= 5% dari 600 burung

    def kelompok(xy):
        n = len(xy)
        dd = ((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1) < AMBANG_JARAK ** 2
        label = -np.ones(n, dtype=int)
        c = 0
        for i in range(n):
            if label[i] >= 0:
                continue
            tumpuk = [i]
            label[i] = c
            while tumpuk:
                j = tumpuk.pop()
                for k in np.nonzero(dd[j] & (label < 0))[0]:
                    label[k] = c
                    tumpuk.append(k)
            c += 1
        ukuran = np.bincount(label)
        return int((ukuran >= MIN_ANGGOTA).sum())

    ticks = sorted(jb["tick"].unique())
    nk = pd.Series({t: kelompok(jb[jb["tick"] == t][["x", "y"]].to_numpy()) for t in ticks})
    # peristiwa pecah/satu dihitung setelah dihaluskan (median 5 tick)
    halus = nk.rolling(5, center=True, min_periods=1).median().round().astype(int)
    pecah = int(((halus.diff() > 0)).sum())
    satu = int(((halus.diff() < 0)).sum())

    fig, ax = plt.subplots(figsize=(7.5, 2.8))
    ax.step(nk.index, nk, where="mid", color="#999", lw=0.7, label="per tick")
    ax.step(halus.index, halus, where="mid", color=BIRU, lw=1.5, label="median 5 tick")
    ax.set_xlabel("tick")
    ax.set_ylabel("jumlah sub-kawanan")
    ax.set_yticks(range(0, int(nk.max()) + 2))
    ax.set_title("Kawanan memecah dan menyatu (demo 600 burung, predator aktif)")
    ax.legend(frameon=False, fontsize=7.5)
    simpan(fig, "fig09-sub-kawanan.png")

    summary["pecah_satu"] = {
        "ambang_jarak": AMBANG_JARAK,
        "min_anggota": MIN_ANGGOTA,
        "maks_sub_kawanan": int(halus.max()),
        "persen_tick_terpecah": round(float((halus >= 2).mean() * 100), 1),
        "peristiwa_pecah": pecah,
        "peristiwa_menyatu": satu,
        "n_tick": len(ticks),
    }

(OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
print("\nringkasan ditulis ke out/summary.json")
print(json.dumps(summary, indent=2, ensure_ascii=False))
