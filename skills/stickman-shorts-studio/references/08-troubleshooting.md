# Troubleshooting: masalah yang pernah terjadi & solusinya

| Gejala | Penyebab | Solusi |
|---|---|---|
| Render terlihat flat, tanpa sisi gelap | Ambient world terlalu tinggi (0,55) membuat ramp jenuh | `world(amb_strength=0.30)`, ramp `lo=0.30, hi=0.50` |
| Wajah tokoh seluruhnya gelap | Cangkang rambut/bagian wajah ikut memberi bayangan | `obj.visible_shadow = False` untuk rambut dan semua bagian wajah |
| Poni rambut bergerigi | Mesh rambut dari boolean/potongan kasar | Grid parametrik dengan fungsi `cutoff(a)` halus (sudah ada di `Char._hair`) |
| Tokoh diam padahal seharusnya berjalan | Key akhir walk jatuh tepat di frame awal shot berikutnya, lalu dibekukan | Akhiri `walk(..., f1 - 1, ...)` |
| Air/tekstur berhenti bergerak, tanah galian membeku | `freeze_boundaries` dijalankan ke semua objek | Batasi ke koleksi Hero saja |
| Gerakan menggali bocor ke shot berikutnya | Loop `while f < f1` menaruh key setelah batas | `while f + durasi_siklus < f1` |
| Pipa tidak menyambung ke pompa | Posisi y berbeda (-0,1 vs 0,55) | Bangun ulang pipa sebagai curve melalui titik konektor pompa; animasikan `bevel_factor_end` |
| Ujung panah menghadap salah | Rotasi cone/teks keliru | Hitung rotasi dari vektor arah; cek di preview |
| Air di bak tidak terlihat | Kamera terlalu rendah, bibir bak menutupi | Naikkan kamera (z ±3,1) dan arahkan ke dalam bak |
| Air keruh di ember tidak terlihat | Sudut kamera datar | Kamera lebih tinggi; turunkan ember (`hold_mid`) |
| Edit string di lib.py gagal ("not found") | File ber-line-ending CRLF | Normalisasi ke LF (`sed -i 's/\r$//' lib.py`) |
| `COMPOSITOR FAIL` / tidak ada bloom | API compositor lama (`scene.node_tree`, node Composite) | Pakai `scene.compositing_node_group` + `NodeGroupOutput`; Glare 'Type' adalah socket MENU |
| `earshot describe` sangat lambat (lebih dari 10 menit, timeout) | CPU dipakai render Blender + torch | Hentikan, pilih dari metadata atau `measure`, jalankan describe setelah render |
| Server MCP earshot timeout saat start | Memuat torch lebih dari 30 dtk | Pakai CLI `earshot` lewat Bash |
| `ffmpeg`/`uv`/`earshot` not found | PATH baru belum terbaca proses lama | Path lengkap atau `export PATH=...` di script; restart aplikasi |
| Tool Blender MCP tidak ada di sesi | Server belum disetujui / Blender tertutup / port 9876 mati | Buka Blender + add-on MCP, setujui server di sesi baru; atau pakai CLI |
| `uvx mcp-for-blender` diblokir | Paket PyPI pihak ketiga ditolak pemeriksaan keamanan | Pakai repo resmi Blender Lab lewat `uv --directory C:\blender_mcp\mcp run blender-mcp` |
| Remotion: video tidak tampil/hitam | `public/render/video.mp4` belum ada atau bukan yuv420p | Encode ulang dengan `-pix_fmt yuv420p` |
| Remotion: video pendek, sisanya beku | MP4 hasil encode frame parsial (render belum selesai) | Encode ulang setelah semua frame ada (cek `ls frames | wc -l`) |
| Caption tidak sinkron | `captions.json` dari naskah yang berbeda dengan VO | Pastikan `naskah.txt` sama dengan VO, jalankan ulang `words.mjs` |
| Shot di Remotion tidak sama dengan Blender | `SHOTS`/`CUTS` di `data.ts` tidak sama dengan `SH` di `build.py` | Salin dict yang sama; potongan = frame awal shot |
| Folder `render/frames` kosong padahal render selesai | `-o` memakai path relatif; frame tersimpan di `C:\render` | Pakai path lengkap di `-o` (lihat `03-blender-pipeline.md`) |
| Warna kartun pucat di gaya kaya | View transform AgX/Filmic memudarkan warna jenuh | `Khronos PBR Neutral` (sudah di `rich_scene`); jika tetap AgX, `rich.STICKER_GAIN = 1.75` |
| Api atau lampu jadi putih-merah muda | Emission terlalu kuat terpotong ke putih | Emission ≤ 1 dan material `soft(..., additive=True)` bertumpuk (lihat `fire()`) |
| Bayangan ganda saat whip cepat | Motion blur EEVEE 1 langkah | `eevee.motion_blur_steps = 3` |
| Partikel melesat melintasi layar saat mengulang | Key lompatan ikut diinterpolasi | `drift()` menandai key sebelum lompatan sebagai CONSTANT; jalankan `apply_interp()` |
| Tepi dunia terlihat saat kamera berputar | Set hanya dibangun di satu arah | Perluas `terrain` dan pohon ke arah belakang; preview semua stasiun `take()` |
| Tokoh ikut bertekstur/tidak flat | `Char` dibuat sebelum `rich.sticker_chars()` | Panggil tepat setelah `import rich` |
| Adegan toon hitam atau kekuningan | Ambient/warna matahari bocor ke kanal lampu | Jangan ubah ambient; atur warna lewat `mood()` |
| Pose geser pelan ke shot berikutnya | Blender menyalin interpolasi key tetangga | `apply_interp()` (otomatis di `freeze_boundaries`) |
| Benda toon tertutup bayangan sendiri | Cangkang outline ikut memberi bayangan | `use_backface_culling_shadow = True` (sudah di `outline_mat`) |
| Remotion timeout "Fetching Montserrat font" | Internet putus; font diambil dari Google saat render | Sambungkan lagi lalu ulangi; render butuh internet sebentar di awal |
| Render Blender berhenti di tengah | Laptop tidur/crash | Lanjutkan dengan `-s <frame berikutnya>`; minta keep-awake bila tersedia |
