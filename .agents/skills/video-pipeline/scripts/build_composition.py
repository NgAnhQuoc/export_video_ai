#!/usr/bin/env python3
"""Build HyperFrames HTML composition from screenplay + scene timings.

Usage:
    python build_composition.py \\
        --screenplay film_script/<project>.json \\
        --timings assets/<project>/scene_timings.json \\
        --assets-dir assets/<project>/ \\
        --output <project>/index.html \\
        [--project-name <name>] [--with-cta football]
"""
import json
import argparse
import os
import html
import math

def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def generate_scene_html(scene, scene_timing, project_name, scene_idx):
    """Generate HTML for a single scene."""
    sid = scene.get('scene_id', f'SC{scene_idx:02d}')
    sid_lower = sid.lower().replace(' ', '-')
    
    # On-screen text
    ost = scene.get('on_screen_text', {})
    title = ''
    subtitle = ''
    if isinstance(ost, dict):
        title = ost.get('content', '')
        subtitle = ost.get('subtitle', '')
    
    # Background image
    visual = scene.get('visual_direction', {})
    if isinstance(visual, dict):
        img_desc = visual.get('primary_action', sid)
    else:
        img_desc = str(visual) if visual else sid
    
    # Image filename: sc01_keyword.png
    img_name = f"{sid_lower}.png"
    img_path = f"assets/{project_name}/{img_name}"
    
    # Scene HTML
    lines = []
    lines.append(f'      <!-- {sid} -->')
    lines.append(f'      <div id="sc{scene_idx:02d}" class="sc">')
    lines.append(f'        <img class="sc-bg" id="bg{scene_idx:02d}" src="{img_path}"')
    lines.append(f'          style="object-fit:cover;width:100%;height:100%" data-layout-ignore>')
    
    if title:
        escaped_title = html.escape(title)
        lines.append(f'        <div id="t{scene_idx:02d}" style="position:absolute;bottom:30%;left:7%;right:15%;')
        lines.append(f'          text-align:center;font-family:\'Inter\',sans-serif;font-size:52px;font-weight:900;')
        lines.append(f'          color:#fff;text-shadow:0 4px 20px rgba(0,0,0,0.8);line-height:1.2;')
        lines.append(f'          opacity:0" data-layout-allow-overflow>{escaped_title}</div>')
    
    if subtitle:
        escaped_sub = html.escape(subtitle)
        lines.append(f'        <div id="st{scene_idx:02d}" style="position:absolute;bottom:24%;left:7%;right:15%;')
        lines.append(f'          text-align:center;font-family:\'Inter\',sans-serif;font-size:32px;font-weight:600;')
        lines.append(f'          color:rgba(255,255,255,0.85);text-shadow:0 2px 10px rgba(0,0,0,0.7);')
        lines.append(f'          opacity:0" data-layout-allow-overflow>{escaped_sub}</div>')
    
    lines.append(f'      </div>')
    return '\n'.join(lines)


