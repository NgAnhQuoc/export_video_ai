---
name: video-pipeline
description: End-to-end automated video production — from brief/topic to rendered MP4. Orchestrates screenplay writing (film-screenplay), TTS voice generation (omnivoice-tts), BGM mixing, transcription, image generation, HTML composition building with auto-sync, CTA insertion, and rendering. Use when the user gives a topic/brief and wants a complete video without manual intervention.
---

# Video Pipeline — Automated Video Production

Tạo video hoàn chỉnh từ brief/chủ đề. User chỉ cần nói "Tạo video về [chủ đề]" → agent tự xử lý toàn bộ → output MP4.

---

## When to Use

- User yêu cầu "tạo video về..." / "làm video..." / "sản xuất video..."
- User đưa chủ đề/brief và muốn output MP4
- User muốn tự động hóa workflow video production

## Prerequisites

- Python venv: `/Users/quoc01/VIdeo_AI/.venv/bin/python3`
- Skills: `film-screenplay`, `omnivoice-tts`, `hyperframes`, `hyperframes-cli`, `hyperframes-media`
- Node.js + `npx hyperframes`

---

## Pipeline Overview

```
┌─────────────────────────────────────────────────────────────────┐
│  INPUT: Brief/chủ đề (text)                                    │
├─────────────────────────────────────────────────────────────────┤
│  Step 1: SCREENPLAY   → JSON storyboard                        │
│  Step 2: TTS + BGM    → voice.wav + narration-loop.wav          │
│  Step 3: TRANSCRIBE   → transcript.json (captions)              │
│  Step 4: SYNC         → scene_timings.json (auto-map)           │
│  Step 5: IMAGES       → assets/<project>/sc*.png                │
│  Step 6: COMPOSE      → index.html (HyperFrames)               │
│  Step 7: RENDER       → output/<project>.mp4                    │
├─────────────────────────────────────────────────────────────────┤
│  OUTPUT: MP4 video (1080×1920, ~60-90s)                         │
└─────────────────────────────────────────────────────────────────┘
```

---

## Step-by-Step Workflow

### Step 0: Intake (MANDATORY — hỏi user trước khi làm)

**LUÔN hỏi user các câu sau trước khi bắt đầu pipeline.** Dùng `ask_question` tool để hỏi tất cả cùng lúc:

#### Câu hỏi bắt buộc:

1. **Giọng đọc** — Chọn voice preset:
   - `huu-bang` — BTV truyền cảm, mạch lạc (documentary, story) ⭐ Recommend
   - `tuan-duong` — BTV năng động, sắc nét (marketing, product)
   - `quang-minh` — BTV trầm, lịch lãm (corporate, brand)
   - `duc-bao` — BTV vui vẻ, thân thiện (casual, entertainment)
   - `hong-nhung` — Nữ ấm áp (lifestyle, education)
   - `thu-ha` — Nữ chuyên nghiệp (news, report)

2. **Tone / Phong cách** — Video nên có cảm giác gì:
   - Cinematic & cảm xúc (documentary, story) ⭐ Recommend for sports
   - Năng động & nhanh (marketing, product launch)
   - Ấm áp & truyền cảm hứng (brand story, motivation)
   - Nghiêm túc & chuyên nghiệp (report, corporate)

3. **Thời lượng** — Video dài bao nhiêu:
   - 60s (ngắn gọn, TikTok)
   - 75s (cân bằng) ⭐ Recommend
   - 90s (chi tiết hơn)
   - 120s (đầy đủ, YouTube)

4. **CTA cuối video** — Kêu gọi hành động:
   - Football CTA (Follow kênh bóng đá) ⭐ Default for sports
   - Generic CTA (Follow kênh chung)
   - Không có CTA

5. **Nền tảng đăng** — Đăng ở đâu:
   - TikTok / Reels / Shorts (9:16 dọc) ⭐ Default
   - YouTube (16:9 ngang)
   - Cả hai

#### Ví dụ intake:

```
User: "Tạo video về Ronaldo CR7"

Agent hỏi:
┌─────────────────────────────────────┐
│ 🎙️ Giọng đọc: huu-bang / tuan-duong / ...?
│ 🎬 Phong cách: Cinematic / Năng động / ...?
│ ⏱️ Thời lượng: 60s / 75s / 90s?
│ 📢 CTA: Football / Generic / Không?
│ 📱 Nền tảng: TikTok / YouTube / Cả hai?
└─────────────────────────────────────┘

User chọn → Agent bắt đầu pipeline
```

**Nếu user đã nói rõ trong request** (ví dụ "tạo video 90s giọng huu-bang"), bỏ qua câu đã trả lời, chỉ hỏi câu còn thiếu.

---

### Step 1: Screenplay (film-screenplay skill)

