# Blender pipeline (Blender 5.3, EEVEE, Python)

Semua scene dibangun **dengan kode** (`build.py` memakai `scripts/blender/lib.py`), bukan klik manual. Dengan begitu perubahan cukup diedit lalu dibangun ulang, dan hasilnya selalu konsisten.

## Dua cara menjalankan
| Cara | Kapan | Perintah |
|---|---|---|
| **CLI headless** (dipakai di Sumur Jernih) | Build penuh, render panjang, saat MCP tidak dimuat | `blender -b -P build.py` / `blender -b file.blend -P preview.py -- 40 108` |
| **Blender MCP** (`execute_blender_code`) | Eksperimen interaktif, cek API, screenshot viewport | Blender GUI terbuka, add-on MCP aktif di port 9876 (lihat `06-tools-mcp-setup.md`) |

Path Blender di Windows: `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`. Dari Git Bash, tambahkan folder itu ke PATH atau pakai path lengkap.

Ragu nama API? Jalankan `blender -b -P scripts/blender/probe_api.py` untuk melihat engine, properti EEVEE, compositor, dan view transform yang tersedia. Bisa juga lewat MCP `search_api_docs`.

> Template default sekarang `build_template.py` = **gaya kaya** (`rich.py`, dijelaskan di `09-gaya-kaya.md`). Bagian di bawah menjelaskan gaya toon (`build_template_toon.py`) dan API `lib.py` yang dipakai keduanya.

## Struktur `build.py` (toon)
```python
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, importlib, lib; importlib.reload(lib)
from lib import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # produksi/<slug>
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = setup_scene(0, N - 1, samples=int(os.environ.get('SAMPLES', '12')))
world(); SUN = sun(energy=3.2); compositor_bloom(threshold=1.0, size=6, strength=0.4)

SH = {...}                                    # dari shot list, sama dengan data.ts
BOUNDS = sorted(v[0] for v in SH.values() if v[0] > 0)
# 1. materials:   M['grass'] = toon('grass', '#79C143', tex='noise', tex_scale=0.5, tex_amt=0.2)
# 2. sets:        Set A di x=0, Set B di x=400, Set C di x=700 (jauh supaya tidak saling terlihat)
# 3. hero+props:  H = Char('hero', CH, loc, rot); props di-attach ke tangan/badan, visibilitas per shot
# 4. shots:       SHOT('S01', [(0.0, cam, tgt, lens), (1.0, cam, tgt, lens)], dof=…, sun_side=…, sky=…)
# 5. finish:      freeze_boundaries(BOUNDS, hero_objs); sc.camera = …; save_as_mainfile(...)
```
Template siap pakai: `scripts/blender/build_template_toon.py` (1 set, 1 tokoh, 3 shot). Contoh lengkap 983 baris: `examples/sumur-jernih/blender/build.py`.

### Helper `SHOT` (taruh di build.py)
```python
def SHOT(name, keys, lens=35, dof=None, interp='BEZIER', sun_side=1, elev=48, energy=3.2,
         scol='#FFF4E0', sky=('#4DB3F2', '#D2F1FF', '#BFD8EE'), amb=0.30):
    f0, f1 = SH[name]
    cam, tgt = shot(name, CK, f0, f1 - 1, keys, lens, dof, interp)   # kamera + marker timeline
    sun_key(SUN, f0, keys[0][1], keys[0][2], sun_side, elev, energy, scol)
    world_key(f0, *sky, strength=amb)
    return cam, tgt
```
Preset langit: `NORMAL ('#4DB3F2','#D2F1FF','#BFD8EE')`, `HOT ('#5BB6F0','#FFF2C8','#FFE2B8')`, `DRY/kemarau ('#F0A040','#FFE1A0','#FFD49A')`, `INDOOR ('#BFE8F5','#EAF8FC','#E2F2F8')`.

## API `lib.py`
**Warna & key**
- `col(hex)`: hex sRGB ke RGBA linear.
- `shadow_hex(hex, k=0.78)`: warna bayangan yang sedikit kebiruan.
- `K(target, path, frame, val=None, interp='BEZIER')`: set nilai lalu keyframe dengan interpolasi tertentu. Bisa dipakai untuk socket node juga, mis. `K(node.inputs['Strength'], 'default_value', f, 2.0)`.
- `vis(objs, f, on)` dan `vis_range(objs, f0, f1)`: visibilitas render per frame, terlihat hanya di [f0, f1).
- `fcurves_of(idb)`: membaca fcurve dari action bertipe "slotted" (Blender 5.x memakai channelbag).
- `set_easing(idb, 'EASE_IN_OUT', path_contains)`

