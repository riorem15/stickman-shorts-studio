# Naskah VO → timing kata → shot list

## 1. Input dari user
- **VO**: biasanya MP3 ElevenLabs (contoh: suara "Roger – Laid-Back, Casual", ±47 dtk). Salin ke `video-<slug>/public/audio/vo.mp3` dan `produksi/<slug>/audio/vo.mp3`.
- **Naskah**: teks yang dibacakan. Simpan **persis** (ejaan dan tanda baca) di `video-<slug>/naskah.txt`, karena caption memakai ejaan naskah, bukan hasil dengar whisper.
- Ukur durasi dengan `ffprobe -v error -show_entries format=duration -of csv=p=0 vo.mp3`.
  - Total frame = `ceil(durasi × 30)`, dibulatkan ke atas ke angka yang enak dengan ekor ±0,5–0,8 dtk untuk ending.
  - Contoh: 47,23 dtk → 1440 frame.

## 2. Timing per kata (whisper.cpp lewat Remotion)
```bash
cd video-<slug>
node scripts/transcribe.mjs     # whisper.cpp 1.5.5, model small, bahasa id, token timestamps -> public/captions-raw.json
node scripts/words.mjs          # gabung sub-token jadi kata, selaraskan ke naskah.txt (DP + Levenshtein) -> public/captions.json
```
- Unduhan pertama: binari whisper.cpp untuk Windows (±6 MB) dan model `ggml-small.bin` (±490 MB), disimpan di `video-<slug>/whisper.cpp/`. Folder ini masuk `.gitignore`. Untuk proyek berikutnya, salin folder ini supaya tidak mengunduh ulang.
- `words.mjs` mengisi kata yang tidak terdengar dengan interpolasi, dan kata ekstra yang terdengar ditempelkan ke kata naskah sebelumnya.
- Cetak hasilnya dan cek kata-kata kunci, terutama angka ("5 meter") dan tanda baca.
- Format keluaran: `Caption` dari `@remotion/captions` → `{text: " kata", startMs, endMs, timestampMs: null, confidence: null}`.

## 3. Memecah jadi shot
Aturan yang terbukti:
- Satu shot = satu frasa VO, **1,1–3,5 dtk** (rata-rata ±2,1 dtk). Potong di jeda napas/koma, dan potongan jatuh **3–4 frame sebelum** kata pertama frasa baru.
- Setiap shot menjawab: apa yang dilihat penonton saat mendengar kalimat ini? Visualnya harfiah dan lucu (mis. "bermil-mil" → drone tinggi di atas jalan berkelok yang sangat panjang).
- **Gaya kaya:** kelompokkan 3–6 frasa yang terjadi di tempat yang sama menjadi **satu take**; tiap frasa = satu stasiun kamera (lihat `09-gaya-kaya.md` §4). Potong hanya saat tempat atau waktu berganti. Isi juga kolom "Detail latar" di shot list supaya latar direncanakan, bukan tempelan.
- Variasi jenis shot: wide (lokasi) → medium (aksi) → close-up (emosi) → cutaway/insert (penjelasan teknis, mis. potongan tanah memperlihatkan lapisan dan air tanah).
- Kamera selalu bergerak: push-in, crane naik/mundur, orbit kecil, tracking samping, drone, low-angle. Lensa 22–60 mm. DOF untuk close-up.
- Momen emosi besar (mis. "Selamat!") diberi transisi **flash** + confetti + SFX tada. Kata penyangkal (mis. "Tapi,") diberi transisi **dip** gelap + nada turun.
- Ending: wide shot yang memperlihatkan "sistem lengkap" + tokoh merayakan, sekitar 3–4 dtk.

## 4. Template shot list
Simpan sebagai `produksi/<slug>/shotlist.md`:

```markdown
# Shot list — "<Judul>" (VO xx,xx dtk · 30 fps · 1080×1920 · total N frame)

Set A = … · Set B = … · Set C = …   (tiap set = lokasi terpisah, digeser jauh di sumbu X)

| # | Frame | Narasi | Visual | Kamera |
|---|---|---|---|---|
| 01 | 0–79 | Jika rumahmu jauh dari sumber air, | Rumah kecil, tokoh di pintu memegang ember kosong | Crane naik + mundur |
| 02 | 79–138 | kamu terpaksa berjalan bermil-mil | Tokoh memikul pikulan 2 ember, matahari terik | Tracking samping |
…
```

Dari shot list, buat dict frame yang sama persis untuk Blender dan Remotion:
```python
SH = {'S01': (0, 79), 'S02': (79, 138), ...}   # build.py   (f1 = frame awal shot berikutnya)
```
```ts
export const SHOTS = { S01: [0, 79], S02: [79, 138], ... };  // data.ts
```

## 5. Contoh lengkap
`examples/sumur-jernih/shotlist.md` (23 shot) dan `examples/sumur-jernih/remotion/words.mjs` (versi dengan naskah ditanam di file).
