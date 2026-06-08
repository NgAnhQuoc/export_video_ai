# Visual Assets Pipeline — Image Generation for Video

## Workflow

Before writing HTML, generate all visual assets from the screenplay's scene descriptions.

```
Screenplay JSON
  → Extract visual descriptions per scene
  → Generate images via generate_image tool
  → Save to assets/ directory
  → Wire into HTML composition as <img> with Ken Burns + effects
```

## Step 1: Extract Visual Direction from Screenplay

Each scene in the screenplay has `visual.description` and optionally `visual.visual_assets`:

```json
"visual": {
  "description": "Close-up Messi's face, tears, dramatic stadium lighting",
  "visual_assets": {
    "type": "ai_generated",
    "prompt": "Cinematic close-up portrait of a soccer player with tears of joy, dramatic stadium lighting from above, blue and white jersey, golden confetti, shallow depth of field, sports photography style, 4K",
    "style": "photorealistic cinematic",
    "aspect_ratio": "9:16",
    "treatment": "ken_burns_slow_zoom"
  }
}
```

## Step 2: Generate Images

Use the `generate_image` tool for each scene that needs an illustration:

### Prompt Engineering for Video Assets

**Consistency rules** (apply to ALL images in one video):

1. **Same art style**: Pick ONE style and use it for every image
   - `photorealistic cinematic` — documentary, sports, brand stories
   - `digital illustration, clean lines` — explainer, tutorial
   - `watercolor painterly` — emotional, artistic
   - `minimalist flat design` — corporate, tech
   - `3D render, studio lighting` — product, luxury

2. **Aspect ratio matches video**:
   - 9:16 video → generate 9:16 portrait images
   - 16:9 video → generate 16:9 landscape images
   - Images should be slightly larger than needed for Ken Burns cropping

3. **Composition for text overlay**:
   - Include negative space (top/bottom/sides) for text placement
   - Avoid busy areas where text will appear
   - Use rule of thirds for subject placement

4. **Color consistency**:
   - Match the screenplay's `color_grading` per scene
   - Cool scenes → cool color palette in prompt
   - Warm scenes → warm golden tones in prompt
   - Include specific color hex codes when possible

5. **Lighting consistency**:
   - All images should have the same lighting direction
   - Match the emotional arc: dark → bright as video progresses

### Prompt Template

```
[Subject/Action], [Art style], [Lighting], [Color palette], [Composition detail], [Quality keywords]
```

Example:
```
"Lionel Messi lifting the World Cup trophy, cinematic sports photography, 
golden hour backlight, warm gold and blue tones, centered composition with 
confetti, shallow depth of field, 4K UHD, dramatic"
```

### Negative prompt patterns (when applicable)
```
"text, watermark, logo, blurry, low quality, cartoon (for photorealistic), 
extra fingers, distorted face"
```

## Step 3: Wire Images into Composition

### Image with Ken Burns (Cinematic Pan)

Every image MUST have motion. Never show a static image.

```html
<!-- Parent handles entrance, child handles Ken Burns -->
<div class="img-wrap" style="overflow:hidden; border-radius:12px;">
  <img class="img-hero" src="assets/scene-01.png"
       style="width:100%; height:100%; object-fit:cover;" />
</div>
<script>
  // Entrance on parent
  tl.from(".img-wrap", { y: 50, opacity: 0, duration: 0.6, ease: "power2.out" }, 0);
  // Ken Burns on child (slow zoom + drift)
  tl.fromTo(".img-hero",
    { scale: 1.0, x: 0, y: 0 },
    { scale: 1.06, x: -15, y: -10, duration: 5, ease: "none" }, 0);
</script>
```

### Image with Parallax Layers

```html
<!-- Background layer (slow) -->
<img class="bg-layer" src="assets/bg-stadium.png" />
<!-- Foreground element (faster) -->
<img class="fg-layer" src="assets/fg-player.png" />
<script>
  tl.to(".bg-layer", { y: -30, duration: 5, ease: "none" }, 0);
  tl.to(".fg-layer", { y: -80, duration: 5, ease: "none" }, 0);
</script>
```

### Image with Reveal Animation

```html
<div class="reveal-container" style="clip-path: inset(0 100% 0 0);">
  <img src="assets/scene-hero.png" style="width:100%;height:100%;object-fit:cover;" />
</div>
<script>
  tl.to(".reveal-container", { clipPath: "inset(0 0% 0 0)", duration: 0.8, ease: "power3.inOut" }, 0.5);
</script>
```

### Image with Color Grade per Scene

```css
/* Cold scene (pain, past) */
.scene-cold img { filter: saturate(0.3) contrast(1.2) brightness(0.8); }

/* Warm scene (hope, victory) */  
.scene-warm img { filter: saturate(1.3) contrast(1.1) sepia(0.15); }

/* Golden scene (glory, climax) */
.scene-gold img { filter: saturate(1.4) contrast(1.0) brightness(1.1) sepia(0.2); }
```

## Step 4: When to Generate vs Skip

| Content Type | Generate Image? | Alternative |
|-------------|----------------|-------------|
| Abstract/conceptual | ✅ YES | — |
| Real people/events | ✅ YES (artistic interpretation) | Reference photos as style guide |
| Product mockups | ✅ YES | — |
| Text-only scenes | ❌ NO | Use typography + VFX from vfx-library |
| Data/statistics | ❌ NO | Use animated charts/counters |
| Simple icons | ❌ NO | Use CSS shapes or SVG |

## Integration Checklist

- [ ] Every scene with `visual_assets.type = "ai_generated"` has a generated image
- [ ] All images use the same art style
- [ ] All images match the video's aspect ratio
- [ ] Every image has motion treatment (Ken Burns, reveal, parallax)
- [ ] Color grading CSS matches screenplay `color_grading` per scene
- [ ] Images saved to `assets/[project-name]/` directory
- [ ] No raw/static images in the composition
