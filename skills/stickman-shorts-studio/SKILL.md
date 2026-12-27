---
name: stickman-shorts-studio
description: Studio lengkap untuk membuat video Shorts/Reels/TikTok vertikal 1080×1920 bergaya kartun "kepala bulat & tungkai lidi" di dunia 3D yang padat dan bertekstur (atau toon flat), dari voice-over (mis. ElevenLabs) sampai MP4 final siap upload. Animasi dibangun di Blender 5.x lewat script Python (CLI atau Blender MCP), lalu dirakit di Remotion (caption 1–3 kata, transisi kabut/whip/flash, label penunjuk, panel progres, x-ray, SFX nyata, musik), dan di-master ke -14 LUFS. Pakai setiap kali user mengirim VO/naskah dan minta dibuatkan video short, reels, animasi stickman, video edukasi/penjelasan kartun, "seperti video contoh", atau minta karakter/lingkungan/kamera/pencahayaan/transisi profesional di Blender + Remotion. Juga berisi setup Blender MCP, Remotion, earshot, Openverse, real-sfx, FFmpeg, serta format caption, hashtag, dan deskripsi untuk upload.
---

# Stickman Shorts Studio

Alur produksi lengkap yang dipakai untuk video **"Sumur Jernih"** (48 detik, 23 shot, 1440 frame). Contoh hasilnya ada di `examples/sumur-jernih/` (contact sheet, `build.py`, cue list, kredit).

**Tampilan default sekarang "gaya kaya"**: dunia bertekstur penuh detail, hanya tokoh yang flat dan bergaris. Baca `references/09-gaya-kaya.md` sebelum mendesain; contoh hasilnya di `examples/gaya-kaya/`. Gaya toon flat yang lama masih ada (`--look toon`) untuk video cepat.

```
VO (mp3) ──► transkrip + timing kata (whisper.cpp) ──► shot list (take panjang, sudut berganti 2–3 dtk)
        ──► Blender: build.py (lib.py + rich.py) ──► preview + contact sheet + metrik.py ──► render frame JPEG
        ──► Remotion: video + transisi + label/HUD + caption 1–3 kata + VO/musik/SFX ──► raw.mp4
        ──► loudnorm 2-pass (-14 LUFS, -1.5 dBTP) ──► QA ──► MP4 final + caption/hashtag/deskripsi
```

## Kapan membaca file referensi
| Langkah | Baca |
|---|---|
| **Membuat dunia padat, take panjang, grafis penjelas (selalu)** | `references/09-gaya-kaya.md` |
| Mendesain karakter, warna, lingkungan, kamera | `references/01-gaya-visual.md` dan buka gambar di `examples/` |
| Naskah VO → timing → shot list | `references/02-naskah-shotlist.md` |
| Menulis/menjalankan scene Blender | `references/03-blender-pipeline.md` (API `scripts/blender/lib.py`) |
| Merakit di Remotion, caption, transisi | `references/04-remotion-assembly.md` |
| SFX, musik, mixing, mastering | `references/05-audio.md` |
| Memasang/memperbaiki tool & MCP | `references/06-tools-mcp-setup.md` |
| Cek kualitas, kirim hasil, caption/hashtag | `references/07-qa-dan-rilis.md` |
| Ada error | `references/08-troubleshooting.md` |

## Langkah kerja (ringkas)

### 0. Siapkan proyek
```bash
python skills/stickman-shorts-studio/scripts/new_project.py <slug> --vo "<path VO.mp3>" --root "<folder proyek>"
```
Perintah ini membuat:
- `produksi/<slug>/{blender,audio,render,output}`, berisi `lib.py`, `rich.py`, `preview.py`, `sheet.py`, dan `build.py` dari template (`--look rich` default, `--look toon` untuk gaya lama), serta `metrik.py`.
- `video-<slug>/`, project Remotion dari `templates/remotion`.

Lalu jalankan `npm i` di `video-<slug>/`. Sebelum mulai, cek tool dengan `references/06` (Blender, FFmpeg, Node, Python+Pillow).

### 1. Naskah & timing
- Tulis naskah persis seperti yang dibacakan ke `video-<slug>/naskah.txt`.
- Jalankan `node scripts/transcribe.mjs`: whisper.cpp model small, bahasa `id`, token timestamps.
- Jalankan `node scripts/words.mjs`: menyelaraskan token dengan ejaan naskah dan menghasilkan `public/captions.json` (satu kata per caption).
- Total frame = ceil(durasi VO × 30) + ekor ±0,5 dtk.

### 2. Shot list
- Ganti **sudut** setiap 2–3 detik di batas frasa VO, tetapi utamakan satu `take()` panjang per tempat dengan beberapa stasiun kamera. Potongan keras paling banyak ±1 per 5 dtk. Kamera selalu **bergerak**.
- Tulis tabel `| # | Frame | Narasi | Visual | Kamera |` ke `produksi/<slug>/shotlist.md`.
- Dict frame `SH` harus **identik** di `build.py` dan `data.ts`.

