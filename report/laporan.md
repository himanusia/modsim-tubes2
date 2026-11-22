---
title: "Simulasi Berbasis Agen untuk Murmuration Burung Bintang dengan Aturan Interaksi Topologis"
subtitle: "Tugas Besar II — Pemodelan dan Simulasi"
author: "Ahmad Ibrahim"
date: "20 November 2026"
lang: id
---

# Abstrak

Murmuration — ribuan jalak (starling) yang terbang sebagai satu kawanan koheren tanpa
pemimpin — adalah contoh klasik perilaku emergent yang hanya dapat dijelaskan melalui
interaksi lokal antar individu. Laporan ini membangun model simulasi berbasis agen di
NetLogo yang mereproduksi fenomena pada video acuan Tugas Besar II. Setiap burung
mengikuti tiga aturan lokal (separation, alignment, cohesion) ditambah tarikan ke
roost, dan dapat berinteraksi secara **metrik** (semua tetangga dalam radius) atau
**topologis** (k tetangga terdekat). Model diverifikasi dengan uji perilaku satuan
dan divalidasi secara kualitatif terhadap video serta kuantitatif terhadap temuan
Ballerini et al. (2008). Hasil eksperimen BehaviorSpace menunjukkan bahwa koherensi
lokal kawanan naik dari 0,164 menjadi
0,773 dalam 110 tick, bahwa aturan
topologis dengan k sekitar 6–7 sudah cukup mencapai koherensi tersebut, dan bahwa
aturan metrik sangat bergantung pada kerapatan sedangkan aturan topologis tidak.
Kawanan berbentuk vorteks yang berputar mengelilingi roost; polarisasi globalnya
rendah (0,522) justru karena burung di sisi berlawanan terbang ke
arah berlawanan. Predator menurunkan koherensi sesaat, dan jumlah burung yang
tertangkap tidak naik sebanding dengan populasi — tanda *confusion effect*.

**Kata kunci:** simulasi berbasis agen, NetLogo, murmuration, boids, interaksi topologis

# Pendahuluan

## Latar belakang

Pada video acuan Tugas Besar II terlihat ribuan burung bergerak serempak: kawanan
memanjang, memutar, memecah menjadi dua, lalu menyatu kembali tanpa pernah bertabrakan.
Tidak ada burung yang memimpin. Setiap individu hanya melihat beberapa tetangga di
sekitarnya, namun dari interaksi lokal itu muncul pola global yang rapi.

Fenomena seperti ini tidak dapat dijelaskan dengan model agregat sederhana, karena
sifat pentingnya justru ada pada hubungan antar individu. Simulasi berbasis agen
(ABS) adalah pendekatan yang tepat: perilaku sistem dibangun dari bawah dengan
mendefinisikan agen, keadaan, dan aturan lokalnya, lalu mengamati pola makro yang
muncul.

## Rumusan masalah

1. Aturan lokal minimum apa yang cukup menghasilkan kawanan burung yang koheren?
2. Apakah interaksi topologis (k tetangga terdekat) lebih tahan terhadap perubahan
   kerapatan dibanding interaksi metrik (radius tetap)?
3. Bagaimana derau, bobot alignment, ukuran populasi, dan keberadaan predator
   memengaruhi koherensi kawanan?

## Tujuan

1. Membangun model ABS murmuration di NetLogo beserta antarmuka yang dapat
   dijalankan dan diubah parameternya.
2. Menguji pengaruh parameter terhadap metrik koherensi kawanan secara sistematis
   dengan BehaviorSpace.
3. Membandingkan aturan interaksi metrik dan topologis, lalu mengaitkan hasilnya
   dengan temuan empiris pada jalak.

## Batasan masalah

Model bekerja pada bidang dua dimensi (pandangan dari atas), tidak memodelkan
aerodinamika sayap, spesies burung selain jalak, maupun lanskap sekitar roost.
Predator dimodelkan sebagai satu agen pemangsa sederhana tanpa manuver aerobatik.

# Landasan teori

## Simulasi berbasis agen

ABS memodelkan sistem sebagai kumpulan agen otonom yang memiliki keadaan, aturan
perilaku, dan lingkungan. Perilaku sistem muncul dari interaksi agen (*emergence*),
bukan dari persamaan global. Tiga komponen yang harus didefinisikan: entitas dan
keadaannya, aturan perilaku, serta lingkungan dan mekanisme interaksi.

