#!/usr/bin/env python3
"""Uji verifikasi model: menjalankan eksperimen V1-V5 dan memeriksa hasilnya.

Setiap uji memeriksa satu perilaku yang harus dipenuhi oleh aturan model,
sehingga kesalahan pada aturan (bukan hanya pada tampilan) langsung terlihat.

Pemakaian: python analysis/verify.py [--existing]
Gunakan --existing jika tabel V1–V5 sudah diekspor dari BehaviorSpace.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--existing", action="store_true")
args = parser.parse_args()
NETLOGO = "/Applications/NetLogo 7.0.4/netlogo-headless.sh"
ENV = {**os.environ,
       "JAVA_HOME": "/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"}

UJI = {
    "V1": "V1 burung tunggal",
    "V2": "V2 dua burung berpisah",
    "V3": "V3 dua burung sejajar",
    "V4": "V4 jumlah burung tetap",
    "V5": "V5 predator menangkap",
}


def jalankan(nama, keluar):
    if not args.existing:
        subprocess.run([NETLOGO, "--headless", "--model", "murmuration.nlogo",
                        "--experiment", nama, "--table", str(keluar)],
                       cwd=ROOT, env=ENV, check=True,
                       capture_output=True, text=True, timeout=600)
    return pd.read_csv(keluar, skiprows=6)


hasil = []


def periksa(uji, lulus, pesan):
    hasil.append((uji, bool(lulus), pesan))
    print(("LULUS  " if lulus else "GAGAL  ") + f"{uji}: {pesan}")


# ---------------- V1: satu burung terbang lurus ----------------
df = jalankan(UJI["V1"], OUT / "verify-v1.csv")
awal, akhir = df.iloc[0], df.iloc[-1]
kol_h = [c for c in df.columns if "heading" in c][0]
kol_y = [c for c in df.columns if "ycor" in c][0]
dh = abs((akhir[kol_h] - awal[kol_h] + 180) % 360 - 180)
periksa("V1", dh < 1e-6 and abs(akhir[kol_y] - awal[kol_y]) < 1e-6,
        f"arah berubah {dh:.4f}°, ordinat berubah {abs(akhir[kol_y]-awal[kol_y]):.4f} "
        f"(seharusnya 0)")

# ---------------- V2: dua burung berdekatan saling menjauh ----------------
df = jalankan(UJI["V2"], OUT / "verify-v2.csv")
nnd = df["mean-nnd"]
periksa("V2", bool(nnd.iloc[-1] > nnd.iloc[0] and nnd.iloc[-1] >= 2.5),
        f"NND {nnd.iloc[0]:.2f} -> {nnd.iloc[-1]:.2f} patch "
        f"(separation-radius 2,5)")

# ---------------- V3: dua burung menyelaraskan arah ----------------
df = jalankan(UJI["V3"], OUT / "verify-v3.csv")
kh0 = df["[heading] of bird 0"]
kh1 = df["[heading] of bird 1"]
selisih = lambda a, b: abs((a - b + 180) % 360 - 180)
awal = selisih(kh0.iloc[0], kh1.iloc[0])
akhir = selisih(kh0.iloc[-1], kh1.iloc[-1])
periksa("V3", akhir < 2 and awal > 10,
        f"beda arah {awal:.1f}° -> {akhir:.1f}° (seharusnya menyusut ke 0)")

# ---------------- V4: jumlah burung tetap tanpa predator ----------------
df = jalankan(UJI["V4"], OUT / "verify-v4.csv")
kol_n = [c for c in df.columns if c.startswith("count")][0]
periksa("V4", int(df[kol_n].iloc[-1]) == 300,
        f"jumlah burung {int(df[kol_n].iloc[-1])} (populasi 300)")

# ---------------- V5: predator menangkap, populasi berkurang ----------------
df = jalankan(UJI["V5"], OUT / "verify-v5.csv")
n_akhir = int(df[kol_n].iloc[-1])
tertangkap = float(df["caught"].iloc[-1])
periksa("V5", tertangkap >= 1 and abs((50 - tertangkap) - n_akhir) < 1e-6,
        f"tertangkap {tertangkap:.0f}, sisa {n_akhir} dari 50")

# ---------------- V6: tidak ada NaN ----------------
na = 0
for f in OUT.glob("0*.csv"):
    d = pd.read_csv(f, skiprows=6)
    na += int(d.select_dtypes("number").isna().sum().sum())
periksa("V6", na == 0, f"{na} sel NaN pada seluruh keluaran eksperimen")

(OUT / "verify-summary.json").write_text(json.dumps(
    [{"uji": u, "lulus": bool(l), "pesan": p} for u, l, p in hasil],
    indent=2, ensure_ascii=False), encoding="utf-8")

gagal = [h for h in hasil if not h[1]]
print()
print(f"{len(hasil) - len(gagal)}/{len(hasil)} uji lulus")
sys.exit(1 if gagal else 0)