def generate_cta_html(project_name):
    """Generate CTA section HTML (football style)."""
    return f'''      <!-- CTA FOLLOW -->
      <div id="sc-cta" class="sc" style="z-index:99" data-layout-allow-overflow>
        <img class="sc-bg" id="bg-cta" src="assets/{project_name}/cta_bg.png" data-layout-ignore>
        <div style="position:absolute;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.55)" data-layout-ignore></div>
        <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);text-align:center;width:85%" data-layout-allow-overflow>
          <img id="cta-emoji" src="assets/{project_name}/avatar.png" style="width:140px;height:140px;border-radius:50%;border:4px solid #e5b842;margin-bottom:20px;box-shadow:0 0 30px rgba(229,184,66,0.5)" data-layout-allow-overflow>
          <div id="cta-line1" style="font-family:'Inter',sans-serif;font-size:36px;font-weight:700;color:rgba(255,255,255,0.85);letter-spacing:2px;margin-bottom:8px" data-layout-allow-overflow>ĐỪNG BỎ LỠ</div>
          <div id="cta-title" style="font-family:'Inter',sans-serif;font-size:52px;font-weight:900;color:#fff;letter-spacing:3px;margin-bottom:30px;line-height:1.2;text-shadow:0 2px 10px rgba(0,0,0,0.5)" data-layout-allow-overflow>NHỮNG CÂU CHUYỆN<br>HUYỀN THOẠI TIẾP THEO</div>
          <div style="position:relative;display:flex;justify-content:center" data-layout-allow-overflow>
            <div id="cta-btn" style="white-space:nowrap;background:linear-gradient(135deg,#fe2c55,#ff4466);color:#fff;font-family:'Inter',sans-serif;font-size:42px;font-weight:900;padding:22px 80px;border-radius:50px;letter-spacing:3px;border:3px solid rgba(255,255,255,0.3);box-shadow:0 0 25px rgba(254,44,85,0.5)" data-layout-allow-overflow>FOLLOW</div>
            <div id="cta-btn-done" style="white-space:nowrap;background:linear-gradient(135deg,#25d366,#20c05c);color:#fff;font-family:'Inter',sans-serif;font-size:42px;font-weight:900;padding:22px 80px;border-radius:50px;letter-spacing:3px;border:3px solid rgba(255,255,255,0.3);position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);opacity:0;box-shadow:0 0 25px rgba(37,211,102,0.5)" data-layout-allow-overflow>Đã Follow</div>
            <div id="btn-ripple" style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);border-radius:50%;background:rgba(254,44,85,0.3);pointer-events:none" data-layout-allow-overflow></div>
          </div>
          <div id="cta-sub" style="font-family:'Inter',sans-serif;font-size:26px;color:rgba(255,255,255,0.6);margin-top:25px;letter-spacing:1px" data-layout-allow-overflow>Câu chuyện các ngôi sao bóng đá</div>
        </div>
        <svg id="cursor-arrow" width="60" height="60" viewBox="0 0 24 24" style="position:absolute;top:78%;left:75%;opacity:0;filter:drop-shadow(2px 4px 6px rgba(0,0,0,0.6))" data-layout-allow-overflow>
          <path d="M5 3l14 9-6 1 4 8-3 1-4-8-5 5z" fill="#fff"/>
        </svg>
        <svg id="cursor-hand" width="64" height="64" viewBox="0 0 24 24" style="position:absolute;top:78%;left:75%;opacity:0;filter:drop-shadow(2px 4px 6px rgba(0,0,0,0.6))" data-layout-allow-overflow>
          <path d="M7.5 3.5a1.5 1.5 0 013 0V9h1V4.5a1.5 1.5 0 013 0V9h1V5.5a1.5 1.5 0 013 0V14a7 7 0 01-7 7H12a7 7 0 01-7-7V8.5a1.5 1.5 0 013 0V9h-.5V3.5z" fill="#FFCC4D" stroke="#333" stroke-width="0.5"/>
        </svg>
      </div>'''


def generate_gsap_scene(scene_idx, timing, next_timing=None, transition_type='dissolve'):
    """Generate GSAP timeline code for a scene."""
    sid = f'sc{scene_idx:02d}'
    start = timing['start']
    end = timing['end']
    dur = end - start
    
    lines = []
    lines.append(f'      // SC{scene_idx:02d} ({start:.1f}→{end:.1f})')
    
    # Ken Burns with alternating pan directions
    scale_start = 1.0 + (scene_idx % 3) * 0.04  # Alternate scales
    scale_end = scale_start + 0.08
    # Alternate pan direction: odd=left-to-right, even=right-to-left
    x_start = -10 if scene_idx % 2 == 0 else 10
    x_end = 10 if scene_idx % 2 == 0 else -10
    lines.append(f'      kenBurns("#bg{scene_idx:02d}", {start:.1f}, {dur:.1f}, {{ s0:{scale_start}, s1:{scale_end}, x0:{x_start}, x1:{x_end} }});')
    
    # Text enter (smooth with scale)
    lines.append(f'      textIn("#t{scene_idx:02d}", {start + 0.8:.1f}, 0.5);')
    
    # Text exit
    lines.append(f'      textOut("#t{scene_idx:02d}", {end - 1.0:.1f}, 0.35);')
    
    # Transition to next scene
    if next_timing:
        next_sid = f'sc{scene_idx+1:02d}'
        t = round(end - 0.5, 1)  # Start transition 0.5s before scene ends
        if transition_type == 'dissolve':
            lines.append(f'      dissolve("#{sid}", "#{next_sid}", {t}, 0.8);')
        elif transition_type == 'zoomDissolve':
            lines.append(f'      zoomDissolve("#{sid}", "#bg{scene_idx:02d}", "#{next_sid}", "#bg{scene_idx+1:02d}", {t}, 0.9);')
        elif transition_type == 'slidePush':
            lines.append(f'      slidePush("#{sid}", "#{next_sid}", {t}, 0.7);')
        elif transition_type == 'fadeBlack':
            lines.append(f'      fadeBlack("#{sid}", "#{next_sid}", {t}, 1.0);')
        elif transition_type == 'blurDissolve':
            lines.append(f'      blurDissolve("#{sid}", "#{next_sid}", {t}, 1.0);')
    
    return '\n'.join(lines)


