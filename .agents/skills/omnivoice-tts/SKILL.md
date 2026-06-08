---
name: omnivoice-tts
description: Vietnamese TTS voice generation using OmniVoice (k2-fsa). Use when generating voiceover narration from screenplay JSON storyboards, creating text-to-speech audio with Vietnamese voices, mixing background music, or producing final audio tracks for HyperFrames video compositions.
---

# OmniVoice TTS — Vietnamese Voice Generation for Video

Generate professional Vietnamese voiceover narration from screenplay JSON storyboards using [OmniVoice](https://github.com/k2-fsa/OmniVoice) — a state-of-the-art multilingual zero-shot TTS model supporting 600+ languages with voice cloning and voice design.

---

## Prerequisites

### Installation

```bash
# Step 1: Install PyTorch (choose your platform)

# Apple Silicon (M1/M2/M3/M4)
pip install torch torchaudio

# NVIDIA GPU
pip install torch torchaudio --extra-index-url https://download.pytorch.org/whl/cu128

# Step 2: Install OmniVoice
pip install omnivoice

# Step 3: Audio dependencies
pip install soundfile numpy
```

### First Run

Model downloads automatically from HuggingFace on first use (~2.5GB). If behind firewall:
```bash
export HF_ENDPOINT="https://hf-mirror.com"
```

---

## Voice Presets

### Vietnamese Voices — Designed for Video Narration

Each voice preset is optimized for Vietnamese pronunciation clarity AND natural English word handling (brand names, tech terms).

```python
VOICE_PRESETS = {
    # ═══════════════════════════════════════════════
    # GIỌNG NAM (Male Voices)
    # ═══════════════════════════════════════════════
    
    "quang-minh": {
        "name": "Quang Minh",
        "description": "BTV Quang Minh (VTV) — Giọng nam trầm, lịch lãm, chín chắn",
        "gender": "Nam",
        "instruct": "male, middle-aged, low pitch",
        "best_for": ["report", "corporate", "brand-story"],
        "tone_range": ["powerful", "contemplative", "matter-of-fact"],
    },
    "tuan-duong": {
        "name": "Tuấn Dương",
        "description": "BTV Tuấn Dương (VTV) — Giọng nam năng động, rõ ràng, sắc nét",
        "gender": "Nam",
        "instruct": "male, young adult, moderate pitch",
        "best_for": ["marketing", "product-launch", "tech-demo"],
        "tone_range": ["excited", "conversational", "urgent"],
    },
    "huu-bang": {
        "name": "Hữu Bằng",
        "description": "BTV Hữu Bằng (VTV) — Giọng nam truyền cảm, rõ ràng, mạch lạc, dễ nghe",
        "gender": "Nam",
        "instruct": "male, middle-aged, moderate pitch",
        "best_for": ["report", "narrative", "documentary"],
        "tone_range": ["warm", "conversational", "building crescendo"],
    },
    "duc-bao": {
        "name": "Đức Bảo",
        "description": "BTV Đức Bảo (VTV) — Giọng nam vui vẻ, thân thiện, hài hước nhẹ",
        "gender": "Nam",
        "instruct": "male, young adult, high pitch",
        "best_for": ["marketing", "social-media", "casual"],
        "tone_range": ["excited", "warm", "conversational"],
    },
    "hoang-trung": {
        "name": "Hoàng Trung",
        "description": "BTV Hoàng Trung (VTV) — Giọng nam mạnh mẽ, rõ ràng, đầy năng lượng",
        "gender": "Nam",
        "instruct": "male, young adult, low pitch",
        "best_for": ["product-launch", "trailer", "sport"],
        "tone_range": ["powerful", "urgent", "excited"],
    },
    "truong-viet-chung": {
        "name": "Trương Việt Chung",
        "description": "MC Trương Việt Chung — Giọng nam phát thanh viên kinh điển, chuẩn mực",
        "gender": "Nam",
        "instruct": "male, middle-aged, very low pitch",
        "best_for": ["documentary", "report", "official"],
        "tone_range": ["powerful", "matter-of-fact", "contemplative"],
    },
    "minh-duc": {
        "name": "Minh Đức",
        "description": "Giọng nam trẻ, hiện đại, gần gũi Gen Z — phù hợp TikTok, Reels",
        "gender": "Nam",
        "instruct": "male, young adult, high pitch",
        "best_for": ["social-media", "marketing", "tutorial"],
        "tone_range": ["conversational", "excited", "whisper"],
    },

    # ═══════════════════════════════════════════════
    # GIỌNG NỮ (Female Voices)
    # ═══════════════════════════════════════════════
    
    "hoai-anh": {
        "name": "Hoài Anh",
        "description": "BTV Hoài Anh (VTV) — Giọng nữ trầm ấm, chuyên nghiệp, uy tín",
        "gender": "Nữ",
        "instruct": "female, middle-aged, low pitch",
        "best_for": ["report", "brand-story", "corporate"],
        "tone_range": ["powerful", "warm", "contemplative"],
    },
    "thu-ha": {
        "name": "Thu Hà",
        "description": "BTV Thu Hà (VTV) — Giọng nữ trong trẻo, nhẹ nhàng, dễ nghe",
        "gender": "Nữ",
        "instruct": "female, young adult, moderate pitch",
        "best_for": ["tutorial", "explainer", "wellness"],
        "tone_range": ["conversational", "gentle landing", "warm"],
    },
    "ngoc-trinh": {
        "name": "Ngọc Trinh",
        "description": "BTV Ngọc Trinh (VTV) — Giọng nữ thanh thoát, sang trọng",
        "gender": "Nữ",
        "instruct": "female, middle-aged, moderate pitch",
        "best_for": ["brand-story", "luxury", "corporate"],
        "tone_range": ["warm", "contemplative", "gentle landing"],
    },
    "mai-ngoc": {
        "name": "Mai Ngọc",
        "description": "BTV Mai Ngọc (VTV) — Giọng nữ tươi tắn, hiện đại, trẻ trung",
        "gender": "Nữ",
        "instruct": "female, young adult, high pitch",
        "best_for": ["marketing", "social-media", "product-launch"],
        "tone_range": ["excited", "conversational", "warm"],
    },
    "thanh-huyen": {
        "name": "Thanh Huyền",
        "description": "NSUT Thanh Huyền — Giọng nữ truyền cảm, sâu lắng, đầy tình cảm",
        "gender": "Nữ",
        "instruct": "female, middle-aged, low pitch",
        "best_for": ["narrative", "documentary", "emotional"],
        "tone_range": ["contemplative", "warm", "gentle landing"],
    },
    "linh-chi": {
        "name": "Linh Chi",
        "description": "Giọng nữ trẻ, nhẹ nhàng, ASMR-friendly — phù hợp whisper narration",
        "gender": "Nữ",
        "instruct": "female, young adult, moderate pitch, whisper",
        "best_for": ["social-media", "asmr", "intimate"],
        "tone_range": ["whisper", "gentle landing", "conversational"],
    },
}
```

### Voice Selection Logic

Match voice to video genre and tone:

| Genre | Recommended Male | Recommended Female | Why |
|-------|-----------------|-------------------|-----|
| `commercial` (marketing) | `tuan-duong` / `duc-bao` | `mai-ngoc` / `linh-chi` | Energetic, young, engaging |
| `narrative` (brand story) | `huu-bang` / `quang-minh` | `thanh-huyen` / `hoai-anh` | Warm, storytelling quality |
| `report` (corporate) | `quang-minh` / `truong-viet-chung` | `hoai-anh` / `ngoc-trinh` | Authoritative, clear, professional |
| `product-launch` | `hoang-trung` / `tuan-duong` | `mai-ngoc` | Powerful, confident, exciting |
| `tutorial` | `duc-bao` / `minh-duc` | `thu-ha` | Friendly, approachable |
| `social-media` (TikTok) | `minh-duc` / `duc-bao` | `linh-chi` / `mai-ngoc` | Young, casual, platform-native |

### Auto-Select from Screenplay

When a screenplay JSON is provided, match voice using:
1. `metadata.genre` → shortlist voices by `best_for`
2. `metadata.style_and_tone` → match to `tone_range`
3. If ambiguous → default `huu-bang` (male) or `hoai-anh` (female)

---

## Vietnamese + English Pronunciation

### The Challenge

OmniVoice speaks Vietnamese natively. However, video scripts often contain English words (brand names, tech terms). These need phonetic mapping for natural delivery.

### English Phonetic Map

```python
ENGLISH_PHONETIC_MAP = {
    # Brand names
    "AirPods": "e-pót",
    "Apple": "áp-pồ",
    "iPhone": "ai-phôn",
    "MacBook": "méc-búc",
    "Google": "gu-gồ",
    "Samsung": "sam-sung",
    "Microsoft": "mai-crô-sóp",
    "Tesla": "tét-la",
    "Netflix": "nét-phờ-líc",
    "TikTok": "tích-tóc",
    "YouTube": "du-túp",
    "Instagram": "in-sta-gram",
    "LinkedIn": "lin-din",
    "Facebook": "phây-búc",
    "Spotify": "spo-ti-phai",
    
    # Tech terms
    "AI": "ây-ai",
    "app": "ép",
    "API": "ây-pi-ai",
    "cloud": "cờ-lao",
    "data": "đây-ta",
    "dashboard": "đa-bó",
    "DNS": "đi-en-ét",
    "ERP": "i-a-pi",
    "GPS": "gi-pi-ét",
    "IoT": "ai-ô-ti",
    "KPI": "kây-pi-ai",
    "LLM": "eo-eo-ém",
    "MagSafe": "méc-sây-phờ",
    "OKR": "ô-kây-a",
    "SaaS": "sát",
    "SDK": "ét-đi-kây",
    "UI": "du-ai",
    "UX": "du-éc",
    "VPN": "vi-pi-en",
    "Wi-Fi": "oai-phai",
    "Zone": "zôn",
    
    # Common words in Vietnamese tech/business context
    "deadline": "đét-lai",
    "feedback": "phít-béc",
    "feature": "phi-chờ",
    "laptop": "láp-tóp",
    "marketing": "ma-két-tinh",
    "meeting": "mi-tinh",
    "online": "on-lai",
    "performance": "pơ-pho-men",
    "podcast": "pót-kát",
    "review": "ri-viu",
    "smartphone": "sờ-mát-phôn",
    "startup": "sờ-ta-ớp",
    "streaming": "sờ-tri-minh",
    "upgrade": "ớp-grây",
    "website": "uép-sai",
}
```

### Normalization Rules

1. **Numbers → Vietnamese words**: `"147%"` → `"một trăm bốn mươi bảy phần trăm"`
2. **Abbreviations → spelled out**: `"Q3"` → `"quý ba"`, `"2M"` → `"hai triệu"`
3. **Brand names → phonetic**: Applied from `ENGLISH_PHONETIC_MAP`
4. **Pause notation → silence**: `[beat]` → 0.3s pause, `[pause]` → 0.7s pause, `[pause Xs]` → X seconds pause
5. **Keep Vietnamese as-is**: Native words pass through unmodified

---

## Generation Pipeline

### From Screenplay JSON → Audio

```python
import json
from omnivoice import OmniVoice
from omnivoice.models.omnivoice import OmniVoiceGenerationConfig

# 1. Load screenplay
with open("airpods3-tiktok-60s.json", "r") as f:
    screenplay = json.load(f)

# 2. Extract narration_script
narration = screenplay["narration_script"]

# 3. Select voice (from screenplay genre)
genre = screenplay["metadata"]["genre"]  # "commercial"
# → commercial → tuan-duong or mai-ngoc

# 4. Configure quality
gen_config = OmniVoiceGenerationConfig(
    num_step=24,           # 16=fast, 24=normal, 32=high
    guidance_scale=2.0,    # Higher = more guided, clearer
    audio_chunk_duration=15.0,  # Max chunk duration
    audio_chunk_threshold=30.0, # Split threshold
)

# 5. Load model
model = OmniVoice.from_pretrained(
    "k2-fsa/OmniVoice",
    device_map="mps",      # "cuda:0" for NVIDIA, "cpu" for CPU
    dtype=torch.float16,
)

# 6. Generate with voice design
audio, sr = model.generate(
    text=normalized_narration,
    language="vi",
    instruct="male, young adult, moderate pitch",  # tuan-duong
    generation_config=gen_config,
)

# 7. Save
import soundfile as sf
sf.write("narration.wav", audio.cpu().numpy(), sr)
```

### Voice Clone Mode (for consistent voice across long videos)

```python
# Generate first chunk
audio_chunk1, sr = model.generate(
    text=chunk1_text,
    language="vi",
    instruct="male, young adult, moderate pitch",
    generation_config=gen_config,
)

# Create voice clone prompt from first chunk
voice_clone_prompt = model.create_voice_clone_prompt(
    ref_audio=(audio_chunk1.cpu().numpy(), sr),
    ref_text=chunk1_text,
)

# Generate remaining chunks with cloned voice
for chunk_text in remaining_chunks:
    audio_chunk, sr = model.generate(
        text=chunk_text,
        language="vi",
        voice_clone_prompt=voice_clone_prompt,
        generation_config=gen_config,
    )
```

### Quality Settings

| Quality | `num_step` | `guidance_scale` | Speed | Use Case |
|---------|-----------|-----------------|-------|----------|
| `fast` | 16 | 1.5 | ~40x realtime | Draft preview, iteration |
| `normal` | 24 | 2.0 | ~25x realtime | Standard production |
| `broadcast` | 32 | 2.2 | ~15x realtime | **Professional anchor-grade** — clear, natural, rõ ràng |
| `high` | 32 | 2.0 | ~15x realtime | Final render, max fidelity |

### Speech Rate Control

Control reading speed for natural, professional delivery:

| Rate | Value | Style | When to Use |
|------|-------|-------|------------|
| Very slow | 0.80 | Contemplative, dramatic | Documentary emotional beats, closings |
| Slow | 0.85 | Calm, deliberate | Brand stories, luxury, wellness |
| **Broadcast** | **0.88** | **Professional anchor pace** | **Documentary, reports, narration** |
| Natural | 0.93 | Slightly measured | Standard narration |
| Normal | 1.0 | Standard TTS speed | Draft, casual content |
| Fast | 1.15 | Energetic, urgent | TikTok, promos, marketing |

```bash
# Broadcast quality (recommended for professional narration)
python generate_tts.py --screenplay script.json --quality broadcast

# Custom speech rate override
python generate_tts.py --screenplay script.json --quality normal --speech-rate 0.85
```

**Vietnamese broadcast pacing**: ~130-150 words/minute. The `broadcast` preset auto-tunes to this range with:
- Sentence-level TTS (each sentence = separate generation → better prosody)
- Auto inter-sentence silence (0.45s after `.`, 0.50s after `?`, 0.35s after `—`)
- Post-processing: head/tail trim, peak normalize, click prevention

### Inter-Sentence Silence (Auto)

The upgraded pipeline auto-inserts natural silence between sentences:

| Punctuation | Silence | Why |
|-------------|---------|-----|
| `.` (period) | 0.45s | Clear breath point, new thought |
| `!` (exclamation) | 0.40s | Energy carries, shorter pause |
| `?` (question) | 0.50s | Let question sink in |
| `;` (semicolon) | 0.35s | Moderate pause, related thought |
| `:` (colon) | 0.30s | Brief before elaboration |
| `—` (em dash) | 0.35s | Dramatic pause |
| `…` (ellipsis) | 0.50s | Trailing thought |
| `,` (comma) | 0.0s | Handled naturally within TTS |

These durations stack with explicit `[beat]`/`[pause]` markers in the screenplay.

### Voice Naturalness Checklist

- [ ] Speech rate ~130-150 words/min (Vietnamese)?
- [ ] Each sentence has natural pause after punctuation?
- [ ] No continuous speech >15s without a break?
- [ ] English words pronounced clearly via phonetic map?
- [ ] Volume consistent across all chunks?
- [ ] No clicks or pops at chunk boundaries?

---

## Pause Processing

Convert screenplay pause notation to audio silence:

```python
import re
import numpy as np

def process_pauses(narration_text, sample_rate=24000):
    """Split narration into text segments and silence gaps."""
    segments = []
    
    # Pattern: [beat], [pause], [pause 1.5s], [breath]
    pause_pattern = r'\[(beat|pause(?:\s+[\d.]+s)?|breath)\]'
    
    PAUSE_DURATIONS = {
        "beat": 0.3,
        "pause": 0.7,
        "breath": 0.25,
    }
    
    parts = re.split(f'({pause_pattern})', narration_text)
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
            
        # Check if it's a pause marker
        match = re.match(r'\[(beat|pause(?:\s+([\d.]+)s)?|breath)\]', part)
        if match:
            pause_type = match.group(1).split()[0]  # "beat", "pause", "breath"
            if match.group(2):  # explicit duration like "1.5"
                duration = float(match.group(2))
            else:
                duration = PAUSE_DURATIONS.get(pause_type, 0.5)
            segments.append(("silence", duration))
        else:
            # It's text to speak
            if part:
                segments.append(("text", part))
    
    return segments
```

---

## Background Music Generation

### Procedural BGM for Video

Generate background music that matches the screenplay's `production_notes.background_music` direction:

```python
def generate_bgm(duration_seconds, sample_rate=24000, bpm=110, volume=0.40):
    """Generate ambient corporate BGM.
    
    Args:
        duration_seconds: Total duration matching narration
        sample_rate: Match TTS sample rate
        bpm: Beats per minute (from screenplay music notes)
        volume: BGM volume relative to voice (0.40 = 40%)
    """
    # ... procedural synthesis ...
    # See scripts/generate_bgm.py for full implementation
```

### BGM Volume Guidelines

| Content Type | Recommended BGM Volume | Why |
|-------------|----------------------|-----|
| Narration-heavy | 25-35% | Voice clarity priority |
| Montage/visual | 50-70% | Music drives energy |
| Emotional beat | 30-40% | Support without competing |
| Silence beat | 0% (mute) | Silence IS the effect |
| CTA section | 40-50% | Build urgency |

### Music Matching to Screenplay

Read `production_notes.background_music` from screenplay JSON:
- Extract BPM cues (e.g., "120 BPM")
- Extract mood (e.g., "Future Bass", "Lo-fi", "Acoustic")
- Extract key (e.g., "major key", "minor key")
- Apply to procedural BGM generator

---

## Integration with Screenplay Director

### Workflow

```
screenplay-director (JSON storyboard)
  → omnivoice-tts skill (this skill)
    → Extract narration_script
    → Select voice from genre/tone
    → Normalize English words
    → Process pause markers
    → Generate TTS per chunk
    → Voice clone for consistency
    → Generate BGM at 40% volume
    → Mix narration + BGM
    → Output: narration.wav + timing.json
  → hyperframes (HTML composition)
  → hyperframes-cli (preview + render → MP4)
```

### Output Format

The TTS pipeline produces:

1. **`narration.wav`** — Mixed audio (voice + BGM)
2. **`timing.json`** — Per-scene timing data for HyperFrames sync:

```json
{
  "total_duration": 62.5,
  "voice_id": "tuan-duong",
  "voice_name": "Tuấn Dương",
  "bgm_volume": 0.40,
  "sections": [
    {
      "scene_id": "S01",
      "start": 0.0,
      "duration": 5.2,
      "text": "Lại trễ deadline?...",
      "has_voiceover": false
    },
    {
      "scene_id": "S03",
      "start": 8.0,
      "duration": 7.0,
      "text": "Không chỉ nghe. Cảm nhận.",
      "has_voiceover": true
    }
  ]
}
```

---

## Script Reference

### generate_tts.py

See [scripts/generate_tts.py](scripts/generate_tts.py) for the complete implementation that:
1. Reads a screenplay JSON file
2. Extracts and normalizes narration
3. Generates TTS with selected voice
4. Creates BGM with matching tempo
5. Mixes at specified volume
6. Outputs WAV + timing JSON

Usage:
```bash
python scripts/generate_tts.py \
    --screenplay airpods3-tiktok-60s.json \
    --voice tuan-duong \
    --quality broadcast \
    --bgm-volume 0.40 \
    --output output/airpods3-narration.wav

# With custom speech rate
python scripts/generate_tts.py \
    --screenplay airpods3-tiktok-60s.json \
    --voice tuan-duong \
    --quality normal \
    --speech-rate 0.88 \
    --bgm-volume 0.35 \
    --output output/airpods3-narration.wav
```

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|---------|
| Model download fails | `export HF_ENDPOINT="https://hf-mirror.com"` |
| MPS out of memory (Apple Silicon) | `export PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.0` |
| Vietnamese pronunciation unclear | Reduce `audio_chunk_duration` to 12.0 |
| English words mispronounced | Add to `ENGLISH_PHONETIC_MAP` |
| Voice drifts between chunks | Enable voice clone after first chunk |
| Audio clipping/distortion | Normalize peak to 0.95 before saving |

### Apple Silicon (M1/M2/M3/M4) Notes

- Use `device_map="mps"` with `dtype=torch.float16`
- Pre-warm Metal kernels with a short generate call before main synthesis
- Call `torch.mps.empty_cache()` between chunks to manage memory
- Expected RTF: ~0.1-0.2 (5-10x realtime) on M1 Pro

---

## HyperFrames Integration

This skill replaces `npx hyperframes tts` (Kokoro) for Vietnamese content. The output files are designed to drop directly into a HyperFrames composition.

### End-to-End Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│  1. SCREENPLAY                                              │
│     film_script/airpods3-tiktok-60s.json                    │
│     (film-screenplay skill → narration_script field)        │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  2. TTS (this skill)                                        │
│     python generate_tts.py --screenplay ... --voice ...     │
│     Outputs:                                                │
│       → narration.wav      (voice + BGM mixed)              │
│       → narration-voice.wav (voice only, no BGM)            │
│       → bgm.wav            (BGM only)                       │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  3. TRANSCRIBE (hyperframes-media skill)                    │
│     npx hyperframes transcribe narration-voice.wav          │
│     → transcript.json (word-level timestamps for captions)  │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  4. COMPOSITION (hyperframes skill)                         │
│     Wire narration.wav + transcript.json into index.html    │
│     → <audio> for narration                                 │
│     → Captions synced to transcript                         │
│     → Scenes timed to storyboard                            │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  5. RENDER (hyperframes-cli skill)                          │
│     npx hyperframes preview   (hot-reload dev)              │
│     npx hyperframes render    (→ output.mp4)                │
└─────────────────────────────────────────────────────────────┘
```

### Step-by-Step CLI Workflow

```bash
# 1. Generate TTS from screenplay (OmniVoice — this skill)
python .agents/skills/omnivoice-tts/scripts/generate_tts.py \
    --screenplay film_script/airpods3-tiktok-60s.json \
    --voice linh-chi \
    --quality normal \
    --bgm-volume 0.40 \
    --output assets/narration.wav

# 2. Transcribe for captions (hyperframes-media skill)
#    Use voice-only file for cleaner word boundaries
npx hyperframes transcribe assets/narration-voice.wav \
    --model small \
    --language vi

# 3. Preview composition (hyperframes-cli skill)
npx hyperframes preview

# 4. Render final video
npx hyperframes render --output output/airpods3.mp4
```

### Wiring Audio into HyperFrames Composition

#### Audio Track (narration.wav)

```html
<!-- Narration audio — full mix (voice + BGM) -->
<audio
  id="narration"
  src="assets/narration.wav"
  data-start="0"
  data-track-index="0"
  data-volume="1"
></audio>
```

**OR** split tracks for independent volume control:

```html
<!-- Voice-only narration -->
<audio
  id="voice"
  src="assets/narration-voice.wav"
  data-start="0"
  data-track-index="0"
  data-volume="1"
></audio>

<!-- Background music (separate track) -->
<audio
  id="bgm"
  src="assets/bgm.wav"
  data-start="0"
  data-track-index="1"
  data-volume="0.4"
></audio>
```

#### Captions from transcript.json

After `npx hyperframes transcribe`, the transcript.json is consumed by the HyperFrames caption system. See the `hyperframes` skill's [references/captions.md](../hyperframes/references/captions.md) for full caption styling options.

```html
<!-- Caption track synced to transcript -->
<div
  id="captions"
  data-start="0"
  data-duration="60"
  data-track-index="2"
  data-captions="transcript.json"
  data-captions-style="minimal"
></div>
```

#### Scene Timing from Storyboard

Map storyboard `timeframe` values to HyperFrames `data-start` / `data-duration`:

```html
<!-- S01: Hook — 00:00-00:05 -->
<div id="scene-1" class="clip" data-start="0" data-duration="5" data-track-index="3">
  <!-- visual content -->
</div>

<!-- S02: Silence — 00:05-00:08 -->
<div id="scene-2" class="clip" data-start="5" data-duration="3" data-track-index="3">
  <!-- AirPods moment -->
</div>

<!-- S03: Spatial Audio — 00:08-00:15 -->
<div id="scene-3" class="clip" data-start="8" data-duration="7" data-track-index="3">
  <!-- awakening visuals -->
</div>

<!-- ... etc -->
```

### Output Files Reference

| File | Content | HyperFrames Usage |
|------|---------|-------------------|
| `narration.wav` | Voice + BGM mixed | Single `<audio>` track |
| `narration-voice.wav` | Voice only (no BGM) | Separate voice `<audio>` + transcribe input |
| `bgm.wav` | BGM only | Separate music `<audio>` with `data-volume="0.4"` |
| `narration.timing.json` | Per-segment start/duration | Scene timing reference |
| `transcript.json` | Word-level timestamps | Captions via `data-captions` |

### When to Use Which TTS

| Scenario | Use | Why |
|----------|-----|-----|
| Vietnamese narration | **omnivoice-tts** (this skill) | Native Vietnamese support, voice design |
| English narration | `npx hyperframes tts` (Kokoro) | Better English voices, simpler |
| Mixed Vietnamese + English | **omnivoice-tts** (this skill) | Handles phonetic mapping automatically |
| Quick English preview | `npx hyperframes tts` (Kokoro) | Faster, no model download |

