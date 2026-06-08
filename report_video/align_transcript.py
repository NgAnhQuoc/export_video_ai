#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aligns Whisper transcript word timestamps with narration.timing.json.
Guarantees perfect caption synchronization by correcting Whisper silence compression shifts.
"""

import json
import re
from pathlib import Path

def clean_word(w):
    return re.sub(r'[^a-zA-Z0-9đđĐđââĂăêêôôơơưưááààảảããạạắắằằẳẳẵẵặặấấầầẩẩẫẫậậééèèẻẻẽẽẹẹếếềềểểễễệệííììỉỉĩĩịịóóòòỏỏõõọọốốồồổổỗỗộộớớờờởởỡỡợợúúùùủủũũụụứứừừửửữữựựýýỳỳỷỷỹỹỵỵ]', '', w).lower()

def main():
    script_dir = Path(__file__).parent
    timing_path = script_dir / "assets" / "narration.timing.json"
    transcript_path = script_dir / "assets" / "transcript.json"

    if not timing_path.exists() or not transcript_path.exists():
        print(f"[!] Required files not found: {timing_path} or {transcript_path}")
        return

    with open(timing_path, "r", encoding="utf-8") as f:
        timing = json.load(f)
    with open(transcript_path, "r", encoding="utf-8") as f:
        transcript = json.load(f)

    sections = timing["sections"]
    
    # Define anchor words for the start of each section (allowing minor transcript variations)
    anchors = [
        ["báo", "cáo", "tiến"],  # Sec 1 (0)
        ["năm", "mười", "mốt", "51"],  # Sec 2 (1)
        ["trong", "đó", "nổi"],  # Sec 3 (2)
        ["đồng", "thời", "tích"],  # Sec 4 (3)
        ["và", "hoàn", "thiện", "luồng"],  # Sec 5 (4)
        ["hiện", "tại", "team", "tìm", "đang"],  # Sec 6 (5)
        ["các", "bước", "tiếp"],  # Sec 7 (6)
        ["erp", "agent", "aisan", "vận", "hành", "thông"]   # Sec 8 (7)
    ]
    
    word_mappings = []
    current_sec = 0
    
    for i, item in enumerate(transcript):
        t = clean_word(item.get("text", ""))
        if not t:
            word_mappings.append(current_sec)
            continue
            
        # Check if we should transition to subsequent sections (only lookahead to next 1 or 2 sections)
        found_next = False
        for next_sec in [current_sec + 1, current_sec + 2]:
            if next_sec < len(sections):
                match_score = 0
                for offset in range(4):
                    if i + offset < len(transcript):
                        next_w = clean_word(transcript[i + offset].get("text", ""))
                        if next_w in anchors[next_sec]:
                            match_score += 1
                if match_score >= 1:
                    current_sec = next_sec
                    found_next = True
                    break
                
        word_mappings.append(current_sec)
        
    # Group words by section
    grouped_words = {i: [] for i in range(len(sections))}
    for i, sec_idx in enumerate(word_mappings):
        grouped_words[sec_idx].append(transcript[i])
        
    # Adjust timestamps for each group
    adjusted_transcript = []
    for sec_idx, words in grouped_words.items():
        if not words:
            continue
        sec = sections[sec_idx]
        sec_start = sec["start"]
        sec_dur = sec["duration"]
        
        # Filter out empty words
        valid_words = [w for w in words if w.get("text", "").strip()]
        if not valid_words:
            adjusted_transcript.extend(words)
            continue
            
        orig_start = valid_words[0]["start"]
        orig_end = valid_words[-1]["end"]
        orig_dur = orig_end - orig_start if orig_end > orig_start else 1.0
        
        for w in words:
            if not w.get("text", "").strip():
                adjusted_transcript.append(w)
                continue
            # Scale linearly to fit timing boundaries of the section
            rel_start = (w["start"] - orig_start) / orig_dur
            rel_end = (w["end"] - orig_start) / orig_dur
            
            w["start"] = round(sec_start + rel_start * sec_dur, 2)
            w["end"] = round(sec_start + rel_end * sec_dur, 2)
            adjusted_transcript.append(w)
            
    # Save adjusted transcript
    with open(transcript_path, "w", encoding="utf-8") as f:
        json.dump(adjusted_transcript, f, ensure_ascii=False, indent=2)
    print(f"[+] Successfully aligned {len(adjusted_transcript)} transcript words with timing boundaries!")

if __name__ == "__main__":
    main()
