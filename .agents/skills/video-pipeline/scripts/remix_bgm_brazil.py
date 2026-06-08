#!/usr/bin/env python3
"""Brazilian Samba BGM — Bossa nova + samba rhythm for Neymar video.

Usage:
    python remix_bgm_brazil.py \\
        --voice assets/<project>/voice-voice.wav \\
        --output assets/<project>/narration-loop.wav \\
        [--bgm-output assets/<project>/bgm.wav] \\
        [--bpm 110] [--volume 0.45] \\
        [--fade-start 64] [--fade-end 67]
"""
import numpy as np
import soundfile as sf
import argparse


def generate_bgm(voice_path, mixed_path, bgm_path=None, bpm=110, bgm_vol=0.45,
                  fade_start=None, fade_end=None):
    """Generate Brazilian samba/bossa nova BGM and mix with voice."""
    voice, sr = sf.read(voice_path, dtype='float32')
    total = len(voice)
    duration = total / sr
    t = np.linspace(0, duration, total, dtype=np.float64)
    
    beat_dur = 60.0 / bpm
    bar_dur = beat_dur * 4
    
    print(f"[*] Voice: {duration:.1f}s @ {sr}Hz")
    print(f"[*] BGM: BRAZILIAN SAMBA — {bpm} BPM, volume={bgm_vol*100:.0f}%")
    
    # Brazilian chords: Am7 → D7 → Gmaj7 → Cmaj7 (Bossa nova progression)
    # Mixed with: Em → Am → D → G (samba feel)
    bossa_chords = [
        [220.00, 261.63, 329.63, 415.30],   # Am7:  A3 C4 E4 G#4
        [293.66, 369.99, 440.00, 523.25],    # D7:   D4 F#4 A4 C5
        [196.00, 246.94, 293.66, 369.99],    # Gmaj7: G3 B3 D4 F#4
        [261.63, 329.63, 392.00, 493.88],    # Cmaj7: C4 E4 G4 B4
    ]
    
    # Nylon guitar high notes (very Brazilian)
    guitar_notes = [659.26, 587.33, 493.88, 523.25]  # E5, D5, B4, C5
    
    loop_bars = 4
    loop_dur = bar_dur * loop_bars
    ci_arr = np.clip(((t % loop_dur) / bar_dur).astype(int), 0, 3)
    
    bgm = np.zeros(total, dtype=np.float64)
    
    # 1. BOSSA NOVA GUITAR (syncopated rhythm)
    for bar_start in np.arange(0, duration, bar_dur):
        lp = bar_start % loop_dur
        ci = min(int(lp / bar_dur), loop_bars - 1)
        notes = bossa_chords[ci]
        
        # Bossa nova strumming pattern: 1-and-a-2-and-a-3-and-a-4-and-a
        # Classic bossa: hit on 1, &2, 3, &4 (syncopated)
        bossa_hits = [0, 1.5, 2, 3.5]  # in beats
        for hit in bossa_hits:
            t_hit = bar_start + hit * beat_dur
            pos = int(t_hit * sr)
            n = int(sr * 0.35)
            if pos + n > total:
                break
            tt = np.linspace(0, 0.35, n, dtype=np.float64)
            att = max(1, int(sr * 0.002))
            env = np.exp(-tt * 5.0)
            env[:att] *= np.linspace(0, 1, att)
            
            chord_tone = np.zeros(n, dtype=np.float64)
            for ni, freq in enumerate(notes):
                # Nylon guitar harmonics — warm, soft attack
                chord_tone += np.sin(2 * np.pi * freq * tt) * 0.5
                chord_tone += np.sin(2 * np.pi * freq * 2 * tt) * 0.15
                chord_tone += np.sin(2 * np.pi * freq * 3 * tt) * 0.05
            
            chord_tone *= env * 0.08
            vel = 0.7 + 0.3 * (1 if hit in [0, 2] else 0.6)  # Accent on 1 and 3
            end = min(pos + n, total)
            bgm[pos:end] += (chord_tone * vel)[:end - pos]
    
    # 2. HIGH GUITAR MELODY (nylon, very Brazilian)
    for bar_start in np.arange(0, duration, bar_dur):
        lp = bar_start % loop_dur
        ci = min(int(lp / bar_dur), loop_bars - 1)
        freq = guitar_notes[ci]
        
        for beat_offset in [0, 2.5]:
            t_hit = bar_start + beat_offset * beat_dur
            pos = int(t_hit * sr)
            n = int(sr * 0.5)
            if pos + n > total:
                break
            tt = np.linspace(0, 0.5, n, dtype=np.float64)
            env = np.exp(-tt * 3.0)
            # Nylon guitar tone — warm harmonics
            note = np.sin(2 * np.pi * freq * tt) * 0.6
            note += np.sin(2 * np.pi * freq * 2 * tt) * 0.2
            note += np.sin(2 * np.pi * freq * 0.5 * tt) * 0.1
            note *= env * 0.06
            end = min(pos + n, total)
            bgm[pos:end] += note[:end - pos]
    
    # 3. SAMBA PERCUSSION — Tamborim pattern
    beat_phase = (t % beat_dur) / beat_dur
    # Samba groove: syncopated 16th note feel
    sixteenth = (t % (beat_dur / 4)) / (beat_dur / 4)
    tamborim_env = np.exp(-sixteenth * 25) * 0.04
    # Frequency: tamborim is high-pitched
    tamborim = tamborim_env * np.sin(2 * np.pi * 1200 * t)
    # Add syncopation: accent certain 16th notes
    bar_phase = (t % bar_dur) / bar_dur
    accent_pattern = np.where(
        (bar_phase > 0.0625) & (bar_phase < 0.125) |
        (bar_phase > 0.25) & (bar_phase < 0.3125) |
        (bar_phase > 0.4375) & (bar_phase < 0.5) |
        (bar_phase > 0.625) & (bar_phase < 0.6875) |
        (bar_phase > 0.8125) & (bar_phase < 0.875),
        1.5, 0.6
    )
    tamborim *= accent_pattern
    bgm += tamborim
    
    # 4. SURDO (low samba drum) — on beat 2 and 4
    for bar_start in np.arange(0, duration, bar_dur):
        for beat in [1, 3]:  # Beat 2 and 4
            t_hit = bar_start + beat * beat_dur
            pos = int(t_hit * sr)
            n = int(sr * 0.2)
            if pos + n > total:
                break
            tt = np.linspace(0, 0.2, n, dtype=np.float64)
            env = np.exp(-tt * 10)
            # Low thump — surdo
            surdo = np.sin(2 * np.pi * 80 * tt) * 0.6
            surdo += np.sin(2 * np.pi * 160 * tt) * 0.3
            surdo += np.sin(2 * np.pi * 240 * tt) * 0.1
            surdo *= env * 0.07
            end = min(pos + n, total)
            bgm[pos:end] += surdo[:end - pos]
    
    # 5. SHAKER (continuous samba groove)
    shaker_freq = bpm / 60 * 4  # 16th notes
    shaker_phase = (t * shaker_freq) % 1.0
    shaker = np.exp(-shaker_phase * 15) * 0.025
    # White noise approximation for shaker
    np.random.seed(42)  # Deterministic
    noise = np.random.randn(total) * 0.3
    shaker_sound = shaker * noise
    # Bandpass: keep 3000-8000Hz feel by adding sine components
    shaker_sound += shaker * np.sin(2 * np.pi * 5000 * t) * 0.15
    shaker_sound += shaker * np.sin(2 * np.pi * 7000 * t) * 0.08
    bgm += shaker_sound
    
    # 6. WARM PAD (strings — very gentle)
    strings = np.zeros(total, dtype=np.float64)
    for ci in range(loop_bars):
        mask = (ci_arr == ci)
        for freq in bossa_chords[ci][:2]:  # Just root + third
            for detune in [0.999, 1.0, 1.001]:
                f = freq * detune
                wave = np.sin(2 * np.pi * f * t) * 0.025
                strings[mask] += wave[mask]
    strings *= (1.0 + 0.003 * np.sin(2 * np.pi * 4.5 * t))
    strings *= (0.5 + 0.5 * np.sin(2 * np.pi * 0.08 * t))
    bgm += strings
    
    # 7. CRESCENDO
    progress = t / duration
    build = np.where(progress < 0.05,
        progress / 0.05,
        np.where(progress < 0.8,
            0.7 + 0.3 * ((progress - 0.05) / 0.75),
            1.0))
    bgm *= build
    
    # 8. FADE OUT before CTA
    if fade_start is None:
        fade_start = duration - 10
    if fade_end is None:
        fade_end = fade_start + 3
    
    fade_start_sample = int(fade_start * sr)
    fade_end_sample = int(fade_end * sr)
    if fade_start_sample < total and fade_end_sample <= total:
        fade_len = fade_end_sample - fade_start_sample
        bgm[fade_start_sample:fade_end_sample] *= np.linspace(1, 0, fade_len) ** 2.0
        bgm[fade_end_sample:] = 0
        print(f"[*] BGM fades out {fade_start:.0f}s → {fade_end:.0f}s (CTA = voice only)")
    
    # Normalize
    peak = np.max(np.abs(bgm))
    if peak > 0:
        bgm *= 0.95 / peak
    bgm = bgm.astype(np.float32)
    
    # Mix
    mixed = voice + bgm * bgm_vol
    m_peak = np.max(np.abs(mixed))
    if m_peak > 0:
        mixed = mixed * (0.95 / m_peak)
    sf.write(mixed_path, mixed, sr)
    print(f"[+] Mixed saved: {mixed_path}")
    
    if bgm_path:
        bgm_out = bgm * (0.95 / max(np.max(np.abs(bgm)), 1e-6))
        sf.write(bgm_path, bgm_out.astype(np.float32), sr)
        print(f"[+] BGM saved: {bgm_path}")
    
    return duration


def main():
    parser = argparse.ArgumentParser(description='BGM mixer — Brazilian samba/bossa nova')
    parser.add_argument('--voice', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--bgm-output', default=None)
    parser.add_argument('--bpm', type=int, default=110)
    parser.add_argument('--volume', type=float, default=0.45)
    parser.add_argument('--fade-start', type=float, default=None)
    parser.add_argument('--fade-end', type=float, default=None)
    args = parser.parse_args()
    
    generate_bgm(
        args.voice, args.output, args.bgm_output,
        bpm=args.bpm, bgm_vol=args.volume,
        fade_start=args.fade_start, fade_end=args.fade_end
    )
    
    print(f"\n✅ BGM: Brazilian Samba — {args.bpm} BPM")
    print(f"   Chords: Am7→D7→Gmaj7→Cmaj7 (Bossa Nova)")
    print(f"   Percussion: Tamborim + Surdo + Shaker")
    print(f"   Volume: {args.volume*100:.0f}%")


if __name__ == '__main__':
    main()
