---
title: "Simulasi Berbasis Agen untuk Murmuration Burung Bintang dengan Aturan Interaksi Topologis"
subtitle: "Tugas Besar II — Pemodelan dan Simulasi"
author:
  - "Ahmad Ibrahim — 13523089"
  - "Faqih Muhammad Syuhada — 13523057"
date: |
  | Sekolah Teknik Elektro dan Informatika
  | Institut Teknologi Bandung
  | 2 Desember 2026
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
Ballerini et al. (2008). Hasil eksperimen BehaviorSpace
menunjukkan bahwa koherensi spasial kawanan naik dari 0,164 menjadi
0,773 dalam sekitar 110 tick, dan bahwa
aturan topologis dengan sekitar 5–7 tetangga sudah mencapai koherensi tersebut. Pada
jumlah tetangga setara, aturan metrik dan topologis menghasilkan koherensi yang hampir
sama; aturan topologis menjaga jumlah tetangga tetap berapa pun kerapatannya, tetapi
dalam model ini tidak membuat koherensi rata-rata lebih tahan terhadap perubahan
ukuran kawanan. Kawanan berbentuk vorteks yang berputar mengelilingi roost; polarisasi
globalnya rendah (0,522) justru karena burung di sisi berlawanan
terbang ke arah berlawanan. Proporsi burung yang ditangkap predator turun ketika
kawanan membesar — efek pengenceran — sedangkan koherensi kawanan secara keseluruhan
tidak berubah secara terukur oleh serangan.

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

Lima besaran dipakai untuk mengukur kawanan:

- **Koherensi spasial** $\varphi_s$ — untuk setiap burung dihitung seberapa searah
  burung itu dengan burung-burung lain dalam radius ukur **tetap 8 patch**
  ($\varphi_{s,i} = \frac{1}{|\mathcal{M}_i|}\left|\sum_{j \in \mathcal{M}_i} \hat{v}_j\right|$,
  $\mathcal{M}_i$ = burung lain dalam radius 8), lalu dirata-ratakan atas seluruh
  burung. Radius ukur ini sengaja tidak mengikuti slider `vision-radius` maupun
  aturan interaksi, sehingga semua konfigurasi diukur dengan penggaris yang sama.
  Ukuran ini dihitung setiap 5 tick karena biayanya $O(N^2)$.
- **Polarisasi global** $\varphi = \frac{1}{N}\left|\sum_i \hat{v}_i\right|$, dengan
  $\hat{v}_i$ vektor arah satuan burung ke-$i$. Nilai 1 berarti semua burung terbang
  searah. Pada kawanan yang berputar mengelilingi roost, nilai ini rendah meskipun
  kawanan sangat teratur — burung di sisi berlawanan memang terbang ke arah
  berlawanan.
- **Jarak tetangga terdekat** (nearest-neighbour distance, NND) sebagai ukuran
  kerapatan lokal.
- **Jumlah tetangga interaksi** — rata-rata banyaknya tetangga yang benar-benar
  dipakai aturan interaksi ($|\mathcal{N}_i|$): selalu $k$ pada aturan topologis,
  dan ikut kerapatan pada aturan metrik.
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

bernilai 1 ketika tetangga dalam $r_s$ masih renggang dan naik sampai 3 ketika
tetangga sangat rapat, sehingga kawanan tidak mengempis menjadi satu titik. Bila
tidak ada tetangga dalam $r_s$ ($\mathcal{C}_i$ kosong), $\hat{\mathbf{s}} = 0$ dan
gaya pisah tidak bekerja. Arah terbang baru dibatasi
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

Sebelas eksperimen BehaviorSpace utama dijalankan headless dengan 10
benih acak berbeda per konfigurasi (6 benih untuk sweep yang berat). Semua
eksperimen berjalan 250 tick kecuali baseline (400 tick) dan run demo (300–420 tick):

| Eksperimen | Yang divariasikan | Metrik |
|---|---|---|
| 01 baseline | — | semua metrik per tick |
| 02 sweep-k | `topological-k` 1–15 | koherensi, NND, radius |
| 03 sweep-derau | `noise-deg` 0–30 | koherensi |
| 04 sweep-alignment | `weight-alignment` 0–3 | koherensi |
| 05 sweep-populasi | `population` 50–800 × aturan (topologis k = 7, metrik radius 8) | koherensi, tetangga interaksi, radius, NND |
| 05b sweep-populasi | `population` 50–800, metrik radius 4 | koherensi, tetangga interaksi, radius, NND |
| 06 sweep-radius | `vision-radius` 2–15 (mode metrik) | koherensi, tetangga interaksi |
| 07 predator | `predator?` × `population`, direkam tiap tick | tertangkap, jumlah burung, koherensi |
| 08 demo | jalur terbang 600 burung, predator aktif, 420 tick | jejak posisi untuk analisis pecah–menyatu |
| 08a / 08b video | 600 burung tanpa predator (400 tick) / dengan predator (300 tick) | jejak posisi untuk video demo dan Gambar 2 |

