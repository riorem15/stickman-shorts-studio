# Gaya visual — Style Bible

> **Diperbarui 2026-12-12.** Bentuk dan akting tokoh di file ini tetap berlaku. Untuk **lingkungan, shading dunia, kamera, dan transisi**, `09-gaya-kaya.md` yang dipakai bila isinya berbeda: dunia bertekstur tanpa garis hitam, take panjang, sambungan kabut.

Dipelajari dari 4 Shorts karya channel lain (2026-12-09). Tonton di `https://www.youtube.com/shorts/<ID>`:
1. "The Spike Effect" — fRiuArwaa5E (60 dtk)
2. "He Could Spot Winning Tickets Just by Looking" — DEe0iKH4KIw (63 dtk)
3. "Why Cashiers Keep Winning The Lottery" — VKsamN3Fk4U (58 dtk)
4. "The Job Nobody Wants in Japan" — 0m6G8pDtzNs (61 dtk)

Cuplikan video itu tidak disertakan di repo. **Sebelum mendesain, buka dengan Read** contoh hasil render sendiri di `examples/gaya-kaya/` dan `examples/sumur-jernih/`. Kalau ada folder `referensi/` buatanmu sendiri di folder skill, buka juga 3–5 gambarnya.

> Aturan orisinalitas: tiru *gaya visual* (bentuk, shading, warna, ritme), bukan konten channel aslinya. Buat karakter, nama, cerita, logo, dan teks sendiri. Jangan menyalin nama karakter atau branding dari referensi.

---

## 1. Format & ritme
- **Vertikal 9:16, 1080×1920, 30 fps.** fps diukur dari referensi, hasilnya 30.
- Durasi **55–65 detik**. Isinya narasi voice-over yang bercerita, dengan premis "Kenapa X…?", "Bagaimana kalau…", atau "Pekerjaan yang tidak ada yang mau".
- **Pergantian shot setiap 2–3 detik**, jadi sekitar 20–28 shot per video. Tidak boleh ada frame yang diam: kamera **selalu bergerak**, misalnya push-in pelan, pan, atau orbit kecil.
- Hook di 1–2 detik pertama: close-up objek dramatis atau ekspresi karakter yang ekstrem.
- Struktur cerita: premis → tokoh utama → eskalasi → twist/punchline lucu di akhir.
- Audio referensi **tidak diverifikasi** (tidak terdengar saat analisis). Asumsikan VO + musik latar ringan + SFX (whoosh, pop, ding).

## 2. Karakter (paling penting)
**Anatomi, dari atas ke bawah. Tinggi total ≈ 4,5–5 "unit kepala" jika badan penuh terlihat:**
- **Kepala:** lingkaran hampir sempurna dan BESAR, lebarnya ≈ 1–1,2× lebar badan. Tidak ada leher; kepala menumpuk langsung di atas badan dan sedikit menutupinya.
- **Rambut:** bentuk "helm"/bowl cut solid yang menutup atas kepala sampai ⅓–½ tinggi kepala, dan dari belakang menutup penuh. Variasi: poni lurus, jambul/cowlick melengkung ke atas, keriting afro (tekstur bulatan kecil), klimis belah samping, uban abu-abu. Rambut diberi 2–4 **goresan highlight** lebih terang yang mengikuti arah rambut.
- **Wajah (sangat minimal, tanpa hidung dan telinga):**
  - Mata normal: oval hitam kecil vertikal, kadang dengan titik highlight putih.
  - Mata kaget/takut: lingkaran putih besar bergaris tebal dengan pupil titik hitam kecil.
  - Mata senang: lengkung "∩" (tertutup senyum).
  - Mata bosan/sinis: oval dengan kelopak datar setengah menutup.
  - Alis: goresan hitam pendek dan tebal yang meruncing. Alis adalah sumber utama emosi (miring = marah, naik = kaget, datar = bosan).
  - Mulut: bentuk hitam kecil. Variasinya: senyum tipis, seringai lebar dengan deretan gigi putih (grid), garis bergelombang (cemas), "o" kecil, atau senyum miring/smirk.
  - Ekstra: kumis tebal cokelat, kacamata kotak hitam, keringat tetes biru muda, titik-titik janggut.
