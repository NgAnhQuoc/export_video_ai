#!/usr/bin/env python3
"""Generate BGM-only audio for HyperFrames composition preview."""
import sys
import json
import numpy as np
import soundfile as sf
from pathlib import Path

# Import BGM generator from omnivoice-tts skill
import importlib.util
_skill_path = str(Path(__file__).resolve().parent / ".agents/skills/omnivoice-tts/scripts/generate_tts.py")
_spec = importlib.util.spec_from_file_location("generate_tts", _skill_path)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
generate_bgm = _mod.generate_bgm
extract_bgm_params = _mod.extract_bgm_params

# Load screenplay
screenplay_path = "film_script/airpods3-tiktok-60s.json"
with open(screenplay_path, "r", encoding="utf-8") as f:
    screenplay = json.load(f)

duration = screenplay["metadata"]["duration_seconds"]  # 60s
sample_rate = 24000
total_samples = int(duration * sample_rate)

bpm, music_key = extract_bgm_params(screenplay)
print(f"[*] Generating BGM: {bpm} BPM, {music_key} key")

bgm = generate_bgm(total_samples, sample_rate, bpm=bpm, key=music_key)

# Normalize
peak = np.max(np.abs(bgm))
if peak > 0.95:
    bgm = bgm * (0.95 / peak)

# Save
out_dir = Path("airpods3-video/assets")
out_dir.mkdir(parents=True, exist_ok=True)

bgm_path = out_dir / "bgm.wav"
sf.write(str(bgm_path), bgm, sample_rate)
print(f"[+] BGM saved: {bgm_path} ({duration}s, {sample_rate}Hz)")

# Also create a silence placeholder for voice track (will be replaced by OmniVoice later)
silence = np.zeros(total_samples, dtype=np.float32)
voice_path = out_dir / "narration-voice.wav"
sf.write(str(voice_path), silence, sample_rate)
print(f"[+] Voice placeholder saved: {voice_path}")

# Create mixed version (BGM at 40% for now)
mixed = bgm * 0.40
mixed_path = out_dir / "narration.wav"
sf.write(str(mixed_path), mixed, sample_rate)
print(f"[+] Mixed audio saved: {mixed_path} (BGM only @ 40%)")

print("\n✅ Audio assets ready for HyperFrames preview")
print(f"   BGM: {bgm_path}")
print(f"   Mixed: {mixed_path}")
print(f"\n🔗 Next: Install OmniVoice for Vietnamese narration:")
print(f"   pip install omnivoice torch")
print(f"   python .agents/skills/omnivoice-tts/scripts/generate_tts.py \\")
print(f"     --screenplay {screenplay_path} --voice tuan-duong --output {mixed_path}")
