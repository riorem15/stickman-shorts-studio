# Setup tool, skill & MCP (Windows 11)

Semua yang terpasang di laptop produksi saat video Sumur Jernih dibuat (Desember 2026).

## 1. Program dasar
| Program | Versi terbukti | Pasang | Cek |
|---|---|---|---|
| Blender | 5.3 | blender.org (installer) → `C:\Program Files\Blender Foundation\Blender 5.3\` | `blender --version` |
| Node.js | 24.14 | nodejs.org / `winget install OpenJS.NodeJS` | `node --version` |
| Python | 3.12.10 + Pillow 11 | python.org, lalu `pip install pillow` | `python -c "import PIL"` |
| FFmpeg | 9.1 (Gyan full) | `winget install Gyan.FFmpeg` | `ffmpeg -version` |
| uv | terbaru | `winget install astral-sh.uv` | `uv --version` |
| Git | 2.53 | git-scm.com | `git --version` |

**Gotcha PATH:** winget menambahkan PATH hanya untuk proses yang dibuka **setelah** instalasi. Kalau Claude/terminal sudah terbuka sebelumnya, `ffmpeg`/`uv`/`earshot` akan "not found". Pakai path lengkap atau tambahkan PATH di awal script, misalnya:
```bash
export PATH="/c/Users/<user>/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin:$PATH"
```

## 2. Plugin & skill di Claude
| Nama | Sumber | Fungsi |
|---|---|---|
| **remotion** (plugin resmi) | Katalog plugin Claude | Skill `remotion-create`, `remotion-captions`, `remotion-render`, `remotion-best-practices`, dll. |
| **stickman-shorts-studio** | repo ini | Alur produksi lengkap (skill ini) |
| **openverse** | repo ini (`skills/openverse`) | Cari/unduh media CC + atribusi |
| **earshot**, **real-sound** | `github.com/Leonxlnx/earshot` folder `skills/` (commit 7a7f7c5 yang dipakai) | Mendengar/membuat suara, alur soundtrack |
| **real-sfx** | `github.com/Clipwing/skills` folder `skills/real-sfx` (commit edbefcb) | Memasang SFX nyata ke video jadi |

Skill pihak ketiga **tidak disalin** ke repo ini (lisensi milik pembuatnya). Pasang langsung dari sumbernya:
```powershell
git clone --depth 1 https://github.com/Leonxlnx/earshot.git $env:TEMP\earshot
git clone --depth 1 https://github.com/Clipwing/skills.git  $env:TEMP\clipwing
# baca dulu isinya, lalu salin ke folder skill (proyek: .claude\skills, atau global: ~\.claude\skills)
Copy-Item -Recurse $env:TEMP\earshot\skills\earshot     .claude\skills\
Copy-Item -Recurse $env:TEMP\earshot\skills\real-sound  .claude\skills\
Copy-Item -Recurse $env:TEMP\clipwing\skills\real-sfx   .claude\skills\
```
`install.ps1 -WithAudioSkills` di root repo melakukan langkah ini otomatis.

Setelah real-sfx terpasang:
```bash
python .claude/skills/real-sfx/scripts/setup.py init --library main="<proyek>/assets/sfx/library" --uisfx --index
python .claude/skills/real-sfx/scripts/setup.py check
```

## 3. Blender MCP (resmi, Blender Lab)
Dipilih versi **resmi** `projects.blender.org/lab/blender_mcp`, bukan versi komunitas.
```powershell
git clone https://projects.blender.org/lab/blender_mcp.git C:\blender_mcp
cd C:\blender_mcp; git checkout v1.0.3
# bangun & pasang add-on sebagai extension
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --command extension build --source-dir C:\blender_mcp\addon\blender_mcp_addon --output-dir $env:TEMP\bmcp
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --command extension install-file -r user_default -e (Get-ChildItem $env:TEMP\bmcp\*.zip).FullName
```
Lalu buka Blender:
1. **Edit → Preferences → System → Allow Online Access** wajib aktif. Tanpa ini, auto-start add-on gagal.
2. Add-on "MCP" (`bl_ext.user_default.mcp`) aktif, auto-start menyala, mendengarkan di **localhost:9876**.

Server MCP dijalankan lewat uv (lihat `.mcp.json` di bawah). Tool yang tersedia antara lain:
- `execute_blender_code`
- `get_objects_summary`, `get_object_detail_summary`
- `search_api_docs`, `get_python_api_docs`, `search_manual_docs`
- `render_viewport_to_path`, `get_screenshot_of_window_as_image`

Gotcha:
- Blender GUI harus terbuka sebelum Claude memanggil tool MCP.
- `open_application "Blender 5.3"` lewat computer-use membuka instance **baru**, bukan memfokuskan yang sudah ada.
- Di sesi baru, server MCP proyek harus disetujui dulu.
- Kalau tool MCP tidak dimuat, semua tetap bisa lewat CLI (`blender -b -P`). Video Sumur Jernih dibuat sepenuhnya dengan cara ini.

## 4. earshot (CLI + MCP)
```powershell
git clone https://github.com/Leonxlnx/earshot $env:TEMP\earshot   # review kodenya dulu
uv tool install --python 3.12 "$env:TEMP\earshot[listen,mcp,measure,images]"
earshot doctor --fetch      # mengunduh model CLAP/AST untuk describe/match/realness (torch CPU, unduhan besar; sekali saja)
earshot doctor
```
- Extra `listen` berat (torch). Saat render Blender berjalan bersamaan, `describe` bisa lebih dari 10 menit, jadi jalankan setelah render atau pakai `measure` saja.
- Perintah yang paling berguna:
  - `earshot measure file`
  - `earshot describe file`
  - `earshot match file "cheerful ukulele"`
  - `earshot make "a cartoon pop" -o pop.wav`
  - `earshot critique final.mp4`

## 5. `.mcp.json` (root proyek video)
Ganti `<user>` dengan nama folder user Windows. Simpan path lengkap karena aplikasi Claude tidak selalu membaca PATH terbaru.
```json
{
  "mcpServers": {
    "blender": {
      "type": "stdio",
      "command": "C:\\Users\\<user>\\AppData\\Local\\Microsoft\\WinGet\\Packages\\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\\uv.exe",
      "args": ["--directory", "C:\\blender_mcp\\mcp", "run", "blender-mcp"]
    },
    "earshot": {
      "type": "stdio",
      "command": "C:\\Users\\<user>\\.local\\bin\\earshot.exe",
      "args": ["mcp"],
      "env": {
        "EARSHOT_THREADS": "3",
        "PATH": "C:\\Users\\<user>\\AppData\\Local\\Microsoft\\WinGet\\Packages\\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\\ffmpeg-9.1-full_build\\bin;${PATH}"
      }
    }
  }
}
```
Template: `templates/mcp.json.example`.
- Server earshot kadang **timeout saat start** (30 dtk), karena memuat torch lama. CLI `earshot` tetap bisa dipakai langsung dari Bash.
- Remotion tidak butuh MCP: cukup Node.js dan paket npm (plugin hanya berisi pengetahuan/skill).

## 6. Struktur folder proyek video
```
<proyek video>/
├── .mcp.json
├── .claude/skills/            (openverse, earshot, real-sfx, real-sound, …)
├── assets/
│   ├── sfx/library/<kategori>/*.mp3 + *.credit.json
│   └── music/*.mp3 + *.credit.json
├── produksi/<slug>/
│   ├── shotlist.md
│   ├── audio/vo.mp3
│   ├── blender/{lib.py, build.py, preview.py, sheet.py, <slug>.blend}
│   ├── render/{frames, preview, qa}
│   └── output/{raw.mp4, <Judul>.mp4, CREDITS.md}
└── video-<slug>/              (Remotion: src/, scripts/, public/, naskah.txt)
```
