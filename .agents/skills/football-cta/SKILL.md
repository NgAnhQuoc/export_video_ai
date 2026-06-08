---
name: football-cta
description: Tự động thêm CTA Follow kênh bóng đá vào cuối video HyperFrames. Bao gồm avatar kênh, nút FOLLOW → Đã Follow, cursor click animation, click SFX, nền sân vận động. Sử dụng khi tạo video bóng đá và cần CTA cuối video. Agent sẽ tự kiểm tra xem composition đã có CTA chưa trước khi thêm.
---

# Football Channel CTA — Skill

Skill này cung cấp template CTA (Call-to-Action) cuối video cho kênh bóng đá trên TikTok/Reels/Shorts.

---

## Khi nào sử dụng

- Khi tạo video mới về bóng đá (cầu thủ, giải đấu, khoảnh khắc...)
- Khi composition HyperFrames chưa có CTA cuối video
- Khi user yêu cầu thêm "follow", "theo dõi", "CTA" vào cuối video

## Quy trình kiểm tra

**LUÔN kiểm tra trước khi thêm:**

1. Mở `index.html` của composition
2. Tìm kiếm `<!-- CTA FOLLOW -->` hoặc `id="cta-btn"`
3. Nếu **đã có** → KHÔNG thêm, báo cho user
4. Nếu **chưa có** → thêm CTA theo template bên dưới

## Assets cần thiết

Trước khi thêm CTA, đảm bảo các file sau tồn tại trong `assets/<project>/`:

| File | Mô tả | Cách tạo |
|------|--------|----------|
| `avatar.png` | Avatar kênh (bóng đá + vương miện gold) | Copy từ `templates/avatar.png` hoặc generate mới |
| `cta_bg.png` | Nền sân vận động cinematic | Copy từ `templates/cta_bg.png` hoặc generate mới |
| `click.wav` | Click SFX (120ms, punchy) | Chạy `scripts/generate_click_sfx.py` |

## Template HTML

Chèn block HTML sau **trước thẻ đóng `</div>` của root composition** (trước `</div>` cuối cùng chứa tất cả scenes):

