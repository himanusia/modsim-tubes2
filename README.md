# Tugas Besar II — Pemodelan dan Simulasi

Simulasi berbasis agen (ABS) untuk *murmuration* burung bintang, dibuat dengan
NetLogo. Model mereproduksi fenomena pada video acuan Tugas Besar II: kawanan
koheren tanpa pemimpin, berputar di atas roost, memecah lalu menyatu kembali,
dan *flash expansion* saat diserang predator.

## Isi

| Berkas | Keterangan |
|---|---|
| `murmuration.nlogo` | model NetLogo (kode + antarmuka + 18 eksperimen BehaviorSpace) |
| `murmuration-code.txt` | sumber kode yang disusun menjadi `.nlogo` |
| `report/laporan.pdf` | laporan tugas besar (PDF) |
| `report/laporan.docx` | versi Word |
| `out/murmuration-demo.mp4` | video demo hasil simulasi |
| `figures/*.png` | gambar untuk laporan |
| `out/*.csv` | keluaran mentah BehaviorSpace |
| `analysis/*.py` | penyusun model, pengolah data, renderer video |
| `experiments/run_all.sh` | menjalankan seluruh eksperimen headless |

## Menjalankan model

Buka `murmuration.nlogo` di NetLogo 7.0.4 (versi yang dipakai untuk menguji
model), lalu tekan **SETUP** dan **GO**.

Kontrol utama:

- `population` — jumlah burung
- `topological-neighbors?` — ON: interaksi topologis (k tetangga terdekat),
  OFF: interaksi metrik (radius `vision-radius`)
- `topological-k` — jumlah tetangga pada mode topologis
- `noise-deg` — derau arah terbang per tick
- `predator?` — mengaktifkan elang
- `run-seed` — benih acak agar hasil dapat diulang

## Menjalankan eksperimen headless

```bash
export JAVA_HOME=/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home
"/Applications/NetLogo 7.0.4/netlogo-headless.sh" --headless \
  --model murmuration.nlogo --experiment "02 sweep-k-topologis" \
  --table out/02-sweep-k.csv --threads 6
```

Atau sekaligus:

```bash
./experiments/run_all.sh 6
.venv/bin/python analysis/verify.py   # uji verifikasi V1–V6
./analysis/make_demo.sh               # video demo, potret, dan GIF dari run 08a/08b
```

## Mengolah hasil

```bash
python3 -m venv .venv && uv pip install --python .venv/bin/python pandas matplotlib numpy
.venv/bin/python analysis/analyze.py        # gambar + out/summary.json
.venv/bin/python analysis/render_video.py   # video demo dari jejak posisi
.venv/bin/python report/build_report.py     # laporan PDF/DOCX
```

## Metrik

- **koherensi spasial** (`spatial-order`) — rata-rata keselarasan arah burung
  dengan burung lain dalam radius ukur tetap 8 patch (`measure-radius`).
  Nilainya menggambarkan keselarasan lokal pada skala radius itu. Radius ukur
  tidak ikut berubah dalam eksperimen radius pandang, jadi skor antar-radius
  dapat dibandingkan langsung. Skor ini bukan ukuran langsung ukuran kawanan
  fisik.
- **tetangga interaksi** (`mean-interacting`) — rata-rata jumlah tetangga yang
  benar-benar dipakai aturan interaksi (k pada mode topologis).
- **polarisasi global** (`order-parameter`) — |rata-rata vektor arah| seluruh
  kawanan; rendah ketika kawanan berputar (vorteks).
- **jarak tetangga terdekat** (`mean-nnd`) dan **radius girasi** (`radius-gyr`).

## Referensi

- Reynolds (1987), *Flocks, herds and schools*.
- Ballerini et al. (2008), *Interaction ruling animal collective behavior
  depends on topological rather than metric distance*, PNAS 105(4).
- Cavagna et al. (2010), *Scale-free correlations in starling flocks*, PNAS 107(26).
