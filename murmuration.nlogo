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
  spatial-order          ;; koherensi spasial: keseragaman arah burung dalam radius ukur TETAP (measure-radius)
  mean-interacting       ;; rata-rata jumlah tetangga yang benar-benar dipakai aturan interaksi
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
      ;; tidak mengempis jadi satu titik (aktif hanya bila ada tetangga
      ;; dalam separation-radius)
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
  let sep-skala (1 + 2 * sep-mag)   ;; pengali gaya pisah: 1 saat renggang, sampai 3 saat sangat padat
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
    ;; metrik lingkungan berbiaya O(n^2); sampel tiap 5 tick sudah cukup
    if ticks mod 5 = 0 [
      set mean-nnd mean [ nearest-neighbor-distance ] of birds
      set mean-neighbors mean [ count other birds in-radius vision-radius ] of birds
      set local-order mean [ local-polarisasi ] of birds
      set spatial-order mean [ spatial-polarisasi ] of birds
      ;; with-local-randomness: pengukuran ini tidak boleh menggeser urutan
      ;; bilangan acak, supaya lintasan burung tidak berubah karena diukur
      with-local-randomness [
        set mean-interacting mean [ count neighbors-of-bird ] of birds
      ]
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
    set mean-interacting 0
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

to-report measure-radius
  ;; radius ukur koherensi: KONSTAN 8 patch, sengaja tidak terikat ke slider
  ;; vision-radius, supaya semua konfigurasi (termasuk sweep vision-radius
  ;; pada mode metrik) diukur dengan penggaris yang sama
  report 8
end

to-report spatial-polarisasi
  ;; seberapa searah burung ini dengan burung-burung di sekitarnya dalam radius
  ;; ukur tetap; tidak bergantung pada aturan interaksi maupun slider yang dipakai
  let nb other birds in-radius measure-radius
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
  go-trace-sampai 420
end

to go-trace-sampai [ batas ]
  ;; dipakai 08a/08b: satu langkah + rekam jejak; berkas ditutup saat tick = batas
  if not any? birds [
    stop-trace
    stop
  ]
  go
  trace-tick
  if ticks >= batas [ stop-trace ]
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
@#$#@#$#@
GRAPHICS-WINDOW
250
10
755
516
-1
-1
5.0
1
10
1
1
1
0
1
1
1
-50
50
-50
50
1
1
1
ticks
30.0

BUTTON
5
10
78
43
NIL
setup
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
83
10
156
43
NIL
go
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
0

SLIDER
4
50
237
83
population
population
20
1000
300
10
1
burung
HORIZONTAL

SLIDER
4
84
237
117
vision-radius
vision-radius
1
15
8
0.5
1
patch
HORIZONTAL

SLIDER
4
118
237
151
topological-k
topological-k
1
15
7
1
1
tetangga
HORIZONTAL

SLIDER
4
152
237
185
interaction-radius
interaction-radius
3
25
15
0.5
1
patch
HORIZONTAL

SLIDER
4
186
237
219
separation-radius
separation-radius
0.5
6
2.5
0.25
1
patch
HORIZONTAL

SLIDER
4
220
237
253
weight-separation
weight-separation
0
3
1.5
0.1
1
bobot
HORIZONTAL

SLIDER
4
254
237
287
weight-alignment
weight-alignment
0
3
1
0.1
1
bobot
HORIZONTAL

SLIDER
4
288
237
321
weight-cohesion
weight-cohesion
0
3
0.5
0.1
1
bobot
HORIZONTAL

SLIDER
4
322
237
355
weight-roost
weight-roost
0
2
0.5
0.05
1
bobot
HORIZONTAL

SLIDER
4
356
237
389
noise-deg
noise-deg
0
30
5
0.5
1
derajat
HORIZONTAL

SLIDER
4
390
237
423
speed-birds
speed-birds
0.1
1.5
0.5
0.05
1
patch/tick
HORIZONTAL

SLIDER
4
424
237
457
max-turn
max-turn
1
45
20
1
1
derajat
HORIZONTAL

SLIDER
4
458
237
491
fear-radius
fear-radius
0
20
6
0.5
1
patch
HORIZONTAL

SLIDER
4
492
237
525
weight-fear
weight-fear
0
10
3
0.5
1
bobot
HORIZONTAL

SLIDER
4
526
237
559
falcon-speed
falcon-speed
0.1
2
0.7
0.05
1
patch/tick
HORIZONTAL

SLIDER
4
560
237
593
catch-radius
catch-radius
0.1
3
0.6
0.1
1
patch
HORIZONTAL

SLIDER
4
594
237
627
run-seed
run-seed
1
1000
42
1
1
seed
HORIZONTAL

SWITCH
5
632
170
665
predator?
predator?
1
1
-1000

SWITCH
5
668
170
701
topologis?
topological-neighbors?
0
1
-1000

MONITOR
176
632
245
665
polarisasi
precision order-parameter 3
3
1
11

MONITOR
176
668
245
701
NND
precision mean-nnd 2
3
1
11

PLOT
250
525
500
700
polarisasi kawanan
waktu (tick)
polarisasi
0
400
0
1
true
true
"" ""
PENS
"polarisasi" 1.0 0 -16777216 true "" "plot order-parameter"

PLOT
505
525
755
700
ukuran kawanan
waktu (tick)
Rg (patch)
0
400
0
50
true
true
"" ""
PENS
"radius girasi" 1.0 0 -7500403 true "" "plot radius-gyr"
@#$#@#$#@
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
@#$#@#$#@
default
true
0
Polygon -7500403 true true 150 5 40 250 150 205 260 250

airplane
true
0
Polygon -7500403 true true 150 0 135 15 120 60 120 105 15 165 15 195 120 180 135 240 105 270 120 285 150 270 180 285 210 270 165 240 180 180 285 195 285 165 180 105 180 60 165 15

arrow
true
0
Polygon -7500403 true true 150 0 0 150 105 150 105 293 195 293 195 150 300 150

box
false
0
Polygon -7500403 true true 150 285 285 225 285 75 150 135
Polygon -7500403 true true 150 135 15 75 150 15 285 75
Polygon -7500403 true true 15 75 15 225 150 285 150 135
Line -16777216 false 150 285 150 135
Line -16777216 false 150 135 15 75
Line -16777216 false 150 135 285 75

bug
true
0
Circle -7500403 true true 96 182 108
Circle -7500403 true true 110 127 80
Circle -7500403 true true 110 75 80
Line -7500403 true 150 100 80 30
Line -7500403 true 150 100 220 30

butterfly
true
0
Polygon -7500403 true true 150 165 209 199 225 225 225 255 195 270 165 255 150 240
Polygon -7500403 true true 150 165 89 198 75 225 75 255 105 270 135 255 150 240
Polygon -7500403 true true 139 148 100 105 55 90 25 90 10 105 10 135 25 180 40 195 85 194 139 163
Polygon -7500403 true true 162 150 200 105 245 90 275 90 290 105 290 135 275 180 260 195 215 195 162 165
Polygon -16777216 true false 150 255 135 225 120 150 135 120 150 105 165 120 180 150 165 225
Circle -16777216 true false 135 90 30
Line -16777216 false 150 105 195 60
Line -16777216 false 150 105 105 60

car
false
0
Polygon -7500403 true true 300 180 279 164 261 144 240 135 226 132 213 106 203 84 185 63 159 50 135 50 75 60 0 150 0 165 0 225 300 225 300 180
Circle -16777216 true false 180 180 90
Circle -16777216 true false 30 180 90
Polygon -16777216 true false 162 80 132 78 134 135 209 135 194 105 189 96 180 89
Circle -7500403 true true 47 195 58
Circle -7500403 true true 195 195 58

circle
false
0
Circle -7500403 true true 0 0 300

circle 2
false
0
Circle -7500403 true true 0 0 300
Circle -16777216 true false 30 30 240

cow
false
0
Polygon -7500403 true true 200 193 197 249 179 249 177 196 166 187 140 189 93 191 78 179 72 211 49 209 48 181 37 149 25 120 25 89 45 72 103 84 179 75 198 76 252 64 272 81 293 103 285 121 255 121 242 118 224 167
Polygon -7500403 true true 73 210 86 251 62 249 48 208
Polygon -7500403 true true 25 114 16 195 9 204 23 213 25 200 39 123

cylinder
false
0
Circle -7500403 true true 0 0 300

dot
false
0
Circle -7500403 true true 90 90 120

face happy
false
0
Circle -7500403 true true 8 8 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Polygon -16777216 true false 150 255 90 239 62 213 47 191 67 179 90 203 109 218 150 225 192 218 210 203 227 181 251 194 236 217 212 240

face neutral
false
0
Circle -7500403 true true 8 7 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Rectangle -16777216 true false 60 195 240 225

face sad
false
0
Circle -7500403 true true 8 8 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Polygon -16777216 true false 150 168 90 184 62 210 47 232 67 244 90 220 109 205 150 198 192 205 210 220 227 242 251 229 236 206 212 183

fish
false
0
Polygon -1 true false 44 131 21 87 15 86 0 120 15 150 0 180 13 214 20 212 45 166
Polygon -1 true false 135 195 119 235 95 218 76 210 46 204 60 165
Polygon -1 true false 75 45 83 77 71 103 86 114 166 78 135 60
Polygon -7500403 true true 30 136 151 77 226 81 280 119 292 146 292 160 287 170 270 195 195 210 151 212 30 166
Circle -16777216 true false 215 106 30

flag
false
0
Rectangle -7500403 true true 60 15 75 300
Polygon -7500403 true true 90 150 270 90 90 30
Line -7500403 true 75 135 90 135
Line -7500403 true 75 45 90 45

flower
false
0
Polygon -10899396 true false 135 120 165 165 180 210 180 240 150 300 165 300 195 240 195 195 165 135
Circle -7500403 true true 85 132 38
Circle -7500403 true true 130 147 38
Circle -7500403 true true 192 85 38
Circle -7500403 true true 85 40 38
Circle -7500403 true true 177 40 38
Circle -7500403 true true 177 132 38
Circle -7500403 true true 70 85 38
Circle -7500403 true true 130 25 38
Circle -7500403 true true 96 51 108
Circle -16777216 true false 113 68 74
Polygon -10899396 true false 189 233 219 188 249 173 279 188 234 218
Polygon -10899396 true false 180 255 150 210 105 210 75 240 135 240

house
false
0
Rectangle -7500403 true true 45 120 255 285
Rectangle -16777216 true false 120 210 180 285
Polygon -7500403 true true 15 120 150 15 285 120
Line -16777216 false 30 120 270 120

leaf
false
0
Polygon -7500403 true true 150 210 135 195 120 210 60 210 30 195 60 180 60 165 15 135 30 120 15 105 40 104 45 90 60 90 90 105 105 120 120 120 105 60 120 60 135 30 150 15 165 30 180 60 195 60 180 120 195 120 210 105 240 90 255 90 263 104 285 105 270 120 285 135 240 165 240 180 270 195 240 210 180 210 165 195
Polygon -7500403 true true 135 195 135 240 120 255 105 255 105 285 135 285 165 240 165 195

line
true
0
Line -7500403 true 150 0 150 300

line half
true
0
Line -7500403 true 150 0 150 150

pentagon
false
0
Polygon -7500403 true true 150 15 15 120 60 285 240 285 285 120

person
false
0
Circle -7500403 true true 110 5 80
Polygon -7500403 true true 105 90 120 195 90 285 105 300 135 300 150 225 165 300 195 300 210 285 180 195 195 90
Rectangle -7500403 true true 127 79 172 94
Polygon -7500403 true true 195 90 240 150 225 180 165 105
Polygon -7500403 true true 105 90 60 150 75 180 135 105

plant
false
0
Rectangle -7500403 true true 135 90 165 300
Polygon -7500403 true true 135 255 90 210 45 195 75 255 135 285
Polygon -7500403 true true 165 255 210 210 255 195 225 255 165 285
Polygon -7500403 true true 135 180 90 135 45 120 75 180 135 210
Polygon -7500403 true true 165 180 165 210 225 180 255 120 210 135
Polygon -7500403 true true 135 105 90 60 45 45 75 105 135 135
Polygon -7500403 true true 165 105 165 135 225 105 255 45 210 60
Polygon -7500403 true true 135 90 120 45 150 15 180 45 165 90

square
false
0
Rectangle -7500403 true true 30 30 270 270

square 2
false
0
Rectangle -7500403 true true 30 30 270 270
Rectangle -16777216 true false 60 60 240 240

star
false
0
Polygon -7500403 true true 151 1 185 108 298 108 207 175 242 282 151 216 59 282 94 175 3 108 116 108

target
false
0
Circle -7500403 true true 0 0 300
Circle -16777216 true false 30 30 240
Circle -7500403 true true 60 60 180
Circle -16777216 true false 90 90 120
Circle -7500403 true true 120 120 60

tree
false
0
Circle -7500403 true true 118 3 94
Rectangle -6459832 true false 120 195 180 300
Circle -7500403 true true 65 21 108
Circle -7500403 true true 116 41 127
Circle -7500403 true true 45 90 120
Circle -7500403 true true 104 74 152

triangle
false
0
Polygon -7500403 true true 150 30 15 255 285 255

triangle 2
false
0
Polygon -7500403 true true 150 30 15 255 285 255
Polygon -16777216 true false 151 99 225 223 75 224

truck
false
0
Rectangle -7500403 true true 4 45 195 187
Polygon -7500403 true true 296 193 296 150 259 134 244 104 208 104 207 194
Rectangle -1 true false 195 60 195 105
Polygon -16777216 true false 238 112 252 141 219 141 218 112
Circle -16777216 true false 234 174 42
Rectangle -7500403 true true 181 185 214 194
Circle -16777216 true false 144 174 42
Circle -16777216 true false 24 174 42
Circle -7500403 false true 24 174 42
Circle -7500403 false true 144 174 42
Circle -7500403 false true 234 174 42

turtle
true
0
Polygon -10899396 true false 215 204 240 233 246 254 228 266 215 252 193 210
Polygon -10899396 true false 195 90 225 75 245 75 260 89 269 108 261 124 240 105 225 105 210 105
Polygon -10899396 true false 105 90 75 75 55 75 40 89 31 108 39 124 60 105 75 105 90 105
Polygon -10899396 true false 132 85 134 64 107 51 108 17 150 2 192 18 192 52 169 65 172 87
Polygon -10899396 true false 85 204 60 233 54 254 72 266 85 252 107 210
Polygon -7500403 true true 119 75 179 75 209 101 224 135 220 225 175 261 128 261 81 224 74 135 88 99

wheel
false
0
Circle -7500403 true true 3 3 294
Circle -16777216 true false 30 30 240
Line -7500403 true 150 285 150 15
Line -7500403 true 15 150 285 150
Circle -7500403 true true 120 120 60
Line -7500403 true 216 40 79 269
Line -7500403 true 40 84 269 221
Line -7500403 true 40 216 269 79
Line -7500403 true 84 40 221 269

x
false
0
Polygon -7500403 true true 270 75 225 30 30 225 75 270
Polygon -7500403 true true 30 75 75 30 270 225 225 270
@#$#@#$#@
NetLogo 7.0.4
@#$#@#$#@

@#$#@#$#@

@#$#@#$#@
<experiments>
  <experiment name="00 uji cepat" repetitions="1" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="10"/>
    <metric>order-parameter</metric>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
      <value value="2"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="01 baseline" repetitions="1" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="400"/>
    <metric>order-parameter</metric>
    <metric>spatial-order</metric>
    <metric>local-order</metric>
    <metric>mean-nnd</metric>
    <metric>radius-gyr</metric>
    <metric>mean-neighbors</metric>
    <metric>mean-dist-roost</metric>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
      <value value="7"/>
      <value value="8"/>
      <value value="9"/>
      <value value="10"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="02 sweep-k-topologis" repetitions="1" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="250"/>
    <metric>spatial-order</metric>
    <metric>order-parameter</metric>
    <metric>mean-nnd</metric>
    <metric>radius-gyr</metric>
    <metric>mean-interacting</metric>
    <enumeratedValueSet variable="topological-neighbors?">
      <value value="true"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="topological-k">
      <value value="1"/>
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
      <value value="7"/>
      <value value="8"/>
      <value value="9"/>
      <value value="10"/>
      <value value="11"/>
      <value value="12"/>
      <value value="13"/>
      <value value="14"/>
      <value value="15"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
      <value value="7"/>
      <value value="8"/>
      <value value="9"/>
      <value value="10"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="03 sweep-derau" repetitions="1" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="250"/>
    <metric>spatial-order</metric>
    <metric>order-parameter</metric>
    <metric>mean-nnd</metric>
    <enumeratedValueSet variable="noise-deg">
      <value value="0"/>
      <value value="2"/>
      <value value="4"/>
      <value value="6"/>
      <value value="8"/>
      <value value="10"/>
      <value value="12"/>
      <value value="15"/>
      <value value="20"/>
      <value value="25"/>
      <value value="30"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
      <value value="7"/>
      <value value="8"/>
      <value value="9"/>
      <value value="10"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="04 sweep-bobot-alignment" repetitions="1" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="250"/>
    <metric>spatial-order</metric>
    <metric>order-parameter</metric>
    <enumeratedValueSet variable="weight-alignment">
      <value value="0.0"/>
      <value value="0.25"/>
      <value value="0.5"/>
      <value value="0.75"/>
      <value value="1.0"/>
      <value value="1.25"/>
      <value value="1.5"/>
      <value value="1.75"/>
      <value value="2.0"/>
      <value value="2.25"/>
      <value value="2.5"/>
      <value value="2.75"/>
      <value value="3.0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
      <value value="7"/>
      <value value="8"/>
      <value value="9"/>
      <value value="10"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="05 sweep-populasi" repetitions="1" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="250"/>
    <metric>spatial-order</metric>
    <metric>order-parameter</metric>
    <metric>mean-nnd</metric>
    <metric>radius-gyr</metric>
    <metric>mean-neighbors</metric>
    <metric>mean-interacting</metric>
    <enumeratedValueSet variable="topological-neighbors?">
      <value value="true"/>
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="population">
      <value value="50"/>
      <value value="100"/>
      <value value="200"/>
      <value value="300"/>
      <value value="500"/>
      <value value="800"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="05b sweep-populasi-metrik-r4" repetitions="1" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="250"/>
    <metric>spatial-order</metric>
    <metric>order-parameter</metric>
    <metric>mean-nnd</metric>
    <metric>radius-gyr</metric>
    <metric>mean-neighbors</metric>
    <metric>mean-interacting</metric>
    <enumeratedValueSet variable="topological-neighbors?">
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="vision-radius">
      <value value="4"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="population">
      <value value="50"/>
      <value value="100"/>
      <value value="200"/>
      <value value="300"/>
      <value value="500"/>
      <value value="800"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="06 sweep-radius-pandang" repetitions="1" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="250"/>
    <metric>spatial-order</metric>
    <metric>order-parameter</metric>
    <metric>mean-neighbors</metric>
    <metric>mean-interacting</metric>
    <enumeratedValueSet variable="topological-neighbors?">
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="vision-radius">
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
      <value value="8"/>
      <value value="10"/>
      <value value="12"/>
      <value value="15"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="08 demo jejak" repetitions="1" runMetricsEveryStep="true">
    <setup>setup start-trace "out/jejak.csv"</setup>
    <go>go-trace</go>
    <timeLimit steps="420"/>
    <metric>spatial-order</metric>
    <enumeratedValueSet variable="population">
      <value value="600"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="predator?">
      <value value="true"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="7"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="08a video vorteks" repetitions="1" runMetricsEveryStep="true">
    <setup>setup start-trace "out/jejak-a.csv"</setup>
    <go>go-trace-sampai 400</go>
    <timeLimit steps="400"/>
    <metric>spatial-order</metric>
    <enumeratedValueSet variable="population">
      <value value="600"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="predator?">
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="7"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="08b video predator" repetitions="1" runMetricsEveryStep="true">
    <setup>setup start-trace "out/jejak-b.csv"</setup>
    <go>go-trace-sampai 300</go>
    <timeLimit steps="300"/>
    <metric>spatial-order</metric>
    <enumeratedValueSet variable="population">
      <value value="600"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="predator?">
      <value value="true"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="7"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="09 uji jalan" repetitions="1" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="150"/>
    <metric>order-parameter</metric>
    <metric>spatial-order</metric>
    <metric>mean-nnd</metric>
    <metric>radius-gyr</metric>
    <metric>count birds</metric>
    <enumeratedValueSet variable="run-seed">
      <value value="42"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="V1 burung tunggal" repetitions="1" runMetricsEveryStep="true">
    <setup>setup-uji-satu-burung</setup>
    <go>go</go>
    <timeLimit steps="20"/>
    <metric>[heading] of one-of birds</metric>
    <metric>[ycor] of one-of birds</metric>
    <metric>count birds</metric>
    <enumeratedValueSet variable="weight-roost">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="noise-deg">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="V2 dua burung berpisah" repetitions="1" runMetricsEveryStep="true">
    <setup>setup-uji-dua-dekat</setup>
    <go>go</go>
    <timeLimit steps="60"/>
    <metric>mean-nnd</metric>
    <enumeratedValueSet variable="weight-alignment">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="weight-cohesion">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="weight-roost">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="noise-deg">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="V3 dua burung sejajar" repetitions="1" runMetricsEveryStep="true">
    <setup>setup-uji-dua-sejajar</setup>
    <go>go</go>
    <timeLimit steps="80"/>
    <metric>[heading] of bird 0</metric>
    <metric>[heading] of bird 1</metric>
    <enumeratedValueSet variable="weight-separation">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="weight-cohesion">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="weight-roost">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="noise-deg">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="V4 jumlah burung tetap" repetitions="1" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="30"/>
    <metric>count birds</metric>
    <enumeratedValueSet variable="predator?">
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="population">
      <value value="300"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="V5 predator menangkap" repetitions="1" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="300"/>
    <metric>count birds</metric>
    <metric>caught</metric>
    <enumeratedValueSet variable="predator?">
      <value value="true"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="population">
      <value value="50"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="07 predator" repetitions="1" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="250"/>
    <metric>spatial-order</metric>
    <metric>order-parameter</metric>
    <metric>radius-gyr</metric>
    <metric>caught</metric>
    <metric>min-pred-dist</metric>
    <metric>count birds</metric>
    <enumeratedValueSet variable="predator?">
      <value value="false"/>
      <value value="true"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="population">
      <value value="100"/>
      <value value="300"/>
      <value value="600"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="run-seed">
      <value value="1"/>
      <value value="2"/>
      <value value="3"/>
      <value value="4"/>
      <value value="5"/>
      <value value="6"/>
    </enumeratedValueSet>
  </experiment>
</experiments>
@#$#@#$#@

@#$#@#$#@
default
0.0
-0.2 0 0.0 1.0
0.0 1 1.0 0.0
0.2 0 0.0 1.0
link direction
true
0
Line -7500403 true 150 150 90 180
Line -7500403 true 150 150 210 180
@#$#@#$#@
0
@#$#@#$#@

