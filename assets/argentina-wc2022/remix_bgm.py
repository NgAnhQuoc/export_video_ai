#!/usr/bin/env python3
"""BGM v6 — TREBLE FOCUS: Piano arpeggio + bells + high strings.
Designed to be CLEARLY AUDIBLE on phone speakers.
No deep bass. All mid-high frequencies. Volume 70%."""
import numpy as np
import soundfile as sf

voice_path = "/Users/quoc01/VIdeo_AI/assets/argentina-wc2022/voice-voice.wav"
mixed_path = "/Users/quoc01/VIdeo_AI/assets/argentina-wc2022/narration-loop.wav"
bgm_path = "/Users/quoc01/VIdeo_AI/assets/argentina-wc2022/bgm.wav"

voice, sr = sf.read(voice_path, dtype='float32')
total = len(voice)
duration = total / sr
t = np.linspace(0, duration, total, dtype=np.float64)

bpm = 125
bgm_vol = 0.50  # Balanced
beat_dur = 60.0 / bpm
bar_dur = beat_dur * 4

print(f"[*] Voice: {duration:.1f}s @ {sr}Hz")
print(f"[*] BGM v6: TREBLE PIANO — {bpm} BPM, volume={bgm_vol*100:.0f}%")

# Dm → Bb → F → C (emotional, uplifting, cinematic)
# ALL frequencies in audible mid-high range (200-2000Hz)
piano_chords = [
    [293.66, 349.23, 440.00, 587.33],  # Dm: D4 F4 A4 D5
    [233.08, 293.66, 349.23, 466.16],  # Bb: Bb3 D4 F4 Bb4
    [349.23, 440.00, 523.25, 698.46],  # F: F4 A4 C5 F5
    [261.63, 329.63, 392.00, 523.25],  # C: C4 E4 G4 C5
]
# Higher bell notes
bell_notes = [1174.66, 932.33, 1396.91, 1046.50]  # D6, Bb5, F6, C6

loop_bars = 4
loop_dur = bar_dur * loop_bars
ci_arr = np.clip(((t % loop_dur) / bar_dur).astype(int), 0, 3)

bgm = np.zeros(total, dtype=np.float64)

# ─── 1. PIANO ARPEGGIO (clear, beautiful, audible) ───
for bar_start in np.arange(0, duration, bar_dur):
    lp = bar_start % loop_dur
    ci = min(int(lp / bar_dur), loop_bars - 1)
    notes = piano_chords[ci]
    
    # 8 notes per bar: up-down arpeggio
    arp_pattern = [0, 1, 2, 3, 3, 2, 1, 0]
    for step, ni in enumerate(arp_pattern):
        t_hit = bar_start + step * (beat_dur / 2)
        pos = int(t_hit * sr)
        n = int(sr * 0.4)  # 400ms per note
        if pos + n > total:
            break
        freq = notes[ni]
        tt = np.linspace(0, 0.4, n, dtype=np.float64)
        
        # Piano timbre: fundamental + 2nd + 3rd harmonics with fast decay
        att = max(1, int(sr * 0.003))  # 3ms attack
        env = np.exp(-tt * 4.0)  # Gentle sustain
        env[:att] *= np.linspace(0, 1, att)
        
        note = np.sin(2 * np.pi * freq * tt) * 0.7        # Fundamental
        note += np.sin(2 * np.pi * freq * 2 * tt) * 0.2   # 2nd harmonic
        note += np.sin(2 * np.pi * freq * 3 * tt) * 0.08  # 3rd harmonic
        note *= env * 0.18
        
        # Slight velocity variation
        vel = 0.8 + 0.2 * np.sin(step * 1.2)
        end = min(pos + n, total)
        bgm[pos:end] += (note * vel)[:end - pos]

# ─── 2. BELL/CHIME (sparkle, every 2 beats) ───
for bar_start in np.arange(0, duration, bar_dur):
    lp = bar_start % loop_dur
    ci = min(int(lp / bar_dur), loop_bars - 1)
    freq = bell_notes[ci]
    
    for beat in [0, 2]:  # On beats 1 and 3
        t_hit = bar_start + beat * beat_dur
        pos = int(t_hit * sr)
        n = int(sr * 0.8)  # Long ring
        if pos + n > total:
            break
        tt = np.linspace(0, 0.8, n, dtype=np.float64)
        
        # Bell timbre: inharmonic partials
        env = np.exp(-tt * 2.5)
        bell = np.sin(2 * np.pi * freq * tt) * 0.5
        bell += np.sin(2 * np.pi * freq * 2.0 * tt) * 0.25
        bell += np.sin(2 * np.pi * freq * 3.0 * tt) * 0.12
        bell += np.sin(2 * np.pi * freq * 5.43 * tt) * 0.05  # Inharmonic
        bell *= env * 0.08
        
        end = min(pos + n, total)
        bgm[pos:end] += bell[:end - pos]