## Model boids Reynolds

Reynolds (1987) merumuskan tiga aturan lokal yang menghasilkan gerak kawanan:

- **Separation** — menghindari tetangga yang terlalu dekat.
- **Alignment** — menyelaraskan arah dengan rata-rata arah tetangga.
- **Cohesion** — bergerak menuju pusat massa tetangga.

Model ini menjadi dasar hampir semua simulasi flocking, termasuk model *Flocking*
bawaan NetLogo.

## Murmuration jalak dan interaksi topologis

Ballerini et al. (2008) mengukur posisi tiga dimensi jalak di lapangan dan
menemukan bahwa jumlah tetangga yang menentukan arah terbang relatif konstan
(6–7 ekor), berapa pun kerapatan kawanan. Artinya burung berinteraksi secara
**topologis**, bukan **metrik**: yang penting adalah "berapa tetangga terdekat",
bukan "siapa saja yang berada dalam radius tertentu". Cavagna et al. (2010) kemudian
menunjukkan bahwa korelasi kecepatan dalam kawanan jalak bersifat *scale-free*,
konsisten dengan interaksi topologis tersebut.

## Metrik koherensi

Empat besaran dipakai untuk mengukur kawanan:

- **Koherensi spasial** $\varphi_s$ — untuk setiap burung dihitung seberapa searah
  burung itu dengan burung-burung lain dalam radius pandangnya, lalu dirata-ratakan
  atas seluruh burung. Ukuran ini **tidak bergantung pada aturan interaksi** yang
  dipakai, sehingga adil untuk membandingkan aturan metrik dan topologis.
- **Polarisasi global** $\varphi = \frac{1}{N}\left|\sum_i \hat{v}_i\right|$, dengan
  $\hat{v}_i$ vektor arah satuan burung ke-$i$. Nilai 1 berarti semua burung terbang
  searah. Pada kawanan yang berputar mengelilingi roost, nilai ini rendah meskipun
  kawanan sangat teratur — burung di sisi berlawanan memang terbang ke arah
  berlawanan.
- **Jarak tetangga terdekat** (nearest-neighbour distance, NND) sebagai ukuran
  kerapatan lokal.
- **Radius girasi** $R_g = \sqrt{\frac{1}{N}\sum_i \lVert \mathbf{r}_i - \bar{\mathbf{r}}\rVert^2}$
  sebagai ukuran sebaran kawanan.

# Metodologi

## Entitas dan lingkungan

| Entitas | Jumlah | Keadaan | Perilaku |
|---|---|---|---|
| Burung (`birds`) | `population` (20–1000) | posisi, arah terbang | aturan lokal boids + roost |
| Elang (`falcons`) | 0 atau 1 | posisi, arah terbang | mengejar burung terdekat |
| Roost | 1 titik | posisi (0,0) | tarikan pasif |
| Dunia | 101 × 101 patch | — | pagar lunak pada radius 42 |

: Entitas, keadaan, dan perilaku dalam model.

Waktu diskret: satu tick = satu langkah keputusan dan gerak semua agen.

## Aturan perilaku

Setiap burung menghitung empat vektor kecenderungan, lalu menjumlahkannya dengan bobot:

$$
\mathbf{v} = w_s\, m_s\, \hat{\mathbf{s}} + w_a\, \hat{\mathbf{a}} + w_c\, \hat{\mathbf{c}} + w_r\, \hat{\mathbf{r}}
$$

dengan $\hat{\mathbf{s}}$ arah menjauh dari tetangga yang terlalu dekat,
$\hat{\mathbf{a}}$ rata-rata arah tetangga, $\hat{\mathbf{c}}$ arah menuju pusat massa
tetangga, dan $\hat{\mathbf{r}}$ arah menuju roost. Faktor kerumunan

$$
m_s = 1 + 2\cdot\frac{1}{|\mathcal{C}_i|}\sum_{j \in \mathcal{C}_i} \frac{r_s - d_{ij}}{r_s},
\quad \mathcal{C}_i = \{j \in \mathcal{N}_i : d_{ij} < r_s\}
$$