Read the `film-screenplay` SKILL.md and `screenplay-director` agent instructions. Write a complete JSON storyboard.

**Defaults (override if user specifies):**
| Field | Default |
|-------|---------|
| Platform | TikTok 9:16 |
| Duration | 70-90s |
| Aspect Ratio | 9:16 (1080×1920) |
| Structure | In Medias Res (hook first) |
| Language | Vietnamese |
| Scenes | 15-20 |

**CRITICAL — Pronunciation Rules:**

Before writing `narration_script`, load pronunciation rules:
```
.agents/skills/video-pipeline/pronunciation_rules.json
```

Apply these rules to ALL foreign names in the script:
- Replace each foreign name with its Vietnamese phonetic spelling
- Use dashes between syllables: `Ki-li-an Êm-báp-pê`
- NEVER use UPPERCASE Vietnamese (TTS reads letter by letter)
- Use comma (,) for continuous flow, period (.) for full stops
- Numbers as words: `2022` → `hai không hai hai`
- `[pause]` tags between major sections only (2-3 max)

**⚠️ Natural English Phonetics — AVOID over-Vietnamization:**
- Phonetics MUST sound recognizable to viewers who know the original word
- Preserve original consonant endings: `Champions League` → `Chêm-pi-ần Lích` (NOT `Chem-pi-ơn Líc`)
- Keep 'k' sounds ending with 'k': `Olympic` → `Ô-lim-pik` (NOT `Ô-lim-pích`)
- `World Cup` → `Guốt Cớp` (NOT `Guốc Cáp`)
- `Follow` → `Phô-lâu` (in CTA)
- Test: read the phonetic aloud — if a Vietnamese speaker CANNOT guess the original word, it's too distorted

**narration_script rules:**
- Keep sentences under 40 words
- CTA phrase at the end: "Nhấn Phô-lâu ngay để không bỏ lỡ..."
- Must flow naturally as BTV broadcast speech
- No `[pause]` inside action sentences

**Output:** Save to `film_script/<project-slug>.json`

---

### Step 2: TTS Voice Generation (omnivoice-tts skill)

Generate voice narration from the screenplay's `narration_script` field.

```bash
/Users/quoc01/VIdeo_AI/.venv/bin/python3 \
  /Users/quoc01/VIdeo_AI/.agents/skills/omnivoice-tts/scripts/generate_tts.py \
  --screenplay film_script/<project>.json \
  --output assets/<project>/voice.wav \
  --voice huu-bang \
  --quality broadcast \
  --speech-rate 1.05
```

**Default settings:**
| Setting | Value | Reason |
|---------|-------|--------|
| Voice | `huu-bang` | BTV truyền cảm, ổn định |
| Quality | `broadcast` | 32 inference steps, no tone drift |
| Speed | `1.05x` | Natural broadcast pacing |

**Output files:**
- `assets/<project>/voice.wav` — mixed (voice + TTS BGM)
- `assets/<project>/voice-voice.wav` — voice only (for transcription)
- `assets/<project>/bgm.wav` — TTS BGM (will be replaced by remix)

---

### Step 3: BGM Remix + Transcription

#### 3a. Remix BGM (phone-optimized piano)

```bash
/Users/quoc01/VIdeo_AI/.venv/bin/python3 \
  /Users/quoc01/VIdeo_AI/.agents/skills/video-pipeline/scripts/remix_bgm.py \
  --voice assets/<project>/voice-voice.wav \
  --output assets/<project>/narration-loop.wav \
  --bgm-output assets/<project>/bgm.wav \
  --fade-start <CTA_START - 3> \
  --fade-end <CTA_START>
```

**Fade timing:** Calculate from voice duration:
- CTA starts at approximately `voice_duration - 5s`
- BGM fade: `CTA_START - 3` → `CTA_START`

#### 3b. Transcribe for captions

```bash
npx hyperframes transcribe \
  assets/<project>/voice-voice.wav \
  --model small --language vi
```

**Output:** `assets/<project>/transcript.json`

---

### Step 4: Auto-Sync (voice → scenes)

```bash
/Users/quoc01/VIdeo_AI/.venv/bin/python3 \
  /Users/quoc01/VIdeo_AI/.agents/skills/video-pipeline/scripts/auto_sync.py \
  --transcript assets/<project>/transcript.json \
  --screenplay film_script/<project>.json \
  --output assets/<project>/scene_timings.json
```

**Output:** `assets/<project>/scene_timings.json` with per-scene start/end times.

**IMPORTANT:** After auto_sync, REVIEW the timing output. If scenes don't match well (low keyword_score), manually adjust by checking the transcript sentences vs screenplay scenes.

---

### Step 5: Image Generation

For each scene in the screenplay, generate an image using `generate_image` tool.

