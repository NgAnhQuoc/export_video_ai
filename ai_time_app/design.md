---
name: TimeMaster AI Promo
format: 9:16 (1080×1920)
duration: 60s
platform: TikTok / Shorts

colors:
  # Phase 1: Stress / Cold (scenes 1-2)
  bg-cold: "#0D1B2A"
  surface-cold: "#1B263B"
  fg-cold: "#E0E1DD"
  accent-danger: "#E71D36"

  # Phase 2: Solution / Warm (scenes 3-6)
  bg-warm: "#0a1628"
  fg-warm: "#F0F4FF"
  accent-primary: "#00D4FF"
  accent-secondary: "#7c3aed"
  accent-success: "#06D6A0"
  accent-cta: "#FF5E5B"

typography:
  headline:
    fontFamily: Space Grotesk
    fontWeight: 900
    fontSize: 88px
    letterSpacing: -0.02em
    textTransform: uppercase
  body:
    fontFamily: Bitter
    fontWeight: 400
    fontSize: 36px
    lineHeight: 1.5
  data:
    fontFamily: JetBrains Mono
    fontWeight: 400
    fontSize: 28px
    fontVariantNumeric: tabular-nums

rounded:
  sm: 12px
  md: 20px
  lg: 32px

motion:
  energy: high
  easing:
    entry-slam: "expo.out"
    entry-slide: "power3.out"
    entry-float: "back.out(1.4)"
    exit: "power3.in"
    ambient: "sine.inOut"
  duration:
    entrance: 0.3-0.6
    hold: varies
    transition: 0.3-0.5
  atmosphere:
    - radial-glow
    - scan-lines
    - grid-pattern
    - particle-dots
  primary-transition: blur-crossfade
  accent-transitions:
    - zoom-through
    - vertical-push
    - color-dip
---

## Overview

A 60-second vertical video (9:16) introducing an AI time management app. The video opens with a stressful, cold-toned first act (scenes 1-2) that transitions dramatically into a bright, empowering second act (scenes 3-6).

## Colors

Two-phase palette. Scenes 1-2 use cold navy/grey tones with red danger accents (deadline stress). Scene 3 marks the pivot — cyan and purple (AI/technology) flood in. Scenes 4-6 carry the warm tech palette with green success accents.

Neutrals are tinted toward blue (cold phase) and blue-purple (warm phase). No dead grays.

## Typography

- **Space Grotesk** (900) — headlines. Industrial geometric sans with strong Vietnamese diacritics support. Bold, direct, tech-forward.
- **Bitter** (400) — body/subtitle. Modern serif that contrasts the geometric headline sans. Warm, readable, human.
- **JetBrains Mono** (400) — data labels, counters, technical details. Monospace for precision and tech credibility.

Cross-category pairing: sans (headline) + serif (body) + mono (data). Each serves a different communicative register.

## Do's and Don'ts

**Do:**
- Use radial glows tinted to the scene's accent color
- Keep all text within the safe area (100px top, 200px bottom, 40px sides)
- Vary entrance directions per scene
- Add 2-4 decorative elements per scene with ambient motion

**Don't:**
- Use gradient text (background-clip: text)
- Use plain cyan-on-dark as the only visual treatment
- Use identical card layouts across scenes
- Place critical text in bottom 200px (TikTok UI overlap zone)
