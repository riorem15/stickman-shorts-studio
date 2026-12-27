# Gaya kaya: dunia padat, tokoh flat (tampilan default)

Dibuat dari perbandingan video kita "Suhepi Tersesat di Gunung" dengan Short referensi "Why Every Train Carries Sand" (t62JpTmUGNs, 61,7 dtk). Kode: `scripts/blender/rich.py` + `build_template.py`. Yang ditiru hanya tekniknya, bukan tokoh, cerita, atau namanya.

## 1. Kenapa video lama terlihat kosong (diukur)
Angka video referensi dan video lama diukur dengan cara yang sama (5 fps, 135×240):

| Ukuran | Referensi | Video lama | Artinya |
|---|---|---|---|
| Detail halus | 23,9 | 10,3 | 2,3× lebih sedikit detail kecil |
| Bidang polos | 26% | 60% | lebih dari separuh layar tidak berisi apa-apa |
| Gerak | 16,7 | 9,9 | kamera dan latar terlalu diam |
| Kontras | 43,8 | 37 | gelap-terang kurang |
| Kejenuhan | 0,33 | 0,47 | warna dasar kita terlalu menyala karena tidak dipecah tekstur |

Penyebab, dari yang paling berpengaruh:
1. **Latar hampir kosong.** Tanah satu bidang warna, pohon beberapa bola. Referensi menebar ribuan benda kecil: kerikil, daun, rumput, bunga, ratusan pohon.
2. **Semua permukaan toon 2 nada.** Tidak ada kasar/mengilap, butiran, lumut, atau pantulan.
3. **Semua benda diberi garis hitam.** Tokoh jadi tidak menonjol. Di referensi **hanya tokoh** yang flat dan bergaris; dunianya tidak.
4. **Terlalu banyak potongan.** 71 potongan dalam 122 dtk, kebanyakan zoom/whip. Referensi membuka dengan satu take ±15,8 dtk dan berpindah adegan lewat kabut/uap ±0,5 dtk yang masuk akal di ceritanya.
5. **Udara kosong.** Tidak ada daun jatuh, debu, uap, percikan, atau kabut.
6. **Penjelasan hanya lewat suara.** Referensi menunjukkan isi benda (x-ray), memberi label, dan memasang panel progres.
7. **Caption terlalu dominan.** Besar, stroke tebal, satu kata. Referensi: 1–3 kata, lebih kecil, stroke tipis, di ±69% tinggi.

Klip uji 8 dtk dengan `rich.py`, diukur `metrik.py`: detail 23 (video lama 8,8), polos 19% (50%), gerak 12,3 (9,8), kontras 41 (37). Rinciannya di `examples/gaya-kaya/README.md`. Angka `metrik.py` sedikit berbeda dari tabel di atas karena rumus hitungnya tidak persis sama; bandingkan hanya sesama hasil `metrik.py`.

## 2. Resep satu adegan (urutannya penting)
1. **Bentuk lahan dulu:** fungsi `path(x, y)` (0 rumput … 1 tanah) dan `hgt(x, y)`; keduanya dipakai semua lapisan. Buat lembah: sisi naik menjauhi jalur.
2. **Minimal lima lapis penutup tanah** dengan `spread()` + `scatter()`: rumput, kerikil, batu, daun gugur, bunga. `focus=(x, y, r)` memadatkan di sekitar kamera.
3. **Bingkai:** pohon di semua arah yang akan dilihat kamera (cek juga arah belakang), beberapa ditaruh manual di kiri-kanan.
4. **Lapisan jauh:** `ridge()` dua lapis, kabut jarak dari `rich_mood`, awan dari `rich_world`.
5. **Satu benda utama dibuat sungguhan:** papan + paku + lumut, tas + tali + saku. Pakai `rivets()`, `stitches()`, `bevel`, bagian terpisah. Jangan satu kotak polos.
6. **Udara:** `drift()` (daun, salju, debu, percikan) dan/atau `steam()`.
7. **Tokoh** dibuat setelah `rich.sticker_chars()`: flat, bergaris, sedikit ikut warna lampu.
8. **Latar depan:** rumput/daun tepat di depan lensa, kamera rendah (z 0,5–1,2), DOF 4–5.

Benda dunia selalu `ol=0` (tanpa garis).