: Rancangan eksperimen BehaviorSpace. Selain itu tersedia "00 uji cepat", "09 uji jalan" (bukti model berjalan), dan uji verifikasi V1–V5.

Eksperimen 05b ditambahkan agar perbandingan topologis–metrik adil: pada kerapatan
default, radius 4 memberi sekitar 8 tetangga, setara dengan k = 7.

## Verifikasi dan validasi

**Verifikasi** dilakukan dengan uji perilaku satuan yang dijalankan sebagai
eksperimen BehaviorSpace khusus V1–V5 (V1–V3 dengan posisi agen deterministik dan
bobot aturan lain dinolkan, sehingga satu aturan diuji terpisah), ditambah V6 yang
memeriksa seluruh keluaran:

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
| V2 | lulus | NND 0.80 -> 48.99 patch (separation-radius 2,5) |
| V3 | lulus | beda arah 30.0° -> 0.0° (seharusnya menyusut ke 0) |
| V4 | lulus | jumlah burung 300 (populasi 300) |
| V5 | lulus | tertangkap 24, sisa 26 dari 50 |
| V6 | lulus | 0 sel NaN pada seluruh keluaran eksperimen |

**Validasi** dilakukan dua tahap. Pertama, validasi kualitatif: membandingkan pola
pada model dengan video acuan — kawanan koheren, gelombang belok, perubahan bentuk,
dan *flash expansion* saat predator menyerang. Kedua, validasi kuantitatif terhadap
literatur: kurva koherensi terhadap jumlah tetangga topologis dibandingkan dengan
temuan Ballerini et al. (2008) bahwa jalak berinteraksi dengan 6–7 tetangga. Karena
parameter model tidak dikalibrasi terhadap data jalak, perbandingan ini menguji
kesesuaian pola, bukan kesesuaian angka. Ciri yang dapat diukur (koherensi,
vorteks, pecah–menyatu) diukur; ciri yang belum diukur ditandai kualitatif pada
tabel kesesuaian.

## Alat dan reproduksibilitas

Model ditulis dan diuji pada NetLogo 7.0.4 (berkas memakai format `.nlogo`), dijalankan headless
melalui `netlogo-headless.sh`, dan diolah dengan Python (pandas, matplotlib).
Seluruh benih acak dicatat pada tabel keluaran sehingga setiap angka pada laporan
ini dapat direproduksi dengan `experiments/run_all.sh`. Pengukuran yang tidak
memengaruhi dinamika (misalnya jumlah tetangga interaksi) dibungkus
`with-local-randomness` agar tidak menggeser urutan bilangan acak.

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

![Koherensi sebagai fungsi jumlah tetangga topologis (rata-rata ± simpangan baku, 10 replikasi). Area jingga adalah rentang 6–7 tetangga yang dilaporkan Ballerini et al. (2008).](../figures/fig02-sweep-k.png){width=70%}

Koherensi naik tajam dari 0,451 pada k = 1 menjadi 0,670 pada
k = 3, lalu mendatar mulai sekitar k = 5: untuk k = 5–15 rata-ratanya
0,785, dengan nilai per k berkisar
0,701–0,820. Kurva pada dataran ini
tidak monoton (misalnya k = 5: 0,789, k = 6: 0,701,
k = 7: 0,776, k = 14: 0,820); selisih antar k di dataran
sebanding dengan galat baku rata-rata (sekitar 0,021, simpangan baku
antar replikasi sekitar 0,067), sehingga lonjakan kecil itu
adalah variasi acak, bukan efek k. Kesimpulannya: dalam model ini beberapa tetangga
terdekat (sekitar 5–7) sudah cukup, dan menambah tetangga tidak lagi menambah
koherensi secara berarti.

Hasil ini **konsisten dengan**, tetapi bukan validasi langsung atas, temuan
Ballerini et al. (2008). Angka 6–7 pada jalak adalah hasil pengukuran jangkauan
interaksi di lapangan, sedangkan letak dataran pada model bergantung pada parameter
lain (derau, bobot, kecepatan) yang tidak dikalibrasi terhadap data jalak.

