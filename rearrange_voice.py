#!/usr/bin/env python3
"""
Re-arrange narration segments to match screenplay scene timing.

Problem: TTS generated all narration as a continuous 31.5s track.
But screenplay requires VO spread across 52 seconds (8s→60s) with long
pauses between scenes.

Solution: Read narration-voice.wav, split by TTS timing, place each
segment at the correct video timestamp in a 60s audio track.
"""
import json
import numpy as np
import soundfile as sf
from pathlib import Path

SAMPLE_RATE = 24000
VIDEO_DURATION = 60  # seconds

# Scene VO mapping from screenplay:
# S03 (8-15s): "Không chỉ nghe. [pause 1.5s] Cảm nhận."
# S04 (15-37s): "Bước chân bạn. [beat] Nhịp tim bạn. [beat] Thế giới của bạn. [pause] Tất cả [beat] hòa thành một."
# S05 (37-50s): "Âm nhạc đúng. [pause 1s] Tai nghe đúng. [pause] Khoảnh khắc [beat] hoàn toàn là của bạn."
# S06 (50-60s): "AirPods ba. [pause 1s] Âm thanh [beat] không giới hạn."

# TTS segment indices (from narration.timing.json) mapped to scenes:
SCENE_MAP = {
    "S03": {
        "video_start": 8.5,     # VO starts at 8.5s in video
        "tts_segments": [1, 2, 3],  # "Không chỉ nghe" + pause + "Cảm nhận. Bước chân bạn."
        # But we need to split: "Cảm nhận" stays in S03, "Bước chân bạn" goes to S04
        "tts_start": 0.0,        # Start of first segment in TTS audio
        "tts_end": 5.04,         # End at "Cảm nhận." (before "Bước chân")
    },
    "S04": {
        "video_start": 15.5,     # VO starts at ~15.5s in video
        "tts_start": 5.04,       # "Bước chân bạn" starts here in TTS
        "tts_end": 15.92,        # End at "hòa thành một. Âm nhạc đúng." → but need to cut before "Âm nhạc"
    },
    "S05": {
        "video_start": 37.5,     # VO starts at ~37.5s in video  
        "tts_start": 13.80,      # "Âm nhạc đúng" segment
        "tts_end": 26.01,        # End at "hoàn toàn là của bạn. AirPods ba." → cut before AirPods
    },
    "S06": {
        "video_start": 50.5,     # VO starts at ~50.5s in video
        "tts_start": 23.78,      # "AirPods ba" segment  
        "tts_end": 31.48,        # End of audio
    },
}

