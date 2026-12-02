## APA INI?

Model ini adalah simulasi berbasis agen (agent-based simulation, ABS) untuk
fenomena *murmuration*: ribuan burung bintang (starling) yang terbang
sebagai satu kawanan koheren, berputar di atas tempat tidur (roost),
memecah, lalu menyatu kembali — seperti pada video acuan Tugas Besar II.

Tidak ada pemimpin dan tidak ada cetak biru global. Setiap burung hanya
melihat beberapa tetangga di sekitarnya dan mengikuti tiga aturan lokal
sederhana. Kawanan yang rapi, gelombang belokan, dan ledakan penyebaran
saat diserang elang adalah **perilaku emergent**: akibat dari interaksi
lokal, bukan dari instruksi terpusat.

## BAGAIMANA CARA KERJANYA

Setiap tick, tiap burung menghitung vektor kemudi dari tetangganya:

- **Separation** — menjauh dari tetangga yang jaraknya kurang dari
  `SEPARATION-RADIUS`, dengan bobot `WEIGHT-SEPARATION`. Arah menjauh
  ditimbang dengan 1/jarak² supaya tetangga yang paling dekat paling
  menentukan arah, dan besarnya dikalikan 1–3 sesuai seberapa rapat
  tetangga dalam radius itu. Bila tidak ada tetangga sedekat itu, gaya
  pisah nol.
- **Alignment** — menyelaraskan arah dengan rata-rata vektor arah
  tetangga, bobot `WEIGHT-ALIGNMENT`.
- **Cohesion** — menuju pusat massa tetangga, bobot `WEIGHT-COHESION`.
- **Roost** — tarikan lembut ke titik (0,0), bobot `WEIGHT-ROOST`, yang
  makin kuat bila burung makin jauh. Ini yang membuat kawanan berputar
  di satu tempat seperti burung sungguhan sebelum tidur.

Keempat vektor dijumlahkan dengan bobotnya, hasilnya diubah menjadi arah
terbang. Perubahan arah dibatasi `MAX-TURN` derajat per tick supaya
lintasan melengkung halus (bukan patah-patah), lalu ditambah derau acak
`NOISE-DEG` derajat sebagai ketidaksempurnaan persepsi dan motorik burung.

**Dua mode lingkungan** (switch `TOPOLOGICAL-NEIGHBORS?`):

- `OFF` (metrik): tetangga = semua burung dalam radius `VISION-RADIUS`.
  Ini aturan boids klasik Reynolds (1987).
- `ON` (topologis): tetangga = `TOPOLOGICAL-K` burung terdekat, berapa pun
  jaraknya. Ini mengikuti temuan Ballerini et al. (2008) bahwa bintang
  berinteraksi dengan sekitar 6–7 tetangga terdekat, bukan dengan semua
  burung dalam radius tertentu. `INTERACTION-RADIUS` hanya dipakai sebagai
  batas pencarian agar model tetap cepat.

## METRIK KOHERENSI SPASIAL

`SPATIAL-ORDER` merata-ratakan, untuk setiap burung, keselarasan arah dengan
burung lain di dalam radius ukur tetap 8 patch (`MEASURE-RADIUS`). Karena itu,
metrik ini menjelaskan keselarasan lokal pada skala jarak itu. Pada eksperimen
radius pandang, hanya radius interaksi yang berubah; radius pengukuran tetap,
sehingga nilai antar-radius dapat dibandingkan langsung. Gunakan
`MEAN-INTERACTING` untuk melihat berapa banyak tetangga yang rata-rata dipakai
aturan interaksi. `SPATIAL-ORDER` sendiri tidak mengukur ukuran satu kawanan fisik.

Pada mode topologis, aturan gerak memakai `TOPOLOGICAL-K` tetangga terdekat,
sementara `SPATIAL-ORDER` tetap memakai radius ukur 8 patch untuk mengukur
koherensi.

**Predator** (switch `PREDATOR?`): satu elang mengejar burung terdekat.
Burung dalam `FEAR-RADIUS` menambahkan vektor menjauh dengan bobot
`WEIGHT-FEAR` dan sekaligus melemahkan cohesion, sehingga kawanan memecah
sesaat (*flash expansion*) lalu menyatu kembali — pola yang terlihat pada
rekaman murmuration yang diserang raptor.

## CARA MENGGUNAKAN

1. Tekan **SETUP**, lalu **GO** (tombol GO berjalan terus).
2. Atur `POPULATION` (jumlah burung) dan slider bobot untuk melihat
   perubahan perilaku. `RUN-SEED` membuat hasil dapat diulang persis.