membuat gaya pisah selalu aktif dan menguat ketika tetangga makin rapat, sehingga
kawanan tidak pernah mengempis menjadi satu titik. Arah terbang baru dibatasi
perubahan maksimumnya sebesar `max-turn` derajat per tick, kemudian ditambah derau
acak seragam pada selang $[-\text{noise},\ \text{noise}]$, dan burung bergerak maju
sejauh `speed-birds` patch.

Pemilihan tetangga $\mathcal{N}_i$ mengikuti switch `topological-neighbors?`:

- **metrik** — semua burung lain dalam radius `vision-radius`;
- **topologis** — `topological-k` burung terdekat (`min-n-of`), dengan batas
  pencarian `interaction-radius` demi efisiensi komputasi.

Saat `predator?` menyala, burung yang berjarak kurang dari `fear-radius` dari elang
menambahkan vektor menjauh berbobot `weight-fear` dan cohesion-nya dilemahkan,
sehingga kawanan memecah sesaat (*flash expansion*) lalu menyatu kembali.

## Parameter

| Parameter | Arti | Nilai default | Rentang |
|---|---|---|---|
| `population` | jumlah burung | 300 | 20–1000 |
| `vision-radius` | radius pandang (mode metrik) | 8 | 1–15 |
| `topological-k` | jumlah tetangga (mode topologis) | 7 | 1–15 |
| `interaction-radius` | batas pencarian tetangga | 15 | 3–25 |
| `separation-radius` | jarak mulai menjauh | 2.5 | 0.5–6 |
| `weight-separation` | bobot separation | 1.5 | 0–3 |
| `weight-alignment` | bobot alignment | 1 | 0–3 |
| `weight-cohesion` | bobot cohesion | 0.5 | 0–3 |
| `weight-roost` | bobot tarikan roost | 0.5 | 0–2 |
| `noise-deg` | derau arah per tick | 5 | 0–30 |
| `speed-birds` | kecepatan burung | 0.5 | 0.1–1.5 |
| `max-turn` | batas belok per tick | 20 | 1–45 |
| `fear-radius` | radius panik terhadap elang | 6 | 0–20 |
| `weight-fear` | bobot menjauh dari elang | 3 | 0–10 |
| `falcon-speed` | kecepatan elang | 0.7 | 0.1–2 |
| `catch-radius` | jarak tangkap elang | 0.6 | 0.1–3 |
| `run-seed` | benih bilangan acak | 42 | 1–1000 |

: Parameter model, nilai default, dan rentang yang diizinkan.

## Rancangan eksperimen

Delapan eksperimen BehaviorSpace dijalankan headless dengan 10 benih
acak berbeda per konfigurasi pada eksperimen utama (6 benih untuk sweep yang berat):

| Eksperimen | Yang divariasikan | Metrik |
|---|---|---|
| 01 baseline | — | semua metrik per tick |
| 02 sweep-k | `topological-k` 1–15 | koherensi, NND, radius |
| 03 sweep-derau | `noise-deg` 0–30 | koherensi |
| 04 sweep-alignment | `weight-alignment` 0–3 | koherensi |
| 05 sweep-populasi | `population` 50–800 | koherensi, radius, NND |
| 06 sweep-radius | `vision-radius` 2–15 (mode metrik) | koherensi, jumlah tetangga |
| 07 predator | `predator?` × `population` | tertangkap, koherensi |
| 08 demo | jalur terbang 600 burung | jejak posisi untuk video |

: Rancangan eksperimen BehaviorSpace.

## Verifikasi dan validasi

**Verifikasi** dilakukan dengan uji perilaku satuan yang dijalankan sebagai
eksperimen BehaviorSpace khusus (V1–V3) dengan posisi agen deterministik:

- **V1** satu burung tanpa tetangga dan tanpa derau harus terbang lurus: arah dan
  ordinatnya tidak berubah.
- **V2** dua burung yang berdekatan harus saling menjauh hingga melewati
  `separation-radius`.
- **V3** dua burung dengan arah berbeda harus menyelaraskan arah: selisih arahnya
  menyusut menuju nol.
- **V4** jumlah burung harus tetap sama dengan populasi ketika predator mati.
- **V5** ketika predator hidup, jumlah burung harus sama dengan populasi dikurangi
  tangkapan, dan tangkapan harus lebih dari nol.
