#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Two-Phase BGM Generator for TimeMaster AI Video.

Phase 1 (0-12s): Lo-fi Hip Hop — minor key, 120 BPM, tense, compressed
Phase 2 (12-60s): Corporate Tech / Future Bass — major key, 110 BPM, bright, uplifting
Crossfade transition at 12s mark.
"""

import numpy as np
import soundfile as sf

SAMPLE_RATE = 24000
DURATION = 61.0  # seconds (slightly over 60 to cover full video)
TOTAL_SAMPLES = int(SAMPLE_RATE * DURATION)

# ═══════════════════════════════════════
# PHASE 1: Lo-fi Hip Hop (0-12s)
# Minor key, 120 BPM, tense
# ═══════════════════════════════════════

def gen_phase1(n_samples, sr=SAMPLE_RATE):
    bpm = 120
    beat = 60.0 / bpm
    dur = n_samples / sr
    t = np.linspace(0, dur, n_samples, dtype=np.float64)
    out = np.zeros(n_samples, dtype=np.float64)

    # Am → Dm → Em → Am (tension loop)
    bar = beat * 4
    chords = [
        [220.0, 261.63, 329.63],  # Am
        [293.66, 349.23, 440.0],  # Dm
        [329.63, 392.0, 493.88],  # Em
        [220.0, 261.63, 329.63],  # Am
    ]
    bass_f = [110.0, 146.83, 164.81, 110.0]
    loop = bar * 4
    ci = np.clip(((t % loop) / bar).astype(int), 0, 3)

    # 1. Sidechain pump
    bp = (t % beat) / beat
    sc = np.clip(bp * 3.0, 0, 1) ** 2.0

    # 2. Dark pad (detuned, lo-fi filtered)
    pad = np.zeros(n_samples, dtype=np.float64)
    for c in range(4):
        mask = ci == c
        for freq in chords[c]:
            for dt in [0.996, 1.0, 1.004]:
                f = freq * 0.5 * dt
                wave = np.zeros(n_samples, dtype=np.float64)
                for h in range(1, 6):
                    if f * h > sr / 2: break
                    wave += ((-1) ** (h + 1)) * np.sin(2 * np.pi * f * h * t) / h
                pad[mask] += (wave * 0.025)[mask]
    # Heavy low-pass (lo-fi warmth)
    win = max(2, int(sr / 500))
    pad = np.convolve(pad, np.ones(win) / win, mode='same')
    pad *= sc * 0.7 + 0.3
    out += pad

    # 3. Sub bass
    bf = np.array([bass_f[c] for c in ci])
    phase = np.cumsum(2 * np.pi * bf / sr)
    sub = np.sin(phase) * 0.15 * sc
    out += sub

    # 4. Lo-fi drums (kick + hihat from synthesis)
    kick_env = np.exp(-((t % beat) / beat) * 12.0)
    kick = np.sin(2 * np.pi * 55 * t + 6.0 * kick_env) * kick_env * 0.12
    out += kick

    # Hi-hat (filtered noise on off-beats)
    hh_phase = ((t + beat * 0.5) % beat) / beat
    hh_env = np.exp(-hh_phase * 20.0)
    hh_noise = np.random.RandomState(42).randn(n_samples) * 0.04
    hh_win = max(2, int(sr / 6000))
    hh_noise = np.convolve(hh_noise, np.ones(hh_win) / hh_win, mode='same')
    out += hh_noise * hh_env

    # 5. Vinyl crackle (lo-fi texture)
    crackle = np.random.RandomState(99).randn(n_samples) * 0.008
    crackle_win = max(2, int(sr / 2000))
    crackle = np.convolve(crackle, np.ones(crackle_win) / crackle_win, mode='same')
    out += crackle

    # 6. Tension riser (subtle pitch sweep at end)
    riser_start = int(n_samples * 0.7)
    riser = np.zeros(n_samples, dtype=np.float64)
    riser_len = n_samples - riser_start
    riser_t = np.linspace(0, 1, riser_len)
    riser_freq = np.linspace(200, 800, riser_len)
    riser[riser_start:] = np.sin(2 * np.pi * np.cumsum(riser_freq) / sr) * riser_t * 0.04
    riser_noise = np.random.RandomState(77).randn(riser_len) * 0.02
    riser_noise_filt = np.convolve(riser_noise, np.ones(max(2, int(sr/3000))) / max(2, int(sr/3000)), mode='same')
    riser[riser_start:] += riser_noise_filt * riser_t * 0.5
    out += riser

    return out


# ═══════════════════════════════════════
# PHASE 2: Corporate Tech / Future Bass (12-60s)
# Major key, 110 BPM, bright, uplifting
# ═══════════════════════════════════════

def gen_phase2(n_samples, sr=SAMPLE_RATE):
    bpm = 110
    beat = 60.0 / bpm
    dur = n_samples / sr
    t = np.linspace(0, dur, n_samples, dtype=np.float64)
    out = np.zeros(n_samples, dtype=np.float64)

    # Bbmaj7 → Gm7 → Ebmaj7 → F (uplifting loop)
    bar = beat * 4
    chords = [
        [233.08, 293.66, 349.23, 440.0],  # Bbmaj7
        [196.0, 233.08, 293.66, 349.23],   # Gm7
        [155.56, 196.0, 233.08, 293.66],   # Ebmaj7
        [174.61, 220.0, 261.63, 329.63],   # F
    ]
    bass_f = [58.27, 49.0, 77.78, 87.31]
    loop = bar * 4
    ci = np.clip(((t % loop) / bar).astype(int), 0, 3)

    # Sidechain
    bp = (t % beat) / beat
    sc = np.clip(bp * 2.5, 0, 1) ** 1.5

    # 1. Bright pad (clean, warm)
    pad = np.zeros(n_samples, dtype=np.float64)
    for c in range(4):
        mask = ci == c
        for freq in chords[c]:
            for dt in [0.999, 1.0, 1.001]:
                f = freq * 0.5 * dt
                wave = np.zeros(n_samples, dtype=np.float64)
                for h in range(1, 10):
                    if f * h > sr / 2: break
                    wave += ((-1) ** (h + 1)) * np.sin(2 * np.pi * f * h * t) / h
                pad[mask] += (wave * 0.018)[mask]
    win = max(2, int(sr / 1200))
    pad = np.convolve(pad, np.ones(win) / win, mode='same')
    # Breathing modulation
    pad *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * t))
    pad *= (0.4 + 0.6 * sc)
    out += pad

    # 2. Sub bass
    bf = np.array([bass_f[c] for c in ci])
    phase = np.cumsum(2 * np.pi * bf / sr)
    sub = np.sin(phase) * 0.12 * sc
    out += sub

    # 3. Arpeggio (characteristic Future Bass)
    arp_pattern = [0, 2, 3, 1, 3, 2, 0, 1]
    note_dur = 0.2
    arp = np.zeros(n_samples, dtype=np.float64)
    for bar_start in np.arange(0, dur, bar):
        lp = bar_start % loop
        c = min(int(lp / bar), 3)
        freqs = chords[c]
        for step, ni in enumerate(arp_pattern):
            t_hit = bar_start + step * (beat / 2)
            pos = int(t_hit * sr)
            n = int(sr * note_dur)
            if pos + n > n_samples: break
            freq = freqs[ni % len(freqs)] * 2
            tt = np.linspace(0, note_dur, n, dtype=np.float64)
            env = np.exp(-tt * 5.0)
            att = max(1, int(sr * 0.003))
            env[:att] *= np.linspace(0, 1, att)
            note = np.sin(2 * np.pi * freq * tt) * env * 0.07
            # Add shimmer
            note += np.sin(2 * np.pi * freq * 2.003 * tt) * env * 0.02
            end = min(pos + n, n_samples)
            ln = end - pos
            arp[pos:end] += note[:ln]
    # Echo
    echo_d = int(beat * 0.75 * sr)
    if echo_d < n_samples:
        echo = np.zeros(n_samples, dtype=np.float64)
        echo[echo_d:] += arp[:-echo_d] * 0.3
        if echo_d * 2 < n_samples:
            echo[echo_d * 2:] += arp[:-echo_d * 2] * 0.12
        arp += echo
    arp *= (0.5 + 0.5 * sc)
    out += arp

    # 4. Light kick
    kick_env = np.exp(-((t % beat) / beat) * 10.0)
    kick = np.sin(2 * np.pi * 50 * t + 5.0 * kick_env) * kick_env * 0.06
    out += kick

    # 5. High shimmer (sparkle)
    shimmer = np.zeros(n_samples, dtype=np.float64)
    for c in range(4):
        mask = ci == c
        freq = chords[c][-1] * 4
        if freq < sr / 2:
            sh = np.sin(2 * np.pi * freq * t) * 0.012
            sh += np.sin(2 * np.pi * freq * 1.005 * t) * 0.006
            shimmer[mask] = sh[mask]
    shimmer *= (0.3 + 0.7 * np.sin(2 * np.pi * 0.15 * t))
    shimmer *= sc
    out += shimmer

    # 6. Clap on beats 2 & 4
    half_beat = beat / 2
    clap_phase = ((t + beat) % (beat * 2)) / (beat * 2)
    clap_hit = clap_phase < 0.02
    clap = np.random.RandomState(55).randn(n_samples) * 0.025
    clap_win = max(2, int(sr / 4000))
    clap = np.convolve(clap, np.ones(clap_win) / clap_win, mode='same')
    clap_env = np.exp(-((t % (beat * 2)) / (beat * 2)) * 15.0)
    # Only on beat 2 position
    beat2_mask = ((t % (beat * 2)) / beat) > 0.9
    beat2_mask &= ((t % (beat * 2)) / beat) < 1.15
    clap *= clap_env * 0.5
    out += clap * 0.3

    return out


# ═══════════════════════════════════════
# MIX TWO PHASES
# ═══════════════════════════════════════

def main():
    print("[*] Generating two-phase BGM for TimeMaster AI...")

    # Phase boundaries
    phase1_end = 12.0   # seconds
    xfade_dur = 1.5     # crossfade duration
    xfade_start = phase1_end - xfade_dur / 2  # 11.25s
    xfade_end = phase1_end + xfade_dur / 2    # 12.75s

    # Generate both phases at full duration
    print("[*] Phase 1: Lo-fi Hip Hop (Am, 120 BPM, minor)...")
    p1 = gen_phase1(TOTAL_SAMPLES)

    print("[*] Phase 2: Corporate Tech (Bb, 110 BPM, major)...")
    p2 = gen_phase2(TOTAL_SAMPLES)

    # Crossfade mix
    print(f"[*] Crossfading at {phase1_end}s (±{xfade_dur/2}s)...")
    mix = np.zeros(TOTAL_SAMPLES, dtype=np.float64)
    t = np.linspace(0, DURATION, TOTAL_SAMPLES)

    # Before crossfade: 100% phase 1
    before = t < xfade_start
    mix[before] = p1[before]

    # During crossfade: smooth blend
    during = (t >= xfade_start) & (t < xfade_end)
    fade = (t[during] - xfade_start) / xfade_dur  # 0→1
    fade = fade * fade * (3 - 2 * fade)  # smoothstep
    mix[during] = p1[during] * (1 - fade) + p2[during] * fade

    # After crossfade: 100% phase 2
    after = t >= xfade_end
    mix[after] = p2[after]

    # Global fades
    fade_in = int(SAMPLE_RATE * 1.5)
    fade_out = int(SAMPLE_RATE * 3.0)
    if fade_in > 0:
        mix[:fade_in] *= np.linspace(0, 1, fade_in) ** 1.5
    if fade_out > 0:
        mix[-fade_out:] *= np.linspace(1, 0, fade_out) ** 2.0

    # Normalize
    peak = np.max(np.abs(mix))
    if peak > 0:
        mix *= 0.88 / peak

    # Save
    out_path = "/Users/quoc01/VIdeo_AI/ai_time_app/assets/bgm.wav"
    sf.write(out_path, mix.astype(np.float32), SAMPLE_RATE)
    print(f"[+] BGM saved: {out_path}")
    print(f"    Duration: {DURATION}s | Phase 1: Lo-fi 120BPM | Phase 2: Tech 110BPM")
    print(f"    Crossfade at {phase1_end}s | Fade in: 1.5s | Fade out: 3s")


if __name__ == "__main__":
    main()