def generate_gsap_cta(cta_timing, click_sfx_time):
    """Generate GSAP code for CTA animation."""
    start = cta_timing['start']
    return f'''      // CTA ({start:.1f}→{cta_timing['end']:.1f})
      tl.set("#sc-cta", {{ visibility:"visible", opacity:0 }}, {start - 0.5:.1f});
      tl.to("#sc-cta", {{ opacity:1, duration:0.7, ease:"power2.inOut" }}, {start:.1f});
      gsap.set("#cta-emoji", {{ opacity:0, scale:0.3 }});
      tl.to("#cta-emoji", {{ opacity:1, scale:1, duration:0.4, ease:"back.out(1.7)" }}, {start + 0.3:.1f});
      gsap.set("#cta-line1", {{ opacity:0, y:20 }});
      tl.to("#cta-line1", {{ opacity:1, y:0, duration:0.4, ease:"power2.out" }}, {start + 0.5:.1f});
      gsap.set("#cta-title", {{ opacity:0, y:40 }});
      tl.to("#cta-title", {{ opacity:1, y:0, duration:0.5, ease:"power2.out" }}, {start + 0.5:.1f});
      gsap.set("#cta-btn", {{ opacity:0, scale:0.5 }});
      tl.to("#cta-btn", {{ opacity:1, scale:1, duration:0.4, ease:"back.out(2)" }}, {start + 0.8:.1f});
      gsap.set("#cta-sub", {{ opacity:0 }});
      tl.to("#cta-sub", {{ opacity:1, duration:0.4, ease:"sine.in" }}, {start + 1.0:.1f});
      tl.to("#cta-btn", {{ scale:1.06, duration:0.35, ease:"sine.inOut", repeat:2, yoyo:true }}, {start + 1.2:.1f});
      gsap.set("#cursor-arrow", {{ opacity:0 }});
      gsap.set("#cursor-hand", {{ opacity:0, scale:1 }});
      tl.to("#cursor-arrow", {{ opacity:1, duration:0.3, ease:"sine.in" }}, {start + 2.0:.1f});
      tl.to("#cursor-arrow", {{ top:"57%", left:"52%", duration:0.8, ease:"power2.inOut" }}, {start + 2.2:.1f});
      tl.to("#cursor-arrow", {{ opacity:0, duration:0.12 }}, {start + 3.0:.1f});
      tl.to("#cursor-hand", {{ opacity:1, duration:0.12 }}, {start + 3.0:.1f});
      tl.to("#cursor-hand", {{ rotation:8, duration:0.15, ease:"sine.inOut" }}, {start + 3.12:.2f});
      tl.to("#cursor-hand", {{ rotation:-5, duration:0.12, ease:"sine.inOut" }}, {start + 3.27:.2f});
      tl.to("#cursor-hand", {{ rotation:0, duration:0.1, ease:"sine.out" }}, {start + 3.39:.2f});
      tl.to("#cursor-hand", {{ scale:0.75, y:8, duration:0.1, ease:"power2.in" }}, {click_sfx_time:.1f});
      tl.to("#cursor-hand", {{ scale:1, y:0, duration:0.15, ease:"back.out(2)" }}, {click_sfx_time + 0.1:.1f});
      tl.to("#cta-btn", {{ scale:0.9, duration:0.1, ease:"power2.in" }}, {click_sfx_time:.1f});
      tl.to("#cta-btn", {{ opacity:0, duration:0.15 }}, {click_sfx_time + 0.1:.1f});
      tl.to("#cta-btn-done", {{ opacity:1, scale:1.1, duration:0.25, ease:"back.out(2)" }}, {click_sfx_time + 0.15:.2f});
      gsap.set("#btn-ripple", {{ width:0, height:0, opacity:0.6 }});
      tl.to("#btn-ripple", {{ width:300, height:300, opacity:0, duration:0.6, ease:"power2.out" }}, {click_sfx_time:.1f});
      tl.to("#cta-btn-done", {{ boxShadow:"0 0 60px rgba(37,211,102,0.8)", scale:1.0, duration:0.4, ease:"sine.out" }}, {click_sfx_time + 0.5:.1f});
      tl.to("#cursor-hand", {{ opacity:0, duration:0.3 }}, {click_sfx_time + 0.6:.1f});
      tl.to("#cta-btn-done", {{ scale:1.06, duration:0.35, ease:"sine.inOut", repeat:3, yoyo:true }}, {click_sfx_time + 0.8:.1f});
      tl.to("#sc-cta", {{ opacity:0, duration:0.8, ease:"sine.in" }}, {cta_timing['end'] - 1.5:.1f});'''