**Process:**
1. Read each scene's `visual_direction.primary_action` and `visual_assets`
2. Craft a prompt following the guidelines below
3. Generate and save to `assets/<project>/sc<NN>.png`
4. Generate CTA assets:
   - `assets/<project>/avatar.png` — Channel avatar
   - `assets/<project>/cta_bg.png` — Dark background for CTA overlay

**⚠️ CRITICAL — Character-Specific Image Prompts:**

When generating images of real people (athletes, celebrities, etc.), the prompt MUST include:
- **Full name** of the person (e.g. "Neymar Jr", "Cristiano Ronaldo CR7")
- **Distinctive physical features**: hairstyle (mohawk, blonde tips), tattoos, beard, etc.
- **Correct jersey number & team**: "yellow Brazil jersey number 10", "Barcelona jersey number 11"
- **Specific moments being depicted**: "injured on stretcher at 2014 World Cup", "kissing Olympic gold medal at Rio 2016"
- **Context-appropriate companions**: "MSN trio — Messi, Suárez and Neymar"

**❌ BAD prompt (generic):**
```
Cinematic portrait of a soccer player celebrating in a stadium
```

**✅ GOOD prompt (character-specific):**
```
Cinematic portrait of Neymar Jr at FC Barcelona, wearing blue and red
striped Barcelona jersey number 11, celebrating a goal with his signature
pointing-to-the-sky gesture, Camp Nou stadium, mohawk hairstyle,
visible tattoos on arms, photorealistic, 9:16 portrait, 4K
```

**Image prompt template:**
```
Cinematic [shot type] of [FULL NAME] [at SPECIFIC MOMENT],
wearing [CORRECT JERSEY with NUMBER], [DISTINCTIVE FEATURES],
[SPECIFIC SETTING/STADIUM], [color_grading from screenplay],
[emotional tone], photorealistic, 9:16 portrait, 4K
```

**Naming convention:** `sc01.png`, `sc02.png`, ... `sc<NN>.png`

---

### Step 6: Build Composition

```bash
/Users/quoc01/VIdeo_AI/.venv/bin/python3 \
  /Users/quoc01/VIdeo_AI/.agents/skills/video-pipeline/scripts/build_composition.py \
  --screenplay film_script/<project>.json \
  --timings assets/<project>/scene_timings.json \
  --output <project>/index.html \
  --project-name <project> \
  --with-cta football
```

**Output:** `<project>/index.html` — Complete HyperFrames composition with:
- All scenes with Ken Burns (zoom + pan, alternating directions)
- GSAP timeline with professional transitions:
  - `dissolve` — smooth opacity crossfade
  - `zoomDissolve` — outgoing zooms in + fading, incoming scales up
  - `slidePush` — horizontal slide push
  - `fadeBlack` — elegant transition through black
  - `blurDissolve` — outgoing blurs out, incoming sharpens in
- **⚠️ NO `softFlash` (white screen flash) — BANNED**
- Vignette overlay for cinematic depth
- Text animations with scale entrance/exit
- Captions integrated (TikTok safe zone)
- CTA with Follow button animation
- Click SFX timing

**IMPORTANT:** After build, review the HTML:
1. Check scene order matches screenplay
2. Verify transition timings feel natural
3. Ensure CTA starts after narration CTA phrase
4. Run `npx hyperframes lint ./<project>` to check

---

### Step 7: Render

```bash
npx hyperframes render ./<project> \
  --output output/<project>.mp4
```

**Output:** `output/<project>.mp4` — Final video

---

## Project Directory Structure

```
<project>/
├── index.html              ← HyperFrames composition
└── assets/<project>/
    ├── voice.wav            ← TTS mixed output
    ├── voice-voice.wav      ← Voice only
    ├── narration-loop.wav   ← Voice + custom BGM
    ├── bgm.wav              ← BGM only
    ├── transcript.json      ← Captions
    ├── scene_timings.json   ← Auto-sync output
    ├── sc01.png             ← Scene images
    ├── sc02.png
    ├── ...
    ├── avatar.png           ← CTA avatar
    ├── cta_bg.png           ← CTA background
    └── click.wav            ← Click SFX
film_script/<project>.json   ← Screenplay JSON
output/<project>.mp4         ← Final video
```

---

## Quick Reference

### Football Video
```
User: "Tạo video về Ronaldo CR7"

Agent workflow:
1. Screenplay: In Medias Res, emotional arc, 15-20 scenes, ~75s
2. TTS: huu-bang, broadcast, 1.05x
3. BGM: Piano 125 BPM, fade before CTA
4. Transcribe: small model, vi
5. Auto-sync: keyword matching
6. Images: 15-20 cinematic scenes + CTA assets
7. Compose: football template + CTA
8. Render: 1080×1920 MP4
```

