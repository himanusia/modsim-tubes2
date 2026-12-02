#!/bin/zsh
# Menjalankan seluruh eksperimen BehaviorSpace secara headless.
# Pemakaian: ./experiments/run_all.sh [jumlah-thread]
set -e
cd "$(dirname "$0")/.."

export JAVA_HOME=/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home
NETLOGO="/Applications/NetLogo 7.0.4/netlogo-headless.sh"
THREADS=${1:-6}

run () {
  local name="$1" out="$2"
  echo "== $name -> $out"
  "$NETLOGO" --headless --model murmuration.nlogo \
    --experiment "$name" --table "$out" --threads "$THREADS" 2>&1 | tail -3
  echo "   baris: $(wc -l < "$out")"
}

rm -f out/jejak.csv
run "01 baseline"              out/01-baseline.csv
run "02 sweep-k-topologis"     out/02-sweep-k.csv
run "03 sweep-derau"           out/03-sweep-noise.csv
run "04 sweep-bobot-alignment" out/04-sweep-alignment.csv
run "05 sweep-populasi"        out/05-sweep-populasi.csv
run "05b sweep-populasi-metrik-r4" out/05b-sweep-populasi-metrik-r4.csv
run "06 sweep-radius-pandang"  out/06-sweep-radius.csv
run "07 predator"              out/07-predator.csv
run "08 demo jejak"            out/08-demo.csv
rm -f out/jejak-a.csv out/jejak-b.csv
run "08a video vorteks"          out/08a-demo.csv
run "08b video predator"         out/08b-demo.csv
run "09 uji jalan"             out/09-uji-jalan.csv
echo "SELESAI (uji verifikasi V1-V6: .venv/bin/python analysis/verify.py)"
