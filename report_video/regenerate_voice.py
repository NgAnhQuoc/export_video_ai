#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Precise 60-second narration regenerator for ERP Agent Report Video.
Places speech segments at exact timestamps to sync perfectly with GSAP animations.
Optimized for Apple Silicon M1 (MPS acceleration).
"""

import os
import sys
import json
import time
import numpy as np
import soundfile as sf
from pathlib import Path

# Insert skill script dir to path so we can import helper functions
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.append(str(PROJECT_ROOT / ".agents" / "skills" / "omnivoice-tts" / "scripts"))

try:
    import torch
    from omnivoice import OmniVoice
    from omnivoice.models.omnivoice import OmniVoiceGenerationConfig
    from generate_tts import normalize_english_words, generate_bgm, VOICE_PRESETS
except ImportError:
    print("[*] Re-executing with /opt/local/bin/python3.11 to ensure packages are available...")
    if sys.executable != "/opt/local/bin/python3.11":
        os.execv("/opt/local/bin/python3.11", ["/opt/local/bin/python3.11"] + sys.argv)
    else:
        print("[!] Failed to import dependencies even under python3.11")
        sys.exit(1)

SAMPLE_RATE = 24000
VIDEO_DURATION = 60

# Define exact start times for each spoken segment to match GSAP animations
SCENE_VO = [
    # (text, start_time_seconds)
    # Scene 1: Hook (0s - 8s)
    ("Báo cáo tiến độ dự án ERP Agent tuần này từ dev Ngô Anh Quốc.", 0.5),
    ("Năm mươi mốt tính năng đã được triển khai hoàn chỉnh.", 4.5),
    
    # Scene 2: Features (8s - 30s)
    ("Trong đó, nổi bật là tự động hóa toàn bộ luồng quản lý Domain: từ DNS, Nameservers đến gia hạn tự động.", 8.5),
    ("Đồng thời tích hợp thành công Firewall thế hệ bảy để gắn PCI", 15.5),
    ("và hoàn thiện luồng mua, cấp phát chứng chỉ SSL.", 21.0),
    
    # Scene 3: Doing (30s - 45s)
    ("Hiện tại, team đang tích cực xử lý tính năng Bật Tắt Firewall tự động, dự kiến hoàn thành và bàn giao ngay trong tuần này.", 30.5),
    
    # Scene 4: Roadmap & Outro (45s - 60s)
    ("Các bước tiếp theo bao gồm: kết nối Terminal và giám sát IP Firewall.", 45.5),
    ("ERP Agent vận hành thông minh, nâng tầm tự động hóa.", 52.5)
]

def main():
    assets_dir = SCRIPT_DIR / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("🎬 OmniVoice Timed VO Generator — Optimized for Apple Silicon M1")
    print("=" * 60)

    # Setup M1 GPU Acceleration
    os.environ["PYTORCH_MPS_HIGH_WATERMARK_RATIO"] = "0.0"
    if torch.backends.mps.is_available():
        device = "mps"
        print("[*] Using Apple Silicon GPU (MPS)")
    else:
        device = "cpu"
        print("[!] MPS not available, falling back to CPU")

    t_load = time.perf_counter()
    model = OmniVoice.from_pretrained(
        "k2-fsa/OmniVoice",
        device_map=device,
        dtype=torch.float16 if device != "cpu" else torch.float32,
    )
    print(f"[+] Model loaded in {time.perf_counter() - t_load:.1f}s")

    # Configure generation quality
    gen_config = OmniVoiceGenerationConfig(
        num_step=24,
        guidance_scale=2.0,
        audio_chunk_duration=15.0,
    )
    voice_instruct = VOICE_PRESETS["tuan-duong"]["instruct"]

    # Warmup Metal kernels
    if device == "mps":
        print("[*] Warming up Metal kernels...")
        with torch.inference_mode():
            try:
                warmup_cfg = OmniVoiceGenerationConfig(num_step=4, guidance_scale=1.0)
                model.generate(text="xin chào", language="vi", generation_config=warmup_cfg)
            except Exception:
                pass
        if hasattr(torch.mps, "empty_cache"):
            torch.mps.empty_cache()

    # Pre-allocate 60s output audio buffer
    total_samples = int(VIDEO_DURATION * SAMPLE_RATE)
    voice_buffer = np.zeros(total_samples, dtype=np.float32)
    voice_clone_prompt = None
    timing_sections = []

    for idx, (raw_text, start_sec) in enumerate(SCENE_VO):
        normalized_text = normalize_english_words(raw_text)
        print(f"\n[*] Generating segment {idx+1}/{len(SCENE_VO)} (Starts at {start_sec}s):")
        print(f"    Raw:        \"{raw_text}\"")
        print(f"    Normalized: \"{normalized_text}\"")

        gen_kwargs = {
            "text": normalized_text,
            "language": "vi",
            "generation_config": gen_config
        }
        if voice_clone_prompt is not None:
            gen_kwargs["voice_clone_prompt"] = voice_clone_prompt
        else:
            gen_kwargs["instruct"] = voice_instruct

        t_gen = time.perf_counter()
        with torch.inference_mode():
            result = model.generate(**gen_kwargs)
        print(f"    [+] Generated in {time.perf_counter() - t_gen:.1f}s")

        # Extract audio numpy array
        if isinstance(result, tuple):
            audio_data, sr = result
        elif isinstance(result, dict):
            audio_data = result.get('audio', result.get('wav', result.get('waveform')))
            sr = result.get('sample_rate', 24000)
        else:
            audio_data = result
            sr = 24000

        if hasattr(audio_data, 'cpu'):
            audio_np = audio_data.cpu().float().numpy()
        else:
            audio_np = np.array(audio_data, dtype=np.float32)

        if audio_np.ndim > 1:
            audio_np = audio_np.squeeze()
        audio_np = audio_np.flatten()

        # Voice cloning to keep quality consistent
        if idx == 0 and voice_clone_prompt is None:
            print("    [*] Activating voice cloning for stability...")
            try:
                with torch.inference_mode():
                    voice_clone_prompt = model.create_voice_clone_prompt(
                        ref_audio=(audio_np, sr),
                        ref_text=normalized_text,
                    )
                print("    [+] Voice clone activated ✓")
            except Exception as e:
                print(f"    [!] Voice clone failed: {e}")

        # Place audio in 60s buffer at exact timeline sample
        start_sample = int(start_sec * SAMPLE_RATE)
        clip_len = len(audio_np)
        clip_dur = clip_len / SAMPLE_RATE

        end_sample = min(start_sample + clip_len, total_samples)
        placed_len = end_sample - start_sample

        if placed_len > 0:
            # Add to buffer (mix in case of minor overlaps)
            voice_buffer[start_sample:end_sample] += audio_np[:placed_len]
            print(f"    [+] Placed at {start_sec:.1f}s - {start_sec + placed_len/SAMPLE_RATE:.1f}s (duration {clip_dur:.1f}s)")
        else:
            print("    [!] Clip starts past total duration limit!")

        timing_sections.append({
            "index": idx + 1,
            "start": round(start_sec, 2),
            "duration": round(clip_dur, 2),
            "text": raw_text
        })

        # Clear GPU cache to avoid MPS out of memory
        if device == "mps" and hasattr(torch.mps, 'empty_cache'):
            torch.mps.empty_cache()

    # Normalize voice buffer to prevent clipping
    v_peak = np.max(np.abs(voice_buffer))
    if v_peak > 0.95:
        voice_buffer = voice_buffer * (0.95 / v_peak)

    # Save voice-only
    voice_file = assets_dir / "narration-voice.wav"
    sf.write(str(voice_file), voice_buffer, SAMPLE_RATE)
    print(f"\n[+] Voice-only track saved: {voice_file}")

    # Generate procedural BGM matching the 60s length
    print("\n[*] Generating background music...")
    bgm_audio = generate_bgm(total_samples, SAMPLE_RATE, bpm=110, key="major")
    
    # Save BGM-only
    bgm_file = assets_dir / "bgm.wav"
    bgm_norm = bgm_audio.copy()
    b_peak = np.max(np.abs(bgm_norm))
    if b_peak > 0.95:
        bgm_norm = bgm_norm * (0.95 / b_peak)
    sf.write(str(bgm_file), bgm_norm, SAMPLE_RATE)
    print(f"[+] BGM-only track saved: {bgm_file}")

    # Mix voice + BGM
    final_audio = voice_buffer + bgm_audio * 0.35
    peak = np.max(np.abs(final_audio))
    if peak > 0.95:
        final_audio = final_audio * (0.95 / peak)

    # Save mixed audio
    mixed_file = assets_dir / "narration.wav"
    sf.write(str(mixed_file), final_audio, SAMPLE_RATE)
    print(f"[+] Mixed narration saved: {mixed_file}")

    # Save narration.timing.json
    timing_file = assets_dir / "narration.timing.json"
    timing_data = {
        "total_duration": VIDEO_DURATION,
        "sample_rate": SAMPLE_RATE,
        "voice_id": "tuan-duong",
        "bgm_volume": 0.35,
        "bgm_bpm": 110,
        "bgm_key": "major",
        "sections": timing_sections
    }
    with open(timing_file, "w", encoding="utf-8") as f:
        json.dump(timing_data, f, ensure_ascii=False, indent=2)
    print(f"[+] Timing JSON saved: {timing_file}")

    print("\n" + "=" * 60)
    print("✅ TIMED VOICE GENERATION COMPLETE!")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