- `apply_interp()`: memaksa interpolasi sesuai yang diminta `K()`; Blender kadang menyalin interpolasi key tetangga. Sudah dipanggil otomatis oleh `freeze_boundaries`.

**Suasana & lampu (toon)**
- `mood(f, nama, **ubah)`: satu key untuk warna terang/gelap, kabut jarak, rim light, dan langit. Pilihan: `day golden mist dusk night deep danger sick fire predawn`. Tanpa `mood()`, hasilnya siang biasa.
- `lamp(nama, c, loc, energy, kind='warm'|'cool', spot)`: lampu yang dibaca toon. Kanal cahaya: matahari = biru, lampu hangat = merah, dingin = hijau. Karena itu warna matahari tidak diatur lewat `sun_key(color=…)`, dan ambient world selalu 0.
- `soft()` gumpalan/halo, `sheet_mat()` lapisan kabut bergerak, `beam_mat()` sorot senter.

**Objek & material**
- `coll(name)`, `empty(name, c, loc, parent)`, `mk(name, mesh, c, loc, rot, scale, parent, mat)`
- `toon(name, base, shadow=None, k=0.78, tex=None, tex_scale, tex_amt, emit=1.0, tex2, flow, lo=0.30, hi=0.50, tex_rot, tex_dist)`:
  - Pilihan `tex`: `noise | dots | tiles | stripes | cracks | wood | bricks`.
  - Handle node tersimpan di `HANDLES[name]` (`base, shadow, ramp, mapping, tex, emission`), jadi bisa dianimasikan.
  - Contoh air mengalir: `K(HANDLES['river']['mapping'].inputs['Location'], 'default_value', f, (dx,0,0), 'LINEAR')`.
