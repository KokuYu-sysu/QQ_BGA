# QQ_BGA

Video link / 视频链接：https://www.bilibili.com/video/BV1D1ULzqEZ9/

GPU-accelerated procedural BGA (Background Animation) construction project for **"QQ"** by **BEMANI Sound Team "PHQUASE & ZAQUVA"** (*SOUND VOLTEX EXCEED GEAR* / *jubeat beyond the Ave.*, `199.0 BPM`, `02:06.11`).

基于 **Python + ModernGL (OpenGL 3.3 Core) + SciPy DSP + Pillow + FFmpeg** 构建的高速冷色调赛博朋克粒子 BGA 渲染工程。

> **Copyright & Media Notice / 版权声明**  
> This repository contains **only the procedural rendering source code (`bga/`) and choreography storyboard (`storyboard.md`)**.  
> Due to copyright, **no audio (`*.mp3`) or rendered video (`*.mp4`) files are distributed in this repository**. Please supply your own licensed copy of `PHQUASE,ZAQUVA - QQ.mp3` locally to render the video.

---

## Visual Concept & Highlights / 视觉与技术亮点

- **Ice-Blue Cool Cyberpunk Aesthetic**: Strict cool-tone palette (`#000000` / `#030A16` void → `#38B6FF` sky blue → `#8AE8FF` ice cyan → `#E8FAFF` frost white) rendered in `RGBA16F` linear HDR with 6-level Dual-Kawase HDR Bloom, beat-reactive radial chromatic aberration, and ACES filmic tone mapping.
- **Square-First GPU Particle Engine**: `40,960` GPU-instanced 3D square particles with clip-space velocity elongation and smooth C¹ formation morphing across all 12 musical segments (`tunnel`, `canyon`, `horizon`, `drift`, `aurora`, `vortex`, `sphere`, `monolith`).
- **Signature Opening Breakthrough (`00:00.00 ~ 00:24.81`)**: Pure-black cybernetic IDE revealing a voxel-grid `QQ` emblem → 199 BPM overclock & beat-synced high-speed `QQ` jitter → central vertical fracture (`Q | Q`) peeling open in 3D across `2,304` independently animated tiles → volumetric frost-white energy beam shattering the interface straight into hyperspace.
- **Precision 199.0 BPM Musical Sync**: Centered STFT multi-band DSP (`Sub / Low / Mid / High / Flux / 32-band FFT`) locked to `199.0 BPM` (`t0 = 0.6874s`), driving side-firing rhythmic lasers (`36.0s~40.5s`), an accelerating and shattering holographic radar (`44.1s~48.9s`), a beat-surging mirrored voxel horizon (`48.9s~58.6s`), a 40-step upward-looking crystal staircase leading to a summit Ice Prism with 4-stage beat-accelerated vibration (`80.3s~89.9s`), a clean Starlight Lattice Corridor, a 3D Voxel `QQ` monument, and a full-circle terminal sign-off (`PHQUASE & ZAQUVA`).

See **[storyboard.md](./storyboard.md)** for the full timestamp-by-timestamp choreography breakdown.

---

## Repository Structure / 目录结构

```text
QQ_BGA/
├── bga/
│   ├── __init__.py               # Track constants (199.0 BPM, offset, duration, paths)
│   ├── audio_analysis.py         # 60 FPS multi-band STFT & 199 BPM beat feature extractor
│   ├── terminal_assets.py        # High-res Pillow terminal IDE, code stream, QQ glyph & reticle atlases
│   ├── timeline.py               # C1-continuous 12-segment choreography state machine & analytic camera travel
│   ├── renderer.py               # ModernGL 3.3 offscreen HDR + 6-level Dual-Kawase bloom pipeline
│   ├── render_main.py            # CLI entrypoint (--preview-grid / --segment / --full)
│   └── shaders/
│       ├── common.glsl           # Shared uniforms, palette, projection & terminal shatter kinematics
│       ├── fullscreen.vert       # Fullscreen triangle vertex shader
│       ├── bg_space.frag         # Cosmic mist, hyper-beam, aurora, holographic radar & shockwaves
│       ├── terminal_split.vert   # 2,304-tile 3D terminal peel & radial explosion
│       ├── terminal_split.frag   # Live code scroll, QQ decode, beat jitter & fracture glow
│       ├── particles.vert        # 40,960 instanced 3D square particles with velocity streaking
│       ├── particles.frag        # Sharp square / bokeh / streak shading
│       ├── gates_grid.vert       # Portal gates, canyon walls, voxel sea, spectrum towers, staircase, lasers & prism
│       ├── gates_grid.frag       # Procedural geometric surface & emissive shading
│       └── post_bloom.frag       # Dual-Kawase HDR bloom, chromatic aberration, HUD overlays & ACES tone mapping
├── storyboard.md                 # Full 12-segment BGA choreography and technical specification
├── README.md                     # Project overview and usage guide
├── .gitattributes                # Line-ending normalization & GLSL language attributes
├── .gitignore                    # Excludes audio, rendered video, caches & output directory
└── LICENSE                       # MIT License
```

---

## Quick Start / 本地渲染指南

### Prerequisites
- **OS**: Windows 10 / 11 (uses system fonts `Consolas` and `Bahnschrift` in `C:/Windows/Fonts` for terminal/HUD atlas generation)
- **Python**: `3.12+`
- **GPU**: OpenGL `3.3 Core` capable GPU (tested on AMD Radeon 780M at ~118–158 FPS for 1080p offscreen rendering)

### 1. Install Dependencies
```bash
pip install numpy scipy pillow moderngl imageio-ffmpeg
```

### 2. Place the Audio Track
Place your own copy of the track in the repository root with the exact filename:
```text
./PHQUASE,ZAQUVA - QQ.mp3
```

### 3. Render
```bash
# Extract 60 FPS DSP audio features (cached to output/audio_features.npz)
python -m bga.audio_analysis

# Render a 16-frame 1080p keyframe pack + contact sheet (output/preview_contact_sheet.png)
python -m bga.render_main --preview-grid

# Render a custom time segment (e.g. 15.5s to 26.5s at 720p30 with synced audio)
python -m bga.render_main --segment 15.5 26.5 --width 1280 --height 720 --fps 30 --out output/preview.mp4

# Render the full 1920x1080 @ 60 FPS BGA video (output/QQ_BGA_1080p60.mp4)
python -m bga.render_main --full
```

---

## Credits & License
- **Music**: *QQ* by BEMANI Sound Team **"PHQUASE & ZAQUVA"** (all music rights belong to their respective owners).
- **Code & Storyboard**: Released under the [MIT License](./LICENSE).