def build_composition(screenplay, timings_data, project_name, with_cta=True):
    """Build complete HyperFrames HTML composition."""
    scenes = screenplay.get('scenes', [])
    scene_timings = timings_data['scenes']
    voice_duration = timings_data['voice_duration']
    total_duration = timings_data['total_duration']
    
    # Separate content scenes from CTA
    content_scenes = [s for s in scene_timings if s['scene_id'] != 'CTA']
    cta_timing = next((s for s in scene_timings if s['scene_id'] == 'CTA'), None)
    
    composition_id = project_name.replace('/', '-')
    
    # Click SFX timing
    click_sfx_time = round(cta_timing['start'] + 3.6, 1) if cta_timing else total_duration - 5
    
    # Build scene HTML
    scene_html_parts = []
    for i, scene in enumerate(scenes):
        if i < len(content_scenes):
            scene_html_parts.append(generate_scene_html(scene, content_scenes[i], project_name, i + 1))
    
    # Build GSAP code
    gsap_parts = []
    # Professional transition cycle — NO white flash (softFlash)
    # Variety: dissolve (smooth), zoomDissolve (energetic), slidePush (dynamic),
    # fadeBlack (dramatic), blurDissolve (emotional/dreamlike)
    transition_cycle = ['zoomDissolve', 'dissolve', 'slidePush', 'dissolve', 'fadeBlack', 'blurDissolve']
    for i in range(len(content_scenes)):
        if i < len(scenes):
            next_t = content_scenes[i + 1] if i + 1 < len(content_scenes) else cta_timing
            trans = transition_cycle[i % len(transition_cycle)]
            gsap_parts.append(generate_gsap_scene(i + 1, content_scenes[i], next_t, trans))
    
    # CTA GSAP
    cta_gsap = ''
    cta_html = ''
    click_sfx_html = ''
    if with_cta and cta_timing:
        cta_gsap = generate_gsap_cta(cta_timing, click_sfx_time)
        cta_html = generate_cta_html(project_name)
        click_sfx_html = f'''
      <!-- Click SFX -->
      <audio id="click-sfx" src="assets/{project_name}/click.wav"
        data-start="{click_sfx_time}" data-track-index="1" data-volume="0.8"></audio>'''
    
    scenes_joined = '\n\n'.join(scene_html_parts)
    gsap_joined = '\n\n'.join(gsap_parts)
    
    # BGM fade time
    bgm_fade_start = round(cta_timing['start'] - 3, 1) if cta_timing else round(voice_duration - 5, 1)
    
    composition = f'''<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <title>{screenplay.get("title", project_name)}</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
  <style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    .sc {{ position:absolute; top:0; left:0; width:100%; height:100%; visibility:hidden; opacity:0; overflow:hidden; }}
    .sc-bg {{ position:absolute; top:0; left:0; width:100%; height:100%; object-fit:cover; will-change:transform; }}
    #sc01 {{ visibility:visible; opacity:1; }}
    /* Vignette overlay for cinematic depth */
    .sc::after {{ content:''; position:absolute; top:0; left:0; width:100%; height:100%; background:radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.4) 100%); pointer-events:none; z-index:2; }}
    /* TikTok Safe Zone: captions at 55-73% height, avoid right 15% (action buttons) */
    #captions {{ position:absolute; top:55%; left:7%; right:15%; max-height:18%; text-align:center; pointer-events:none; z-index:50; }}
  </style>
</head>
<body>
    <!-- Auto-generated by video-pipeline -->
    <div id="root" data-composition-id="{composition_id}"
      data-width="1080" data-height="1920" data-start="0" data-duration="{math.ceil(total_duration)}">

      <audio id="narration" src="assets/{project_name}/narration-loop.wav"
        data-start="0" data-track-index="0" data-volume="1"></audio>
      <div id="captions" class="clip" data-start="0" data-duration="{math.ceil(voice_duration)}"
        data-track-index="1" data-captions="assets/{project_name}/transcript.json"
        data-captions-style="minimal"></div>

{scenes_joined}

{cta_html}
{click_sfx_html}
    </div>

    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});

      // === PROFESSIONAL TRANSITION HELPERS ===

      // Ken Burns: slow zoom + subtle pan on image
      function kenBurns(sel, t, dur, opts) {{
        var s0 = opts && opts.s0 || 1.0, s1 = opts && opts.s1 || 1.15;
        var x0 = opts && opts.x0 || 0, x1 = opts && opts.x1 || 0;
        var y0 = opts && opts.y0 || 0, y1 = opts && opts.y1 || 0;
        gsap.set(sel, {{ scale: s0, x: x0, y: y0 }});
        tl.to(sel, {{ scale: s1, x: x1, y: y1, duration: dur, ease: "none" }}, t);
      }}

      // Dissolve: smooth opacity crossfade (no white/black flash)
      function dissolve(outSc, inSc, t, dur) {{
        dur = dur || 0.8;
        tl.set(inSc, {{ visibility: "visible", opacity: 0 }}, t);
        tl.to(inSc, {{ opacity: 1, duration: dur, ease: "sine.inOut" }}, t);
        tl.to(outSc, {{ opacity: 0, duration: dur, ease: "sine.inOut" }}, t);
      }}

      // Zoom dissolve: outgoing zooms in while fading, incoming scales up
      function zoomDissolve(outSc, outBg, inSc, inBg, t, dur) {{
        dur = dur || 0.9;
        tl.set(inSc, {{ visibility: "visible", opacity: 0 }}, t);
        tl.to(outBg, {{ scale: "+=0.08", duration: dur, ease: "power2.in" }}, t);
        tl.to(outSc, {{ opacity: 0, duration: dur * 0.7, ease: "power2.in" }}, t);
        gsap.set(inBg, {{ scale: 0.95 }});
        tl.to(inBg, {{ scale: 1.0, duration: dur, ease: "power2.out" }}, t);
        tl.to(inSc, {{ opacity: 1, duration: dur * 0.7, ease: "power2.out" }}, t + dur * 0.3);
      }}

      // Slide push: outgoing slides left, incoming slides from right
      function slidePush(outSc, inSc, t, dur) {{
        dur = dur || 0.7;
        tl.set(inSc, {{ visibility: "visible", opacity: 1, x: "100%" }}, t);
        tl.to(outSc, {{ x: "-30%", opacity: 0.3, duration: dur, ease: "power3.inOut" }}, t);
        tl.to(inSc, {{ x: "0%", duration: dur, ease: "power3.inOut" }}, t);
      }}

      // Fade through black: elegant dark transition (NOT white)
      function fadeBlack(outSc, inSc, t, dur) {{
        dur = dur || 1.0;
        tl.set(inSc, {{ visibility: "visible", opacity: 0 }}, t);
        tl.to(outSc, {{ opacity: 0, duration: dur * 0.5, ease: "power2.in" }}, t);
        tl.to(inSc, {{ opacity: 1, duration: dur * 0.5, ease: "power2.out" }}, t + dur * 0.5);
      }}

      // Blur dissolve: outgoing blurs out, incoming sharpens in
      function blurDissolve(outSc, inSc, t, dur) {{
        dur = dur || 1.0;
        tl.set(inSc, {{ visibility: "visible", opacity: 0, filter: "blur(8px)" }}, t);
        tl.to(outSc, {{ filter: "blur(6px)", opacity: 0, duration: dur * 0.6, ease: "power2.in" }}, t);
        tl.to(inSc, {{ filter: "blur(0px)", opacity: 1, duration: dur * 0.7, ease: "power2.out" }}, t + dur * 0.3);
      }}

      // Text animations with scale for premium feel
      function textIn(sel, t, dur) {{
        gsap.set(sel, {{ y: 40, opacity: 0, scale: 0.92 }});
        tl.to(sel, {{ y: 0, opacity: 1, scale: 1, duration: dur || 0.5, ease: "power3.out" }}, t);
      }}
      function textOut(sel, t, dur) {{
        tl.to(sel, {{ y: -20, opacity: 0, duration: dur || 0.35, ease: "power2.in" }}, t);
      }}

      // === TIMELINE ===
{gsap_joined}

{cta_gsap}

      window.__timelines["{composition_id}"] = tl;
    </script>
</body>
</html>'''
    
    return composition


def main():
    parser = argparse.ArgumentParser(description='Build HyperFrames HTML composition')
    parser.add_argument('--screenplay', required=True)
    parser.add_argument('--timings', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--project-name', required=True)
    parser.add_argument('--with-cta', default='football', choices=['football', 'generic', 'none'])
    args = parser.parse_args()
    
    screenplay = load_json(args.screenplay)
    timings = load_json(args.timings)
    
    html_content = build_composition(
        screenplay, timings, args.project_name,
        with_cta=(args.with_cta != 'none')
    )
    
    os.makedirs(os.path.dirname(args.output) or '.', exist_ok=True)
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ Composition built: {args.output}")
    print(f"   Duration: {timings['total_duration']}s")
    print(f"   Scenes: {len(timings['scenes'])}")


if __name__ == '__main__':
    main()