- **V6** tidak ada metrik bernilai NaN pada seluruh keluaran.

Hasil pengujian (dijalankan dengan `analysis/verify.py`):

| Uji | Hasil | Keterangan |
|---|---|---|
| V1 | lulus | arah berubah 0.0000°, ordinat berubah 0.0000 (seharusnya 0) |
| V2 | lulus | NND 0.80 -> 48.99 patch (separation-radius 3) |
| V3 | lulus | beda arah 30.0° -> 0.0° (seharusnya menyusut ke 0) |
| V4 | lulus | jumlah burung 300 (populasi 300) |
| V5 | lulus | tertangkap 29, sisa 21 dari 50 |
| V6 | lulus | 0 sel NaN pada seluruh keluaran eksperimen |

**Validasi** dilakukan dua tahap. Pertama, validasi kualitatif: membandingkan pola
pada model dengan video acuan — kawanan koheren, gelombang belok, perubahan bentuk,
dan *flash expansion* saat predator menyerang. Kedua, validasi kuantitatif terhadap
literatur: kurva koherensi terhadap jumlah tetangga topologis dibandingkan dengan
temuan Ballerini et al. (2008) bahwa 6–7 tetangga sudah menentukan arah terbang.

## Alat dan reproduksibilitas

Model ditulis dalam NetLogo 6.4 (berjalan juga di NetLogo 7.0.4), dijalankan headless
melalui `netlogo-headless.sh`, dan diolah dengan Python (pandas, matplotlib).
Seluruh benih acak dicatat pada tabel keluaran sehingga setiap angka pada laporan
ini dapat direproduksi dengan `experiments/run_all.sh`.

# Hasil dan pembahasan

## Perilaku dasar

![Dinamika kawanan pada 10 replikasi. Pita menunjukkan satu simpangan baku.](../figures/fig01-baseline.png){width=100%}

Pada kondisi default, kawanan mulai dari arah acak dan mengatur diri sendiri:
koherensi spasial naik dari 0,164 menjadi
0,773, dan sudah mencapai 90% dari nilai jenuhnya pada tick
ke-110.
Radius girasi bertahan di sekitar 16,3–15,8 patch,
sedangkan jarak tetangga terdekat stabil di 1,80 patch: kawanan
mempertahankan ukuran dan kerapatannya sambil terus berputar.

Polarisasi global hanya sekitar 0,522. Ini bukan tanda kawanan
tidak teratur: kawanan berputar mengelilingi roost, sehingga burung di sisi kiri dan
kanan terbang ke arah yang berlawanan. Pola ini adalah **vorteks**, dan memang
merupakan bentuk khas murmuration sebelum burung hinggap. Karena itu analisis
selanjutnya memakai koherensi spasial, bukan polarisasi global.

![Potret kawanan pada salah satu tick, dirender dari jejak posisi burung.](../figures/fig08-snapshot.png){width=62%}

## Berapa tetangga yang dibutuhkan?

![Koherensi sebagai fungsi jumlah tetangga topologis. Area jingga adalah rentang 6–7 tetangga yang dilaporkan Ballerini et al. (2008).](../figures/fig02-sweep-k.png){width=70%}

Koherensi naik dari 0,451 pada k = 1 menjadi 0,670 pada k = 3,
lalu 0,776 pada k = 7 dan mendatar sesudahnya (rata-rata k ≥ 7:
0,794; k = 15: 0,803). Artinya untuk membentuk
kawanan koheren tidak perlu melihat banyak burung: sekitar tujuh tetangga terdekat
sudah cukup, dan menambah tetangga tidak lagi menambah koherensi. Hasil ini
konsisten dengan temuan empiris bahwa jalak berinteraksi dengan 6–7 tetangga
terdekat.

## Derau dan batas keteraturan

![Koherensi menurun saat derau diperbesar.](../figures/fig03-sweep-noise.png){width=70%}

