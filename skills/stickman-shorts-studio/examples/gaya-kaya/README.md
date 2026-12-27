# Contoh gaya kaya

Semua gambar di sini hasil render sendiri.

| File | Isi |
|---|---|
| `sebelum.jpg` | video "Suhepi Tersesat di Gunung" dengan gaya toon lama |
| `sesudah.jpg` | jalur gunung yang sama temanya, dibangun `scripts/blender/build_template.py` |
| `contact-sheet.jpg` | klip uji 8 detik setelah dirakit di Remotion: HUD, whip, x-ray + label, kabut, api unggun |

Hasil `metrik.py` untuk video jadi:

| Ukuran | Sebelum (122 dtk) | Klip uji (8 dtk) | Target |
|---|---|---|---|
| detail | 8,8 | 23,1 | ≥ 20 |
| polos | 50% | 19% | ≤ 35% |
| kontras | 37,0 | 41,4 | ≥ 40 |
| gerak | 9,8 | 12,3 | ≥ 12 |

Mengulang klip uji: `python scripts/new_project.py kaya --root <folder> --frames 240`, lalu build, render, dan rakit seperti di `SKILL.md`.
