# VFX Library — Ready-to-Use Visual Effects

Drop-in VFX patterns for HyperFrames compositions. Each effect includes HTML + CSS + GSAP code that you copy and adapt.

**Usage:** Pick 2-3 effects per scene based on the emotional beat. Don't overload — effects serve the story, not the other way around.

---

## 1. Particle Systems (Canvas 2D)

### Confetti Burst

For celebration, victory, achievement moments.

```html
<canvas id="confetti-canvas" width="1080" height="1920"
  style="position:absolute;top:0;left:0;pointer-events:none;z-index:50;"></canvas>
<script>
  var cc = document.getElementById("confetti-canvas");
  var ctx = cc.getContext("2d");
  var COLORS = ["#f5c542","#75aadb","#ffffff","#ffeaa7","#e74c3c"];
  var PARTICLES = [];
  
  // Deterministic PRNG for render consistency
  var seed = 42;
  function rng() { seed = (seed * 16807 + 0) % 2147483647; return seed / 2147483647; }
  
  // Create particles
  for (var i = 0; i < 80; i++) {
    PARTICLES.push({
      x: rng() * 1080,
      y: -rng() * 400,
      w: 4 + rng() * 8,
      h: 12 + rng() * 16,
      color: COLORS[Math.floor(rng() * COLORS.length)],
      speedY: 200 + rng() * 400,
      speedX: (rng() - 0.5) * 100,
      rotation: rng() * 360,
      rotSpeed: (rng() - 0.5) * 200,
    });
  }
  
  function drawConfetti(t) {
    ctx.clearRect(0, 0, 1080, 1920);
    PARTICLES.forEach(function(p) {
      var py = p.y + p.speedY * t;
      var px = p.x + p.speedX * t + Math.sin(t * 2 + p.rotation) * 20;
      var rot = (p.rotation + p.rotSpeed * t) * Math.PI / 180;
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(rot);
      ctx.fillStyle = p.color;
      ctx.fillRect(-p.w/2, -p.h/2, p.w, p.h);
      ctx.restore();
    });
  }
  
  var confProxy = { time: 0 };
  tl.to(confProxy, {
    time: 5, duration: 5, ease: "none",
    onUpdate: function() { drawConfetti(confProxy.time); }
  }, CONFETTI_START_TIME);
</script>
```

### Sparkle Rain

For magical, golden, luxury moments.

```html
<canvas id="sparkle-canvas" width="1080" height="1920"
  style="position:absolute;top:0;left:0;pointer-events:none;z-index:40;"></canvas>
<script>
  var sc = document.getElementById("sparkle-canvas");
  var sctx = sc.getContext("2d");
  var SPARKLES = [];
  var sseed = 137;
  function srng() { sseed = (sseed * 16807) % 2147483647; return sseed / 2147483647; }
  
  for (var i = 0; i < 40; i++) {
    SPARKLES.push({
      x: srng() * 1080,
      y: srng() * 1920,
      size: 1.5 + srng() * 3,
      speed: 0.5 + srng() * 1.5,
      phase: srng() * Math.PI * 2,
    });
  }
  
  function drawSparkles(t) {
    sctx.clearRect(0, 0, 1080, 1920);
    SPARKLES.forEach(function(s) {
      var alpha = 0.3 + 0.7 * Math.abs(Math.sin(t * s.speed + s.phase));
      var y = (s.y + t * 40 * s.speed) % 1960 - 20;
      sctx.beginPath();
      sctx.arc(s.x, y, s.size * alpha, 0, Math.PI * 2);
      sctx.fillStyle = "rgba(245, 197, 66, " + alpha * 0.6 + ")";
      sctx.fill();
      // Cross sparkle lines
      sctx.strokeStyle = "rgba(255, 234, 167, " + alpha * 0.3 + ")";
      sctx.lineWidth = 0.5;
      sctx.beginPath();
      sctx.moveTo(s.x - s.size * 3, y);
      sctx.lineTo(s.x + s.size * 3, y);
      sctx.stroke();
      sctx.beginPath();
      sctx.moveTo(s.x, y - s.size * 3);
      sctx.lineTo(s.x, y + s.size * 3);
      sctx.stroke();
    });
  }
  
  var sparkProxy = { time: 0 };
  tl.to(sparkProxy, {
    time: 6, duration: 6, ease: "none",
    onUpdate: function() { drawSparkles(sparkProxy.time); }
  }, SPARKLE_START_TIME);
</script>
```

---

## 2. Light Effects (CSS + GSAP)

### Lens Flare

For dramatic reveals, hero moments, cinematic transitions.

```html
<!-- Lens flare element — position absolute, z-index above content -->
<div id="lens-flare" style="
  position: absolute;
  width: 800px; height: 800px;
  top: 30%; left: 50%;
  transform: translate(-50%, -50%);
  background: radial-gradient(circle,
    rgba(255,255,255,0.4) 0%,
    rgba(245,197,66,0.2) 20%,
    rgba(245,197,66,0.05) 50%,
    rgba(245,197,66,0) 70%);
  pointer-events: none;
  opacity: 0;
  z-index: 60;
" data-layout-ignore></div>
<script>
  tl.fromTo("#lens-flare",
    { opacity: 0, scale: 0.3, x: -200 },
    { opacity: 0.8, scale: 1.2, x: 100, duration: 0.6, ease: "power2.out" }, FLARE_TIME);
  tl.to("#lens-flare",
    { opacity: 0, scale: 1.5, duration: 1, ease: "power1.in" }, FLARE_TIME + 0.8);
</script>
```

