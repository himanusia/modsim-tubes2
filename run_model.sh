#!/bin/zsh
# Bukti cepat bahwa model jalan: setup + 150 tick dengan parameter default.
# Pemakaian: ./run_model.sh
set -e
cd "$(dirname "$0")"

export JAVA_HOME=/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home
NETLOGO="/Applications/NetLogo 7.0.4/netlogo-headless.sh"
OUT="out/09-uji-jalan.csv"

mkdir -p out
rm -f "$OUT"

echo "menjalankan model: setup + 150 tick (300 burung, mode topologis k=7)"
"$NETLOGO" --headless --model murmuration.nlogo --experiment "09 uji jalan" --table "$OUT"

.venv/bin/python - "$OUT" <<'PY'
import sys
import pandas as pd

df = pd.read_csv(sys.argv[1], skiprows=6)
awal, tengah, akhir = df.iloc[0], df.iloc[len(df) // 2], df.iloc[-1]
print()
print(f"tick akhir          : {int(akhir['[step]'])}")
print(f"jumlah burung       : {int(akhir['count birds'])}  (harus 300)")
print(f"koherensi spasial   : {awal['spatial-order']:.3f} -> {akhir['spatial-order']:.3f}")
print(f"polarisasi global   : {akhir['order-parameter']:.3f}")
print(f"jarak tetangga (NND): {akhir['mean-nnd']:.2f} patch")
print(f"radius girasi       : {akhir['radius-gyr']:.1f} patch")
assert int(akhir["[step]"]) == 150, "tick tidak sampai 150 — go berhenti/error"
assert int(akhir["count birds"]) == 300, "populasi berubah padahal predator mati"
assert akhir["spatial-order"] > awal["spatial-order"] + 0.2, "kawanan tidak mengatur diri"
print("\nHASIL: model jalan dan kawanan terbentuk.")
PY
