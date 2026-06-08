#!/usr/bin/env python3
"""
Re-generate narration with per-scene TTS calls + manual silence insertion.
Fixes the bug where [beat] and [pause] tags were spoken by TTS.
"""
import os
import sys
import json
import time
import numpy as np
import soundfile as sf
from pathlib import Path

SAMPLE_RATE = 24000
VIDEO_DURATION = 60

# Per-scene narration (CLEAN text only — no [beat] or [pause] tags)
SCENE_VO = [
    # (scene, video_start_sec, text_lines_with_gaps)
    ("S03", 8.5, [
        ("Không chỉ nghe.", 1.5),   # text, then 1.5s pause
        ("Cảm nhận.", 0),            # end of S03 VO
    ]),
    ("S04", 16.0, [
        ("Bước chân bạn.", 0.6),     # beat
        ("Nhịp tim bạn.", 0.6),      # beat
        ("Thế giới của bạn.", 0.8),  # pause
        ("Tất cả", 0.3),            # beat
        ("hòa thành một.", 0),       # end of S04 VO
    ]),
    ("S05", 37.5, [
        ("Âm nhạc đúng.", 1.0),     # pause 1s
        ("Tai nghe đúng.", 0.7),    # pause
        ("Khoảnh khắc", 0.3),       # beat
        ("hoàn toàn là của bạn.", 0), # end of S05 VO
    ]),
    ("S06", 50.5, [
        ("e-pót ba.", 1.0),          # "AirPods 3" in Vietnamese phonetic, pause 1s
        ("Âm thanh", 0.3),           # beat
        ("không giới hạn.", 0),      # end
    ]),
]

def main():
    assets = Path("airpods3-video/assets")
    
    # Try importing OmniVoice
    try:
        import torch
        from omnivoice import OmniVoice
    except ImportError:
        print("[!] OmniVoice not available. Trying /opt/local/bin/python3.11...")
        # If running under python3, re-exec with python3.11
        if sys.executable != "/opt/local/bin/python3.11":
            os.execv("/opt/local/bin/python3.11", ["/opt/local/bin/python3.11"] + sys.argv)
        else:
            print("[!] Cannot import OmniVoice even with python3.11")
            sys.exit(1)
    
    print("=" * 60)
    print("🎬 OmniVoice Per-Scene TTS Generator")
    print("=" * 60)
    
    # Setup device
    os.environ.setdefault("PYTORCH_MPS_HIGH_WATERMARK_RATIO", "0.0")
    if torch.backends.mps.is_available():
        device = "mps"
    elif torch.cuda.is_available():
        device = "cuda"
    else:
        device = "cpu"
    print(f"[*] Device: {device}")
    
    # Load model
    t0 = time.time()
    model = OmniVoice.from_pretrained("k2-fsa/OmniVoice")
    model = model.to(device)
    print(f"[+] Model loaded in {time.time()-t0:.1f}s")
    
    # Config  
    from omnivoice.models.omnivoice import OmniVoiceGenerationConfig
    gen_config = OmniVoiceGenerationConfig(
        num_step=24,
        guidance_scale=2.0,
        audio_chunk_duration=15.0,
    )
    voice_instruct = "male, young adult, moderate pitch"
    
    # Warmup
    print("[*] Warming up...")
    with torch.inference_mode():
        model.generate(text="Xin chào.", language="vi",
                      generation_config=gen_config, instruct=voice_instruct)
    
    # Create 60s output buffer
    total_samples = int(VIDEO_DURATION * SAMPLE_RATE)
    output = np.zeros(total_samples, dtype=np.float32)
    
    # Voice clone prompt from first generation
    voice_clone_prompt = None
    
    timing_sections = []
    
    for scene_name, scene_start, lines in SCENE_VO:
        print(f"\n{'='*40}")
        print(f"[*] Scene {scene_name} — starts at {scene_start}s")
        
        cursor = scene_start  # current position in video timeline
        
        for text, gap_after in lines:
            print(f"    → Generating: \"{text}\"")
            
            gen_kwargs = {
                "text": text,
                "language": "vi",
                "generation_config": gen_config,
            }
            if voice_clone_prompt is not None:
                gen_kwargs["voice_clone_prompt"] = voice_clone_prompt
            else:
                gen_kwargs["instruct"] = voice_instruct
            
            with torch.inference_mode():
                result = model.generate(**gen_kwargs)
            
            # Extract audio
            if isinstance(result, tuple):
                audio_data, sr = result
            elif isinstance(result, dict):
                audio_data = result.get('audio', result.get('wav', result.get('waveform')))
                sr = result.get('sample_rate', result.get('sr', SAMPLE_RATE))
            else:
                audio_data = result
                sr = SAMPLE_RATE
            
            if hasattr(audio_data, 'cpu'):
                audio_np = audio_data.cpu().float().numpy()
            else:
                audio_np = np.array(audio_data, dtype=np.float32)
            audio_np = audio_np.flatten()
            
            # Voice clone from first segment
            if voice_clone_prompt is None:
                try:
                    with torch.inference_mode():
                        voice_clone_prompt = model.create_voice_clone_prompt(
                            ref_audio=(audio_np, sr),
                            ref_text=text,
                        )
                    print("    [+] Voice clone activated ✓")
                except Exception as e:
                    print(f"    [!] Voice clone failed: {e}")
            
            # Place audio at correct position
            audio_dur = len(audio_np) / sr
            start_sample = int(cursor * sr)
            end_sample = min(start_sample + len(audio_np), total_samples)
            seg_len = end_sample - start_sample
            
            if seg_len > 0:
                output[start_sample:end_sample] = audio_np[:seg_len]
            
            timing_sections.append({
                "scene": scene_name,
                "text": text,
                "video_start": round(cursor, 2),
                "duration": round(audio_dur, 2),
            })
            
            print(f"    [+] Placed at {cursor:.1f}s ({audio_dur:.1f}s)")
            
            cursor += audio_dur + gap_after
            
            # Clear GPU cache
            if device == "mps" and hasattr(torch.mps, 'empty_cache'):
                torch.mps.empty_cache()
    
    # Save voice-only
    sf.write(str(assets / "narration-voice.wav"), output, SAMPLE_RATE)
    print(f"\n[+] Voice-only saved: {assets / 'narration-voice.wav'} (60s)")
    
    # Load BGM and mix
    bgm_data, _ = sf.read(str(assets / "bgm.wav"))
    if len(bgm_data) > total_samples:
        bgm_data = bgm_data[:total_samples]
    elif len(bgm_data) < total_samples:
        bgm_data = np.pad(bgm_data, (0, total_samples - len(bgm_data)))
    
    mixed = output + bgm_data * 0.40
    peak = np.max(np.abs(mixed))
    if peak > 0.95:
        mixed = mixed * (0.95 / peak)
    sf.write(str(assets / "narration.wav"), mixed, SAMPLE_RATE)
    print(f"[+] Mixed audio saved: {assets / 'narration.wav'} (60s)")
    
    # Save timing
    timing = {
        "total_duration": VIDEO_DURATION,
        "sample_rate": SAMPLE_RATE,
        "voice": "tuan-duong",
        "sections": timing_sections,
    }
    with open(assets / "narration.timing.json", "w") as f:
        json.dump(timing, f, ensure_ascii=False, indent=2)
    print(f"[+] Timing saved: {assets / 'narration.timing.json'}")
    
    print(f"\n{'='*60}")
    print("✅ Per-scene narration generated!")
    for scene_name, scene_start, _ in SCENE_VO:
        print(f"   {scene_name}: {scene_start}s")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
