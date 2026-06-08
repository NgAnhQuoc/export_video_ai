#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Voice-Scene Sync Tool.

Reads the generated narration-voice.wav + timing.json, maps each voiceover
segment to its target scene start time, and outputs a new audio file with
proper silence gaps so voiceover perfectly aligns with scene transitions.

Rule: Each VO segment starts 0.3s after its scene begins (allowing visual
entrance to breathe before narration kicks in).

Usage:
    python sync_voice_scenes.py \
        --voice assets/narration-voice.wav \
        --timing assets/narration.timing.json \
        --scenes screenplay-tts.json \
        --output assets/narration-voice.wav \
        --offset 0.3
"""

import json
import re
import argparse
import numpy as np
import soundfile as sf
from pathlib import Path


def parse_timeframe(tf_str):
    """Parse '00:12 - 00:25' → (12.0, 25.0)"""
    parts = tf_str.split("-")
    times = []
    for p in parts:
        p = p.strip()
        match = re.match(r'(\d+):(\d+)', p)
        if match:
            mins, secs = int(match.group(1)), int(match.group(2))
            times.append(mins * 60.0 + secs)
    return tuple(times) if len(times) == 2 else (0, 0)


def sync_voice_scenes(voice_path, timing_path, scenes_path, output_path, offset=0.3):
    """Main sync function."""
    
    # 1. Read audio
    audio_data, sr = sf.read(voice_path)
    print(f"[*] Voice audio: {len(audio_data)/sr:.1f}s @ {sr}Hz")
    
    # 2. Read timing
    with open(timing_path, "r", encoding="utf-8") as f:
        timing = json.load(f)
    sections = timing["sections"]
    print(f"[*] Voice segments: {len(sections)}")
    
    # 3. Read scene timings
    with open(scenes_path, "r", encoding="utf-8") as f:
        screenplay = json.load(f)
    scenes = screenplay["storyboard"]
    print(f"[*] Scenes: {len(scenes)}")
    
    # 4. Map segments to scenes (1-to-1 by index)
    n_segments = min(len(sections), len(scenes))
    
    # Calculate target start times
    scene_starts = []
    for i in range(n_segments):
        start, end = parse_timeframe(scenes[i]["timeframe"])
        scene_starts.append(start)
    
    # 5. Calculate total duration (match video duration)
    video_duration = screenplay.get("metadata", {}).get("duration_seconds", 60)
    total_samples = int(sr * video_duration)
    synced = np.zeros(total_samples, dtype=np.float32)
    
    print(f"\n{'='*65}")
    print(f"  {'#':<3} {'Scene':<20} {'VO Start':>10} {'→ Target':>10} {'Duration':>10}")
    print(f"{'='*65}")
    
    for i in range(n_segments):
        seg = sections[i]
        seg_start_sample = int(seg["start"] * sr)
        seg_duration_samples = int(seg["duration"] * sr)
        seg_end_sample = seg_start_sample + seg_duration_samples
        
        # Extract segment audio
        seg_audio = audio_data[seg_start_sample:min(seg_end_sample, len(audio_data))]
        
        # Target position: scene start + offset
        target_start = scene_starts[i] + offset
        target_sample = int(target_start * sr)
        
        # Check if segment fits
        seg_len = len(seg_audio)
        if target_sample + seg_len > total_samples:
            # Trim to fit within video duration
            seg_len = total_samples - target_sample
            seg_audio = seg_audio[:seg_len]
        
        if target_sample >= 0 and target_sample < total_samples and seg_len > 0:
            synced[target_sample:target_sample + seg_len] += seg_audio[:seg_len]
        
        scene_name = scenes[i].get("section", f"Scene {i+1}")
        print(f"  {i+1:<3} {scene_name:<20} {seg['start']:>8.1f}s → {target_start:>8.1f}s  {seg['duration']:>8.1f}s")
    
    # 6. Normalize
    peak = np.max(np.abs(synced))
    if peak > 0.95:
        synced = synced * (0.95 / peak)
    
    # 7. Save
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_path), synced, sr)
    
    print(f"{'='*65}")
    print(f"\n[+] Synced audio saved: {out_path}")
    print(f"    Duration: {video_duration}s | Segments: {n_segments} | Offset: {offset}s")
    
    # 8. Save sync timing for reference
    sync_timing = {
        "total_duration": video_duration,
        "sample_rate": sr,
        "voice_id": timing.get("voice_id", "unknown"),
        "offset": offset,
        "segments": []
    }
    for i in range(n_segments):
        seg = sections[i]
        target_start = scene_starts[i] + offset
        sync_timing["segments"].append({
            "index": i + 1,
            "scene": scenes[i].get("section", f"Scene {i+1}"),
            "scene_start": scene_starts[i],
            "voice_start": round(target_start, 2),
            "voice_duration": round(seg["duration"], 2),
            "voice_end": round(target_start + seg["duration"], 2),
            "text": seg["text"],
        })
    
    sync_path = out_path.with_suffix('.sync.json')
    with open(sync_path, "w", encoding="utf-8") as f:
        json.dump(sync_timing, f, ensure_ascii=False, indent=2)
    print(f"[+] Sync timing saved: {sync_path}")
    
    return sync_timing


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sync voiceover to scene timings")
    parser.add_argument("--voice", required=True, help="Path to voice-only WAV")
    parser.add_argument("--timing", required=True, help="Path to narration timing JSON")
    parser.add_argument("--scenes", required=True, help="Path to screenplay JSON with storyboard")
    parser.add_argument("--output", required=True, help="Output synced WAV path")
    parser.add_argument("--offset", type=float, default=0.3, help="Seconds after scene start before VO begins (default: 0.3)")
    
    args = parser.parse_args()
    sync_voice_scenes(args.voice, args.timing, args.scenes, args.output, args.offset)