3. Nyalakan `TOPOLOGICAL-NEIGHBORS?` untuk membandingkan aturan topologis
   dengan aturan metrik; nyalakan `PREDATOR?` untuk melihat reaksi
   kawanan terhadap elang.
4. Panel kanan menampilkan polarisasi kawanan dan radius girasi. Nilai
   polarisasi 1 berarti semua burung terbang ke arah yang sama, 0 berarti
   arahnya acak.
5. Tersimpan 18 eksperimen BehaviorSpace: tiga belas skenario bernomor 00–09
   (baseline, sweeps termasuk 05b, predator, demo jejak 08/08a/08b, dan uji
   jalan) serta lima uji verifikasi V1–V5.
6. Eksperimen demo jejak menyimpan CSV ke `out/jejak.csv` dan menutupnya otomatis. Untuk merekam jejak manual, jalankan di Command Center:

   ```
   start-trace "out/jejak.csv"
   repeat 400 [ go trace-tick ]
   stop-trace
   ```

## YANG PERLU DIPERHATIKAN

- Koherensi spasial naik dari sekitar 0,16 ke sekitar 0,77 dalam ~110 tick
  pertama: kawanan mengatur diri sendiri tanpa pemimpin.
- Kawanan berputar mengelilingi roost; bentuknya terus berubah tapi
  koherensinya bertahan.
- Dengan aturan topologis, koherensi sudah mendatar mulai `TOPOLOGICAL-K`
  sekitar 5–7, dan jumlah tetangga yang dipakai tetap k berapa pun
  kerapatannya. Dengan aturan metrik, jumlah tetangga yang dipakai ikut
  naik-turun mengikuti kerapatan kawanan.
- Saat `PREDATOR?` menyala, kawanan membuka lubang di sekitar elang
  (flash expansion) lalu menutup lagi.

## YANG BISA DICOBA

- Bandingkan `TOPOLOGICAL-K` = 1, 3, 7, 12: kapan kawanan mulai koheren?
- Naikkan `NOISE-DEG` sedikit demi sedikit: koherensi turun bertahap
  mulai sekitar 15 derajat, tanpa transisi tajam pada rentang 0–30.
- Set `WEIGHT-ALIGNMENT` = 0: cohesion dan separation saja tidak cukup
  menghasilkan kawanan yang bergerak searah.
- Ubah `POPULATION` dari 50 ke 1000: apakah polarisasi berubah? Apakah
  radius kawanan berubah?
- Nyalakan predator dan amati `CAUGHT`: proporsi yang tertangkap turun
  ketika kawanan membesar (efek pengenceran). Model ini sengaja tidak
  memodelkan *confusion effect* — elang selalu mengincar burung terdekat —
  jadi coba tambahkan sendiri, misalnya peluang tangkap yang turun bila
  banyak burung berada di dekat mangsa.

## FITUR NETLOGO YANG DIPAKAI

- `min-n-of` untuk lingkungan topologis (k tetangga terdekat).
- `unit-vector` buatan sendiri untuk operasi vektor, karena NetLogo tidak
  punya tipe vektor bawaan.
- `subtract-headings` + `MAX-TURN` untuk membatasi laju belok.
- BehaviorSpace dengan `--experiment` dijalankan headless lewat
  `netlogo-headless.sh`, lalu diolah dengan Python (pandas, matplotlib).
- `file-open`/`file-print` untuk merekam jejak posisi burung menjadi CSV
  yang dipakai membuat video demo.

## MODEL TERKAIT

- Flocking (Models Library, Biology) — model boids klasik; model ini
  menambahkan roost, predator, dan lingkungan topologis.
- Wolf Sheep Predation — contoh perilaku emergent predator–mangsa.
- Ants — contoh agen dengan aturan lokal sederhana.

## KREDIT DAN REFERENSI

Model disusun oleh Ahmad Ibrahim dan Faqih Muhammad Syuhada untuk Tugas Besar II
Pemodelan dan Simulasi.

- Reynolds, C. W. (1987). Flocks, herds and schools: A distributed
  behavioral model. *SIGGRAPH '87*, 25–34.
- Ballerini, M., et al. (2008). Interaction ruling animal collective
  behavior depends on topological rather than metric distance: Evidence
  from a field study. *PNAS*, 105(4), 1232–1237.
- Cavagna, A., et al. (2010). Scale-free correlations in starling flocks.
  *PNAS*, 107(26), 11865–11870.
- Wilensky, U. (1999). NetLogo Flocking model. Center for Connected
  Learning, Northwestern University.
