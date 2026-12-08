---
title: "Simulasi Berbasis Agen untuk Murmuration Burung Bintang dengan Aturan Interaksi Topologis"
subtitle: "Tugas Besar II — Pemodelan dan Simulasi"
author:
  - Ahmad Ibrahim
  - Faqih Muhammad Syuhada
cover-logo: logo-itb.png
date: "20 November 2026"
lang: id
---

# Abstrak

Murmuration adalah pola terbang kawanan jalak yang muncul dari interaksi lokal.
Laporan ini menguji simulasi berbasis agen di NetLogo dengan aturan separation,
alignment, cohesion, serta tarikan ke roost. Tetangga dapat dipilih berdasarkan
radius (metrik) atau peringkat jarak (topologis). Pada baseline, rata-rata
koherensi spasial berawal dari 0,164 dan mencapai
0,773 pada tick 400. Ambang 90% dari rata-rata 50 tick
terakhir pertama kali tercapai pada tick 110. Pada
uji topologis, koherensi pada k = 7 adalah 0,776. Pada uji predator,
proporsi burung yang tertangkap turun ketika populasi bertambah. Hasil ini
menggambarkan perilaku model dua dimensi dan dibandingkan secara kualitatif
dengan fenomena murmuration serta temuan literatur.

**Kata kunci:** simulasi berbasis agen, NetLogo, murmuration, boids, interaksi topologis

# Pendahuluan

## Latar belakang

Pada video acuan Tugas Besar II terlihat ribuan burung bergerak serempak: kawanan
memanjang, memutar, memecah menjadi kelompok, lalu menyatu kembali.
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

Dari rekonstruksi posisi tiga dimensi jalak, Ballerini et al. (2008)
memperkirakan bahwa setiap burung berinteraksi dengan enam sampai tujuh
tetangga terdekat secara rata-rata. Temuan itu memotivasi penggunaan aturan
topologis pada model ini. Cavagna et al. (2010) melaporkan bahwa panjang
korelasi fluktuasi kecepatan bertambah seiring dengan ukuran linear kawanan.

## Metrik koherensi

Empat metrik utama dipakai untuk mengukur keadaan kawanan.

- **Koherensi spasial** $\varphi_s$ (`spatial-order`). Untuk tiap burung $i$,
  bentuk himpunan $\mathcal{V}_i$ berisi burung lain dalam `vision-radius`.
  Hitung panjang rata-rata vektor arah burung di $\mathcal{V}_i$, lalu
  rata-ratakan nilai tersebut untuk semua burung. Lingkungan kosong bernilai
  nol. Definisi ini sama pada kedua mode interaksi ketika radius pengukurannya
  sama. Pada uji perubahan `vision-radius`, skala pengukuran ikut berubah.
- **Polarisasi global**
  $\varphi = \frac{1}{N}\left|\sum_i \hat{v}_i\right|$, dengan
  $\hat{v}_i$ vektor arah satuan burung ke-$i$. Nilai 1 berarti semua burung
  terbang searah. Polarisasi dapat rendah pada pola melingkar karena arah di
  sisi-sisi kawanan berbeda.
- **Jarak tetangga terdekat** (nearest-neighbor distance, NND). Rata-rata
  jarak setiap burung ke tetangga terdekatnya, dalam satuan patch.
- **Radius girasi**
  $R_g = \sqrt{\frac{1}{N}\sum_i \lVert \mathbf{r}_i - \bar{\mathbf{r}}\rVert^2}$,
  dengan $\bar{\mathbf{r}}$ posisi rata-rata kawanan.

`mean-neighbors` menghitung jumlah tetangga rata-rata dalam `vision-radius`
pada kedua mode. Koherensi spasial, jumlah tetangga, dan NND diperbarui setiap
lima tick. Nilai yang dicatat di antaranya sama dengan pengukuran terakhir.

# Metodologi

## Entitas dan lingkungan

| Entitas | Jumlah | Keadaan | Perilaku |
|---|---|---|---|
| Burung (`birds`) | `population` (20–1000) | posisi, arah terbang | aturan lokal boids + roost |
| Elang (`falcons`) | 0 atau 1 | posisi, arah terbang | mengejar burung terdekat |
| Roost | 1 titik | posisi (0,0) | tarikan pasif |
| Dunia | 101 × 101 patch | — | pagar lunak pada radius 42 |

: Entitas, keadaan, dan perilaku dalam model.

