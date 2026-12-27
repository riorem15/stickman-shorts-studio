# Audio: VO, musik, SFX nyata, mixing, mastering

## Tool yang dipakai
| Tool | Peran | Catatan |
|---|---|---|
| **openverse** (skill di repo ini) | Cari dan unduh SFX nyata (Freesound) dan musik CC0/PDM, plus atribusi otomatis | `python -I skills/openverse/scripts/openverse.py …`, tanpa API key |
| **earshot** (MCP + CLI) | "Telinga" Claude: `measure` (LUFS/peak/BPM), `describe`/`match`/`realness` (extra listen), `make` untuk membuat SFX dari kata, `critique` | Repo `github.com/Leonxlnx/earshot`, lihat `06-tools-mcp-setup.md` |
| **real-sfx** (skill Clipwing) | Memasang SFX dari pustaka sendiri ke video jadi, tepat di frame-nya, lengkap dengan track SFX terpisah dan laporan | Pustaka utama: `assets/sfx/library` |
| **real-sound** (skill dari repo earshot) | Alur soundtrack lengkap: sourcing berlisensi, edit musik di bar line, mix JSON deterministik, QA, kredit | Untuk produksi yang lebih serius |
| **FFmpeg** | Konversi, loudnorm 2-pass, ebur128, ekstraksi frame | `winget install Gyan.FFmpeg` |

Untuk Shorts bergaya ini, pipeline yang terbukti paling cepat adalah:
1. openverse → `assets/sfx/library/<kategori>/`
2. Salin file yang dipakai ke `public/audio/sfx/`
3. Susun cue list di `data.ts`, lalu Remotion me-mix semuanya
4. Master dengan ffmpeg

real-sfx dan real-sound adalah alternatif kalau videonya sudah jadi dan hanya perlu ditambah suara.

## Sourcing
```bash
OV="python -I skills/openverse/scripts/openverse.py"
$OV search audio "shovel digging dirt" --license cc0,pdm --source freesound --max-duration 6 -n 15
$OV info audio <ID>
$OV download audio <ID> --out assets/sfx/library/foley
$OV search audio "happy ukulele" --category music --license cc0,pdm --commercial -n 15
$OV download audio <ID> --out assets/music
$OV credits assets            # menggabungkan semua *.credit.json → assets/CREDITS.md
```
- Freesound di Openverse **tidak punya kategori**. Pakai `--source freesound`, jangan `--category sound_effect`.
- Kategori pustaka: `ambience, foley, water, hit, machine, accent, pop, chime, whoosh`.
- Daftar SFX yang terbukti terpakai untuk tema "air/sumur": birds, cicadas, river, brook, footsteps-dirt, splash-big/small, shovel ×3, pour-bucket, bubbles, drip, diesel-idle, power-drill, quake-rumble, pipe-clank, motorpump-idle, thud-slam, tada, party-horn, slide-whistle, wrong, sparkle, sparkle-star, pop2/pop5, 3 whoosh, deep-whoosh.
- Musik: pilih yang ceria, tempo sedang, tanpa vokal (Sumur Jernih memakai "Blue Sky" oleh Sergmusic, CC0). Kalau beberapa kandidat terasa sama, ukur dengan `earshot measure` (LUFS, BPM) dan pilih yang tidak bertabrakan dengan frekuensi VO.
- Kalau tidak ada rekaman yang cocok: `earshot make "cartoon pop" -o pop.wav`, atau `earshot make --set` untuk satu keluarga suara.

## Cue list (di `data.ts`)
```ts
{ src: s("birds"), from: 0, dur: 233, vol: 0.16, fadeIn: 10, fadeOut: 20, loop: true },   // bed
{ src: s("splash-big"), from: 211, vol: 0.55 },                                           // one-shot
{ src: s("slide-whistle"), from: 562, vol: 0.45, rate: 0.8 },                             // pitch turun = "gagal"
```
Patokan level (sebelum master; VO ElevenLabs aslinya ±-23 LUFS):
| Lapisan | Volume |
|---|---|
| VO | 1.0 |
| Musik | 0.11 selama VO, naik ke 0.22 di ekor, fade out 12 frame |
| Ambience/bed | 0.10–0.38 (lebih kecil saat ada VO padat) |
| Foley/aksi | 0.3–0.6 |
| Aksen (tada, horn, wrong) | 0.3–0.5 |
| Pop/klik UI | 0.3–0.8 (file pop biasanya pelan) |
| Whoosh potongan | 0.3, mulai 5 frame sebelum potongan, durasi 18 frame |

Prinsip:
- Setiap aksi yang terlihat punya suara (sekop, cipratan, pompa jatuh).
- Setiap lokasi punya bed ambience.
- Momen emosi diberi aksen.
- SFX tidak boleh menutupi kata kunci VO; geser 3–6 frame kalau bentrok.

## Mastering (2-pass loudnorm, standar Shorts/Reels/TikTok)
```bash
J=$(ffmpeg -hide_banner -i raw.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
# baca input_i, input_tp, input_lra, input_thresh, target_offset dari $J lalu:
ffmpeg -i raw.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=…:measured_TP=…:measured_LRA=…:measured_thresh=…:offset=…:linear=true,aresample=48000" \
  -c:a aac -b:a 320k -movflags +faststart final.mp4
```
Sudah otomatis di `scripts/finalize.sh`. Verifikasi:
```bash
ffmpeg -hide_banner -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E "I:|Peak:|LRA:"
```
Target: **I ≈ -14 LUFS (±0,5), Peak ≤ -1,0 dBFS**. Hasil Sumur Jernih: -13,9 LUFS, -1,4 dBFS, LRA 5,5.

## Kredit
- Setiap unduhan menghasilkan `<file>.credit.json`. Untuk setiap video, buat `output/CREDITS.md` yang berisi musik dan semua SFX yang dipakai (contoh: `examples/sumur-jernih/CREDITS.md`).
- CC0/PDM tidak wajib kredit, tapi tetap dicatat. CC BY wajib dicantumkan di deskripsi video. NC/ND tidak boleh untuk konten yang dimonetisasi.