### Bokeh Background

For dreamy, intimate, emotional scenes.

```html
<div id="bokeh-field" style="position:absolute;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:5;" data-layout-ignore>
  <div class="bokeh-dot" style="width:120px;height:120px;top:15%;left:20%;background:radial-gradient(circle,rgba(245,197,66,0.15)0%,rgba(245,197,66,0)70%);position:absolute;border-radius:50%;"></div>
  <div class="bokeh-dot" style="width:200px;height:200px;top:60%;left:70%;background:radial-gradient(circle,rgba(117,170,219,0.12)0%,rgba(117,170,219,0)70%);position:absolute;border-radius:50%;"></div>
  <div class="bokeh-dot" style="width:80px;height:80px;top:40%;left:85%;background:radial-gradient(circle,rgba(255,234,167,0.2)0%,rgba(255,234,167,0)70%);position:absolute;border-radius:50%;"></div>
  <div class="bokeh-dot" style="width:150px;height:150px;top:80%;left:35%;background:radial-gradient(circle,rgba(200,148,30,0.1)0%,rgba(200,148,30,0)70%);position:absolute;border-radius:50%;"></div>
</div>
<script>
  // Bokeh dots drift and pulse
  tl.to(".bokeh-dot", {
    y: "-=40", x: "+=20", scale: 1.1,
    duration: 6, ease: "sine.inOut",
    stagger: { each: 0.5, repeat: -1, yoyo: true }
  }, 0);
</script>
```

### God Rays

For epic, divine, triumphant moments.

```html
<div id="god-rays" style="
  position: absolute;
  top: -20%; left: 50%;
  width: 200%; height: 120%;
  transform: translateX(-50%);
  background: repeating-conic-gradient(
    from 0deg at 50% 0%,
    rgba(245,197,66,0.08) 0deg 3deg,
    rgba(245,197,66,0) 3deg 12deg
  );
  pointer-events: none;
  opacity: 0;
  z-index: 8;
" data-layout-ignore></div>
<script>
  tl.fromTo("#god-rays",
    { opacity: 0, rotation: -5 },
    { opacity: 0.6, rotation: 5, duration: 4, ease: "sine.inOut" }, RAYS_TIME);
</script>
```

---

## 3. Glitch & Distortion (CSS)

### RGB Split

For tension, digital, tech aesthetic.

```html
<div id="glitch-container" style="position:relative;">
  <!-- Original -->
  <div class="glitch-base">CONTENT</div>
  <!-- Red channel -->
  <div class="glitch-r" style="position:absolute;top:0;left:0;color:red;mix-blend-mode:screen;opacity:0.35;">CONTENT</div>
  <!-- Blue channel -->
  <div class="glitch-b" style="position:absolute;top:0;left:0;color:cyan;mix-blend-mode:screen;opacity:0.35;">CONTENT</div>
</div>
<script>
  // Quick glitch burst
  tl.to(".glitch-r", { x: 8, y: -3, duration: 0.05, ease: "steps(2)" }, GLITCH_TIME);
  tl.to(".glitch-b", { x: -6, y: 2, duration: 0.05, ease: "steps(2)" }, GLITCH_TIME);
  tl.to(".glitch-r", { x: -4, y: 1, duration: 0.04, ease: "steps(3)" }, GLITCH_TIME + 0.05);
  tl.to(".glitch-b", { x: 5, y: -2, duration: 0.04, ease: "steps(3)" }, GLITCH_TIME + 0.05);
  tl.set(".glitch-r", { x: 0, y: 0 }, GLITCH_TIME + 0.12);
  tl.set(".glitch-b", { x: 0, y: 0 }, GLITCH_TIME + 0.12);
</script>
```

### Scan Lines

Static overlay for retro/analog/VHS feel.

```css
.scan-lines {
  position: absolute;
  top: 0; left: 0;
  width: 100%; height: 100%;
  background: repeating-linear-gradient(
    0deg,
    rgba(0,0,0,0) 0px,
    rgba(0,0,0,0) 2px,
    rgba(0,0,0,0.06) 2px,
    rgba(0,0,0,0.06) 4px
  );
  pointer-events: none;
  z-index: 95;
}
```

---

## 4. Text Effects (GSAP)

### Neon Glow Pulse

For emphasis, key statements, brand names.