```html
<!-- CTA FOLLOW -->
<div id="sc-cta" class="sc" style="z-index:99" data-layout-allow-overflow>
  <!-- Stadium background -->
  <img class="sc-bg" id="bg-cta" src="assets/<PROJECT>/cta_bg.png" data-layout-ignore>
  <!-- Dark overlay for text readability -->
  <div style="position:absolute;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.55)" data-layout-ignore></div>
  <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);text-align:center;width:85%" data-layout-allow-overflow>
    <!-- Avatar image -->
    <img id="cta-emoji" src="assets/<PROJECT>/avatar.png" style="width:140px;height:140px;border-radius:50%;border:4px solid #e5b842;margin-bottom:20px;box-shadow:0 0 30px rgba(229,184,66,0.5)" data-layout-allow-overflow>
    <div id="cta-line1" style="font-family:'Inter',sans-serif;font-size:36px;font-weight:700;color:rgba(255,255,255,0.85);letter-spacing:2px;margin-bottom:8px" data-layout-allow-overflow>ĐỪNG BỎ LỠ</div>
    <div id="cta-title" style="font-family:'Inter',sans-serif;font-size:52px;font-weight:900;color:#fff;letter-spacing:3px;margin-bottom:30px;line-height:1.2;text-shadow:0 2px 10px rgba(0,0,0,0.5)" data-layout-allow-overflow>NHỮNG CÂU CHUYỆN<br>HUYỀN THOẠI TIẾP THEO</div>
    <div style="position:relative;display:flex;justify-content:center" data-layout-allow-overflow>
      <div id="cta-btn" style="white-space:nowrap;background:linear-gradient(135deg,#fe2c55,#ff4466);color:#fff;font-family:'Inter',sans-serif;font-size:42px;font-weight:900;padding:22px 80px;border-radius:50px;letter-spacing:3px;border:3px solid rgba(255,255,255,0.3);box-shadow:0 0 25px rgba(254,44,85,0.5)" data-layout-allow-overflow>FOLLOW</div>
      <div id="cta-btn-done" style="white-space:nowrap;background:linear-gradient(135deg,#25d366,#20c05c);color:#fff;font-family:'Inter',sans-serif;font-size:42px;font-weight:900;padding:22px 80px;border-radius:50px;letter-spacing:3px;border:3px solid rgba(255,255,255,0.3);position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);opacity:0;box-shadow:0 0 25px rgba(37,211,102,0.5)" data-layout-allow-overflow>Đã Follow</div>
    </div>
    <div id="cta-sub" style="font-family:'Inter',sans-serif;font-size:26px;color:rgba(255,255,255,0.6);margin-top:25px;letter-spacing:1px" data-layout-allow-overflow>Câu chuyện các ngôi sao bóng đá</div>
  </div>
  <!-- Arrow cursor -->
  <svg id="cursor-arrow" width="60" height="60" viewBox="0 0 24 24" style="position:absolute;top:78%;left:75%;opacity:0;filter:drop-shadow(2px 4px 6px rgba(0,0,0,0.6))" data-layout-allow-overflow>
    <path d="M5 3l14 8-6 1.5L9.5 19z" fill="#fff" stroke="#000" stroke-width="1"/>
  </svg>
  <!-- Index finger pointing SVG (gold) -->
  <svg id="cursor-hand" width="65" height="65" viewBox="0 0 24 24" style="position:absolute;top:57%;left:52%;opacity:0;filter:drop-shadow(3px 3px 8px rgba(0,0,0,0.7))" data-layout-allow-overflow>
    <path d="M12 2C11.2 2 10.5 2.7 10.5 3.5V12L8 10.5C7.2 10 6.2 10.2 5.7 11C5.2 11.8 5.5 12.8 6.3 13.3L10 16C11 17.2 12.5 18 14.5 18C17.5 18 19 15.5 19 13V7.5C19 6.7 18.3 6 17.5 6C17.1 6 16.7 6.2 16.5 6.4V5.5C16.5 4.7 15.8 4 15 4C14.6 4 14.2 4.2 14 4.4V3.5C14 2.7 13.3 2 12.5 2H12Z" fill="#ffd700" stroke="#c9a200" stroke-width="1.2" stroke-linejoin="round"/>
  </svg>
  <!-- Click ripple -->
  <div id="btn-ripple" style="position:absolute;top:57%;left:50%;width:0;height:0;border-radius:50%;background:rgba(255,255,255,0.4);transform:translate(-50%,-50%);opacity:0" data-layout-allow-overflow></div>
</div>

<!-- Click SFX -->
<audio id="click-sfx" src="assets/<PROJECT>/click.wav"
  data-start="{{CLICK_TIME}}" data-track-index="1" data-volume="0.8"></audio>
```

**Thay thế:**
- `<PROJECT>` → tên thư mục project (vd: `argentina-wc2022`)
- `{{CLICK_TIME}}` → thời gian click = `CTA_START + 3.8` giây

## Template GSAP Animation

Chèn đoạn JS sau vào **trước dòng `window.__timelines`** trong `<script>`:

```javascript
// ═══ CTA FOLLOW ═══
// Timing: CTA_START = thời điểm scene cuối kết thúc (vd: 55.0)
// CTA chạy 5.5 giây: CTA_START → CTA_START + 5.5
var CTA = {{CTA_START}}; // ← Thay bằng thời gian thực

crossfade("#sc-last", "#sc-cta", CTA + 0.5, 1.0); // sc-last = scene cuối trước CTA

// SC-CTA appears
tl.set("#sc-cta", { visibility:"visible", opacity:0 }, CTA);
tl.to("#sc-cta", { opacity:1, duration:0.8, ease:"power2.inOut" }, CTA + 0.5);

// Avatar bounce in
gsap.set("#cta-emoji", { opacity:0, scale:0.3 });
tl.to("#cta-emoji", { opacity:1, scale:1, duration:0.4, ease:"back.out(1.7)" }, CTA + 1.0);

// "ĐỪNG BỎ LỠ" fade in
gsap.set("#cta-line1", { opacity:0, y:20 });
tl.to("#cta-line1", { opacity:1, y:0, duration:0.4, ease:"power2.out" }, CTA + 1.2);

// Title slide up
gsap.set("#cta-title", { opacity:0, y:40 });
tl.to("#cta-title", { opacity:1, y:0, duration:0.5, ease:"power2.out" }, CTA + 1.4);

// Button pop in
gsap.set("#cta-btn", { opacity:0, scale:0.5 });
tl.to("#cta-btn", { opacity:1, scale:1, duration:0.4, ease:"back.out(2)" }, CTA + 1.8);

// Sub text fade in
gsap.set("#cta-sub", { opacity:0 });
tl.to("#cta-sub", { opacity:1, duration:0.4, ease:"sine.in" }, CTA + 2.0);

// Button pulse
tl.to("#cta-btn", { scale:1.06, duration:0.35, ease:"sine.inOut", repeat:2, yoyo:true }, CTA + 2.2);

// Cursor ARROW appears → moves to button
gsap.set("#cursor-arrow", { opacity:0 });
gsap.set("#cursor-hand", { opacity:0, scale:1 });
tl.to("#cursor-arrow", { opacity:1, duration:0.3, ease:"sine.in" }, CTA + 2.8);
tl.to("#cursor-arrow", { top:"57%", left:"52%", duration:0.8, ease:"power2.inOut" }, CTA + 3.0);

// SWAP: Arrow → Hand (hover)
tl.to("#cursor-arrow", { opacity:0, duration:0.12 }, CTA + 3.75);
tl.to("#cursor-hand", { opacity:1, duration:0.12 }, CTA + 3.75);
// Hand wiggle
tl.to("#cursor-hand", { rotation:8, duration:0.15, ease:"sine.inOut" }, CTA + 3.87);
tl.to("#cursor-hand", { rotation:-5, duration:0.12, ease:"sine.inOut" }, CTA + 4.02);
tl.to("#cursor-hand", { rotation:0, duration:0.1, ease:"sine.out" }, CTA + 4.14);

// CLICK (CTA + 3.8 = click SFX time)
tl.to("#cursor-hand", { scale:0.75, y:8, duration:0.1, ease:"power2.in" }, CTA + 4.3);
tl.to("#cursor-hand", { scale:1, y:0, duration:0.15, ease:"back.out(2)" }, CTA + 4.4);
// FOLLOW → Đã Follow
tl.to("#cta-btn", { scale:0.9, duration:0.1, ease:"power2.in" }, CTA + 4.3);
tl.to("#cta-btn", { opacity:0, duration:0.15 }, CTA + 4.4);
tl.to("#cta-btn-done", { opacity:1, scale:1.1, duration:0.25, ease:"back.out(2)" }, CTA + 4.45);
// Ripple
gsap.set("#btn-ripple", { width:0, height:0, opacity:0.6 });
tl.to("#btn-ripple", { width:300, height:300, opacity:0, duration:0.6, ease:"power2.out" }, CTA + 4.3);
// Green glow
tl.to("#cta-btn-done", { boxShadow:"0 0 60px rgba(37,211,102,0.8)", scale:1.0, duration:0.4, ease:"sine.out" }, CTA + 4.7);

// Hand fades out
tl.to("#cursor-hand", { opacity:0, duration:0.3 }, CTA + 4.8);

// Final green pulse
tl.to("#cta-btn-done", { scale:1.06, duration:0.35, ease:"sine.inOut", repeat:2, yoyo:true }, CTA + 5.0);

// Fade out
tl.to("#sc-cta", { opacity:0, duration:0.8, ease:"sine.in" }, CTA + 5.5);
```

**Thay thế:**
- `{{CTA_START}}` → thời gian bắt đầu CTA (= thời điểm scene cuối fade out)
- `"#sc-last"` → ID của scene cuối cùng trước CTA

## Duration

CTA cần **5.5 giây**. Cập nhật `data-duration` của root composition:

```
data-duration = narration_duration + 5.5
```

## Quy tắc

1. **KHÔNG dùng emoji** trong video — chỉ dùng text và SVG/hình ảnh
2. Avatar phải **bo tròn** (`border-radius:50%`) với viền gold
3. Nút FOLLOW phải `white-space:nowrap` để không rớt dòng
4. Click SFX phải **punchy, ngắn** (≤ 150ms), không phô
5. Font CTA dùng **Inter** (sans-serif, đọc rõ trên mobile)
6. Nền sân vận động cần **dark overlay ≥ 50%** để text đọc rõ
