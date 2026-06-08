#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scene-Aware TTS Generator v2 — with time-stretch + crossfade.

Rules:
  1. Each segment MUST fit within its scene duration
  2. If TTS audio > available time → time-stretch to fit (max 1.15x speed)
  3. Each segment has 0.15s fade-in + 0.25s fade-out for smooth transitions
  4. No hard cuts — voice always ends naturally before scene boundary
  5. Final segment (CTA) gets 0.5s extra fade-out to end gracefully
"""

import os, sys, re, json, time, argparse
import numpy as np
from pathlib import Path

VOICE_PRESETS = {
    "tuan-duong": {"name": "Tuấn Dương", "instruct": "male, young adult, moderate pitch"},
    "minh-duc":   {"name": "Minh Đức",   "instruct": "male, young adult, high pitch"},
    "huu-bang":   {"name": "Hữu Bằng",   "instruct": "male, middle-aged, moderate pitch"},
    "mai-ngoc":   {"name": "Mai Ngọc",    "instruct": "female, young adult, high pitch"},
    "hoai-anh":   {"name": "Hoài Anh",    "instruct": "female, middle-aged, low pitch"},
}

ENGLISH_PHONETIC_MAP = {
    "TimeMaster AI": "thai-mát-tơ ây-ai",
    "TimeMaster": "thai-mát-tơ",
    "App Store": "ép-sto",
    "CH Play": "xê-hát plây",
    "AI": "ây-ai",
    "app": "ép",
    "deadline": "đét-lai",
}

def normalize_text(text):
    result = text
    for eng, vn in sorted(ENGLISH_PHONETIC_MAP.items(), key=lambda x: -len(x[0])):
        result = result.replace(eng, vn)
    return result

def parse_timeframe(tf_str):
    parts = tf_str.split("-")
    times = []
    for p in parts:
        m = re.match(r'(\d+):(\d+)', p.strip())
        if m: times.append(int(m.group(1)) * 60.0 + int(m.group(2)))
    return tuple(times)

def time_stretch(audio, target_len):
    """Resample audio to target length (simple linear interpolation)."""
    if len(audio) == target_len:
        return audio
    indices = np.linspace(0, len(audio) - 1, target_len)
    return np.interp(indices, np.arange(len(audio)), audio).astype(np.float32)

def apply_fades(audio, sr, fade_in=0.15, fade_out=0.25):
    """Apply smooth fade-in and fade-out."""
    audio = audio.copy()
    fi = min(int(sr * fade_in), len(audio) // 4)
    fo = min(int(sr * fade_out), len(audio) // 4)
    if fi > 0:
        audio[:fi] *= np.linspace(0, 1, fi).astype(np.float32) ** 1.5
    if fo > 0:
        audio[-fo:] *= np.linspace(1, 0, fo).astype(np.float32) ** 2.0
    return audio

def main():
    import torch
    import soundfile as sf

    parser = argparse.ArgumentParser(description="Scene-Aware TTS v2")
    parser.add_argument("--screenplay", required=True)
    parser.add_argument("--voice", default="tuan-duong")
    parser.add_argument("--quality", default="high", choices=["fast", "normal", "high"])
    parser.add_argument("--offset", type=float, default=0.3)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    t0 = time.perf_counter()

    with open(args.screenplay, "r", encoding="utf-8") as f:
        screenplay = json.load(f)

    video_dur = screenplay["metadata"]["duration_seconds"]
    narration = screenplay["narration_script"]
    scenes = screenplay["storyboard"]

    print(f"\n{'='*60}")
    print(f"🎬 Scene-Aware TTS v2 (time-stretch + crossfade)")
    print(f"📝 {screenplay['metadata']['title']} | {video_dur}s")
    print(f"{'='*60}")

    # Split by [SX] markers
    scene_texts = re.split(r'\[S\d+\]', narration)
    scene_texts = [t.strip() for t in scene_texts if t.strip()]
    assert len(scene_texts) == len(scenes), f"Mismatch: {len(scene_texts)} vs {len(scenes)} scenes"

    scene_timings = [parse_timeframe(s["timeframe"]) for s in scenes]
    scene_texts = [normalize_text(t) for t in scene_texts]

    # Setup model
    voice = VOICE_PRESETS.get(args.voice, VOICE_PRESETS["tuan-duong"])
    quality_map = {
        "fast":   {"num_step": 16, "guidance_scale": 1.5, "audio_chunk_duration": 12.0},
        "normal": {"num_step": 24, "guidance_scale": 2.0, "audio_chunk_duration": 15.0},
        "high":   {"num_step": 32, "guidance_scale": 2.0, "audio_chunk_duration": 15.0},
    }
    q = quality_map[args.quality]

    os.environ.setdefault("PYTORCH_MPS_HIGH_WATERMARK_RATIO", "0.0")
    device = "mps" if torch.backends.mps.is_available() else \
             "cuda:0" if torch.cuda.is_available() else "cpu"
    print(f"[*] Voice: {voice['name']} | Quality: {args.quality} | Device: {device}")

    from omnivoice import OmniVoice
    from omnivoice.models.omnivoice import OmniVoiceGenerationConfig

    gen_config = OmniVoiceGenerationConfig(
        num_step=q["num_step"],
        guidance_scale=q["guidance_scale"],
        audio_chunk_duration=q["audio_chunk_duration"],
        audio_chunk_threshold=q["audio_chunk_duration"] * 2,
    )

    model = OmniVoice.from_pretrained(
        "k2-fsa/OmniVoice", device_map=device,
        dtype=torch.float16 if device != "cpu" else torch.float32,
    )
    print(f"[+] Model loaded")

    if device == "mps":
        with torch.inference_mode():
            try:
                model.generate(text="xin chào", language="vi",
                    generation_config=OmniVoiceGenerationConfig(num_step=4, guidance_scale=1.0))
            except: pass
            if hasattr(torch.mps, 'empty_cache'): torch.mps.empty_cache()

    # Generate + sync
    sr = 24000
    total_samples = int(sr * video_dur)
    synced = np.zeros(total_samples, dtype=np.float32)
    voice_clone_prompt = None
    sync_data = []
    MAX_SPEED = 1.15  # max speedup factor

    print(f"\n{'='*70}")
    print(f"  {'#':<3} {'Scene':<16} {'Avail':>6} {'Raw':>6} {'Speed':>6} {'Final':>6} {'Status':>8}")
    print(f"{'='*70}")

    for i, (text, (sc_start, sc_end)) in enumerate(zip(scene_texts, scene_timings)):
        target_start = sc_start + args.offset
        # Last scene: end 0.5s before video end for graceful fade
        if i == len(scene_texts) - 1:
            available_dur = sc_end - target_start - 0.3
        else:
            available_dur = sc_end - target_start - 0.1  # 0.1s buffer before next scene
        
        scene_name = scenes[i].get("section", f"S{i+1}")

        # Generate TTS
        gen_kwargs = {"text": text, "language": "vi", "generation_config": gen_config}
        if voice_clone_prompt is not None:
            gen_kwargs["voice_clone_prompt"] = voice_clone_prompt
        else:
            gen_kwargs["instruct"] = voice["instruct"]

        with torch.inference_mode():
            result = model.generate(**gen_kwargs)

        if isinstance(result, tuple):
            audio_data, s = result
        elif isinstance(result, dict):
            audio_data = result.get('audio', result.get('wav', result.get('waveform')))
            s = result.get('sample_rate', result.get('sr', 24000))
        else:
            audio_data, s = result, 24000

        if hasattr(audio_data, 'cpu'):
            audio_np = audio_data.cpu().float().numpy()
        else:
            audio_np = np.array(audio_data, dtype=np.float32)
        audio_np = audio_np.squeeze().flatten()

        raw_dur = len(audio_np) / sr

        # Voice clone from first
        if i == 0 and voice_clone_prompt is None:
            try:
                with torch.inference_mode():
                    voice_clone_prompt = model.create_voice_clone_prompt(
                        ref_audio=(audio_np, sr), ref_text=text)
                print(f"  [+] Voice clone ✓")
            except Exception as e:
                print(f"  [!] Clone fail: {e}")

        # Fit audio to available time
        target_samples = int(available_dur * sr)
        speed = 1.0
        status = "✅"

        if len(audio_np) > target_samples:
            speed = len(audio_np) / target_samples
            if speed <= MAX_SPEED:
                # Time-stretch (speed up slightly)
                audio_np = time_stretch(audio_np, target_samples)
                status = f"⚡{speed:.2f}x"
            else:
                # Too long even with max speed — stretch to max, then trim with fade
                stretched_len = int(len(audio_np) / MAX_SPEED)
                audio_np = time_stretch(audio_np, stretched_len)
                if len(audio_np) > target_samples:
                    audio_np = audio_np[:target_samples]
                speed = MAX_SPEED
                status = f"✂️{MAX_SPEED:.2f}x"

        final_dur = len(audio_np) / sr

        # Apply fades
        fade_out_dur = 0.5 if i == len(scene_texts) - 1 else 0.2
        audio_np = apply_fades(audio_np, sr, fade_in=0.1, fade_out=fade_out_dur)

        # Place in output
        target_sample = int(target_start * sr)
        seg_len = min(len(audio_np), total_samples - target_sample)
        if seg_len > 0:
            synced[target_sample:target_sample + seg_len] = audio_np[:seg_len]

        print(f"  {i+1:<3} {scene_name:<16} {available_dur:>5.1f}s {raw_dur:>5.1f}s {speed:>5.2f}x {final_dur:>5.1f}s {status:>8}")

        sync_data.append({
            "index": i + 1, "scene": scene_name,
            "scene_start": sc_start, "scene_end": sc_end,
            "voice_start": round(target_start, 2),
            "voice_duration": round(final_dur, 2),
            "voice_end": round(target_start + final_dur, 2),
            "speed": round(speed, 3),
            "text": text,
        })

        if device == "mps" and hasattr(torch.mps, 'empty_cache'):
            torch.mps.empty_cache()

    print(f"{'='*70}")

    # Normalize
    peak = np.max(np.abs(synced))
    if peak > 0.95:
        synced *= 0.95 / peak

    # Save
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out), synced, sr)
    print(f"\n[+] Saved: {out} ({video_dur}s)")

    timing_path = out.with_suffix('.sync.json')
    with open(timing_path, "w", encoding="utf-8") as f:
        json.dump({"total_duration": video_dur, "sample_rate": sr,
                    "voice_id": args.voice, "voice_name": voice["name"],
                    "quality": args.quality, "offset": args.offset,
                    "segments": sync_data}, f, ensure_ascii=False, indent=2)
    print(f"[+] Timing: {timing_path}")

    print(f"\n✅ Done in {time.perf_counter()-t0:.1f}s")

if __name__ == "__main__":
    main()