- `flat(name, color, strength)`: emission murni, untuk wajah, glow, dan outline.
- `outline(o, thick=0.02)`: inverted hull (Solidify, flip normals, material OUTLINE #241C1C dengan backface culling).
- Mesh:
  - `sphere_mesh`, `box_mesh(anchor)`, `cyl_mesh`, `lathe_mesh(profil)`, `poly_mesh`
  - `curve_obj(name, pts, c, bevel, mat, parent, radii, kind='POLY'|'NURBS', order, closed)`
  - `text_obj(name, body, c, size, …)`: font ARLRDBD + salinan hitam di belakang sebagai outline. Path font bisa diganti lewat env `STICKMAN_FONT`.
- Prop siap pakai (otomatis diberi outline): `ball`, `block(size, anchor, bevel)`, `tube(r1, h, r2)`, `lathe(profil)`.

**Scene**
- `setup_scene(f0, f1, samples=12)`:
  - EEVEE, 1080×1920, 30 fps.
  - View Transform **Standard** agar warna flat tidak pudar.
  - JPEG q93, raytracing dan fast GI mati, bayangan murah.
- `world(sky_top, sky_hor, amb, amb_strength=0.30)`:
  - Gradien langit untuk sinar kamera, ambient rata untuk pencahayaan.
  - Handle tersimpan di `HANDLES['WORLD']`.
- `sun(energy, rot, color, angle)`
- `camera(name, c, lens, dof_fstop)`: kamera dengan target empty (TRACK_TO).
- `shot(name, c, f0, f1, keys, lens, dof, interp, focus)`:
  - Format `keys`: `[(frac 0..1, cam_loc, tgt_loc, lens|None), …]`.
  - Membuat marker timeline yang terikat ke kamera, jadi satu timeline bisa memuat banyak kamera.
- `compositor_bloom(threshold, size, strength)`: Glare tipe Bloom di compositor node group.
- `sun_key(sun, f, cam_loc, tgt_loc, side=±1, elev, energy, color)`: matahari diputar 38° dari arah pandang kamera, diberi key CONSTANT per shot.
- `world_key(f, top, hor, amb, strength)`
- `face_dir(dx, dy)`: rotasi Z agar tokoh menghadap arah (dx, dy).
- `freeze_boundaries(bounds, objs)`: key terakhir sebelum batas shot dijadikan CONSTANT agar animasi tidak "bocor" ke shot berikutnya.
- `attach(obj, parent, loc_m, rot, char_scale=0.42)`: menempelkan prop (ukuran meter) ke bagian tokoh yang ber-scale 0,42.

**Karakter `Char(name, c, loc, rot_z, scale=0.42, shirt, hair, hair_hi, towel=None, skin, pocket=True)`**
- Bagian: `root` → `upper` (pinggul z=1,95) → `body`, `head`, `arms[L/R]`, `hands[L/R]`; `legs`/`shoes` menempel ke `root`.
- `expr(f, eyes, brows, mouth)`, dengan pilihan:
  - eyes: normal/happy/tired/wide
  - brows: neutral/up/sad/angry
  - mouth: smile/grin/open/wavy/flat/frown
- `blink(f)`
- `pose(f, la, ra, ll, rl, bob, lean)`:
  - Lengan `(siku, tangan)` dalam ruang `upper`; kaki `(lutut, kaki)` dalam ruang `root`.
  - Preset: `Char.arm_down(±1)`, `Char.arm_up(±1, spread)`, `Char.leg_stand(±1)`.
- `stand(f, la, ra, bob, lean)`, `move(f, loc, rz)`, `head_rot(f, (x,y,z))`
- `walk(f0, f1, p0, p1, cadence=2.0, step=0.3, la, ra, bounce, lean)`: siklus kaki dan ayunan lengan, satu key per 2 frame. **Akhiri di `f1 - 1`.**

## Preview → contact sheet (wajib sebelum render penuh)
```bash
PCT=50 OUT=render/preview blender -b blender/<slug>.blend -P blender/preview.py -- 40 108 170 222 ...
python blender/sheet.py render/preview render/sheet1.jpg 6 40,108,170,222,...
```
Ambil 1–2 frame per shot (tengah dan akhir), lalu buka sheet-nya dengan Read. Yang dicek:
- Tokoh terlihat dan aksinya terbaca.
- Wajah tidak gelap.
- Prop muncul di shot yang benar.
- Kamera tidak menembus objek.
- Tidak ada objek dari set lain yang ikut terlihat.

Biaya: ±70 dtk kompilasi shader per proses + ±1 dtk/frame pada 50%.

## Render penuh
```bash
cd produksi/<slug>/blender
OUT="$(cygpath -m "$(realpath ../render/frames)")"   # path lengkap, mis. C:/.../render/frames
blender -b <slug>.blend -o "$OUT/f_####" -F JPEG -s 0 -e <N-1> -a > ../render/render_log.txt
```
- **`-o` wajib path lengkap.** Di Windows, Blender membaca path relatif dari akar drive: `../render/frames` dan `render/frames` sama-sama menjadi `C:\render\frames`.
- Jalankan di **background**. Pantau dengan Monitor (`ls frames | wc -l` tiap 20 dtk, beri tanda tiap 200 frame, dan saat proses Blender berhenti).
- Patokan laptop pengguna: **1,6–2,2 dtk/frame** di 1080×1920 dengan 12 sampel, jadi 1440 frame ≈ 45–50 menit.
- Kalau proses berhenti di tengah, lanjutkan dengan `-s <frame berikutnya>`. File yang sudah ada tidak perlu dirender ulang.

## Gotcha Blender 5.3 (sudah terbukti)
- Compositor:
  - Pakai `scene.compositing_node_group = bpy.data.node_groups.new('Comp','CompositorNodeTree')`. Node Composite sudah tidak ada; keluaran lewat `NodeGroupOutput` + `interface.new_socket('Image', in_out='OUTPUT')`.
  - Jenis Glare sekarang input socket bertipe MENU: `s.default_value = 'Bloom'`.
- Engine id `BLENDER_EEVEE` (bukan `_NEXT`).
- Action bersifat "slotted": fcurve dibaca via `anim_utils.action_get_channelbag_for_slot`.
- Toon ramp: ambient world harus 0 (sisi gelap diwarnai oleh `mood`, bukan ambient). Ambient akan terbaca sebagai lampu hangat/dingin.
- Cangkang rambut dan bagian wajah wajib `visible_shadow = False`; kalau tidak, seluruh wajah tertutup bayangan.
- Walk atau aksi yang berakhir tepat di frame awal shot berikutnya akan dibekukan oleh `freeze_boundaries`. Selalu berhenti di `f1 - 1`.
- `freeze_boundaries` hanya untuk objek koleksi Hero. Animasi kontinu (tekstur air bergerak, tanah galian) jangan dibekukan.
- Loop aksi berulang (menggali, memompa) pakai `while f + durasi_siklus < f1`, supaya key tidak bocor ke shot berikutnya.
- Simpan `lib.py` dengan **LF** line endings. CRLF bisa membuat edit string gagal.
- Pipa atau aliran yang "tumbuh": curve dengan `bevel_factor_end` dianimasikan 0→1, lebih mudah daripada mesh.
- Air "mengalir naik" di pipa: geser `mapping.Location` tekstur ke arah berlawanan.