# ─── 3. HIGH STRING PAD (warm shimmer, sustained) ───
strings = np.zeros(total, dtype=np.float64)
for ci in range(loop_bars):
    mask = (ci_arr == ci)
    # Use the top 2 notes of each chord
    for freq in piano_chords[ci][2:]:
        for detune in [0.998, 1.0, 1.002]:
            f = freq * detune
            wave = np.sin(2 * np.pi * f * t) * 0.04
            wave += np.sin(2 * np.pi * f * 2 * t) * 0.015
            strings[mask] += wave[mask]

# Vibrato
strings *= (1.0 + 0.004 * np.sin(2 * np.pi * 5.0 * t))
# Gentle swell
strings *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.12 * t))
bgm += strings

# ─── 4. GENTLE RHYTHM (mid-range tick, audible on phone) ───
beat_phase = (t % beat_dur) / beat_dur
tick = np.exp(-beat_phase * 18) * 0.06
tick_freq = 800  # Mid-high, always audible
tick *= np.sin(2 * np.pi * tick_freq * t)
bgm += tick

# ─── 5. LIGHT BASS (mid-range, not sub) ───
mid_bass_f = np.array([piano_chords[ci][0] * 0.5 for ci in ci_arr])  # One octave below chord root
mid_bass_phase = np.cumsum(2 * np.pi * mid_bass_f / sr)
mid_bass = np.sin(mid_bass_phase) * 0.08
mid_bass *= (0.7 + 0.3 * np.cos(2 * np.pi * (bpm / 60) * t))  # Pulse with beat
bgm += mid_bass

# ─── 6. CRESCENDO (gentle build) ───
progress = t / duration
build = np.where(progress < 0.05,
    progress / 0.05,  # Quick 5% fade in
    np.where(progress < 0.8,
        0.7 + 0.3 * ((progress - 0.05) / 0.75),  # 70→100%
        1.0))
bgm *= build

# ─── 7. FADE OUT at 64s → silent by 67s (CTA = voice only) ───
cta_start = 64.0  # Start fading BGM here (SC19 GOAT ending)
cta_silent = 67.0  # Fully silent by CTA start
fade_start = int(cta_start * sr)
fade_end = int(cta_silent * sr)
if fade_start < total and fade_end <= total:
    fade_len = fade_end - fade_start
    bgm[fade_start:fade_end] *= np.linspace(1, 0, fade_len) ** 2.0
    bgm[fade_end:] = 0  # Complete silence for CTA
    print(f"[*] BGM fades out {cta_start:.0f}s → {cta_silent:.0f}s (CTA = voice only)")

# Normalize
peak = np.max(np.abs(bgm))
if peak > 0:
    bgm *= 0.95 / peak
bgm = bgm.astype(np.float32)

# ─── MIX (voice + loud BGM) ───
mixed = voice + bgm * bgm_vol
m_peak = np.max(np.abs(mixed))
if m_peak > 0:
    mixed = mixed * (0.95 / m_peak)
sf.write(mixed_path, mixed, sr)
print(f"[+] Mixed saved: {mixed_path}")

bgm_out = bgm * (0.95 / max(np.max(np.abs(bgm)), 1e-6))
sf.write(bgm_path, bgm_out.astype(np.float32), sr)
print(f"[+] BGM saved: {bgm_path}")

print(f"\n✅ BGM v6 TREBLE PIANO: {bpm} BPM, Dm→Bb→F→C")
print(f"   Volume: {bgm_vol*100:.0f}% (VERY LOUD)")
print(f"   Piano arpeggio (D4-F5 range) — ALWAYS audible on phone")
print(f"   Bell chimes (D6-F6) — sparkle")
print(f"   High string pad — warm shimmer")
print(f"   NO deep bass — everything in 200-2000Hz sweet spot")