### 3. Blender
- **Gaya kaya (default):** mulai dari `build.py` hasil template. Pola: `rich.sticker_chars()` → `rich_scene` → `rich_world` → lahan `path`/`hgt` + `terrain` → ≥ 5 lapis `scatter` → pohon → `ridge` → benda utama → `Char` → `take` + `rich_mood` per tempat → `drift`/`steam`/`fire` → `freeze_boundaries` → save.
- **Gaya toon:** pola `setup_scene` → `world` → `sun` → `compositor_bloom` → materi `toon()` → set lokasi (tiap set digeser jauh di sumbu X) → `Char` → shot per shot (`SHOT()`: kamera + `sun_key` + `world_key`) → `freeze_boundaries` → save.
- Bangun dengan `blender -b -P build.py`.
- Preview setengah resolusi: `blender -b file.blend -P preview.py -- <frame...>`, lalu buat contact sheet dengan `python sheet.py` dan **lihat gambarnya** (Read). Perbaiki sampai semua shot terbaca, lalu ukur dengan `python ../metrik.py ../render/preview/*.jpg` (detail ≥ 20, polos ≤ 35%, kontras ≥ 40).
- Render penuh di background: `blender -b file.blend -o "<path lengkap>/produksi/<slug>/render/frames/f_####" -F JPEG -s 0 -e <N-1> -a` (`-o` wajib path lengkap; path relatif tersimpan ke `C:\render`), sekitar 4–7 dtk/frame (gaya kaya) atau 1–2 dtk/frame (toon) di laptop ini. Pantau jumlah file dengan Monitor.

### 4. Remotion
- Isi `src/data.ts`:
  - `SHOTS`, `CUTS` (jenis transisi per potongan), `KEYWORDS` (kata kunci kuning).
  - `CUES` (SFX/ambience/whoosh).
  - `LABELS` (pil penunjuk), `HUD` (panel progres), `BADGES`, `CROSSES`, `QUESTIONS`, `SHUTTERS`.
  - `SPARKLES`, `CONFETTI`, `SHAKE`, `SPEEDLINES`.
- Cek still di titik penting: `npx remotion still Short out.png --frame=N`.

### 5. Audio
- Sumber SFX dan musik: skill `openverse` (CC0/PDM, `--source freesound`) ke `assets/sfx/library/<kategori>/` dan `assets/music/`. Bila tidak ada rekaman yang cocok, pakai `earshot make`.
- Level awal yang terbukti enak: VO 1.0, musik 0.11 (naik ke 0.22 di ekor), ambience 0.12–0.25, SFX 0.3–0.6, whoosh 0.3 dimulai 5 frame sebelum potongan (deep whoosh 0.35, 8 frame sebelumnya, untuk flash).

### 6. Final
- Jalankan `bash scripts/finalize.sh` (env `ROOT`, `SLUG`, `FRAMES`, `COMP`, `OUT_NAME`). Isinya: encode frame → `npx remotion render` → loudnorm 2-pass ke **-14 LUFS / -1.5 dBTP**, AAC 320k.
- QA: ambil frame di tiap shot ke contact sheet, ukur loudness (`ebur128`), cek sinkron caption. Lalu kirim file ke user (SendUserFile) dan salin ke folder yang diminta.
- Siapkan teks upload: judul/caption 2–5 kata (bisa berupa pertanyaan pancingan, mis. "Sumurmu masih keruh? 💧"), deskripsi singkat, dan 3 hashtag. Lihat `references/07`.

## Aturan penting
- **Orisinal:** tiru *gaya* referensi (bentuk, shading, ritme), jangan karakter, nama, logo, atau cerita channel lain.
- **Lisensi audio:** default CC0/PDM. Simpan `*.credit.json`, buat `CREDITS.md` per video, dan tolak NC/ND untuk konten yang dimonetisasi.
- **Tidak ada bidang kosong:** setiap gambar punya lapisan depan, tengah, jauh, dan partikel di udara. Garis hitam hanya untuk tokoh dan barang bawaannya.
- **Tidak ada frame diam:** setiap shot ada gerak kamera dan aksi karakter. Ekspresi diganti dengan keyframe `hide_render`.
- **Batas shot:** key terakhir sebuah shot ada di `f1 - 1`, tidak pernah di frame pertama shot berikutnya (`freeze_boundaries` akan membekukannya).
- Claude tidak bisa mendengar. Pilih audio dari metadata, verifikasi dengan `earshot describe/measure`, dan ukur loudness dengan ffmpeg.
- Render panjang (lebih dari 2 menit) selalu dijalankan di background, lalu dipantau.