## Derau dan batas keteraturan

![Koherensi menurun saat derau diperbesar.](../figures/fig03-sweep-noise.png){width=70%}

Untuk derau 0–10 derajat per tick koherensi praktis datar (rata-rata
0,763); pada derau 12 derajat koherensi masih 0,725. Penurunan
yang melebihi dua galat baku dari dataran itu baru muncul pada derau
15 derajat (0,647), lalu berlanjut bertahap:
0,644 pada 20 derajat dan 0,512 pada 30 derajat. Tidak ada
transisi tajam di dalam rentang yang diuji: derau memperlemah koherensi secara
gradual, bukan mematahkannya sekaligus. Pola ini sejalan dengan model Vicsek, yang
juga menunjukkan penurunan keteraturan seiring bertambahnya derau, dengan titik
kritis yang bergantung pada kerapatan dan jumlah tetangga.

## Peran alignment

![Koherensi sebagai fungsi bobot alignment.](../figures/fig04-sweep-alignment.png){width=70%}

Tanpa alignment (bobot 0), koherensi hanya 0,183. Kawanan baru
terbentuk ketika bobot alignment dinaikkan: 0,274 pada bobot 0,25
dan 0,481 pada bobot 0,5. Koherensi terus naik sampai
0,936 pada bobot 3, jadi alignment yang lebih kuat selalu menambah
keteraturan pada rentang yang diuji. Dengan bobot cohesion dan separation tetap
pada nilai default, cohesion dan separation saja tidak menghasilkan kawanan yang
searah: alignment adalah syarat perlu bagi koherensi arah. Peran cohesion dan
separation terhadap bentuk dan kerapatan tidak di-sweep tersendiri dalam laporan ini.

## Skala populasi: aturan topologis versus metrik

![Pengaruh populasi pada tiga aturan interaksi: topologis k = 7, metrik radius 8 (default), dan metrik radius 4 (jumlah tetangga setara k = 7 pada kerapatan default). (a) koherensi, rata-rata ± simpangan baku, 6 replikasi; (b) jumlah tetangga yang benar-benar dipakai aturan interaksi; (c) jarak tetangga terdekat.](../figures/fig05-sweep-populasi.png){width=100%}

Untuk menguji rumusan masalah kedua, populasi divariasikan 50–800 pada tiga
aturan interaksi. Makin besar populasi, kawanan makin rapat: jarak tetangga
terdekat turun dari sekitar 2,2 menjadi sekitar 1,2–1,3 patch pada ketiga aturan.

Perbedaan yang jelas ada pada **jumlah tetangga yang dipakai**. Pada aturan
topologis jumlahnya tetap 7 berapa pun kerapatannya. Pada aturan metrik jumlahnya
ikut kerapatan: 5,2 sampai
18,9 tetangga pada radius 4
(3,6 kali lipat), dan
18,6 sampai
76,6 pada radius 8.

Namun **koherensi rata-rata aturan topologis tidak lebih stabil**. Dari 50 ke 800
burung koherensi topologis turun 0,850 menjadi
0,666 (rentang 0,184),
sedangkan metrik radius 4 turun 0,827 menjadi
0,715 (rentang 0,112)
dan metrik radius 8 0,929 menjadi
0,804 (rentang 0,126).
Penjelasan yang paling mungkin: pada aturan topologis tiap burung tetap hanya
mendengar 7 tetangga walaupun kawanan makin besar, sehingga informasi arah harus
merambat melalui lebih banyak "langkah" untuk menyeragamkan kawanan yang lebih luas;
pada aturan metrik, kawanan yang lebih rapat justru memberi lebih banyak tetangga.

Satu tanda yang mendukung keunggulan topologis muncul pada **kerapatan rendah**.
Pada 50 dan 100 burung, metrik radius 4 hanya memakai sekitar
5–6
tetangga dan hasilnya tidak andal antar replikasi (simpangan baku
0,148 dan 0,127), sedangkan
topologis tetap 0,028 dan 0,078.
Dengan hanya 6 replikasi, temuan ini baru berupa indikasi.

Jadi jawaban rumusan masalah kedua untuk model ini: aturan topologis menjamin
**jumlah tetangga** yang tidak bergantung pada kerapatan, dan tampak lebih andal
ketika kawanan renggang, tetapi **tidak** membuat koherensi rata-rata lebih tahan
terhadap perubahan ukuran atau kerapatan kawanan.