Tanpa derau, koherensi mencapai 0,753. Koherensi masih tinggi pada derau
0,718 derajat per tick, lalu menurun bertahap sampai
0,500 pada 30 derajat. Penurunan mulai terlihat pada sekitar
25 derajat. Tidak ada transisi tajam di dalam rentang yang
diuji: derau memperlemah koherensi secara gradual, bukan mematahkannya sekaligus.
Pola ini konsisten dengan model Vicsek, yang juga menunjukkan penurunan keteraturan
seiring bertambahnya derau, dengan titik kritis yang bergantung pada kerapatan dan
jumlah tetangga.

## Peran alignment

![Koherensi sebagai fungsi bobot alignment.](../figures/fig04-sweep-alignment.png){width=70%}

Tanpa alignment (bobot 0), koherensi hanya 0,183. Kawanan baru
terbentuk ketika bobot alignment dinaikkan: 0,274 pada bobot 0,25
dan 0,482 pada bobot 0,5. Koherensi terus naik sampai 0,941 pada bobot 3, jadi alignment yang
lebih kuat selalu menambah keteraturan pada rentang yang diuji. Ini menunjukkan bahwa alignment — bukan cohesion —
adalah mekanisme utama yang menyelaraskan arah kawanan; cohesion dan separation
mengatur bentuk dan kerapatannya.

## Skala populasi

![Pengaruh populasi terhadap koherensi, ukuran kawanan, dan kerapatan.](../figures/fig05-sweep-populasi.png){width=100%}

Koherensi menurun perlahan seiring bertambahnya populasi: 0,885
pada 50 burung sampai 0,666 pada 800 burung. Pada saat yang
sama radius girasi tumbuh dari 8,0 menjadi
18,6 patch dan jarak tetangga terdekat mengecil — kawanan yang
lebih besar menjadi lebih rapat, sehingga setiap burung melihat lebih banyak
tetangga dengan arah yang lebih beragam. Penurunan ini bertahap, bukan keruntuhan:
kawanan tetap koheren pada semua ukuran yang diuji.

## Metrik versus topologis

![Koherensi kedua aturan sebagai fungsi jumlah tetangga yang benar-benar dipakai.](../figures/fig06-metrik-vs-topologis.png){width=70%}

Pada jumlah tetangga yang setara, kedua aturan mencapai koherensi tinggi: aturan
metrik mencapai 0,83–0,86 ketika memakai 4–9 tetangga, aturan topologis mencapai
0,78–0,80 untuk k ≥ 7. Perbedaan yang penting bukan nilai puncaknya, melainkan
ketahanannya: pada aturan metrik jumlah tetangga ikut berubah mengikuti kerapatan —
dari 3 tetangga pada radius 2 sampai
131 tetangga pada radius 15 — sehingga perilaku kawanan
bergeser bila populasi atau ukuran kawanan berubah. Pada aturan topologis, jumlah
tetangga tetap 0,776 berapa pun kerapatannya, sehingga koherensi jauh
lebih stabil. Inilah alasan biologis mengapa jalak tampaknya memakai aturan
topologis: aturan itu membuat perilaku kawanan tidak bergantung pada jarak dan
kerapatan.

## Predator dan flash expansion

![Efek predator: jumlah burung tertangkap dan koherensi kawanan.](../figures/fig07-predator.png){width=95%}

Ketika predator dinyalakan, kawanan membuka lubang di sekitar elang lalu menutup
kembali. Rata-rata burung yang tertangkap dalam 250 tick adalah
31,8 dari 100 burung (32%), 50,8 dari
300 burung (17%), dan 63,3 dari 600 burung (10,5%). Proporsi
tangkapan turun tajam ketika kawanan membesar, walaupun jumlah absolutnya naik.
Ini konsisten dengan *confusion effect*: predator kesulitan memilih dan mengunci
satu target di antara banyak individu yang bergerak, sehingga kawanan besar relatif
lebih aman bagi tiap individu.

## Kesesuaian dengan video acuan

| Ciri pada video | Muncul di model | Keterangan |
|---|---|---|
| Kawanan koheren tanpa pemimpin | ya | koherensi spasial 0,773 tanpa agen pusat |
| Bentuk memanjang dan berubah-ubah | ya | radius girasi berfluktuasi; kawanan memutar mengelilingi roost |
| Gelombang belokan menyebar | ya | perubahan arah menjalar lewat alignment lokal |
| Kawanan memecah lalu menyatu | ya | terjadi pada derau tinggi dan saat predator menyerang |
| Flash expansion saat diserang | ya | lubang di sekitar elang lalu menutup kembali |

