#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OmniVoice TTS Generator for Screenplay JSON Storyboards.

Reads a screenplay JSON (film-screenplay skill output), extracts narration,
generates Vietnamese TTS with OmniVoice, creates procedural BGM, and mixes
them into a final narration.wav + timing.json.

Usage:
    python generate_tts.py \
        --screenplay airpods3-tiktok-60s.json \
        --voice tuan-duong \
        --quality normal \
        --bgm-volume 0.40 \
        --output output/airpods3-narration.wav
"""

import os
import sys
import re
import json
import time
import argparse
import numpy as np
from pathlib import Path
import soundfile as sf

# ═══════════════════════════════════════════════════════════════
# VOICE PRESETS
# ═══════════════════════════════════════════════════════════════

VOICE_PRESETS = {
    # Male Voices
    "quang-minh": {
        "name": "Quang Minh",
        "description": "BTV Quang Minh (VTV) — Giọng nam trầm, lịch lãm, chín chắn",
        "gender": "Nam",
        "instruct": "male, middle-aged, low pitch",
        "best_for": ["report", "corporate", "brand-story"],
    },
    "tuan-duong": {
        "name": "Tuấn Dương",
        "description": "BTV Tuấn Dương (VTV) — Giọng nam năng động, rõ ràng, sắc nét",
        "gender": "Nam",
        "instruct": "male, young adult, moderate pitch",
        "best_for": ["marketing", "product-launch", "tech-demo"],
    },
    "huu-bang": {
        "name": "Hữu Bằng",
        "description": "BTV Hữu Bằng (VTV) — Giọng nam truyền cảm, rõ ràng, mạch lạc, dễ nghe",
        "gender": "Nam",
        "instruct": "male, middle-aged, moderate pitch",
        "best_for": ["report", "narrative", "documentary"],
    },
    "duc-bao": {
        "name": "Đức Bảo",
        "description": "BTV Đức Bảo (VTV) — Giọng nam vui vẻ, thân thiện, hài hước nhẹ",
        "gender": "Nam",
        "instruct": "male, young adult, high pitch",
        "best_for": ["marketing", "social-media", "casual"],
    },
    "hoang-trung": {
        "name": "Hoàng Trung",
        "description": "BTV Hoàng Trung (VTV) — Giọng nam mạnh mẽ, rõ ràng, đầy năng lượng",
        "gender": "Nam",
        "instruct": "male, young adult, low pitch",
        "best_for": ["product-launch", "trailer", "sport"],
    },
    "truong-viet-chung": {
        "name": "Trương Việt Chung",
        "description": "MC Trương Việt Chung — Giọng nam phát thanh viên kinh điển",
        "gender": "Nam",
        "instruct": "male, middle-aged, very low pitch",
        "best_for": ["documentary", "report", "official"],
    },
    "minh-duc": {
        "name": "Minh Đức",
        "description": "Giọng nam trẻ, hiện đại, gần gũi Gen Z — phù hợp TikTok",
        "gender": "Nam",
        "instruct": "male, young adult, high pitch",
        "best_for": ["social-media", "marketing", "tutorial"],
    },
    # Female Voices
    "hoai-anh": {
        "name": "Hoài Anh",
        "description": "BTV Hoài Anh (VTV) — Giọng nữ trầm ấm, chuyên nghiệp, uy tín",
        "gender": "Nữ",
        "instruct": "female, middle-aged, low pitch",
        "best_for": ["report", "brand-story", "corporate"],
    },
    "thu-ha": {
        "name": "Thu Hà",
        "description": "BTV Thu Hà (VTV) — Giọng nữ trong trẻo, nhẹ nhàng, dễ nghe",
        "gender": "Nữ",
        "instruct": "female, young adult, moderate pitch",
        "best_for": ["tutorial", "explainer", "wellness"],
    },
    "ngoc-trinh": {
        "name": "Ngọc Trinh",
        "description": "BTV Ngọc Trinh (VTV) — Giọng nữ thanh thoát, sang trọng",
        "gender": "Nữ",
        "instruct": "female, middle-aged, moderate pitch",
        "best_for": ["brand-story", "luxury", "corporate"],
    },
    "mai-ngoc": {
        "name": "Mai Ngọc",
        "description": "BTV Mai Ngọc (VTV) — Giọng nữ tươi tắn, hiện đại, trẻ trung",
        "gender": "Nữ",
        "instruct": "female, young adult, high pitch",
        "best_for": ["marketing", "social-media", "product-launch"],
    },
    "thanh-huyen": {
        "name": "Thanh Huyền",
        "description": "NSUT Thanh Huyền — Giọng nữ truyền cảm, sâu lắng, đầy tình cảm",
        "gender": "Nữ",
        "instruct": "female, middle-aged, low pitch",
        "best_for": ["narrative", "documentary", "emotional"],
    },
    "linh-chi": {
        "name": "Linh Chi",
        "description": "Giọng nữ trẻ, nhẹ nhàng, ASMR-friendly — whisper narration",
        "gender": "Nữ",
        "instruct": "female, young adult, moderate pitch, whisper",
        "best_for": ["social-media", "asmr", "intimate"],
    },
}

# ═══════════════════════════════════════════════════════════════
# ENGLISH PHONETIC MAP
# ═══════════════════════════════════════════════════════════════

ENGLISH_PHONETIC_MAP = {
    # Brand names
    "AirPods": "e-pót",
    "AirPod": "e-pót",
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
    "Spatial Audio": "sờ-pây-sồ ó-đi-ô",
    "Adaptive EQ": "a-đáp-típ i-cu",
    "MagSafe": "méc-sây-phờ",
    "Vietnix": "viết-ních",
    "DevZone": "đép-zôn",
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
    "OKR": "ô-kây-a",
    "SaaS": "sát",
    "SDK": "ét-đi-kây",
    "UI": "du-ai",
    "UX": "du-éc",
    "VPN": "vi-pi-en",
    "Wi-Fi": "oai-phai",
    "Zone": "zôn",
    "zone": "zôn",
    "SSL": "ét-ét-eo",
    "PCI": "pi-ci-ai",
    "Firewall": "phai-uô",
    "Agent": "ây-dần",
    "IP": "ai-pi",
    # Common words
    "dev": "đép",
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
    "IPX4": "ai-pi-ét-bốn",
}

# ═══════════════════════════════════════════════════════════════
# TEXT NORMALIZATION
# ═══════════════════════════════════════════════════════════════

def normalize_english_words(text):
    """Replace English words/brands with Vietnamese phonetic for TTS."""
    result = text
    # Sort by length descending to match longer phrases first
    for eng, vn in sorted(ENGLISH_PHONETIC_MAP.items(), key=lambda x: -len(x[0])):
        result = result.replace(eng, vn)
    return result


# ═══════════════════════════════════════════════════════════════
# INTER-SENTENCE SILENCE — Natural pacing like a real anchor
# ═══════════════════════════════════════════════════════════════

# Silence durations after punctuation marks (in seconds)
# Calibrated to match professional Vietnamese broadcast pacing:
#   ~130-150 words/min, with clear pauses between thoughts.
PUNCTUATION_SILENCE = {
    ".": 0.28,     # Full stop — clear but quick breath point
    "!": 0.25,     # Exclamation — short, energy carries forward
    "?": 0.32,     # Question — brief, let question land
    ";": 0.22,     # Semicolon — moderate pause
    ":": 0.18,     # Colon — brief pause before elaboration
    "—": 0.22,     # Em dash — dramatic but not dragging
    "…": 0.32,     # Ellipsis — trailing thought
    ",": 0.0,      # Comma — handled within TTS naturally (no extra silence)
}


def process_narration_segments(narration_text):
    """Split narration_script into (type, content) segments.
    
    Upgraded pipeline:
    1. Extract explicit pause markers ([beat], [pause], [silence], [breath])
    2. Split remaining text into INDIVIDUAL SENTENCES
    3. Auto-insert inter-sentence silence based on punctuation type
    
    This produces many small text chunks (1 sentence each) with silence
    between them — resulting in natural, broadcast-quality pacing.
    
    Types: 'text' (to be spoken), 'silence' (pause duration in seconds)
    """
    PAUSE_DURATIONS = {
        "beat": 0.2,
        "pause": 0.45,
        "silence": 0.5,
        "breath": 0.15,
    }
    
    segments = []
    # Step 1: Split on explicit pause markers (added silence support)
    pattern = r'\[(?:beat|pause(?:\s+[\d.]+s)?|silence(?:\s+[\d.]+s)?|breath)\]'
    parts = re.split(f'({pattern})', narration_text)
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        # Match pattern containing beat, pause, silence, or breath
        match = re.match(r'\[(beat|pause(?:\s+([\d.]+)s)?|silence(?:\s+([\d.]+)s)?|breath)\]', part)
        if match:
            # We want to capture the main tag: beat, pause, silence, or breath
            full_tag = match.group(1)
            pause_type = full_tag.split()[0]
            
            # Check if there is an explicit duration specified (either in group 2 or group 3)
            duration_str = match.group(2) or match.group(3)
            if duration_str:
                duration = float(duration_str)
            else:
                duration = PAUSE_DURATIONS.get(pause_type, 0.5)
            segments.append(("silence", duration))
        else:
            cleaned = part.strip()
            if cleaned:
                # Step 2: Split text block into individual sentences
                _split_into_sentences(cleaned, segments)
    
    return segments


def _split_into_sentences(text, segments):
    """Split a text block into individual sentences with inter-sentence silence.
    
    Each sentence becomes its own TTS chunk, followed by appropriate silence
    based on the ending punctuation. This produces natural broadcast pacing.
    """
    # Split on sentence-ending punctuation, keeping the delimiter
    sentence_parts = re.split(r'([.!?;…—]+)', text)
    
    i = 0
    while i < len(sentence_parts):
        sentence = sentence_parts[i].strip()
        i += 1
        
        if not sentence:
            continue
        
        # Check if next part is punctuation
        punct = ""
        if i < len(sentence_parts):
            candidate = sentence_parts[i].strip()
            if candidate and all(c in '.!?;…—' for c in candidate):
                punct = candidate
                i += 1
        
        # Add sentence (with its punctuation for proper TTS intonation)
        full_sentence = (sentence + punct).strip()
        if full_sentence:
            segments.append(("text", full_sentence))
            
            # Add inter-sentence silence based on punctuation type
            if punct:
                last_punct = punct[-1]
                silence_dur = PUNCTUATION_SILENCE.get(last_punct, 0.3)
                if silence_dur > 0:
                    segments.append(("silence", silence_dur))


def split_text_chunks(text, max_chars=120):
    """Split long text into sentence-based chunks for stable voice.
    
    Now splits more aggressively (max 120 chars vs 180) to ensure each
    TTS generation is short and natural-sounding. Shorter chunks = better
    prosody and more consistent voice quality.
    """
    # Split on sentence-ending punctuation
    sentences = re.split(r'(?<=[.!?。;])', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # If no sentences found, try comma-based splitting for very long text
    if len(sentences) <= 1 and len(text) > max_chars:
        sentences = [s.strip() for s in text.split(',') if s.strip()]
        sentences = [s + ',' if i < len(sentences) - 1 else s 
                     for i, s in enumerate(sentences)]
    
    chunks = []
    current = ""
    for sent in sentences:
        candidate = (current + " " + sent).strip() if current else sent
        if len(candidate) > max_chars and current:
            chunks.append(current)
            current = sent
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks if chunks else [text]


# ═══════════════════════════════════════════════════════════════
# BACKGROUND MUSIC GENERATOR
# ═══════════════════════════════════════════════════════════════

def generate_bgm(total_samples, sample_rate=24000, bpm=110, key="major"):
    """Generate procedural ambient background music.
    
    Args:
        total_samples: Total number of audio samples (matches narration length)
        sample_rate: Audio sample rate (should match TTS output)
        bpm: Beats per minute
        key: "major" (warm, positive) or "minor" (tension, moody)
    """
    duration = total_samples / sample_rate
    t = np.linspace(0, duration, total_samples, dtype=np.float64)
    
    beat_dur = 60.0 / bpm
    bar_dur = beat_dur * 4
    loop_bars = 4
    
    # Chord progressions
    if key == "major":
        # Warm: Bbmaj7 → Gm9 → Ebmaj7 → F(add9)
        chord_freqs = [
            [233.08, 293.66, 349.23, 440.00],
            [196.00, 233.08, 293.66, 349.23],
            [155.56, 196.00, 233.08, 293.66],
            [174.61, 220.00, 261.63, 329.63],
        ]
        chord_bass = [58.27, 49.00, 77.78, 87.31]
    else:
        # Moody: Am → F → C → G
        chord_freqs = [
            [220.00, 261.63, 329.63, 440.00],
            [174.61, 220.00, 261.63, 349.23],
            [261.63, 329.63, 392.00, 523.25],
            [196.00, 246.94, 293.66, 392.00],
        ]
        chord_bass = [55.00, 43.65, 65.41, 49.00]
    
    loop_dur = bar_dur * loop_bars
    bgm = np.zeros(total_samples, dtype=np.float64)
    ci_arr = np.clip(((t % loop_dur) / bar_dur).astype(int), 0, loop_bars - 1)
    
    # 1. Rhythmic Pulse (sidechain-style)
    beat_phase = (t % beat_dur) / beat_dur
    sidechain = np.clip(beat_phase * 2.5, 0, 1) ** 1.5
    pulse = np.sin(2 * np.pi * 110 * t) * 0.08 * sidechain
    pulse *= (0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t))
    bgm += pulse
    
    # 2. Warm Pad (detuned saw waves → low-passed)
    pad = np.zeros(total_samples, dtype=np.float64)
    for ci in range(loop_bars):
        mask = (ci_arr == ci)
        for freq in chord_freqs[ci]:
            for detune in [0.998, 1.0, 1.002]:
                f = freq * 0.5 * detune
                saw = np.zeros(total_samples, dtype=np.float64)
                for h in range(1, 9):
                    if f * h > sample_rate / 2:
                        break
                    saw += ((-1) ** (h + 1)) * np.sin(2 * np.pi * f * h * t) / h
                pad[mask] += (saw * 0.02)[mask]
    
    lpf_win = max(2, int(sample_rate / 800))
    lpf_k = np.ones(lpf_win) / lpf_win
    pad = np.convolve(pad, lpf_k, mode='same')
    
    pos_in_bar = t % bar_dur
    xf_dur = 0.3
    xf_mask = pos_in_bar < xf_dur
    pad[xf_mask] *= (pos_in_bar[xf_mask] / xf_dur) ** 0.5
    pad *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * t))
    pad *= (0.4 + 0.6 * sidechain)
    bgm += pad
    
    # 3. Arpeggiated Motif
    arp_pattern = [0, 1, 2, 3, 3, 2, 1, 0]
    note_dur = 0.25
    echo_delay = int(beat_dur * 0.75 * sample_rate)
    echo_decay = 0.35
    
    motif = np.zeros(total_samples, dtype=np.float64)
    for bar_start in np.arange(0, duration, bar_dur):
        lp = bar_start % loop_dur
        ci = min(int(lp / bar_dur), loop_bars - 1)
        freqs = chord_freqs[ci]
        
        for step, note_idx in enumerate(arp_pattern):
            t_hit = bar_start + step * (beat_dur / 2)
            pos = int(t_hit * sample_rate)
            n = int(sample_rate * note_dur)
            if pos + n > total_samples:
                break
            freq = freqs[note_idx] * 2
            tt = np.linspace(0, note_dur, n, dtype=np.float64)
            env = np.exp(-tt * 6.0)
            att = max(1, int(sample_rate * 0.003))
            env[:att] *= np.linspace(0, 1, att)
            note = np.sin(2 * np.pi * freq * tt) * env * 0.08
            vel = 0.8 + 0.2 * ((step + 1) % 3 == 0)
            end = min(pos + n, total_samples)
            ln = end - pos
            motif[pos:end] += note[:ln] * vel
    
    if echo_delay < total_samples:
        echo = np.zeros(total_samples, dtype=np.float64)
        echo[echo_delay:] += motif[:-echo_delay] * echo_decay
        if echo_delay * 2 < total_samples:
            echo[echo_delay * 2:] += motif[:-echo_delay * 2] * echo_decay ** 2
        motif += echo
    
    motif *= (0.5 + 0.5 * sidechain)
    bgm += motif
    
    # 4. Sub Bass
    bass_freqs = np.array([chord_bass[ci] for ci in ci_arr])
    bass_phase = np.cumsum(2 * np.pi * bass_freqs / sample_rate)
    sub = np.sin(bass_phase) * 0.12 * sidechain
    bgm += sub
    
    # 5. Filtered Noise
    noise = np.random.randn(total_samples) * 0.015
    lp_win2 = max(2, int(sample_rate / 4000))
    lp_k2 = np.ones(lp_win2) / lp_win2
    noise = np.convolve(noise, lp_k2, mode='same')
    noise *= sidechain * 0.5
    bgm += noise
    
    # 6. High Shimmer
    shimmer = np.zeros(total_samples, dtype=np.float64)
    for ci in range(loop_bars):
        mask = (ci_arr == ci)
        freq = chord_freqs[ci][-1] * 4
        if freq < sample_rate / 2:
            sh = np.sin(2 * np.pi * freq * t) * 0.015
            sh += np.sin(2 * np.pi * freq * 1.003 * t) * 0.008
            shimmer[mask] = sh[mask]
    shimmer *= (0.3 + 0.7 * np.sin(2 * np.pi * 0.2 * t))
    shimmer *= sidechain
    bgm += shimmer
    
    # 7. Fades (3s in, 4s out)
    fi = int(sample_rate * 3.0)
    fo = int(sample_rate * 4.0)
    if 0 < fi < total_samples:
        bgm[:fi] *= np.linspace(0, 1, fi) ** 2
    if 0 < fo < total_samples:
        bgm[-fo:] *= np.linspace(1, 0, fo) ** 2
    
    # Normalize
    peak = np.max(np.abs(bgm))
    if peak > 0:
        bgm *= 0.85 / peak
    
    return bgm.astype(np.float32)


def generate_whoosh_sfx(sample_rate, duration=0.5, volume=0.06):
    """Generate a transition whoosh SFX between scenes."""
    n = int(sample_rate * duration)
    t = np.linspace(0, duration, n, dtype=np.float32)
    
    # Sub-bass swoosh
    sub_freq = np.linspace(120, 50, n)
    sub_wave = np.sin(2 * np.pi * np.cumsum(sub_freq) / sample_rate).astype(np.float32) * 0.4
    
    # Air sweep
    noise = np.random.randn(n).astype(np.float32) * 0.12
    win = 24
    if n > win * 3:
        kernel = np.ones(win, dtype=np.float32) / win
        for _ in range(3):
            noise = np.convolve(noise, kernel, mode='same').astype(np.float32)
    
    # Ping
    ping_pos = int(n * 0.25)
    ping_len = int(sample_rate * 0.08)
    ping = np.zeros(n, dtype=np.float32)
    if ping_pos + ping_len < n:
        t_ping = np.linspace(0, 0.08, ping_len, dtype=np.float32)
        chime = np.sin(2 * np.pi * 1600 * t_ping) + 0.5 * np.sin(2 * np.pi * 2400 * t_ping)
        decay = np.exp(-100 * t_ping)
        ping[ping_pos:ping_pos + ping_len] = chime * decay * 0.15
    
    # Envelope
    env = np.zeros(n, dtype=np.float32)
    attack = int(n * 0.25)
    release_start = int(n * 0.3)
    env[:attack] = np.sin(np.linspace(0, np.pi / 2, attack))
    env[attack:release_start] = 1.0
    env[release_start:] = np.linspace(1, 0, n - release_start) ** 3.0
    
    return (sub_wave + noise + ping) * env * volume


# ═══════════════════════════════════════════════════════════════
# POST-PROCESSING — Natural broadcast quality
# ═══════════════════════════════════════════════════════════════

def postprocess_audio_chunk(audio_np, sample_rate):
    """Post-process a single TTS chunk for broadcast quality.
    
    1. Trim leading/trailing silence (< -40dB)
    2. Peak normalize to -1dB headroom
    3. Smooth fade-in/out to prevent clicks
    """
    if len(audio_np) == 0:
        return audio_np
    
    # 1. Trim silence from head and tail
    threshold = 0.01  # ~-40dB
    abs_audio = np.abs(audio_np)
    
    # Find first sample above threshold
    above = np.where(abs_audio > threshold)[0]
    if len(above) == 0:
        return audio_np  # All silence, return as-is
    
    start_idx = max(0, above[0] - int(sample_rate * 0.02))  # Keep 20ms before first sound
    end_idx = min(len(audio_np), above[-1] + int(sample_rate * 0.05))  # Keep 50ms after last sound
    audio_np = audio_np[start_idx:end_idx]
    
    if len(audio_np) < 100:
        return audio_np
    
    # 2. Peak normalize to -1dB headroom (0.89)
    peak = np.max(np.abs(audio_np))
    if peak > 0.01:
        audio_np = audio_np * (0.89 / peak)
    
    # 3. Smooth fade-in/out to prevent clicks (5ms each)
    fade_samples = min(int(sample_rate * 0.005), len(audio_np) // 4)
    if fade_samples > 1:
        audio_np[:fade_samples] *= np.linspace(0, 1, fade_samples).astype(np.float32)
        audio_np[-fade_samples:] *= np.linspace(1, 0, fade_samples).astype(np.float32)
    
    return audio_np


def generate_breath_sound(sample_rate, duration=0.18, volume=0.012):
    """Generate a subtle breath/inhale sound for natural pacing.
    
    Placed between long sentences to mimic natural speech patterns.
    Very subtle — just enough to make silence feel alive.
    """
    n = int(sample_rate * duration)
    if n < 10:
        return np.zeros(1, dtype=np.float32)
    
    # Filtered white noise shaped like a breath
    noise = np.random.randn(n).astype(np.float32)
    
    # Bandpass-ish: low-pass then slight high-pass
    lp_win = max(2, int(sample_rate / 2000))  # ~2kHz cutoff
    lp_k = np.ones(lp_win, dtype=np.float32) / lp_win
    noise = np.convolve(noise, lp_k, mode='same').astype(np.float32)
    
    # Breath envelope: quick inhale shape
    env = np.zeros(n, dtype=np.float32)
    rise = int(n * 0.3)
    fall = n - rise
    env[:rise] = np.linspace(0, 1, rise) ** 2
    env[rise:] = np.linspace(1, 0, fall) ** 1.5
    
    return noise * env * volume


def postprocess_final_audio(all_audio, sample_rate, speech_rate=1.0):
    """Final post-processing on the complete narration.
    
    1. Insert subtle breath sounds between long text segments
    2. Normalize overall loudness
    3. Apply speech rate adjustment via resampling (pitch-preserving if possible)
    """
    # Concatenate
    final = np.concatenate(all_audio) if len(all_audio) > 1 else all_audio[0]
    
    # Apply speech rate via resampling (if not 1.0)
    if abs(speech_rate - 1.0) > 0.02:
        import tempfile
        import subprocess
        
        original_len = len(final)
        print(f"[*] Speech rate requested: {speech_rate:.2f}x. Trying pitch-preserving stretch via FFmpeg...")
        
        with tempfile.TemporaryDirectory() as tmpdir:
            in_path = os.path.join(tmpdir, "in.wav")
            out_path = os.path.join(tmpdir, "out.wav")
            sf.write(in_path, final, sample_rate)
            
            # FFmpeg atempo filter changes speed without changing pitch
            cmd = ["ffmpeg", "-y", "-i", in_path, "-filter:a", f"atempo={speech_rate}", out_path]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            if res.returncode == 0:
                final, _ = sf.read(out_path)
                final = final.astype(np.float32)
                print(f"[+] Pitch-preserving speed change ({speech_rate}x) via FFmpeg completed successfully: {original_len/sample_rate:.1f}s → {len(final)/sample_rate:.1f}s")
            else:
                print(f"[!] FFmpeg atempo failed (code {res.returncode}). Falling back to linear interpolation (will change pitch).")
                # Fallback to linear interpolation (pitch shifting)
                target_len = int(original_len / speech_rate)
                if target_len > 100:
                    x_original = np.linspace(0, 1, original_len)
                    x_target = np.linspace(0, 1, target_len)
                    final = np.interp(x_target, x_original, final).astype(np.float32)
    
    # Final peak normalize
    peak = np.max(np.abs(final))
    if peak > 0.95:
        final = final * (0.95 / peak)
    
    return final


# ═══════════════════════════════════════════════════════════════
# MAIN TTS PIPELINE
# ═══════════════════════════════════════════════════════════════

def select_voice(screenplay, requested_voice=None):
    """Auto-select or validate voice from screenplay metadata."""
    if requested_voice and requested_voice in VOICE_PRESETS:
        v = VOICE_PRESETS[requested_voice]
        print(f"[*] Giọng nói: {v['name']} — {v['description']}")
        return requested_voice, v["instruct"]
    
    # Auto-select from genre
    genre = screenplay.get("metadata", {}).get("genre", "commercial")
    genre_map = {
        "commercial": "tuan-duong",
        "narrative": "huu-bang",
        "report": "quang-minh",
        "tutorial": "duc-bao",
    }
    vid = genre_map.get(genre, "huu-bang")
    v = VOICE_PRESETS[vid]
    print(f"[*] Auto-selected voice: {v['name']} (genre={genre})")
    return vid, v["instruct"]


def extract_bgm_params(screenplay):
    """Extract BGM parameters from screenplay production_notes."""
    notes = screenplay.get("production_notes", {})
    music_notes = notes.get("background_music", {})
    
    bpm = 110  # default
    key = "major"
    
    # Try to find BPM in music notes
    for timerange, desc in music_notes.items():
        bpm_match = re.search(r'(\d+)\s*BPM', desc)
        if bpm_match:
            bpm = int(bpm_match.group(1))
            break
    
    # Detect key
    all_notes = " ".join(music_notes.values()).lower()
    if "minor" in all_notes and "major" not in all_notes:
        key = "minor"
    
    return bpm, key


def generate_tts(screenplay_path, voice_id=None, quality="normal", bgm_volume=0.40, output_path=None, speech_rate=None):
    """Main pipeline: Screenplay JSON → narration.wav + timing.json
    
    Upgraded pipeline with broadcast-quality pacing:
    - Sentence-level TTS generation (each sentence = separate chunk)
    - Auto inter-sentence silence based on punctuation
    - Post-processing: trim, normalize, breath insertion
    - Speech rate control for natural anchor delivery
    """
    import torch
    import soundfile as sf
    
    t0 = time.perf_counter()
    
    # Load screenplay
    with open(screenplay_path, "r", encoding="utf-8") as f:
        screenplay = json.load(f)
    
    title = screenplay["metadata"]["title"]
    print(f"\n{'='*60}")
    print(f"🎬 OmniVoice TTS Generator v2.0")
    print(f"📝 {title}")
    print(f"{'='*60}")
    
    # Extract narration
    narration_script = screenplay.get("narration_script", "")
    if not narration_script:
        print("[!] Không tìm thấy narration_script trong screenplay!")
        sys.exit(1)
    
    # Select voice
    voice_id, voice_instruct = select_voice(screenplay, voice_id)
    
    # Quality config (with speech rate defaults per quality level)
    QUALITY_MAP = {
        "fast":      {"num_step": 16, "guidance_scale": 1.5, "audio_chunk_duration": 12.0, "speech_rate": 1.0},
        "normal":    {"num_step": 24, "guidance_scale": 2.0, "audio_chunk_duration": 15.0, "speech_rate": 0.93},
        "broadcast": {"num_step": 32, "guidance_scale": 2.2, "audio_chunk_duration": 12.0, "speech_rate": 0.88},
        "high":      {"num_step": 32, "guidance_scale": 2.0, "audio_chunk_duration": 15.0, "speech_rate": 0.90},
    }
    q = QUALITY_MAP.get(quality, QUALITY_MAP["normal"])
    
    # Speech rate: CLI override > quality default
    effective_rate = speech_rate if speech_rate is not None else q["speech_rate"]
    print(f"[*] Speech rate: {effective_rate:.2f}x ({quality} quality)")
    
    # Normalize English words
    normalized = normalize_english_words(narration_script)
    print(f"[*] Normalized narration:\n    {normalized[:100]}...")
    
    # Pre-clean narration to prevent hallucination triggers
    # Replace all "..." with "," before processing — prevents TTS ending confusion
    normalized = re.sub(r'\.{3,}', ',', normalized)    # ... → ,
    normalized = re.sub(r'…', ',', normalized)          # … → ,
    
    # Process into segments
    segments = process_narration_segments(normalized)
    print(f"[*] Parsed {len(segments)} segments ({sum(1 for s in segments if s[0] == 'text')} text, "
          f"{sum(1 for s in segments if s[0] == 'silence')} pauses)")
    
    # Setup device
    os.environ.setdefault("PYTORCH_MPS_HIGH_WATERMARK_RATIO", "0.0")
    
    if torch.backends.mps.is_available():
        device = "mps"
        print("[*] Device: Apple Silicon MPS")
    elif torch.cuda.is_available():
        device = "cuda:0"
        print("[*] Device: NVIDIA CUDA")
    else:
        device = "cpu"
        print("[!] Device: CPU (will be slow)")
    
    # Load model
    from omnivoice import OmniVoice
    from omnivoice.models.omnivoice import OmniVoiceGenerationConfig
    
    gen_config = OmniVoiceGenerationConfig(
        num_step=q["num_step"],
        guidance_scale=q["guidance_scale"],
        audio_chunk_duration=q["audio_chunk_duration"],
        audio_chunk_threshold=q["audio_chunk_duration"] * 2,
    )
    
    t_load = time.perf_counter()
    model = OmniVoice.from_pretrained(
        "k2-fsa/OmniVoice",
        device_map=device,
        dtype=torch.float16 if device != "cpu" else torch.float32,
    )
    print(f"[+] Model loaded in {time.perf_counter() - t_load:.1f}s")
    
    # Warm up MPS
    if device == "mps":
        print("[*] Warming up Metal kernels...")
        with torch.inference_mode():
            try:
                warmup_cfg = OmniVoiceGenerationConfig(num_step=4, guidance_scale=1.0)
                model.generate(text="xin chào", language="vi", generation_config=warmup_cfg)
            except Exception:
                pass
        if hasattr(torch.mps, 'empty_cache'):
            torch.mps.empty_cache()
    
    # Generate audio per segment
    sample_rate = None
    all_audio = []
    voice_clone_prompt = None
    timing_sections = []
    cumulative_time = 0.0
    text_idx = 0
    
    for seg_type, seg_content in segments:
        if seg_type == "silence":
            if sample_rate is None:
                sample_rate = 24000  # default
            silence = np.zeros(int(sample_rate * seg_content), dtype=np.float32)
            all_audio.append(silence)
            cumulative_time += seg_content
            
        elif seg_type == "text":
            text_idx += 1
            print(f"[*] Generating TTS [{text_idx}]: \"{seg_content[:60]}...\"")
            
            chunks = split_text_chunks(seg_content)
            chunk_audios = []
            
            for ci, chunk_text in enumerate(chunks):
                # ── Anti-hallucination cleanup ──────────────────────────
                # OmniVoice hallucinates "phần trăm" (percent) when chunks
                # end with dots, ellipsis, or trailing punctuation.
                # Solution: strip ALL trailing sentence-end punctuation and
                # let the model end naturally without a period trigger.
                cleaned_text = chunk_text.strip()
                cleaned_text = re.sub(r'\.{2,}', ',', cleaned_text)   # multi-dot → comma
                cleaned_text = re.sub(r'…+', ',', cleaned_text)        # ellipsis → comma
                cleaned_text = re.sub(r'[.]+$', '', cleaned_text)      # strip trailing period
                cleaned_text = re.sub(r'[,]+$', '', cleaned_text)      # strip trailing comma too
                cleaned_text = cleaned_text.strip()
                if not cleaned_text:
                    continue
                
                gen_kwargs = {
                    "text": cleaned_text,
                    "language": "vi",
                    "generation_config": gen_config,
                }
                
                if voice_clone_prompt is not None:
                    gen_kwargs["voice_clone_prompt"] = voice_clone_prompt
                else:
                    gen_kwargs["instruct"] = voice_instruct
                
                with torch.inference_mode():
                    result = model.generate(**gen_kwargs)
                
                # Handle various output formats
                if isinstance(result, tuple):
                    audio_data, sr = result
                elif isinstance(result, dict):
                    audio_data = result.get('audio', result.get('wav', result.get('waveform')))
                    sr = result.get('sample_rate', result.get('sr', 24000))
                else:
                    audio_data = result
                    sr = 24000
                
                if sample_rate is None:
                    sample_rate = sr
                
                if hasattr(audio_data, 'cpu'):
                    audio_np = audio_data.cpu().float().numpy()
                else:
                    audio_np = np.array(audio_data, dtype=np.float32)
                
                if audio_np.ndim > 1:
                    audio_np = audio_np.squeeze()
                audio_np = audio_np.flatten()
                chunk_audios.append(audio_np)
                
                # Voice clone from first chunk
                if text_idx == 1 and ci == 0 and voice_clone_prompt is None:
                    print("[*] Creating voice clone prompt for consistency...")
                    try:
                        with torch.inference_mode():
                            voice_clone_prompt = model.create_voice_clone_prompt(
                                ref_audio=(audio_np, sample_rate),
                                ref_text=chunk_text,
                            )
                        print("[+] Voice clone activated ✓")
                    except Exception as e:
                        print(f"[!] Voice clone failed: {e}")
                
                if device == "mps" and hasattr(torch.mps, 'empty_cache'):
                    torch.mps.empty_cache()
            
            audio_np = np.concatenate(chunk_audios) if len(chunk_audios) > 1 else chunk_audios[0]
            
            # Post-process each text chunk for broadcast quality
            audio_np = postprocess_audio_chunk(audio_np, sample_rate)
            
            audio_duration = len(audio_np) / sample_rate
            
            timing_sections.append({
                "index": text_idx,
                "start": round(cumulative_time, 2),
                "duration": round(audio_duration, 2),
                "text": seg_content,
            })
            
            all_audio.append(audio_np)
            cumulative_time += audio_duration
    
    # Post-process complete narration (speech rate + normalization)
    final_narration = postprocess_final_audio(all_audio, sample_rate, speech_rate=effective_rate)
    total_duration = len(final_narration) / sample_rate
    print(f"\n[+] Narration generated: {total_duration:.1f}s")
    
    # Generate BGM
    bpm, music_key = extract_bgm_params(screenplay)
    print(f"[*] Generating BGM: {bpm} BPM, {music_key} key, volume={bgm_volume*100:.0f}%")
    
    bgm_audio = generate_bgm(len(final_narration), sample_rate, bpm=bpm, key=music_key)
    
    # Mix voice + BGM
    final_audio = final_narration + bgm_audio * bgm_volume
    
    # Normalize to prevent clipping
    peak = np.max(np.abs(final_audio))
    if peak > 0.95:
        final_audio = final_audio * (0.95 / peak)
    
    # ─── Save outputs (3 files for HyperFrames integration) ───
    out_file = Path(output_path) if output_path else Path("assets/narration.wav")
    out_file.parent.mkdir(parents=True, exist_ok=True)
    
    # 1. Mixed audio (voice + BGM) — single <audio> track
    sf.write(str(out_file), final_audio, sample_rate)
    print(f"[+] Mixed audio saved: {out_file}")
    
    # 2. Voice-only — for transcription (captions) + separate track control
    voice_file = out_file.with_stem(out_file.stem + "-voice")
    voice_norm = final_narration.copy()
    v_peak = np.max(np.abs(voice_norm))
    if v_peak > 0.95:
        voice_norm = voice_norm * (0.95 / v_peak)
    sf.write(str(voice_file), voice_norm, sample_rate)
    print(f"[+] Voice-only saved: {voice_file}")
    
    # 3. BGM-only — separate music track
    bgm_file = out_file.parent / "bgm.wav"
    bgm_norm = bgm_audio.copy()
    b_peak = np.max(np.abs(bgm_norm))
    if b_peak > 0.95:
        bgm_norm = bgm_norm * (0.95 / b_peak)
    sf.write(str(bgm_file), bgm_norm, sample_rate)
    print(f"[+] BGM-only saved: {bgm_file}")
    
    # ─── Save timing JSON ───
    timing_file = out_file.with_suffix('.timing.json')
    timing_data = {
        "total_duration": round(total_duration, 2),
        "sample_rate": sample_rate,
        "voice_id": voice_id,
        "voice_name": VOICE_PRESETS[voice_id]["name"],
        "bgm_volume": bgm_volume,
        "bgm_bpm": bpm,
        "bgm_key": music_key,
        "quality": quality,
        "screenplay": str(screenplay_path),
        "files": {
            "mixed": str(out_file),
            "voice": str(voice_file),
            "bgm": str(bgm_file),
        },
        "sections": timing_sections,
        "hyperframes_hint": {
            "next_step": f"npx hyperframes transcribe {voice_file} --model small --language vi",
            "audio_tag": f'<audio id="narration" src="{out_file}" data-start="0" data-track-index="0" data-volume="1"></audio>',
        },
    }
    with open(timing_file, "w", encoding="utf-8") as f:
        json.dump(timing_data, f, ensure_ascii=False, indent=2)
    print(f"[+] Timing saved: {timing_file}")
    
    total_time = time.perf_counter() - t0
    print(f"\n{'='*60}")
    print(f"✅ Done in {total_time:.1f}s")
    print(f"   Audio: {total_duration:.1f}s | Voice: {VOICE_PRESETS[voice_id]['name']}")
    print(f"   BGM: {bpm} BPM {music_key} @ {bgm_volume*100:.0f}%")
    print(f"\n📦 HyperFrames files:")
    print(f"   {out_file}          ← mixed (single audio track)")
    print(f"   {voice_file}  ← voice only (transcribe for captions)")
    print(f"   {bgm_file}              ← BGM only (data-volume=\"0.4\")")
    print(f"\n🔗 Next step:")
    print(f"   npx hyperframes transcribe {voice_file} --model small --language vi")
    print(f"{'='*60}\n")
    
    return total_duration, timing_data


def list_voices():
    """Print available voice presets."""
    print(f"\n{'='*70}")
    print("🎤 DANH SÁCH GIỌNG NÓI CÓ SẴN")
    print(f"{'='*70}")
    print(f"{'ID':<25} {'Giới tính':^10} {'Mô tả'}")
    print("-" * 70)
    for vid, v in VOICE_PRESETS.items():
        print(f"  {vid:<23} {v['gender']:^10} {v['description']}")
    print("-" * 70)
    print(f"  Default: huu-bang (male) / hoai-anh (female)")
    print(f"{'='*70}\n")


# ═══════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="OmniVoice TTS Generator for Screenplay JSON",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python generate_tts.py --screenplay script.json --voice tuan-duong
  python generate_tts.py --screenplay script.json --voice linh-chi --quality high --bgm-volume 0.35
  python generate_tts.py --list-voices
        """
    )
    parser.add_argument("--screenplay", type=str, help="Path to screenplay JSON file")
    parser.add_argument("--voice", type=str, default=None, help="Voice preset ID (see --list-voices)")
    parser.add_argument("--quality", choices=["fast", "normal", "broadcast", "high"], default="normal",
                        help="TTS quality: fast (draft), normal (standard), broadcast (anchor-grade), high (max quality)")
    parser.add_argument("--speech-rate", type=float, default=None,
                        help="Speech rate multiplier (0.7-1.3, default: auto from quality). Lower = slower/clearer.")
    parser.add_argument("--bgm-volume", type=float, default=0.40, help="BGM volume (0.0-1.0, default: 0.40)")
    parser.add_argument("--output", type=str, default=None, help="Output WAV path")
    parser.add_argument("--list-voices", action="store_true", help="List all available voices")
    
    args = parser.parse_args()
    
    if args.list_voices:
        list_voices()
        sys.exit(0)
    
    if not args.screenplay:
        parser.error("--screenplay is required (or use --list-voices)")
    
    if not Path(args.screenplay).exists():
        print(f"[!] File not found: {args.screenplay}")
        sys.exit(1)
    
    # Validate speech rate
    if args.speech_rate is not None and not (0.7 <= args.speech_rate <= 1.3):
        parser.error("--speech-rate must be between 0.7 and 1.3")
    
    generate_tts(
        screenplay_path=args.screenplay,
        voice_id=args.voice,
        quality=args.quality,
        bgm_volume=args.bgm_volume,
        output_path=args.output,
        speech_rate=args.speech_rate,
    )