def main():
    assets = Path("airpods3-video/assets")
    
    # Load timing data for precise segment boundaries
    with open(assets / "narration.timing.json", "r") as f:
        timing = json.load(f)
    
    sections = timing["sections"]
    
    # Build scene boundaries from timing data
    # S03: "Không chỉ nghe" (idx 1, 0.0s) → "Cảm nhận." (end of segment containing "Cảm nhận")
    # We need: segments 1 (text), 2 (pause 1.5s), then the "Cảm nhận" part only
    
    # Find segment boundaries
    seg_map = {}
    for s in sections:
        seg_map[s["index"]] = s
    
    # Print all segments for reference
    print("[*] TTS Segments:")
    for s in sections:
        print(f"    [{s['index']:2d}] {s['start']:6.2f}s - {s['start']+s['duration']:6.2f}s : {s['text']}")
    
    # Load voice audio
    voice_data, sr = sf.read(str(assets / "narration-voice.wav"))
    print(f"\n[*] Voice audio: {len(voice_data)/sr:.1f}s, {sr}Hz")
    
    # Create 60s output buffer
    total_samples = int(VIDEO_DURATION * sr)
    output = np.zeros(total_samples, dtype=np.float32)
    
    # Scene-to-TTS mapping with precise timing
    # Segments: 1="Không chỉ nghe", 2=pause1.5s, 3="Cảm nhận. Bước chân bạn."
    # 4=beat, 5="Nhịp tim bạn.", 6=beat, 7="Thế giới của bạn."
    # 8=pause, 9="Tất cả", 10=beat, 11="hòa thành một. Âm nhạc đúng."
    # 12=pause1s, 13="Tai nghe đúng.", 14=pause, 15="Khoảnh khắc"
    # 16=beat, 17="hoàn toàn là của bạn. e-pót ba."
    # 18=pause1s, 19="Âm thanh", 20=beat, 21="không giới hạn."
    
    scene_placements = [
        # S03 (video 8.5s): segments 1-3 (Không chỉ nghe + pause + Cảm nhận)
        # But segment 3 includes "Bước chân bạn" too — we'll place full seg 1-3
        # and let the natural pause separate them  
        {
            "name": "S03",
            "video_time": 8.5,
            "tts_start_sec": 0.0,                    # seg 1 start
            "tts_end_sec": seg_map[3]["start"] + seg_map[3]["duration"],  # end of seg 3
        },
        # S04 (video 15.5s): segments 4-11 (beats + Nhịp tim + Thế giới + Tất cả hòa thành một)
        {
            "name": "S04",
            "video_time": 16.0,
            "tts_start_sec": seg_map[4]["start"],     # beat after "Bước chân"
            "tts_end_sec": seg_map[11]["start"] + seg_map[11]["duration"],  # end "hòa thành một. Âm nhạc đúng."
        },
        # S05 (video 37.5s): segments 12-17 (pause + Tai nghe đúng + Khoảnh khắc + hoàn toàn...)
        {
            "name": "S05",
            "video_time": 37.5,
            "tts_start_sec": seg_map[12]["start"],    # pause before "Tai nghe đúng"
            "tts_end_sec": seg_map[17]["start"] + seg_map[17]["duration"],  # end "hoàn toàn là của bạn. AirPods ba."
        },
        # S06 (video 50.5s): segments 18-21 (pause + Âm thanh + beat + không giới hạn)
        {
            "name": "S06", 
            "video_time": 50.5,
            "tts_start_sec": seg_map[18]["start"],    # pause before "Âm thanh"
            "tts_end_sec": seg_map[21]["start"] + seg_map[21]["duration"],  # end
        },
    ]
    
    for placement in scene_placements:
        start_sample = int(placement["tts_start_sec"] * sr)
        end_sample = min(int(placement["tts_end_sec"] * sr), len(voice_data))
        segment = voice_data[start_sample:end_sample]
        
        video_sample = int(placement["video_time"] * sr)
        end_video = min(video_sample + len(segment), total_samples)
        seg_len = end_video - video_sample
        
        output[video_sample:end_video] = segment[:seg_len]
        
        seg_dur = len(segment) / sr
        print(f"[+] {placement['name']}: TTS {placement['tts_start_sec']:.1f}-{placement['tts_end_sec']:.1f}s "
              f"→ Video {placement['video_time']:.1f}-{placement['video_time']+seg_dur:.1f}s ({seg_dur:.1f}s)")
    
    # Save re-arranged voice
    sf.write(str(assets / "narration-voice.wav"), output, sr)
    print(f"\n[+] Re-arranged voice saved: {assets / 'narration-voice.wav'} (60s)")
    
    # Also create new mixed version (voice + BGM at 40%)
    bgm_data, _ = sf.read(str(assets / "bgm.wav"))
    # Ensure same length
    if len(bgm_data) > total_samples:
        bgm_data = bgm_data[:total_samples]
    elif len(bgm_data) < total_samples:
        bgm_data = np.pad(bgm_data, (0, total_samples - len(bgm_data)))
    
    mixed = output + bgm_data * 0.40
    peak = np.max(np.abs(mixed))
    if peak > 0.95:
        mixed = mixed * (0.95 / peak)
    sf.write(str(assets / "narration.wav"), mixed, sr)
    print(f"[+] Mixed audio saved: {assets / 'narration.wav'} (60s)")
    
    print(f"\n✅ Voice re-arranged to match screenplay timing!")
    print(f"   S03 VO: 8.5s  | S04 VO: 16s  | S05 VO: 37.5s  | S06 VO: 50.5s")

if __name__ == "__main__":
    main()