```html
<div id="neon-text" style="
  font-size: 72px; font-weight: 900; color: #f5c542;
  text-shadow: 0 0 20px rgba(245,197,66,0.5);
">CHAMPIONS</div>
<script>
  tl.fromTo("#neon-text",
    { textShadow: "0 0 20px rgba(245,197,66,0.3), 0 0 40px rgba(245,197,66,0.1)" },
    { textShadow: "0 0 40px rgba(245,197,66,0.8), 0 0 80px rgba(245,197,66,0.4), 0 0 120px rgba(245,197,66,0.2)",
      duration: 0.8, ease: "sine.inOut", repeat: 2, yoyo: true }, NEON_TIME);
</script>
```

### Scramble Text Reveal

For tech, mysterious, data-driven moments.

```html
<div id="scramble-text" style="font-family:monospace;font-size:48px;letter-spacing:4px;"></div>
<script>
  var CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%";
  var TARGET = "ARGENTINA";
  var el = document.getElementById("scramble-text");
  var scrSeed = 99;
  function scrRng() { scrSeed = (scrSeed * 16807) % 2147483647; return scrSeed / 2147483647; }
  
  // Scramble animation via proxy
  var scrProxy = { progress: 0 };
  tl.to(scrProxy, {
    progress: 1, duration: 0.8, ease: "power2.out",
    onUpdate: function() {
      var result = "";
      for (var i = 0; i < TARGET.length; i++) {
        if (i / TARGET.length < scrProxy.progress) {
          result += TARGET[i];
        } else {
          result += CHARS[Math.floor(scrRng() * CHARS.length)];
        }
      }
      el.textContent = result;
    }
  }, SCRAMBLE_TIME);
</script>
```

---

## 5. Cinematic Effects

### Animated Letterbox Bars

For cinematic widescreen feel in vertical video.

```html
<div id="letterbox-top" style="
  position:absolute;top:0;left:0;width:100%;height:120px;
  background:#000;z-index:80;transform:translateY(-120px);
" data-layout-ignore></div>
<div id="letterbox-bot" style="
  position:absolute;bottom:0;left:0;width:100%;height:120px;
  background:#000;z-index:80;transform:translateY(120px);
" data-layout-ignore></div>
<script>
  // Bars slide in for cinematic moment
  tl.to("#letterbox-top", { y: 0, duration: 0.5, ease: "power3.out" }, BARS_IN_TIME);
  tl.to("#letterbox-bot", { y: 0, duration: 0.5, ease: "power3.out" }, BARS_IN_TIME);
  // Bars slide out
  tl.to("#letterbox-top", { y: -120, duration: 0.4, ease: "power2.in" }, BARS_OUT_TIME);
  tl.to("#letterbox-bot", { y: 120, duration: 0.4, ease: "power2.in" }, BARS_OUT_TIME);
</script>
```

### Color Flash (Emotional Punctuation)

For victory, impact, climax moments.

```html
<div id="color-flash" style="
  position:absolute;top:0;left:0;width:100%;height:100%;
  background:rgba(245,197,66,0.9);
  opacity:0;pointer-events:none;z-index:70;
" data-layout-ignore></div>
<script>
  // Quick golden flash
  tl.to("#color-flash", { opacity: 0.8, duration: 0.08, ease: "power4.in" }, FLASH_TIME);
  tl.to("#color-flash", { opacity: 0, duration: 0.5, ease: "power2.out" }, FLASH_TIME + 0.1);
</script>
```

### Animated Film Grain

For cinematic texture — changes every frame for organic feel.

```html
<svg id="grain-svg" style="position:absolute;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:98;opacity:0.15;" data-layout-ignore>
  <filter id="grain-filter">
    <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="4" seed="0" stitchTiles="stitch"/>
  </filter>
  <rect width="100%" height="100%" filter="url(#grain-filter)" opacity="0.5"/>
</svg>
<script>
  // Animate grain seed for organic texture change
  var grainProxy = { seed: 0 };
  tl.to(grainProxy, {
    seed: 100, duration: 33, ease: "none",
    onUpdate: function() {
      var turb = document.querySelector("#grain-filter feTurbulence");
      if (turb) turb.setAttribute("seed", Math.floor(grainProxy.seed));
    }
  }, 0);
</script>
```

---

## Effect Selection by Emotion

| Emotional Beat | Primary VFX | Accent VFX | Avoid |
|---------------|------------|-----------|-------|
| **Pain/Loss** | Scan lines, desaturation | Subtle grain | Sparkles, warm glows |
| **Hope** | Bokeh, subtle lens flare | Warm glow | Glitch, distortion |
| **Tension** | RGB split, quick flash | Scan lines | God rays, confetti |
| **Climax/Victory** | Confetti burst, golden flash | God rays, lens flare | Subtle effects |
| **Sacred/Emotional** | Sparkle rain, bokeh | Animated grain | Glitch, harsh effects |
| **Closing** | Fade, particle dissolve | Soft glow | High-energy effects |

## Rules

1. **Never use more than 3 VFX per scene.** Effects compete for attention.
2. **All canvas effects use deterministic PRNG.** Required for render consistency.
3. **All animations attach to `tl`, never standalone `gsap.to()`.** Required for seekable preview.
4. **Mark all VFX elements with `data-layout-ignore`.** Prevents layout interference.
5. **VFX z-index order**: Content (1-50) < VFX overlays (51-80) < Grain/vignette (90-100).