Dalam satu tick, setiap burung menghitung arah dan langsung bergerak. NetLogo
menjalankan giliran burung dalam urutan acak. Elang bergerak setelah semua
burung mendapat giliran.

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

memperkuat gaya pisah ketika tetangga dekat makin rapat. Jika tidak ada burung
di $\mathcal{C}_i$, vektor separation bernilai nol. Bobot tarikan ke roost
bertambah setelah jarak 25 patch dan ditetapkan menjadi 4 ketika jarak
melebihi 42 patch. Perubahan arah menuju vektor hasil dibatasi oleh
`max-turn`. Setelah itu model menambahkan derau seragam dari
$-\text{noise-deg}$ hingga $+\text{noise-deg}$, sehingga perubahan arah total
dapat melampaui `max-turn`. Burung lalu bergerak sejauh `speed-birds` patch.

Pemilihan tetangga $\mathcal{N}_i$ mengikuti switch `topological-neighbors?`:

- **metrik** — semua burung lain dalam radius `vision-radius`;
- **topologis** — hingga `topological-k` burung terdekat, sesuai jumlah
  burung lain yang tersedia. Pencarian dimulai di dalam `interaction-radius`
  dan dilanjutkan ke seluruh kawanan jika kandidat di radius itu kurang.

Saat `predator?` aktif, bobot respons menjauh meningkat ketika jarak ke
elang mengecil di dalam `fear-radius`. Pada kondisi itu, kontribusi cohesion
menjadi separuhnya. Elang mengejar burung terdekat dan menangkapnya jika
jaraknya kurang dari `catch-radius` setelah bergerak.

## Parameter

| Parameter | Arti | Nilai default | Rentang |
|---|---|---|---|
| `population` | jumlah burung | 300 | 20–1000 |
| `vision-radius` | radius pandang (mode metrik) | 8 | 1–15 |
| `topological-k` | jumlah tetangga (mode topologis) | 7 | 1–15 |
| `interaction-radius` | radius pencarian awal tetangga | 15 | 3–25 |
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
| `topological-neighbors?` | mode pemilihan tetangga | aktif | aktif atau nonaktif |
| `predator?` | keberadaan elang | nonaktif | aktif atau nonaktif |

: Parameter model, nilai default, dan rentang yang diizinkan.

## Rancangan eksperimen

Eksperimen 01–07 dianalisis dari tabel BehaviorSpace. Baseline mencatat
metrik pada setiap tick hingga tick 400. Uji perubahan parameter (02–07)
mencatat hasil pada tick 250 dan mengubah parameter sebagaimana dirinci
berikut. Pita dan batang galat pada grafik menunjukkan satu simpangan baku
antarreplikasi.

| Eksperimen | Yang divariasikan | Benih per konfigurasi | Metrik utama |
|---|---|---:|---|
| 01 baseline | pengaturan default | 10 | semua metrik per tick |
| 02 sweep-k | `topological-k` 1–15 | 10 | koherensi spasial, NND, radius girasi |
| 03 sweep-derau | `noise-deg` 0–30 | 10 | koherensi spasial |
| 04 sweep-alignment | `weight-alignment` 0–3 | 10 | koherensi spasial |
| 05 sweep-populasi | `population` 50–800 (mode topologis) | 6 | koherensi spasial, radius girasi, NND |
| 06 sweep-radius | `vision-radius` 2–15 (mode metrik) | 6 | koherensi spasial, jumlah tetangga |
| 07 predator | `predator?` × populasi 100, 300, dan 600 | 6 | tangkapan, koherensi spasial |

: Rancangan eksperimen BehaviorSpace.

Skenario demonstrasi 08 memulai simulasi dengan 600 burung dan merekam
jejak agen hingga tick 420.

## Verifikasi dan validasi

Uji V1–V3 memakai posisi awal yang ditentukan untuk mengisolasi perilaku
dasar. V4–V5 memeriksa jumlah agen dalam kondisi eksperimen masing-masing.
V6 memeriksa kolom numerik tabel keluaran eksperimen.

- **V1** satu burung tanpa derau dan tarikan roost mempertahankan arah dan ordinat.
- **V2** dua burung yang berdekatan saling menjauh hingga melewati `separation-radius`.
- **V3** dua burung menyelaraskan arah ketika alignment aktif.
- **V4** jumlah burung sama dengan populasi awal dengan predator nonaktif.
- **V5** predator menangkap setidaknya satu burung dan jumlah yang tersisa
  sama dengan populasi awal dikurangi tangkapan.
