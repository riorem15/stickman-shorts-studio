# Contoh: "Sumur Jernih" (Desember 2026)

Short edukasi 48 dtk tentang sumur gali → sumur bor + pompa. VO ElevenLabs bahasa Indonesia (47,23 dtk).

| File | Isi |
|---|---|
| `shotlist.md` | 23 shot (frame, narasi, visual, kamera) |
| `blender/build.py` | Seluruh scene: 3 set (lanskap, halaman + potongan tanah, kamar mandi), tokoh + 7 prop, 23 shot kamera, cahaya/langit per shot (983 baris) |
| `blender/test.py` | Scene uji karakter (close-up dan medium) yang dipakai saat menyetel shading |
| `remotion/data.ts` | Potongan, kata kunci, 55 cue SFX/ambience + 22 whoosh otomatis, sparkle/confetti/shake/speedlines |
| `remotion/Sumur.tsx`, `Root.tsx` | Komposisi asli (template `Short.tsx` diturunkan dari sini) |
| `remotion/words.mjs` | Penyelarasan caption dengan naskah yang ditanam langsung di file |
| `finalize.sh` | Versi asli dengan path tetap (versi umum ada di `scripts/finalize.sh`) |
| `CREDITS.md` | Kredit musik dan SFX (semua CC0) |
| `contact-sheet-*.jpg` | 24 frame dari MP4 final (caption, transisi, confetti) |

Statistik:
- 684 objek di Blender.
- Render EEVEE 1440 frame ±48 menit (1,6–2,2 dtk/frame).
- Remotion ±5 menit.
- Hasil: -13,9 LUFS, -1,4 dBFS, 85 MB.

Path di file ini masih path asli (`C:\Antigravity\Web\proyek video\...`). Untuk proyek baru, pakai `scripts/new_project.py` dan template, lalu jadikan file ini contoh pola.
