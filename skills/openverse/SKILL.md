---
name: openverse
description: Cari dan unduh media berlisensi terbuka (CC0, Public Domain, CC BY, CC BY-SA) dari Openverse (openverse.org) lewat API resminya - efek suara asli (banyak dari Freesound), musik, foto, ilustrasi, tekstur dan referensi visual - lengkap dengan catatan atribusi otomatis. Pakai setiap kali video/animasi butuh SFX nyata, musik latar, gambar referensi untuk karakter/lingkungan/props, tekstur untuk material Blender, atau ketika user menyebut Openverse, Creative Commons, CC0, "bebas hak cipta", "royalty free", atau minta mengisi pustaka suara untuk real-sfx.
---

# Openverse: media berlisensi terbuka + atribusi

Openverse adalah mesin pencari media berlisensi terbuka (lebih dari 800 juta gambar dan audio dari Freesound, Jamendo, Wikimedia, Flickr, dll.). Skill ini memakai **API resmi** `https://api.openverse.org/v1/` lewat `scripts/openverse.py` (hanya library standar Python, tanpa API key).

## Perintah
Jalankan dari folder proyek: `python -I .claude/skills/openverse/scripts/openverse.py ...`

```
# SFX nyata (Freesound) yang boleh dipakai komersial, maks 5 detik
# (item Freesound TIDAK punya kategori: pakai --source freesound, jangan --category sound_effect)
openverse.py search audio "whoosh swoosh" --license cc0,pdm --source freesound --max-duration 5 -n 15
# musik latar
openverse.py search audio "upbeat ukulele" --category music --license cc0,pdm,by --commercial
# gambar referensi / tekstur
openverse.py search images "terrazzo floor texture" --license cc0,pdm --commercial -n 10
openverse.py info audio <ID>                         # semua metadata satu item
openverse.py download audio <ID> --out assets/sfx/library/whoosh
openverse.py download images <ID> --out assets/textures
openverse.py credits assets                          # gabungkan semua atribusi ke assets/CREDITS.md
```

## Aturan lisensi (wajib)
- **Default: `cc0,pdm`** (tanpa kewajiban kredit) untuk SFX dan tekstur; `by` / `by-sa` boleh asal kreditnya dicantumkan di deskripsi video. `download` menolak lisensi **NC/ND** kecuali `--allow-nc` (hanya untuk proyek pribadi non-komersial, jangan untuk Shorts yang dimonetisasi).
- Selalu pakai `--commercial` untuk konten YouTube yang bisa dimonetisasi.
- Setiap unduhan menyimpan `<file>.credit.json` + baris di `CREDITS.md`. Sebelum publish, jalankan `credits` dan salin isi `CREDITS.md` (yang `needs_credit: true`) ke deskripsi video.
- Lisensi di Openverse dikumpulkan dari sumber aslinya; untuk aset penting, buka `landing_url` dan pastikan lisensinya masih sama.

## Peran dalam pipeline video stickman
- **SFX nyata** → unduh ke `assets/sfx/library/<kategori>/` (whoosh, pop, hit, click, coin, footstep, ambience...), lalu indeks dengan skill **real-sfx** (`setup.py add-library` / `build_index.py`) supaya bisa dipasang otomatis ke video.
- **Musik latar** → `assets/music/` (cek BPM & panjang dengan earshot `measure` bila perlu).
- **Gambar referensi** → bahan desain props/lingkungan di Blender (jangan ditempel mentah ke video kecuali lisensinya cocok dan dikredit).
- **Tekstur** (terrazzo, bata, kayu, gabus) → tekstur halus untuk toon material di Blender (lihat skill stickman-shorts-style).

## Batas
- Tanpa token: kuota anonim terbatas (sekitar puluhan permintaan per menit / ratusan per hari). Kalau kena 429, script menunggu dan mencoba ulang; untuk kuota lebih besar user bisa mendaftar token gratis di Openverse dan menyetel `OPENVERSE_TOKEN` di environment (jangan pernah tulis token ke file atau chat).
- Audio Freesound di Openverse biasanya berupa file preview (mp3 kualitas tinggi), cukup untuk SFX video.
- Claude tidak bisa mendengar: pilih kandidat dari judul/tag/durasi, lalu verifikasi dengan skill **earshot** (`describe`, `match`, `measure`) bila extra `listen` terpasang.