- **Badan:** bentuk **kacang/kapsul** (pill) membulat, sedikit lebih sempit di atas. Warnanya solid sesuai pakaian, tanpa lengan baju. Detail pakaian digambar *di permukaan* badan: tali lanyard + kartu ID, dasi, name tag ("KYLE"), kerah, rompi hi-vis dengan strip reflektif, setelan jas dengan kerah, kancing.
- **Lengan & kaki: GARIS LIDI** dengan ketebalan seragam (≈ 1/12 lebar kepala) dan warna gelap (#2B2222). Pada referensi 1 warnanya taupe (#6E5650). Lengan menekuk di siku secara halus, seperti kurva, bukan sudut tajam. Kaki **panjang dan kurus**, ≈ 40–45% tinggi tubuh.
- **Tangan:** **bola bulat** gelap tanpa jari. Saat memegang benda, bola "menempel" ke objek.
- **Kaki/sepatu:** sering tidak terlihat. Kalau tampak, bentuknya sepatu oval cokelat sederhana.
- **Garis luar (outline):** tebal dan rapi, warna **cokelat-hitam #241C1C** (bukan hitam murni), ≈ 6–8 px pada 1080p untuk close-up, dan lebih tipis untuk objek jauh. Ketebalannya konsisten seperti tinta.

**Shading karakter:** cel/toon 2 nada dengan gradasi halus.
- Kepala putih krem #F4F1EC, dengan bayangan lembut ke abu-lavender #D6D1DA di sisi bawah/berlawanan cahaya.
- Badan: warna dasar + sisi gelap ±15–20% lebih gelap ke arah tepi.
- Pada adegan malam/lampu hangat, kepala ikut tertint warna cahaya (oranye/biru).

**Akting/gerak karakter:** pose simpel dan jelas, hold lama dengan ganti ekspresi. Gerakan lengan berupa ayunan kurva (pegang ponsel, minum, angkat tangan menang). Sedikit squash/bounce saat kaget. Dua karakter sering diletakkan berdampingan dekat kamera untuk reaksi. Karakter latar pakai pose diam dengan variasi warna baju.

## 3. Lingkungan & objek
Ada dua mode yang terlihat:
- **Mode A (utama, video 2–4): 3D toon-shaded + outline Line Art.** Ini paling cocok untuk Blender.
  - Ruang interior realistis secara perspektif (kantor, toko kelontong/kasir, loket hadiah, ruang tunggu, gudang kecil), dimodelkan low-poly dengan sudut tegas.
  - **Semua tepi bergaris hitam-cokelat** (Line Art/Freestyle), ketebalannya mengikuti jarak.
  - Material dibuat dari warna flat + gradasi lembut, ditambah **tekstur halus**: bintik terrazzo di lantai, garis bata di dinding (bata hijau mint/lime), grid plafon kantor, serat kayu di meja/konter, papan gabus berbintik.
  - Objek props jelas dan terbaca: mesin lotre, kartu gosok, ponsel, gelas minuman dengan payung, jam dinding merah, rak warna-warni, kardus "DESK STUFF", panel saklar berlabel. Teks/label di objek dipakai untuk humor.
- **Mode B (video 1): karakter 2D di atas kota 3D semi-realistis** (gaya aset game: gedung bata merah/teal, mobil warna-warni mengilap, langit biru bergradasi, bayangan lembut, bloom). Karakter tetap flat 2D bergaris. Pakai mode ini untuk adegan jalanan atau kota besar.

**Pencahayaan:**
- Siang interior: terang merata (key lembut + ambient tinggi), bayangan kontak tipis.
- **Patch cahaya dramatis**: sinar matahari dari jendela berupa bidang kuning keras di dinding, atau pola bayangan tirai/blinds bergaris.
- Malam: dominan biru/ungu, ditambah sumber hangat (lampu jalan, lampu dinding) dengan **glow/bloom** kuat.
- Lampu gantung plafon ditampilkan dengan glow putih.

## 4. Palet warna (perkiraan dari frame)
- Outline / tungkai: #241C1C, #2B2222 (alternatif taupe #6E5650)
- Kulit/kepala: #F4F1EC, bayangan #D6D1DA
- Rambut cokelat: dasar #8A4B1E, highlight #B8733A, gelap #5A2E12. Rambut hitam: #1E1E26 dengan highlight #4A4A5A
- Baju (jenuh, cerah): oranye-mustard #E8A21C, merah #E0352B, teal #2E9E9A, biru royal #2648B8, ungu #8E5BD0, hijau #3BB54A, kuning #F2C21B, navy jas #1F2E5A, hi-vis #C8E62B
- Interior: karpet biru elektrik #1E4FD8, dinding bata mint #8FD3A8 / lime #9CC46A, dinding kuning #F2C21B, aksen teal #1FA9A6, plafon putih #EEF0F4, kayu #C98A4B
- Malam: ungu #3A2A6B → magenta #C14FB0, bulan pink pucat #F6D6EE, air biru #2E5BD8
- Aksen cahaya: emas hangat #FFC24A, glow #FFE9A8

Prinsip: saturasi tinggi tapi tidak neon. Setiap shot punya 1 warna dominan latar + 1 warna kontras untuk baju karakter. Hitam murni hanya dipakai untuk pupil.

## 5. Motion graphic & efek
- **Kamera:** push-in pelan konstan (zoom 1.0→1.15 per shot) dan sesekali pan/orbit. Ada juga POV orang pertama dengan tangan lidi yang memegang objek.
- **Transisi cepat** antar shot: zoom-punch, whip pan, atau slide dengan motion blur (di referensi terlihat frame ganda/terpotong saat transisi). Durasi 4–8 frame.
- **Depth of field:** latar di-blur saat close-up karakter.
- **Iris/spotlight vignette:** lingkaran terang di tengah, sisa layar gelap, ditambah garis-garis kecepatan (speed lines) untuk momen "rahasia" atau penekanan.
- **Kilau/sparkle:** bintang 4 titik putih dengan glow pada objek penting (paku, kartu menang, ponsel).
- **Glow emphasis:** angka atau objek kunci menyala kuning-emas. Objek "pemenang" dibuat bercahaya, sementara yang lain lebih gelap.
- **Efek kartun:** serpihan benturan kuning, tetes keringat, garis kaget.
- **Insert close-up objek:** layar ponsel, tiket, dan panel diberi grafis UI yang rapi dan terbaca.

## 6. Caption (wajib)
- **Satu kata per kemunculan**, sinkron dengan VO.
- Font sans tebal membulat (mis. Montserrat ExtraBold / Poppins Bold), ±72–84 px pada lebar 1080, warna **putih** dengan **stroke hitam tebal** (±6 px) dan bayangan tipis.
- Posisi tengah horizontal, di sekitar **62–70% tinggi layar**.
- Animasi pop-in cepat (scale 0.8→1.0 dalam 3–4 frame). Tanda baca ikut ditampilkan ("garbage.", "friends,").
- Buat di **Remotion**, bukan di Blender.

## 7. Implementasi yang terbukti (proyek Sumur Jernih)
- **Karakter** = kelas `Char` di `scripts/blender/lib.py`: kepala sphere r=0,5, badan "kacang" (sphere yang dideformasi per-vertex), tungkai kurva NURBS order-3 bevel 0,042 warna #2B2222, tangan bola, sepatu oval. Dibangun skala unit lalu root di-scale 0,42 (tinggi ±1,77 m).
- **Wajah** = objek tipis yang ditempel di permukaan kepala (`fpt(u,v)`), bukan Grease Pencil. Varian mata (normal/happy/tired/wide), alis (neutral/up/sad/angry), mulut (smile/grin/open/wavy/flat/frown) diganti dengan keyframe `hide_render` lewat `Char.expr()`; kedip lewat `Char.blink()`.
- **Rambut** = cangkang bowl-cut parametrik + goresan highlight; `visible_shadow=False` agar wajah tidak gelap.
- **Outline** = inverted hull (Solidify flip normal + material emission #241C1C backface culling), ketebalan 0,02–0,03 m. Lebih cepat dan stabil daripada Line Art untuk render EEVEE panjang.
- **Toon** = Diffuse → Shader to RGB → ColorRamp EASE (lo 0,30 / hi 0,50) → Mix(bayangan, dasar) → Emission, + tekstur halus opsional (noise, dots, tiles, bricks, stripes, wood, cracks). Ambient world 0,30.
- **Cahaya per shot**: `sun_key()` memutar matahari relatif ke arah kamera (38° ke samping, elevasi ±48°) supaya setiap shot punya sisi terang/gelap yang jelas; `world_key()` mengganti warna langit/ambient (siang, terik, kemarau jingga, interior).
- **Ritme**: 23 shot dalam 48 dtk (rata-rata 2,1 dtk), transisi whip/zoom 4+6 frame, flash pada momen "Selamat!", dip gelap pada "Tapi,".
- Lihat `examples/sumur-jernih/contact-sheet-*.jpg` untuk tampilan akhirnya.

## 8. Checklist cepat sebelum render
- [ ] Kepala besar bulat, tanpa leher; tungkai lidi gelap; tangan bola
- [ ] Outline cokelat-hitam tebal dan konsisten di karakter (gaya toon: juga di lingkungan)
- [ ] Gaya kaya: lolos checklist `09-gaya-kaya.md` · gaya toon: shading 2–3 nada + tekstur halus di permukaan besar
- [ ] Palet jenuh; 1 warna dominan latar + baju kontras
- [ ] Kamera selalu bergerak; sudut berganti tiap 2–3 detik, utamakan tanpa potongan
- [ ] Caption 1–3 kata, putih + stroke hitam tipis, ±68% tinggi
- [ ] Karakter, nama, cerita, dan branding orisinal
