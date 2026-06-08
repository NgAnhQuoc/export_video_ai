# HyperFrames Video AI Project

## Overview
This project uses **HyperFrames** — an HTML-to-video framework by HeyGen — to create, preview, and render video compositions using standard HTML, CSS, and JavaScript.

## Tech Stack
- **Framework**: HyperFrames (HTML → MP4/MOV/WebM)
- **Animation**: GSAP for timeline-based animations
- **Styling**: CSS / Tailwind (optional)
- **Rendering**: `npx hyperframes render` (local) or AWS Lambda (cloud)

## Skills Available
The following HyperFrames agent skills are installed in `.agents/skills/`:

| Skill | Description |
|-------|-------------|
| `hyperframes` | Core composition authoring — data attributes, structure, timing |
| `hyperframes-cli` | CLI commands for init, preview, render, lint |
| `hyperframes-registry` | Pre-built blocks and components from the HyperFrames catalog |
| `hyperframes-media` | Audio transcription, caption timing, media handling |
| `gsap` | GSAP animation timelines and motion design |
| `css-animations` | CSS keyframe animations |
| `animejs` | Anime.js animation library |
| `waapi` | Web Animations API |
| `tailwind` | Tailwind CSS utility styling |
| `three` | Three.js 3D rendering |
| `typegpu` | TypeGPU shader programming |
| `lottie` | Lottie animation integration |
| `remotion-to-hyperframes` | Migration guide from Remotion |
| `website-to-hyperframes` | Capture websites and convert to video |
| `contribute-catalog` | Contributing blocks to the HyperFrames registry |
| `film-screenplay` | **Cinematic screenplay authoring** — write professional screenplays and output structured JSON storyboards. Covers dramatic structure, camera language, sound design, color psychology, pacing. |
| `omnivoice-tts` | **Vietnamese TTS voice generation** — Generate voiceover from screenplay JSON using OmniVoice. 14 voice presets, English phonetic mapping, pause processing, procedural BGM, voice cloning. |
| `football-cta` | **Football channel CTA** — Tự động thêm CTA Follow kênh bóng đá vào cuối video. Avatar, nút FOLLOW → Đã Follow, cursor click animation, click SFX, nền sân vận động. Hook kiểm tra tự động. |
| `video-pipeline` | **End-to-end video production** — Từ chủ đề/brief → MP4 hoàn chỉnh. Auto screenplay, TTS (broadcast quality), BGM (piano phone-optimized), image gen, HTML composition build, auto-sync, CTA, render. Pronunciation rules database tích hợp. |

## Key Commands

```bash
# Initialize a new project
npx hyperframes init my-video

# Start preview server (hot reload)
npx hyperframes preview

# Lint composition for issues
npx hyperframes lint

# Render to MP4
npx hyperframes render --output output.mp4

# Install a catalog block
npx hyperframes add <block-name>
```

## Composition Structure
HyperFrames compositions are HTML files with `data-*` attributes controlling timing and behavior:

- `data-duration` — clip/scene duration
- `data-enter` / `data-exit` — enter/exit animations
- `data-delay` — animation delay
- `class="clip"` — marks a timed scene container

## Best Practices
1. Always use `npx hyperframes lint` before rendering
2. Keep the preview server running during development for real-time feedback
3. Mention "HyperFrames" or "composition" in prompts for better skill matching
4. Use `data-composition-src` for multi-scene compositions
5. Install registry blocks for advanced effects rather than building from scratch

## Agents Available

| Agent | File | Description |
|-------|------|-------------|
| `screenplay-director` | `.agents/screenplay-director.md` | Đạo diễn kiêm biên kịch chuyên nghiệp — viết kịch bản điện ảnh và trả về JSON storyboard |

## Video Production Workflow

### Quick — Automated (video-pipeline skill)
```
Brief (user input) → video-pipeline skill → MP4 (fully automated)

Internal steps:
  1. Screenplay (film-screenplay) → JSON storyboard
  2. TTS (omnivoice-tts, broadcast, 1.05x) → voice.wav
  3. BGM remix (piano 125BPM) + Transcribe → narration-loop.wav + transcript.json
  4. Auto-sync (voice → scenes) → scene_timings.json
  5. Image generation → assets/<project>/sc*.png
  6. Build composition → index.html
  7. Render → output/<project>.mp4
```

### Manual — Step-by-step
```
Brief (user input)
  → screenplay-director agent (viết kịch bản)
  → JSON storyboard (film-screenplay skill output)
  → omnivoice-tts (TTS + BGM từ narration_script)
  → hyperframes (HTML composition từ storyboard)
  → hyperframes-cli (preview + render → MP4)
```

## Project Layout
```
├── .agents/
│   ├── screenplay-director.md  # Screenplay Director agent
│   └── skills/                 # HyperFrames agent skills (auto-loaded)
│       ├── film-screenplay/    # Cinematic screenplay skill
│       ├── omnivoice-tts/      # Vietnamese TTS + BGM generation
│       ├── football-cta/       # Football CTA template
│       └── video-pipeline/     # ⭐ End-to-end automated pipeline
│           ├── SKILL.md        # Orchestration instructions
│           ├── scripts/        # auto_sync.py, build_composition.py, remix_bgm.py
│           ├── pronunciation_rules.json  # Pronunciation database
│           └── templates/      # HTML templates
├── film_script/                # Generated screenplay JSONs
├── <project>/index.html        # Project composition
├── assets/<project>/           # Project assets (voice, images, BGM)
├── output/                     # Rendered video output
├── AGENTS.md                   # This file — cross-agent instructions
└── CLAUDE.md                   # Claude-specific instructions (if using Claude model)
```