## 3. API `rich.py`
| Fungsi | Guna |
|---|---|
| `rich_scene(f0, f1, samples, blur)` | EEVEE + pantulan layar, AO, motion blur 3 langkah, view transform **Khronos PBR Neutral** |
| `rich_world(clouds)` | langit gradasi + awan |
| `rich_mood(f, nama, SUN, cam, tgt, side)` | cahaya, langit, kabut, rona tokoh sekaligus: `day golden overcast dusk night danger`; parameter bisa ditimpa, mis. `dens=.05` |
| `pbr(nama, warna, warna2, rough, metal, bump, tint, top, trans)` | permukaan bertekstur. `top='#hex'` = lumut/salju di sisi atas; `trans` = daun tembus cahaya; `tint=True` = warna dari palet `spread()` |
| `ground_mat`, `terrain(nama, c, area, res, hgt, path, mat)` | tanah rumput/jalur dengan tepi tidak rata |
| `p_grass p_stone p_leaf p_flower p_conifer p_crown p_trunk` | bentuk kecil siap tebar; bentuk baru: `proto(verts, tris, shade)` |
| `spread(...)` → `scatter(...)` | ribuan benda jadi **beberapa mesh besar** (seluruh set contoh, 3 juta titik, dibangun ±10 dtk) |
| `ridge`, `glow`, `fire`, `steam`, `drift` | pegunungan, lampu berwarna, api + lampu berkedip, uap/asap, partikel |
| `xray(nama)` | cangkang hologram. Tukar dengan cangkang asli lewat `vis` / `vis_range` |
| `take(nama, c, stations, lens, whip, dof)` | satu take dengan beberapa stasiun; antar stasiun whip 9 frame |

## 4. Kamera dan sambungan
- Satu tempat = **satu `take()`** 5–15 dtk dengan 2–5 stasiun: depan → rendah samping → close-up → belakang/x-ray. Sudut berubah tiap 2–3 dtk, tetapi tanpa potongan.
- Ganti tempat atau waktu = `kind: "mist"` di `data.ts`. Beri alasan di gambar: kabut, uap panci, asap, debu. Warna lewat `color`.
- Sambungan lain yang tidak terlihat: whip bertemu whip, benda melintas di depan lensa, masuk ke layar/lubang. Pakai `kind: "none"`.
- `zoom`/`whip` paling banyak 1 dari 4 sambungan. `flash` dan `dip` hanya untuk momen senang/gelap.

## 5. Grafis penjelas (Remotion, `data.ts`)
- `LABELS`: pil + garis penunjuk ke benda. Maksimal 3 sekaligus, muncul berurutan 5–6 frame.
- `HUD`: panel progres (rute, biaya, waktu, level) untuk cerita bertahap. Jangan menumpuk dengan `BADGES` (posisinya sama).
- `BADGES` langkah bernomor, `CROSSES` pilihan salah, `QUESTIONS` bingung, `SHUTTERS` kamera.

## 6. Cerita
- Satu tokoh, satu tempat utama, satu masalah yang naik bertahap (pos 1 → 2 → 3), sebab-akibat jelas.
- Satu sisipan perumpamaan lucu di tengah dan satu lelucon gambar di akhir.

## 7. Biaya render
Laptop ini, 1080×1920, 24 sampel: **4,4 dtk/frame** siang, ±6–7 dtk malam berapi. Gaya toon ±1,1 dtk. Video 60 dtk ≈ 2,5–3 jam, jadi render malam hari.
- Lebih cepat: `SAMPLES=12`, `rich_scene(blur=False)`, kurangi jumlah rumput di belakang, set terpisah disembunyikan dengan `vis_range`.
- Jangan menjalankan dua render Blender sekaligus; totalnya lebih lambat.
- `--look toon` pada `new_project.py` memakai gaya flat lama bila waktunya sempit.

## 8. Lolos sebelum render penuh
- [ ] `python metrik.py <preview.jpg ...>`: detail ≥ 20, polos ≤ 35%, kontras ≥ 40; setelah jadi video: gerak ≥ 12
- [ ] Tidak ada bidang satu warna lebih besar dari kepala tokoh (kecuali langit)
- [ ] ≥ 5 lapis penutup tanah, 2 lapis jauh, 1 jenis partikel
- [ ] Garis hitam hanya di tokoh dan barang bawaannya
- [ ] Latar lebih gelap/lebih kusam daripada tokoh; siluet tokoh terbaca saat gambar dikecilkan
- [ ] Setiap sambungan punya alasan; potongan keras ≤ 1 per 5 dtk
- [ ] Ada minimal satu momen "lihat bagian dalam" atau label penunjuk