## Metrik versus topologis pada jumlah tetangga setara

![Koherensi kedua aturan sebagai fungsi jumlah tetangga yang benar-benar dipakai (rata-rata ± simpangan baku). Koherensi kedua aturan diukur dengan radius ukur yang sama, 8 patch.](../figures/fig06-metrik-vs-topologis.png){width=70%}

Koherensi pada eksperimen ini diukur dengan radius ukur tetap 8 patch untuk semua
konfigurasi, termasuk ketika `vision-radius` divariasikan. Kalau radius ukur
mengikuti `vision-radius`, radius kecil akan tampak sangat koheren hanya karena
rata-rata dari sedikit vektor arah cenderung besar: arah acak dengan tiga tetangga
pun sudah menghasilkan nilai sekitar 0,5.

Dengan pengukuran yang adil, kedua aturan berada pada satu kurva yang hampir sama:
koherensi naik seiring jumlah tetangga yang dipakai lalu mendatar. Aturan metrik
mencapai 0,518 dengan sekitar 3 tetangga
(radius 2), 0,754 dengan 8 tetangga (radius 4),
dan puncak 0,850 pada radius 6
(21 tetangga). Aturan topologis sedikit lebih tinggi pada jumlah
tetangga kecil (k = 3: 0,670; k = 5: 0,789), dan setara pada
jumlah tetangga lebih besar. Artinya, untuk koherensi yang sama aturan topologis
cukup memakai sedikit tetangga, sedangkan aturan metrik dengan radius default
memproses beberapa kali lebih banyak tetangga.

## Predator dan flash expansion

![Efek predator (6 replikasi per konfigurasi). (a) Persen burung yang tertangkap dalam 250 tick; angka pada batang adalah jumlah ekor. (b) Selisih koherensi per tick antara run dengan dan tanpa predator. (c) Selisih koherensi akhir terhadap kawanan tanpa predator yang berukuran sama (± galat baku).](../figures/fig07-predator.png){width=100%}

Rata-rata burung yang tertangkap dalam 250 tick adalah
32,5 dari 100 burung (32,5%),
50,7 dari 300 burung (16,9%), dan
63,3 dari 600 burung (10,6%). Jumlah
absolut tangkapan naik, tetapi proporsinya turun ketika kawanan membesar.

Penurunan proporsi ini adalah **efek pengenceran** (*dilution effect*), bukan
*confusion effect*. Elang di model selalu mengincar burung terdekat dan tidak pernah
"bingung" memilih target, jadi tidak ada mekanisme kebingungan di model. Elang hanya
bisa menangkap satu burung setiap beberapa tick, sehingga tangkapannya hampir tidak
bergantung pada besar kawanan, dan risiko per individu otomatis mengecil ketika
kawanan membesar. Tingkat tangkapan absolutnya juga jauh lebih tinggi daripada di
alam, karena elang selalu lebih cepat daripada burung (0,7 vs 0,5 patch/tick) dan
setiap kontak dalam `catch-radius` pasti berhasil. Angka tangkapan ini karena itu
hanya bermakna sebagai perbandingan antar ukuran kawanan, bukan sebagai prediksi
tingkat keberhasilan raptor sungguhan.

Pengaruh predator terhadap koherensi **tidak konsisten**. Rata-rata selisih koherensi
(tick 50–250) adalah 0,065 untuk 100 burung,
-0,012 untuk 300 burung, dan
0,029 untuk 600 burung. Selisih mentah ini juga
dipengaruhi faktor lain: kawanan yang diserang kehilangan anggota, dan kawanan yang
lebih kecil memang lebih koheren (bagian sebelumnya). Setelah dibandingkan dengan
kawanan tanpa predator yang berukuran sama, selisihnya
0,010 ± 0,015,
-0,043 ± 0,035, dan
0,005 ± 0,022:
semuanya dalam kisaran dua galat baku dari nol. Jadi predator tidak menurunkan
koherensi kawanan secara keseluruhan secara terukur. *Flash expansion* — lubang
yang terbuka di sekitar elang lalu menutup kembali — terlihat jelas pada video demo,
tetapi efeknya lokal pada burung dalam `fear-radius` dan tidak tertangkap oleh
koherensi rata-rata seluruh kawanan.

## Kawanan memecah dan menyatu

![Jumlah sub-kawanan pada run demo (600 burung, predator aktif). Sub-kawanan adalah kelompok burung yang terhubung oleh jarak < 3 patch dan beranggota minimal 30 ekor (5% populasi).](../figures/fig09-sub-kawanan.png){width=95%}

