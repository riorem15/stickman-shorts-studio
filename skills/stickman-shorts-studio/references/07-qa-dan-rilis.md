# QA, pengiriman & teks upload

## 1. Cek teknis file final
```bash
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate -show_entries format=duration -of compact final.mp4
ffmpeg -hide_banner -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E "I:|Peak:|LRA:"
```
Harus:
- h264 1080×1920 30/1, aac 48 kHz
- durasi = DURATION/30
- I ≈ -14 LUFS, Peak ≤ -1 dBFS

## 2. Cek visual (contact sheet dari file FINAL, bukan dari frame Blender)
```bash
mkdir -p render/qa
for f in 15 100 170 222 ...; do   # 1 frame per shot (+0.5 frame supaya tidak jatuh tepat di potongan)
  ffmpeg -v error -y -ss $(python -c "print(($f+0.5)/30)") -i output/final.mp4 -frames:v 1 render/qa/p_$(printf %04d $f).jpg
done
python blender/sheet.py render/qa render/qa/qa1.jpg 6 15,100,170,...
```
Buka sheet-nya dengan Read, lalu cek:
- [ ] Caption tampil dan sesuai VO di frame itu; kata kunci kuning.
- [ ] Caption tidak menutupi wajah atau aksi utama.
- [ ] Ada confetti/sparkle di momen yang benar; flash dan dip terlihat di potongannya.
- [ ] Tokoh, prop, dan ekspresi sesuai shot list.
- [ ] Tidak ada frame hitam, kosong, atau prop "nyasar" dari shot lain.

## 2b. Ukur kekayaan gambar
```bash
python metrik.py output/final.mp4
```
Target: detail ≥ 20, polos ≤ 35%, gerak ≥ 12, kontras ≥ 40. Kalau "KURANG": tambah lapisan `scatter`/partikel (detail, polos), stasiun kamera atau latar depan (gerak), atau matahari lebih kuat dan ambient lebih rendah (kontras). Adegan gelap atau kabut tebal boleh di bawah target bila memang disengaja.

## 3. Cek audio
- Hitung jumlah cue (`CUES.length`) dan pastikan setiap file ada di `public/audio/sfx/`. Remotion akan error kalau ada file yang hilang.
- Opsional: `earshot timeline final.mp4` (peristiwa, loudness, sinkron) atau `earshot critique final.mp4`. Butuh extra listen; jalankan saat tidak ada render berat.

## 4. Mengirim ke user
1. Kirim file dengan `SendUserFile` (display `render`) supaya bisa langsung diputar.
2. Kalau user minta "kirim di project", salin MP4 final ke root folder proyek (`<proyek video>/<Judul>.mp4`) dan kirim lagi dengan display `attach`.
3. Laporan singkat (bahasa Indonesia):
   - Spesifikasi (resolusi, durasi, LUFS).
   - Isi per bagian cerita.
   - Efek dan audio yang dipakai, ditambah link `CREDITS.md`.
   - Cara mengubah: edit `build.py` lalu render ulang (±45 menit), atau edit `data.ts` lalu jalankan `finalize.sh` (±10 menit).
4. Sebutkan file sementara yang boleh dihapus (`output/raw.mp4`, `render/preview`, `render/qa`).

## 5. Teks upload (format yang disukai user)
**Caption/judul:** 2–5 kata. Pilihan bentuk:
- Pernyataan manfaat: `Sumur bor, air lebih jernih 💧`
- **Pertanyaan pancingan** (paling disukai, mengajak komentar): `Sumurmu masih keruh? 💧`

**Deskripsi singkat** (2–3 kalimat: masalah → solusi → manfaat), lalu hashtag:
> Rumah jauh dari sumber air? Sumur gali 5 meter bisa jadi solusi, tapi saat kemarau airnya surut dan keruh. Solusinya: sumur bor dengan pipa dan pompa air. Air dari lapisan tanah yang lebih dalam langsung mengalir ke bak mandimu, lebih jernih dan lancar! 💧

**3 hashtag:** 1 topik spesifik + 1 manfaat + 1 umum/jangkauan, mis. `#sumurbor #airjernih #faktaunik`.

Kalau ada aset CC BY, tempelkan kreditnya di bawah deskripsi.
