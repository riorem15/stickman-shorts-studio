# Perakitan di Remotion (v4.0.549)

Blender hanya menghasilkan gambar bergerak tanpa teks. Semua lapisan "editor video" dibuat di Remotion:
- transisi
- overlay grafis
- caption
- suara

## Membuat project
Pilih salah satu:
- `scripts/new_project.py`, yang menyalin `templates/remotion` ke `video-<slug>/`.
- Dari nol: `npx create-video@latest --yes --blank --no-tailwind video-<slug>`, lalu salin `src/` dan `scripts/` dari template.

Paket yang dipakai (versi harus sama persis):
```
remotion @remotion/cli @remotion/captions @remotion/google-fonts @remotion/install-whisper-cpp @remotion/transitions  = 4.0.549
```
`remotion.config.ts`: `setVideoImageFormat("jpeg")`, `setOverwriteOutput(true)`, `setRspack(true)`.

## Isi folder `public/`
```
public/render/video.mp4     ← frame Blender yang di-encode (crf 14, yuv420p)
public/audio/vo.mp3         ← VO
public/audio/music.mp3      ← musik latar
public/audio/sfx/*.mp3      ← SFX yang dipakai (salinan dari assets/sfx/library)
public/captions.json        ← dari scripts/words.mjs
```
Encode cepat untuk preview dari frame yang sudah ada (tanpa perlu menunggu render selesai):
```bash
ffmpeg -y -framerate 30 -start_number 0 -i ../produksi/<slug>/render/frames/f_%04d.jpg -c:v libx264 -crf 14 -pix_fmt yuv420p public/render/video.mp4
```

## `src/data.ts`: satu-satunya file yang diedit per video
| Ekspor | Isi |
|---|---|
| `FPS`, `DURATION` | 30, total frame |
| `SHOTS` | `{S01:[0,79], …}`, sama dengan `build.py` |
| `CUTS` | `[{at: 79, kind: 'whipL'}, …]`. Jenis: `mist` (kabut 1 dtk, default antar tempat/waktu; `color` opsional), `none` (sambungan sudah disembunyikan di render), `zoom`, `whipL`/`whipR`, `flash` (momen gembira), `dip` (gelap, untuk "Tapi…") |
| `KEYWORDS` | kata (huruf kecil, tanpa tanda baca) yang dicetak kuning |
| `CUES` | daftar audio `{src, from, dur?, vol, trim?(dtk), fadeIn?, fadeOut?, loop?, rate?}` |
| `MUSIC_VOL`, `MUSIC_TAIL_VOL` | 0,11 dan 0,22 (musik naik di ekor setelah VO selesai) |
| `LABELS` | `{from, to, x, y, text, point?, color?}` pil dengan garis penunjuk ke benda |
| `HUD` | panel progres `{from, to, profile, marks, progress}` (nilai 0..1), `null` = mati |
| `BADGES` `CROSSES` `QUESTIONS` `SHUTTERS` | langkah bernomor, silang merah, tanda tanya, kilat kamera |
| `CAPTION` | `words` (maks kata per caption, 1–3), `maxChars`, `size`, `stroke`, `top` |
| `SPARKLES` | `[frame, x, y, size]` bintang 4 titik bersinar di objek penting |
| `CONFETTI` | `[frame, durasi]` |
| `SHAKE` | `[dari, sampai, amplitudo px]`; mesin bor 5 px, benturan 16 px |
| `SPEEDLINES` | `[dari, sampai]` garis kecepatan radial |

Whoosh otomatis per jenis sambungan (`whooshCues`): `mist` lembut 0,16, `zoom` 0,14, `whip` 0,24, `flash` 0,35, `none`/`dip` tanpa suara. Whip di dalam satu take tidak ada di `CUTS`, jadi tambahkan whoosh-nya manual di `CUES`. File whoosh dibuat bergantian supaya tidak monoton; potongan `flash` memakai deep whoosh mulai `c.at - 8`, vol 0.35. Lihat `examples/sumur-jernih/remotion/data.ts`.

## Komponen di `src/Short.tsx` (urutan lapisan)
1. **VideoLayer**:
   - `OffthreadVideo` dengan transform transisi: PRE 4 frame keluar, POST 6 frame masuk.
   - `zoom`/`flash`/`dip`: scale 1→1,24 + blur 9 px.
   - `whip`: scale 1,18–1,30 + geser ±175 px + blur 14 px.
   - Shake memakai `random()` deterministik per frame.
2. **Vignette**: radial gradient tipis.
3. **SpeedLines**: 46 poligon SVG radial, berubah tiap 2 frame.
4. **Sparkles**: SVG bintang 4 titik + drop-shadow emas, muncul selama 16 frame.
5. **Confetti**: 95 kertas per ledakan dari kedua sisi bawah, dengan fisika parabola, flip `scaleY(cos)`, dan outline gelap.
6. **Labels**, lalu **CutFlash** (putih/gelap) dan **Mist** (22 gumpalan kabut, 13 frame menutup + 17 frame membuka), lalu **Questions, Crosses, Badges, Hud**.
7. **Captions**: 1–3 kata, tidak pernah melewati tanda baca atau jeda > 300 ms:
   - Font Montserrat 800, 84 px, `top: 1300` (±68% tinggi layar).
   - Stroke 11 px #120c0c + `paintOrder: stroke fill`, bayangan lembut.
   - Pop scale 0,82 → 1,06 → 1,0 dalam 4 frame; maksimal satu kata kunci #FFD84A per kalimat.
   - Kata bertahan sampai kata berikutnya atau maksimal +450 ms.
8. **Soundtrack**: VO (vol 1), musik dengan kurva volume, dan `CueAudio` per cue (`Sequence` + `Audio` dengan `trimBefore`, `loop`, `playbackRate`, serta volume callback untuk fade).

## Perintah
```bash
npx tsc --noEmit                                   # cek tipe
npx remotion studio                                # preview interaktif (opsional)
npx remotion still Short out/f403.png --frame=403  # cek satu frame
npx remotion render Short out/raw.mp4 --codec h264 --crf 16 --audio-bitrate 320k
```
- Render 1440 frame 1080×1920 butuh ±4–6 menit.
- Cek still di: potongan flash/dip, frame dengan confetti, satu kata kunci kuning, dan frame dengan caption terpanjang.
- Caption tidak boleh menutupi wajah tokoh. Kalau bentrok, geser kamera di Blender, jangan memindahkan caption per shot.

## Gotcha
- `Audio` di Remotion 4.0.5xx memakai `trimBefore` (frame), bukan `startFrom` yang sudah usang.
- `import captionsJson from "../public/captions.json"` butuh `resolveJsonModule`, yang sudah aktif lewat moduleResolution Bundler.
- Video sumber harus `yuv420p`. Kalau tidak, OffthreadVideo bisa gagal decode di Windows.
- Jangan menaruh file besar di `src/`. Aset statis selalu di `public/` + `staticFile()`.