Untuk mengukur pecah–menyatu, jejak posisi run demo dikelompokkan setiap tick:
dua burung dianggap satu kelompok bila jaraknya kurang dari
3 patch (sekitar 1,7 kali jarak tetangga terdekat), dan
kelompok dihitung sebagai sub-kawanan bila beranggota minimal
30 burung. Selama 420 tick, kawanan
memecah menjadi paling banyak 2 sub-kawanan sebanyak
4 kali, dan setiap kali menyatu kembali
(4 peristiwa menyatu). Kawanan terpecah selama
5,5% waktu; sisanya berupa satu kawanan utuh.
Perilaku pecah–menyatu memang muncul, tetapi singkat dan tidak sesering pada video
acuan.

## Kesesuaian dengan video acuan

| Ciri pada video | Muncul di model | Bukti |
|---|---|---|
| Kawanan koheren tanpa pemimpin | ya | koherensi spasial 0,773 tanpa agen pusat (terukur) |
| Bentuk berubah-ubah, berputar di atas roost | ya | vorteks: polarisasi global 0,522 sementara koherensi lokal tinggi (terukur) |
| Kawanan memecah lalu menyatu | ya, jarang | 4 kali pecah dan menyatu kembali dalam 420 tick (terukur, Gambar 9) |
| Flash expansion saat diserang | ya, lokal | terlihat pada video demo; tidak tampak pada koherensi rata-rata (kualitatif) |
| Gelombang belokan menyebar | belum diukur | perubahan arah menjalar lewat alignment lokal secara visual; kecepatan rambat tidak diukur (kualitatif) |

: Perbandingan ciri pada video acuan dengan perilaku model, beserta jenis buktinya.

# Kesimpulan dan saran

## Kesimpulan

1. Tiga aturan lokal Reynolds ditambah tarikan roost sudah cukup menghasilkan
   kawanan yang koheren dan berputar di atas roost tanpa kendali terpusat;
   alignment adalah syarat perlu bagi koherensi arah.
2. Dengan aturan topologis, sekitar 5–7 tetangga terdekat sudah cukup; menambah
   tetangga tidak lagi menambah koherensi secara berarti. Ini konsisten dengan
   (bukan validasi langsung atas) angka 6–7 tetangga pada jalak.
3. Pada jumlah tetangga setara, aturan metrik dan topologis menghasilkan koherensi
   yang hampir sama. Aturan topologis menjaga jumlah tetangga tetap berapa pun
   kerapatannya dan tampak lebih andal pada kawanan renggang, tetapi dalam model ini
   tidak membuat koherensi rata-rata lebih tahan terhadap perubahan ukuran atau
   kerapatan kawanan. Hipotesis pada rumusan masalah kedua hanya terdukung sebagian.
4. Derau menurunkan koherensi secara bertahap mulai sekitar 15 derajat per tick,
   tanpa transisi tajam pada rentang 0–30 derajat.
5. Proporsi burung yang tertangkap turun ketika kawanan membesar (efek
   pengenceran). Predator tidak menurunkan koherensi seluruh kawanan secara
   terukur; *flash expansion* terjadi secara lokal di sekitar elang.

## Saran

Model dapat dikembangkan ke tiga dimensi, menambahkan beberapa predator, hierarki
peran (burung tepi versus pusat), serta memakai data lapangan untuk mengkalibrasi
jarak antar burung. Beberapa pengembangan yang langsung menjawab keterbatasan
laporan ini: (1) memodelkan *confusion effect* secara eksplisit, misalnya peluang
tangkap yang turun bila banyak burung berada di dekat mangsa, lalu
membandingkannya dengan model tanpa efek tersebut; (2) mengukur koherensi lokal di
sekitar elang dan kecepatan rambat gelombang belok; (3) menambah jumlah replikasi
pada kerapatan rendah untuk memastikan keandalan aturan topologis. Validasi
kuantitatif lebih lanjut dapat memakai data posisi 3D seperti pada Ballerini et al.
(2008).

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
| `analysis/verify.py` | uji verifikasi V1–V6 |
| `analysis/analyze.py` | pengolahan tabel BehaviorSpace menjadi gambar |
| `analysis/render_video.py` | render jejak posisi menjadi video dan potret |
| `analysis/make_demo.sh` | menyusun video demo dan GIF dari run 08a dan 08b |
| `out/*.csv` | keluaran mentah BehaviorSpace |
| `figures/*.png` | gambar untuk laporan |
