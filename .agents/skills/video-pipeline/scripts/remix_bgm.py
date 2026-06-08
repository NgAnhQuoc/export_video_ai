#!/usr/bin/env python3
"""BGM Mixer — Treble piano arpeggio optimized for phone speakers.

Usage:
    python remix_bgm.py \\
        --voice assets/<project>/voice-voice.wav \\
        --output assets/<project>/narration-loop.wav \\
        [--bgm-output assets/<project>/bgm.wav] \\
        [--bpm 125] [--volume 0.50] \\
        [--fade-start 64] [--fade-end 67]

Based on Argentina WC2022 BGM v6 — all frequencies in 200-2000Hz sweet spot.
"""
import numpy as np
import soundfile as sf
import argparse


def generate_bgm(voice_path, mixed_path, bgm_path=None, bpm=125, bgm_vol=0.50, 
                  fade_start=None, fade_end=None):
    """Generate piano arpeggio BGM and mix with voice."""
    voice, sr = sf.read(voice_path, dtype='float32')
    total = len(voice)
    duration = total / sr
    t = np.linspace(0, duration, total, dtype=np.float64)
    
    beat_dur = 60.0 / bpm
    bar_dur = beat_dur * 4
    
    print(f"[*] Voice: {duration:.1f}s @ {sr}Hz")
    print(f"[*] BGM: TREBLE PIANO — {bpm} BPM, volume={bgm_vol*100:.0f}%")
    
    # Dm → Bb → F → C (emotional, uplifting, cinematic)
    # ALL frequencies in audible mid-high range (200-2000Hz)
    piano_chords = [
        [293.66, 349.23, 440.00, 587.33],  # Dm: D4 F4 A4 D5
        [233.08, 293.66, 349.23, 466.16],  # Bb: Bb3 D4 F4 Bb4
        [349.23, 440.00, 523.25, 698.46],  # F: F4 A4 C5 F5
        [261.63, 329.63, 392.00, 523.25],  # C: C4 E4 G4 C5
    ]
    bell_notes = [1174.66, 932.33, 1396.91, 1046.50]  # D6, Bb5, F6, C6
    
    loop_bars = 4
    loop_dur = bar_dur * loop_bars
    ci_arr = np.clip(((t % loop_dur) / bar_dur).astype(int), 0, 3)
    
    bgm = np.zeros(total, dtype=np.float64)
    
    # 1. PIANO ARPEGGIO
    for bar_start in np.arange(0, duration, bar_dur):
        lp = bar_start % loop_dur
        ci = min(int(lp / bar_dur), loop_bars - 1)
        notes = piano_chords[ci]
        arp_pattern = [0, 1, 2, 3, 3, 2, 1, 0]
        for step, ni in enumerate(arp_pattern):
            t_hit = bar_start + step * (beat_dur / 2)
            pos = int(t_hit * sr)
            n = int(sr * 0.4)
            if pos + n > total:
                break
            freq = notes[ni]
            tt = np.linspace(0, 0.4, n, dtype=np.float64)
            att = max(1, int(sr * 0.003))
            env = np.exp(-tt * 4.0)
            env[:att] *= np.linspace(0, 1, att)
            note = np.sin(2 * np.pi * freq * tt) * 0.7
            note += np.sin(2 * np.pi * freq * 2 * tt) * 0.2
            note += np.sin(2 * np.pi * freq * 3 * tt) * 0.08
            note *= env * 0.18
            vel = 0.8 + 0.2 * np.sin(step * 1.2)
            end = min(pos + n, total)
            bgm[pos:end] += (note * vel)[:end - pos]
    
    # 2. BELL/CHIME
    for bar_start in np.arange(0, duration, bar_dur):
        lp = bar_start % loop_dur
        ci = min(int(lp / bar_dur), loop_bars - 1)
        freq = bell_notes[ci]
        for beat in [0, 2]:
            t_hit = bar_start + beat * beat_dur
            pos = int(t_hit * sr)
            n = int(sr * 0.8)
            if pos + n > total:
                break
            tt = np.linspace(0, 0.8, n, dtype=np.float64)
            env = np.exp(-tt * 2.5)
            bell = np.sin(2 * np.pi * freq * tt) * 0.5
            bell += np.sin(2 * np.pi * freq * 2.0 * tt) * 0.25
            bell += np.sin(2 * np.pi * freq * 3.0 * tt) * 0.12
            bell += np.sin(2 * np.pi * freq * 5.43 * tt) * 0.05
            bell *= env * 0.08
            end = min(pos + n, total)
            bgm[pos:end] += bell[:end - pos]
    
    # 3. HIGH STRING PAD
    strings = np.zeros(total, dtype=np.float64)
    for ci in range(loop_bars):
        mask = (ci_arr == ci)
        for freq in piano_chords[ci][2:]:
            for detune in [0.998, 1.0, 1.002]:
                f = freq * detune
                wave = np.sin(2 * np.pi * f * t) * 0.04
                wave += np.sin(2 * np.pi * f * 2 * t) * 0.015
                strings[mask] += wave[mask]
    strings *= (1.0 + 0.004 * np.sin(2 * np.pi * 5.0 * t))
    strings *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.12 * t))
    bgm += strings
    
    # 4. GENTLE RHYTHM
    beat_phase = (t % beat_dur) / beat_dur
    tick = np.exp(-beat_phase * 18) * 0.06
    tick *= np.sin(2 * np.pi * 800 * t)
    bgm += tick
    
    # 5. MID BASS
    mid_bass_f = np.array([piano_chords[ci][0] * 0.5 for ci in ci_arr])
    mid_bass_phase = np.cumsum(2 * np.pi * mid_bass_f / sr)
    mid_bass = np.sin(mid_bass_phase) * 0.08
    mid_bass *= (0.7 + 0.3 * np.cos(2 * np.pi * (bpm / 60) * t))
    bgm += mid_bass
    
    # 6. CRESCENDO
    progress = t / duration
    build = np.where(progress < 0.05,
        progress / 0.05,
        np.where(progress < 0.8,
            0.7 + 0.3 * ((progress - 0.05) / 0.75),
            1.0))
    bgm *= build
    
    # 7. FADE OUT before CTA
    if fade_start is None:
        fade_start = duration - 10  # Default: 10s before end
    if fade_end is None:
        fade_end = fade_start + 3  # 3s fade
    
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
    parser = argparse.ArgumentParser(description='BGM mixer — treble piano arpeggio')
    parser.add_argument('--voice', required=True, help='Path to voice-voice.wav')
    parser.add_argument('--output', required=True, help='Path for mixed output')
    parser.add_argument('--bgm-output', default=None, help='Path for BGM-only output')
    parser.add_argument('--bpm', type=int, default=125)
    parser.add_argument('--volume', type=float, default=0.50)
    parser.add_argument('--fade-start', type=float, default=None)
    parser.add_argument('--fade-end', type=float, default=None)
    args = parser.parse_args()
    
    generate_bgm(
        args.voice, args.output, args.bgm_output,
        bpm=args.bpm, bgm_vol=args.volume,
        fade_start=args.fade_start, fade_end=args.fade_end
    )
    
    print(f"\n✅ BGM: {args.bpm} BPM, Dm→Bb→F→C")
    print(f"   Volume: {args.volume*100:.0f}%")
    print(f"   200-2000Hz — optimized for phone speakers")


if __name__ == '__main__':
    main()