- **V6** tidak ada sel NaN pada kolom numerik keluaran yang diperiksa.

| Uji | Hasil | Keterangan |
|---|---|---|
| V1 | lulus | arah berubah 0.0000°, ordinat berubah 0.0000 (seharusnya 0) |
| V2 | lulus | NND 0.80 -> 48.99 patch (separation-radius 2,5) |
| V3 | lulus | beda arah 30.0° -> 0.0° (seharusnya menyusut ke 0) |
| V4 | lulus | jumlah burung 300 (populasi 300) |
| V5 | lulus | tertangkap 24, sisa 26 dari 50 |
| V6 | lulus | 0 sel NaN pada seluruh keluaran eksperimen |

Perbandingan dengan video acuan bersifat kualitatif. Nilai k dari Ballerini
et al. (2008) memberi acuan untuk membaca uji sensitivitas terhadap jumlah
tetangga. Kurva simulasi mengukur keselarasan arah dalam dunia dua dimensi,
sementara penelitian lapangan memperkirakan interaksi dari posisi tiga
dimensi.

## Alat dan reproduksibilitas

Simulasi dan pengujian dijalankan dengan NetLogo 7.0.4. Benih acak tercatat
pada tabel BehaviorSpace. Kode model lengkap dicantumkan pada
[Lampiran C](#lampiran-kode), dan petunjuk untuk menjalankan ulang eksperimen
tersedia pada Lampiran A.

# Hasil dan pembahasan

## Perilaku dasar

![Dinamika kawanan pada 10 replikasi. Pita menunjukkan satu simpangan baku.](../figures/fig01-baseline.png){width=100%}

Pada baseline, rata-rata koherensi spasial berubah dari
0,164 pada tick 0 menjadi 0,773
pada tick 400. Nilai pertama yang mencapai 90% dari rata-rata 50 tick terakhir
tercatat pada tick 110. Radius girasi rata-rata
berubah dari 16,3 menjadi 15,8 patch.
Rata-rata NND pada tick 400 adalah 1,80 patch.

Polarisasi global pada tick 400 adalah 0,522. Koherensi
spasial dapat lebih tinggi pada kawanan yang melengkung atau berputar, karena
burung di bagian berbeda dapat bergerak dalam arah berlainan.

![Potret kawanan pada tick 316 dari skenario demonstrasi yang dimulai dengan 600 burung.](../figures/fig08-snapshot.png){width=62%}

## Pengaruh jumlah tetangga topologis

![Koherensi sebagai fungsi jumlah tetangga topologis. Area jingga adalah rentang 6–7 tetangga yang dilaporkan Ballerini et al. (2008).](../figures/fig02-sweep-k.png){width=70%}

Koherensi spasial rata-rata adalah 0,451 pada k = 1,
0,670 pada k = 3, 0,776 pada k = 7, dan
0,819 pada k = 15. Rata-rata untuk konfigurasi k ≥ 7 adalah
0,794. Nilai-nilai ini menggambarkan sensitivitas model
terhadap k pada konfigurasi yang diuji. Rentang enam sampai tujuh dari Ballerini
et al. (2008) ditampilkan sebagai acuan empiris.

## Derau dan batas keteraturan

![Koherensi spasial pada beberapa tingkat derau.](../figures/fig03-sweep-noise.png){width=70%}

Koherensi spasial rata-rata adalah 0,753 tanpa derau,
0,725 pada 12 derajat per tick, dan 0,512 pada
30 derajat per tick. Pada tingkat derau tertinggi, koherensi lebih rendah
daripada kondisi tanpa derau. Nilai rata-rata pertama yang lebih dari 15% di bawah
kondisi tanpa derau muncul pada 25 derajat per tick.
Perbandingan ini menunjukkan pengaruh derau pada konfigurasi uji. Penetapan
titik kritis membutuhkan pengukuran dan rancangan eksperimen tambahan.

## Peran alignment

![Koherensi sebagai fungsi bobot alignment.](../figures/fig04-sweep-alignment.png){width=70%}

Rata-rata koherensi spasial pada bobot alignment 0, 0,25, 0,5, dan 3
berturut-turut adalah 0,183, 0,274,
0,481, dan 0,936. Perbedaan ini menunjukkan
pengaruh alignment terhadap keselarasan arah dengan bobot aturan lain
ditahan pada nilai default.

## Skala populasi

![Pengaruh populasi terhadap koherensi, ukuran kawanan, dan kerapatan.](../figures/fig05-sweep-populasi.png){width=100%}

Pada mode topologis, populasi 50 dan 800 burung menghasilkan rata-rata
koherensi spasial 0,850 dan 0,666.
Radius girasi rata-ratanya masing-masing 8,7 dan
18,6 patch, sedangkan rata-rata NND berubah dari
2,31 menjadi 1,28 patch.

## Metrik versus topologis

![Koherensi spasial pada uji radius metrik dan uji jumlah tetangga topologis. Sumbu horizontal memakai jumlah tetangga metrik rata-rata atau nilai k yang ditetapkan pada mode topologis.](../figures/fig06-metrik-vs-topologis.png){width=85%}

Pada mode metrik, jumlah tetangga rata-rata berubah dari
2,8 pada radius 2 patch menjadi
130,8 pada radius 15 patch. Karena `vision-radius`
juga mengatur radius pengukuran koherensi spasial, nilai pada tiap titik
kurva metrik diukur pada skala berbeda. Untuk perbandingan pada satu skala,
pada radius pengukuran 8 patch, rata-rata koherensi adalah
0,825 pada mode metrik dan 0,776 pada mode
topologis dengan k = 7. Kedua konfigurasi itu tetap memakai jumlah tetangga
interaksi yang berbeda. Ketahanan relatif terhadap perubahan kerapatan
memerlukan pengujian kedua mode pada beberapa populasi dengan radius
pengukuran tetap.

## Predator dan flash expansion

![Efek predator: jumlah burung tertangkap dan koherensi kawanan.](../figures/fig07-predator.png){width=95%}

Pada tick 250, jumlah tangkapan rata-rata untuk populasi 100, 300, dan
600 burung berturut-turut adalah 32,5,
50,7, dan 63,3. Proporsi
tangkapan masing-masing 32,5%, 16,9%,
dan 10,6%. Grafik koherensi membandingkan nilai pada akhir
simulasi untuk setiap populasi. Respons sesaat saat elang mendekat dapat
diamati pada animasi. Model memakai aturan mengejar burung terdekat,
sehingga proporsi tangkapan mengukur hasil dari aturan itu dan respons
menghindar kawanan.

## Kesesuaian dengan video acuan

Perbandingan kualitatif berfokus pada ciri visual. Model memperlihatkan
gerak berkelompok, perubahan arah, dan perubahan bentuk kawanan. Respons
menjauh dari elang dapat memicu pelebaran lokal yang menyerupai *flash
expansion*. Tabel BehaviorSpace mengukur koherensi, sebaran, dan tangkapan.
Pengukuran kecepatan rambat gelombang belok atau frekuensi kawanan pecah
masih memerlukan analisis lintasan.

# Kesimpulan dan saran

## Kesimpulan

1. Pada baseline, aturan lokal dan tarikan roost menghasilkan koherensi
   spasial rata-rata 0,773 pada tick 400.
2. Pada mode topologis, k = 7 menghasilkan koherensi rata-rata
   0,776 pada tick 250. Eksperimen radius metrik juga mengubah
   skala pengukuran, sehingga kesimpulan tentang pengaruh kerapatan
   memerlukan rancangan yang mengontrol radius pengukuran.
3. Koherensi spasial berubah ketika bobot alignment atau tingkat derau
   diubah. Besarnya pengaruh ditunjukkan oleh uji sensitivitas terhadap
   masing-masing parameter.
4. Dalam skenario predator, proporsi tangkapan lebih rendah pada populasi
   yang lebih besar di antara tiga ukuran kawanan yang diuji.

## Saran

Model dapat dikembangkan ke tiga dimensi, menambahkan beberapa predator, hierarki
peran (burung tepi versus pusat), serta memakai data lapangan untuk mengkalibrasi
jarak antar burung. Validasi kuantitatif lebih lanjut dapat memakai data posisi 3D
seperti pada Ballerini et al. (2008).

# Daftar pustaka

Ballerini, M., Cabibbo, N., Candelier, R., Cavagna, A., Cisbani, E., Giardina, I.,
Lecomte, J., Orlandi, A., Parisi, G., Procaccini, A., Viale, M., & Zdravkovic, V. (2008).
Interaction ruling animal collective behavior depends on topological rather than
metric distance: Evidence from a field study. *Proceedings of the National Academy
of Sciences*, 105(4), 1232–1237. <https://doi.org/10.1073/pnas.0711437105>

Cavagna, A., Cimarelli, A., Giardina, I., Parisi, G., Santagati, R., Stefanini, F.,
& Viale, M. (2010). Scale-free correlations in starling flocks. *Proceedings of the
National Academy of Sciences*, 107(26), 11865–11870. <https://doi.org/10.1073/pnas.1005766107>

Reynolds, C. W. (1987). Flocks, herds and schools: A distributed behavioral model.
*ACM SIGGRAPH Computer Graphics*, 21(4), 25–34.

Vicsek, T., Czirók, A., Ben-Jacob, E., Cohen, I., & Shochet, O. (1995). Novel type
of phase transition in a system of self-driven particles. *Physical Review Letters*,
75(6), 1226–1229.

Wilensky, U. (1999). *NetLogo Flocking model*. Center for Connected Learning and
Computer-Based Modeling, Northwestern University.

# Lampiran A — Cara menjalankan {-}

1. Buka `murmuration.nlogo` dengan NetLogo 7.0.4, lalu tekan **SETUP** dan
   **GO**. Atur benih acak melalui `run-seed` untuk mengulang suatu kondisi.
2. Untuk mengulang eksperimen, buka menu **Tools → BehaviorSpace**, pilih
   eksperimen yang sesuai dengan tabel rancangan, lalu simpan keluaran
   dalam format tabel CSV. Repositori juga menyediakan
   `experiments/run_all.sh` untuk menjalankan eksperimen melalui
   NetLogo headless dengan konfigurasi macOS.
3. Simpan CSV sebagai `out/01-baseline.csv` hingga `out/07-predator.csv`
   sesuai nama eksperimen. Jalankan `python analysis/analyze.py`
   dari direktori utama repositori untuk membuat ulang ringkasan dan grafik.

```{=latex}
\clearpage
```

# Lampiran B — Struktur berkas {-}

| Berkas | Isi |
|---|---|
| `murmuration.nlogo` | model NetLogo (kode, antarmuka, eksperimen BehaviorSpace) |
| `murmuration-code.txt` | sumber kode yang disusun menjadi `.nlogo` |
| `analysis/build_model.py` | penyusun berkas model dari bagian-bagiannya |
| `experiments/run_all.sh` | menjalankan seluruh eksperimen headless |
| `analysis/verify.py` | uji verifikasi V1–V6 |
| `analysis/analyze.py` | pengolahan tabel BehaviorSpace menjadi gambar |
| `analysis/render_video.py` | render jejak posisi menjadi video dan potret |
| `out/*.csv` | keluaran mentah BehaviorSpace |
| `figures/*.png` | gambar untuk laporan |

```{=latex}
\clearpage
```

# Lampiran C — Kode model NetLogo {#lampiran-kode .unnumbered}

Kode berikut berasal dari tab **Code** pada `murmuration.nlogo`.
Berkas model tersebut juga memuat antarmuka, bentuk agen, dan konfigurasi
BehaviorSpace yang diperlukan untuk menjalankan simulasi.

```netlogo
;; =====================================================================
;;  MURMURATION OF STARLINGS  —  Agent-Based Model
;;  Tugas Besar II  —  Pemodelan dan Simulasi
;;  Ahmad Ibrahim, Faqih Muhammad Syuhada
;; ---------------------------------------------------------------------
;;  Fenomena acuan: video "Birds Swarm" (edunex, TUBES-2) — ribuan
;;  burung bergerak sebagai satu kawanan koheren tanpa pemimpin,
;;  memecah lalu menyatu kembali sebelum hinggap di roost.
;;
;;  Setiap burung hanya punya informasi lokal. Perilaku global
;;  (kawanan koheren, gelombang belok, flash expansion saat diserang)
;;  muncul dari tiga aturan lokal Reynolds (1987):
;;     separation — menjauh dari tetangga yang terlalu dekat
;;     alignment  — menyelaraskan arah terbang dengan tetangga
;;     cohesion   — menuju pusat massa tetangga
;;  Ditambah tarikan lembut ke roost agar kawanan berputar di satu
;;  titik, seperti bintang sungguhan sebelum tidur.
;;
;;  Dua mode lingkungan (switch TOPOLOGICAL-NEIGHBORS?):
;;     OFF — "metric"      : tetangga = semua burung dalam VISION-RADIUS
;;     ON  — "topological" : tetangga = TOPOLOGICAL-K burung terdekat
;;  Mode kedua mengikuti temuan Ballerini et al. (2008): bintang
;;  berinteraksi dengan ~6-7 tetangga terdekat, bukan dengan semua
;;  burung dalam radius tertentu.
;;
;;  Referensi:
;;    Reynolds (1987) SIGGRAPH, "Flocks, Herds, and Schools"
;;    Ballerini et al. (2008) PNAS 105(4), "Interaction ruling animal
;;      collective behavior depends on topological rather than metric
;;      distance"
;;    Cavagna et al. (2010) PNAS 107(26), "Scale-free correlations in
;;      starling flocks"
;; =====================================================================

globals [
  order-parameter        ;; polarisasi kawanan: |rata-rata vektor arah|, 0..1
  mean-nnd               ;; rata-rata jarak ke tetangga terdekat
  radius-gyr             ;; radius girasi kawanan (ukuran sebaran)
  mean-dist-roost        ;; rata-rata jarak burung ke roost
  mean-neighbors         ;; rata-rata jumlah tetangga dalam radius pandang
  local-order            ;; polarisasi lokal: rata-rata koherensi tiap lingkungan tetangga
  spatial-order          ;; koherensi spasial: keseragaman arah burung dalam radius pandang
  min-pred-dist          ;; jarak burung terdekat ke predator
  caught                 ;; jumlah burung yang tertangkap predator
  roost-x                ;; koordinat roost
  roost-y
]

breed [birds bird]
breed [falcons falcon]

;; ---------------------------------------------------------------------
;; SETUP
;; ---------------------------------------------------------------------
to setup
  clear-all
  ;; langit senja: latar biru gelap supaya siluet burung putih terlihat.
  ;; diwarnai SEBELUM random-seed supaya urutan bilangan acak tidak bergeser
  ask patches [ set pcolor 104.5 ]
  random-seed run-seed
  set roost-x 0
  set roost-y 0
  set caught 0
  set min-pred-dist 0
  create-birds population [
    set shape "airplane"
    set color white
    set size 0.85
    ;; sebar di sekitar roost, bukan di seluruh dunia
    setxy (random-float 40 - 20) (random-float 40 - 20)
    set heading random 360
  ]
  if predator? [
    create-falcons 1 [
      set shape "default"
      set color red
      set size 3
      setxy 45 45
      set heading 225
    ]
  ]
  reset-ticks
  update-stats
end

;; ---------------------------------------------------------------------
;; GO
;; ---------------------------------------------------------------------
to go
  if not any? birds [ stop ]
  ask birds [ flock ]
  if predator? [ ask falcons [ hunt ] ]
  tick
  update-stats
end

;; ---------------------------------------------------------------------
;; ATURAN LOKAL SATU BURUNG
;; ---------------------------------------------------------------------
to flock
  let nbhd neighbors-of-bird

  ;; alignment: rata-rata vektor arah tetangga
  let ali-x 0
  let ali-y 0
  ;; cohesion: vektor menuju pusat massa tetangga
  let coh-x 0
  let coh-y 0
  ;; separation: vektor menjauh dari tetangga yang terlalu dekat
  let sep-x 0
  let sep-y 0
  let sep-mag 0      ;; seberapa padat tetangga terdekat (0 = tidak ada yang terlalu dekat)

  if any? nbhd [
    set ali-x sum [sin heading] of nbhd
    set ali-y sum [cos heading] of nbhd

    let cx mean [xcor] of nbhd
    let cy mean [ycor] of nbhd
    set coh-x cx - xcor
    set coh-y cy - ycor

    let close-nbhd nbhd with [distance myself < separation-radius]
    if any? close-nbhd [
      set sep-x sum [ (([xcor] of myself) - xcor) / (max list 0.04 ((distance myself) ^ 2)) ] of close-nbhd
      set sep-y sum [ (([ycor] of myself) - ycor) / (max list 0.04 ((distance myself) ^ 2)) ] of close-nbhd
      ;; besar gaya pisah tumbuh saat tetangga makin rapat, supaya kawanan
      ;; tidak pernah mengempis jadi satu titik
      set sep-mag (sum [ (separation-radius - distance myself) / separation-radius ] of close-nbhd) / (count close-nbhd)
    ]
  ]

  let ali unit-vector ali-x ali-y
  let coh unit-vector coh-x coh-y
  let sep unit-vector sep-x sep-y

  ;; tarikan ke roost, makin kuat makin jauh
  let dr sqrt ((roost-x - xcor) ^ 2 + (roost-y - ycor) ^ 2)
  let roost-pull unit-vector (roost-x - xcor) (roost-y - ycor)
  let w-roost weight-roost * (1 + max list 0 ((dr - 25) / 10))
  if dr > 42 [ set w-roost 4 ]   ;; pagar lunak: jangan sampai keluar dunia

  ;; vektor hasil: jumlah berbobot dari empat kecenderungan
  let sep-skala (1 + 2 * sep-mag)   ;; selalu ada gaya pisah, menguat saat padat
  let vx (weight-separation * sep-skala * item 0 sep) +
         (weight-alignment  * item 0 ali) +
         (weight-cohesion   * item 0 coh) +
         (w-roost           * item 0 roost-pull)
  let vy (weight-separation * sep-skala * item 1 sep) +
         (weight-alignment  * item 1 ali) +
         (weight-cohesion   * item 1 coh) +
         (w-roost           * item 1 roost-pull)

  ;; respons terhadap predator: menjauh sekuat tenaga
  if predator? [
    let menace one-of falcons
    if menace != nobody [
      let df distance menace
      if df < fear-radius [
        let away unit-vector (xcor - [xcor] of menace) (ycor - [ycor] of menace)
        let panik (fear-radius - df) / fear-radius
        set vx vx + weight-fear * item 0 away * panik
        set vy vy + weight-fear * item 1 away * panik
        ;; cohesion dilemahkan saat panik -> kawanan memecah (flash expansion)
        set vx vx - 0.5 * weight-cohesion * item 0 coh
        set vy vy - 0.5 * weight-cohesion * item 1 coh
      ]
    ]
  ]

  ;; ubah vektor jadi heading, dengan batas kecepatan belok
  if (vx * vx + vy * vy) > 0 [
    let target atan vx vy
    let delta subtract-headings target heading
    ifelse abs delta > max-turn [
      set heading heading + (ifelse-value delta > 0 [1] [-1]) * max-turn
    ] [
      set heading heading + delta
    ]
  ]

  ;; derau persepsi/motorik + maju
  set heading heading + (random-float (2 * noise-deg) - noise-deg)
  fd speed-birds
end

;; ---------------------------------------------------------------------
;; PREDATOR
;; ---------------------------------------------------------------------
to hunt
  let prey min-one-of birds [distance myself]
  if prey != nobody [
    face prey
    fd falcon-speed
    if distance prey < catch-radius [
      set caught caught + 1
      ask prey [ die ]
    ]
  ]
end

;; ---------------------------------------------------------------------
;; TETANGGA: metrik (radius) atau topologis (k terdekat)
;; ---------------------------------------------------------------------
to-report neighbors-of-bird
  ifelse not topological-neighbors? [
    report other birds in-radius vision-radius
  ] [
    let all-cand other birds
    let k min list topological-k (count all-cand)
    ifelse k = 0 [
      report no-turtles
    ] [
      let near-cand all-cand in-radius interaction-radius
      ;; Jika radius pencarian menemukan sedikitnya k kandidat, semuanya
      ;; pasti lebih dekat daripada agen di luar radius. Jika kurang, cari
      ;; pada seluruh kawanan agar mode ini tetap memilih k terdekat.
      ifelse count near-cand >= k [
        report min-n-of k near-cand [distance myself]
      ] [
        report min-n-of k all-cand [distance myself]
      ]
    ]
  ]
end

;; ---------------------------------------------------------------------
;; STATISTIK KAWANAN (dihitung tiap tick)
;; ---------------------------------------------------------------------
to update-stats
  ifelse any? birds [
    let n count birds
    let sx sum [sin heading] of birds
    let sy sum [cos heading] of birds
    set order-parameter sqrt (sx * sx + sy * sy) / n
    let cx mean [xcor] of birds
    let cy mean [ycor] of birds
    set radius-gyr sqrt (mean [ (xcor - cx) ^ 2 + (ycor - cy) ^ 2 ] of birds)
    set mean-dist-roost mean [ sqrt ((xcor - roost-x) ^ 2 + (ycor - roost-y) ^ 2) ] of birds
    ;; dua metrik ini O(n^2); cukup diperbarui tiap 5 tick agar model tetap cepat
    ;; metrik lingkungan berbiaya O(n^2); sampel tiap 5 tick sudah cukup
    if ticks mod 5 = 0 [
      set mean-nnd mean [ nearest-neighbor-distance ] of birds
      set mean-neighbors mean [ count other birds in-radius vision-radius ] of birds
      set local-order mean [ local-polarisasi ] of birds
      set spatial-order mean [ spatial-polarisasi ] of birds
    ]
    ifelse predator? [
      let menace one-of falcons
      ifelse menace = nobody [ set min-pred-dist 0 ] [
        set min-pred-dist min [ distance menace ] of birds
      ]
    ] [
      set min-pred-dist 0
    ]
  ] [
    set order-parameter 0
    set mean-nnd 0
    set radius-gyr 0
    set mean-dist-roost 0
    set mean-neighbors 0
    set local-order 0
    set spatial-order 0
    set min-pred-dist 0
  ]
end

to-report local-polarisasi
  ;; seberapa searah burung ini dengan lingkungan tetangganya sendiri
  let nb neighbors-of-bird
  ifelse any? nb [
    let sx sum [sin heading] of nb
    let sy sum [cos heading] of nb
    report sqrt (sx * sx + sy * sy) / (count nb)
  ] [
    report 0
  ]
end

to-report spatial-polarisasi
  ;; seberapa searah burung ini dengan burung-burung di sekitarnya (radius tetap),
  ;; tidak bergantung pada aturan interaksi yang dipakai
  let nb other birds in-radius vision-radius
  ifelse any? nb [
    let sx sum [sin heading] of nb
    let sy sum [cos heading] of nb
    report sqrt (sx * sx + sy * sy) / (count nb)
  ] [
    report 0
  ]
end

to-report nearest-neighbor-distance
  let others other birds
  ifelse any? others [
    report min [distance myself] of others
  ] [
    report 0
  ]
end

;; ---------------------------------------------------------------------
;; UTILITAS VEKTOR
;; ---------------------------------------------------------------------
to-report unit-vector [ax ay]
  let m sqrt (ax * ax + ay * ay)
  ifelse m > 0 [
    report list (ax / m) (ay / m)
  ] [
    report list 0 0
  ]
end

;; ---------------------------------------------------------------------
;; REKAM JEJAK UNTUK VIDEO DEMO
;; ---------------------------------------------------------------------
to start-trace [ nama-file ]
  file-open nama-file
  file-print "tick,x,y,heading,jenis"
end

to trace-tick
  ask birds [ file-print (word ticks "," xcor "," ycor "," heading ",burung") ]
  if predator? [
    ask falcons [ file-print (word ticks "," xcor "," ycor "," heading ",elang") ]
  ]
end
to go-trace
  if not any? birds [
    stop-trace
    stop
  ]
  go
  trace-tick
  if ticks >= 420 [ stop-trace ]
end

to stop-trace
  file-close
end

;; =====================================================================
;; PROSEDUR SETUP KHUSUS VERIFIKASI
;; (dipakai eksperimen V1-V3; posisi agen dibuat deterministik agar
;;  perilaku aturan tunggal dapat diuji terpisah)
;; =====================================================================
to setup-uji-satu-burung
  clear-all
  random-seed run-seed
  set roost-x 0
  set roost-y 0
  set caught 0
  set min-pred-dist 0
  create-birds 1 [
    set shape "airplane"
    set color white
    set size 0.85
    setxy -10 0
    set heading 90
  ]
  reset-ticks
  update-stats
end

to setup-uji-dua-dekat
  clear-all
  random-seed run-seed
  set roost-x 0
  set roost-y 0
  set caught 0
  set min-pred-dist 0
  create-birds 2 [
    set shape "airplane"
    set color white
    set size 0.85
    set heading 0
  ]
  ask bird 0 [ setxy 0 0 ]
  ask bird 1 [ setxy 0.8 0 ]
  reset-ticks
  update-stats
end

to setup-uji-dua-sejajar
  clear-all
  random-seed run-seed
  set roost-x 0
  set roost-y 0
  set caught 0
  set min-pred-dist 0
  create-birds 2 [
    set shape "airplane"
    set color white
    set size 0.85
  ]
  ask bird 0 [ setxy 0 -2 set heading 90 ]
  ask bird 1 [ setxy 0 2 set heading 120 ]
  reset-ticks
  update-stats
end
```