: Perbandingan ciri pada video acuan dengan perilaku model.

# Kesimpulan dan saran

## Kesimpulan

1. Tiga aturan lokal Reynolds ditambah tarikan roost sudah cukup menghasilkan
   kawanan yang koheren dan dinamis; tidak diperlukan kendali terpusat.
2. Aturan topologis dengan k ≈ 7 menghasilkan koherensi yang sebanding dengan
   aturan metrik pada jumlah tetangga setara (0,77 berbanding 0,86), dan jauh lebih
   tahan terhadap perubahan kerapatan karena jumlah tetangganya tidak ikut berubah.
3. Alignment adalah mekanisme utama koherensi; cohesion dan separation mengatur
   bentuk dan kerapatan kawanan. Derau di atas ambang tertentu memecah kawanan.
4. Kawanan besar relatif lebih sulit ditangkap predator (*confusion effect*),
   meskipun koherensinya sedikit menurun saat serangan berlangsung.

## Saran

Model dapat dikembangkan ke tiga dimensi, menambahkan beberapa predator, hierarki
peran (burung tepi versus pusat), serta memakai data lapangan untuk mengkalibrasi
jarak antar burung. Validasi kuantitatif lebih lanjut dapat memakai data posisi 3D
seperti pada Ballerini et al. (2008).

# Daftar pustaka

Ballerini, M., Cabibbo, N., Candelier, R., Cavagna, A., Cisbani, E., Giardina, I.,
Orlandi, A., Parisi, G., Procaccini, A., Viale, M., & Zdravkovic, V. (2008).
Interaction ruling animal collective behavior depends on topological rather than
metric distance: Evidence from a field study. *Proceedings of the National Academy
of Sciences*, 105(4), 1232–1237.

Cavagna, A., Cimarelli, A., Giardina, I., Parisi, G., Santagati, R., Stefanini, F.,
& Viale, M. (2010). Scale-free correlations in starling flocks. *Proceedings of the
National Academy of Sciences*, 107(26), 11865–11870.

Reynolds, C. W. (1987). Flocks, herds and schools: A distributed behavioral model.
*ACM SIGGRAPH Computer Graphics*, 21(4), 25–34.

Vicsek, T., Czirók, A., Ben-Jacob, E., Cohen, I., & Shochet, O. (1995). Novel type
of phase transition in a system of self-driven particles. *Physical Review Letters*,
75(6), 1226–1229.

Wilensky, U. (1999). *NetLogo Flocking model*. Center for Connected Learning and
Computer-Based Modeling, Northwestern University.

# Lampiran A — Cara menjalankan

```bash
# 1. Buka model di NetLogo, tekan SETUP lalu GO
open -a "NetLogo 7.0.4" murmuration.nlogo

# 2. Jalankan seluruh eksperimen headless (butuh Java 21)
export JAVA_HOME=/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home
"/Applications/NetLogo 7.0.4/netlogo-headless.sh" --headless \
  --model murmuration.nlogo --experiment "02 sweep-k-topologis" \
  --table out/02-sweep-k.csv --threads 6

# 3. Olah hasil menjadi gambar dan ringkasan
.venv/bin/python analysis/analyze.py

# 4. Render video demo dari jejak posisi
.venv/bin/python analysis/render_video.py
```

# Lampiran B — Struktur berkas

| Berkas | Isi |
|---|---|
| `murmuration.nlogo` | model NetLogo (kode, antarmuka, eksperimen BehaviorSpace) |
| `murmuration-code.txt` | sumber kode yang disusun menjadi `.nlogo` |
| `analysis/build_model.py` | penyusun berkas model dari bagian-bagiannya |
| `experiments/run_all.sh` | menjalankan seluruh eksperimen headless |
| `analysis/verify.py` | uji verifikasi V1–V5 |
| `analysis/analyze.py` | pengolahan tabel BehaviorSpace menjadi gambar |
| `analysis/render_video.py` | render jejak posisi menjadi video dan potret |
| `out/*.csv` | keluaran mentah BehaviorSpace |
| `figures/*.png` | gambar untuk laporan |
