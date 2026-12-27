# Stickman Shorts Studio — skill Claude Code

Skill untuk membuat **video Shorts/Reels/TikTok vertikal (1080×1920, 30 fps)** bergaya kartun "kepala bulat & tungkai lidi" di dunia 3D yang padat dan bertekstur. Input: voice-over. Output: MP4 final siap upload. Prosesnya:
- **Blender 5.x**: karakter, set, kamera, pencahayaan, semuanya lewat script Python.
- **Remotion**: transisi, caption 1–3 kata, label penunjuk, panel progres, dan mix VO + musik + SFX nyata.
- **FFmpeg**: mastering ke -14 LUFS.

Dibuat dari produksi nyata pertama, **"Sumur Jernih"** (48 dtk, 23 shot):

| | |
|---|---|
| ![contact sheet 1](skills/stickman-shorts-studio/examples/sumur-jernih/contact-sheet-1.jpg) | ![contact sheet 2](skills/stickman-shorts-studio/examples/sumur-jernih/contact-sheet-2.jpg) |

## Dua tampilan
| Gaya kaya (default) | Gaya toon (`--look toon`) |
|---|---|
| ![gaya kaya](skills/stickman-shorts-studio/examples/gaya-kaya/sesudah.jpg) | ![gaya toon](skills/stickman-shorts-studio/examples/gaya-kaya/sebelum.jpg) |
| Dunia bertekstur, ribuan benda kecil, partikel, take panjang. ±4–7 dtk/frame | Flat 2 nada, garis di semua benda. ±1–2 dtk/frame |

Alasan dan cara membuatnya: [`references/09-gaya-kaya.md`](skills/stickman-shorts-studio/references/09-gaya-kaya.md).

## Isi repo
```
skills/
├── stickman-shorts-studio/        ← skill utama
│   ├── SKILL.md                   alur kerja: VO → shot list → Blender → Remotion → audio → master → QA → upload
│   ├── references/                01 gaya visual · 02 naskah & shot list · 03 Blender · 04 Remotion
│   │                              05 audio · 06 setup tool & MCP · 07 QA & teks upload · 08 troubleshooting · 09 gaya kaya
│   ├── scripts/
│   │   ├── blender/rich.py        gaya kaya: PBR, tebaran rumput/batu/pohon, partikel, api, x-ray, take panjang
│   │   ├── blender/lib.py         toon shader + mood, outline, kelas karakter Char, kamera/shot, cahaya per shot
│   │   ├── blender/build_template.py   scene contoh gaya kaya (jalur hutan, x-ray tas, api unggun)
│   │   ├── blender/build_template_toon.py   scene contoh gaya toon (1 set, 1 tokoh, 3 shot)
│   │   ├── metrik.py              mengukur detail, bidang polos, gerak, kontras
│   │   ├── blender/preview.py, sheet.py, probe_api.py
│   │   ├── new_project.py         membuat folder produksi + project Remotion baru
│   │   └── finalize.sh            encode → render Remotion → loudnorm -14 LUFS
│   ├── templates/remotion/        project Remotion 4.0.549 (Short.tsx, data.ts, transcribe/words whisper.cpp)
│   ├── templates/mcp.json.example konfigurasi MCP Blender + earshot
│   ├── examples/gaya-kaya/        gambar sebelum/sesudah (render sendiri)
│   └── examples/sumur-jernih/     build.py lengkap, shot list, cue list, komposisi, kredit, contact sheet
└── openverse/                     skill cari/unduh SFX, musik, tekstur CC0 dari Openverse + atribusi otomatis
install.ps1                        memasang skill ke ~/.claude/skills (opsional: skill audio pihak ketiga)
```

## Pasang
```powershell
git clone https://github.com/riorem15/stickman-shorts-studio.git
cd stickman-shorts-studio
.\install.ps1                      # skill global (~\.claude\skills)
.\install.ps1 -WithAudioSkills     # + earshot, real-sound, real-sfx dari repo aslinya
```
Atau salin manual folder `skills/stickman-shorts-studio` dan `skills/openverse` ke `~/.claude/skills/` (global) atau `<proyek>/.claude/skills/`.

Kebutuhan:
- Windows 11, Blender 5.3, Node.js 20+, Python 3.12 + Pillow, FFmpeg, uv, Git.
- Opsional: Blender MCP resmi (Blender Lab) dan earshot.
- Plugin **remotion** di Claude.

Langkah lengkapnya: [`references/06-tools-mcp-setup.md`](skills/stickman-shorts-studio/references/06-tools-mcp-setup.md).

## Pakai
Di Claude Code, kirim VO + naskah, lalu minta misalnya:
> "Buatkan video short dari VO ini, tema membuat sumur jernih, gaya stickman, transisi dan kamera profesional."

Skill akan dimuat otomatis. Kalau mau mulai manual:
```bash
python skills/stickman-shorts-studio/scripts/new_project.py sumur --root "C:/path/proyek video" --vo "C:/path/vo.mp3"
```

## Kredit & lisensi
- Kode, dokumen, template, dan gambar contoh di repo ini berlisensi [MIT](LICENSE): bebas dipakai, diubah, dan disebarkan, asalkan teks lisensi dan nama pemiliknya tetap disertakan.
- Blender, Remotion, FFmpeg, dan tool lain punya lisensi sendiri. Remotion gratis untuk perorangan dan tim kecil; perusahaan perlu mengecek [syaratnya](https://www.remotion.dev/license).
- Skill pihak ketiga **tidak disertakan**; `install.ps1` mengunduhnya dari sumber aslinya:
  - [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) (earshot, real-sound)
  - [Clipwing/skills](https://github.com/Clipwing/skills) (real-sfx)
- Video YouTube yang menjadi bahan studi gaya hanya disebut judul dan ID-nya. Cuplikan gambarnya **tidak disertakan** karena milik pembuatnya. Semua gambar di repo ini hasil render sendiri.
- Audio contoh (Sumur Jernih) seluruhnya CC0 dari Freesound via Openverse. Daftarnya di `examples/sumur-jernih/CREDITS.md`; file audionya tidak disertakan.