### Marketing/Brand Video
```
User: "Tạo video giới thiệu app XYZ"

Agent workflow:
1. Screenplay: PAS structure, product-focused
2. TTS: tuan-duong (năng động), broadcast, 1.05x  
3. BGM: Piano 130 BPM
4-8: Same as above, with-cta generic
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| TTS tone drift | Use `--quality broadcast` |
| TTS reads UPPERCASE letter by letter | Never use UPPERCASE Vietnamese |
| BGM too quiet on phone | Keep 200-2000Hz, no deep bass |
| Scene sync off | Check auto_sync keyword_score, adjust manually |
| CTA too abrupt | Ensure 3s BGM fade before CTA |
| Video too fast | Increase speech-rate buffer or add [pause] tags |

---

## Production Rules (from Argentina WC2022 experience)

1. **Voice must be generated FIRST** — everything else syncs to voice timing
2. **BGM fades 3s before CTA** — CTA is voice-only with dark overlay
3. **Ken Burns on ALL static images** — never show a static frame
4. **Crossfade 0.8s default** — mix with softLeak and softFlash for variety
5. **Scene duration = voice duration + 0.5s buffer**
6. **CTA = 10s at end** — Follow button with click animation
7. **Click SFX at CTA_START + 3.6s** — matches cursor click timing
8. **Portrait 1080×1920** for TikTok/Reels/Shorts
9. **Total video = voice_duration + ~6s** (buffer + CTA tail)
10. **Always lint before render** — `npx hyperframes lint`
11. **Captions/text MUST be in TikTok safe zone** — see below

---

## TikTok Safe Zone (1080×1920)

TikTok overlays UI elements that cover video content. ALL text, captions, and on-screen elements MUST stay within the safe zone.

```
        1080px
   ┌─────────────────────┐ 0px
   │  ❌ STATUS BAR       │ 
   │  ❌ Explore|Following│ 150px
   ├─────────────────────┤
   │                     │
   │   ✅ SAFE ZONE      │
   │   (content area)    │
   │                 ❌🤍 │ ← Like (right 120px)
   │                 ❌💬 │ ← Comment
   │                 ❌🔖 │ ← Bookmark  
   │                 ❌➡️ │ ← Share
   │                     │
   │  ┌─ CAPTION ZONE ─┐ │ 1050px (55%)
   │  │  Subtitles here │ │
   │  └─────────────────┘ │ 1400px (73%)
   │                     │
   ├─────────────────────┤ 1520px
   │  ❌ @username        │
   │  ❌ Description...   │
   │  ❌ 🎵 Music ticker  │
   └─────────────────────┘ 1920px
```

### Safe Zone Coordinates (pixels)

| Zone | Top | Bottom | Left | Right | Purpose |
|------|-----|--------|------|-------|---------|
| **Content safe** | 150px | 1520px | 60px | 960px | Main content area |
| **Caption safe** | 1050px | 1400px | 80px | 920px | Subtitles/captions |
| **Title safe** | 250px | 1000px | 80px | 920px | On-screen text, titles |
| **CTA safe** | 400px | 1400px | 80px | 920px | Buttons, UI elements |

### Safe Zone as Percentages

| Zone | Top % | Bottom % | Left % | Right % |
|------|-------|----------|--------|---------|
| **Content** | 8% | 79% | 6% | 89% |
| **Caption** | 55% | 73% | 7% | 85% |
| **Title** | 13% | 52% | 7% | 85% |

### CSS Implementation

```css
/* Caption container — TikTok safe */
.caption-container {
  position: absolute;
  top: 55%;        /* 1056px */
  left: 7%;        /* 76px */
  right: 15%;       /* tránh nút like/share bên phải */
  max-height: 18%;  /* ~345px */
  text-align: center;
  pointer-events: none;
}

/* On-screen text — TikTok safe */
.scene-text {
  position: absolute;
  bottom: 27%;     /* 518px from bottom = 1402px from top */
  left: 7%;
  right: 15%;
  text-align: center;
}
```

### Rules for Composition Building

1. **Captions (`data-captions`)**: Position at `top: 55%` with `max-height: 18%`
2. **On-screen text (titles)**: Position at `bottom: 27%` (above caption zone)
3. **Subtitles**: Same as captions — `top: 55%`, `left: 7%`, `right: 15%`
4. **NEVER place text below 73%** — covered by @username + description
5. **NEVER place text in right 15%** — covered by action buttons
6. **CTA elements**: Center at `top: 50%` — safe from all overlays
7. **Scene titles with subtitle**: Title at `bottom: 30%`, subtitle at `bottom: 24%`

### Important Notes

- Right-side action buttons span from ~35% to ~78% vertically
- Bottom 21% (400px) is ALWAYS covered by username/description
- Top 8% (150px) is ALWAYS covered by status bar/navigation
- These measurements apply to TikTok, Instagram Reels, and YouTube Shorts

