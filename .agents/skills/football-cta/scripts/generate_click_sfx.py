#!/usr/bin/env python3
"""Generate a punchy click SFX for the CTA FOLLOW button."""
import numpy as np
import soundfile as sf
import sys
import os

output = sys.argv[1] if len(sys.argv) > 1 else "click.wav"

sr = 24000
duration = 0.12
t = np.linspace(0, duration, int(sr * duration))

# Sharp POP
pop = np.sin(2 * np.pi * 1000 * t) * np.exp(-t * 60) * 0.8
# Low thud
thud = np.sin(2 * np.pi * 200 * t) * np.exp(-t * 40) * 0.4
# Noise crack
crack = np.random.randn(len(t)) * np.exp(-t * 150) * 0.3

click = np.clip(pop + thud + crack, -0.85, 0.85)
click = click / np.max(np.abs(click)) * 0.85

sf.write(output, click.astype(np.float32), sr)
print(f"[+] Click SFX: {output} ({duration*1000:.0f}ms)")
