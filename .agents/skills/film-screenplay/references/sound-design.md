# Sound Design Philosophy — Triết lý Thiết kế Âm thanh

Âm thanh chiếm 50% trải nghiệm video. Viewer có thể tha thứ cho hình ảnh kém, nhưng KHÔNG tha thứ cho âm thanh tệ.

---

## Diegetic vs Non-Diegetic

### Diegetic Sound (Âm thanh trong thế giới phim)
Âm thanh mà nhân vật trong video cũng nghe thấy:
- Tiếng gõ phím, chuông điện thoại, bước chân
- Tiếng nói chuyện, xe cộ, quạt máy tính
- Nhạc từ loa/headphone trong scene

**Khi dùng:** Tạo immersion, khiến viewer cảm thấy "đang ở đó". Đặc biệt quan trọng cho phần Problem — viewer phải nghe thấy stress.

### Non-Diegetic Sound (Âm thanh ngoài thế giới phim)
Âm thanh chỉ viewer nghe thấy:
- Nhạc nền
- Voiceover
- Sound effects biểu tượng (whoosh, impact, rise)
- Stinger âm nhạc

**Khi dùng:** Điều khiển cảm xúc viewer. Nhạc nền set tone, voiceover dẫn dắt narrative.

### Mixing Rules
1. **Problem scenes:** Diegetic > Non-diegetic. Để viewer NGHE thấy chaos.
2. **Solution scenes:** Non-diegetic > Diegetic. Nhạc nền mạnh hơn, tạo emotional lift.
3. **Transition:** Diegetic → Non-diegetic = shift từ reality sang aspiration.

---

## Sound Bridge — Cầu nối Âm thanh

Kỹ thuật mạnh nhất để nối hai scene mượt mà. Âm thanh của scene sau bắt đầu TRƯỚC visual cut.

### J-Cut (Audio leads Visual)
Âm thanh scene B bắt đầu 0.5-1s trước khi visual chuyển sang scene B.

```
Visual:  [---Scene A---][---Scene B---]
Audio:   [---Scene A--][Scene B audio][---Scene B---]
                       ↑ Audio starts here
```

**Hiệu ứng:** Tạo anticipation, curiosity. "Cái gì sắp đến?"
**Dùng khi:** Chuyển từ Problem → Solution. Tiếng notification nhẹ nhàng của app bắt đầu khi còn thấy cảnh stress.

### L-Cut (Visual leads Audio)
Visual chuyển sang scene B nhưng audio scene A vẫn tiếp tục 0.5-1s.

```
Visual:  [---Scene A---][---Scene B---]
Audio:   [---Scene A--------][---Scene B---]
                             ↑ Audio changes here
```

**Hiệu ứng:** Smoothing, continuity. Viewer không cảm nhận "cắt" cảnh.
**Dùng khi:** Voiceover câu cuối scene A chạy qua visual mở scene B.

---

## Silence as a Tool — Im lặng là Vũ khí

> "Khoảnh khắc im lặng trước tiếng sấm — đó mới là thứ khiến bạn sợ."

### Khi nào dùng Silence
1. **Trước reveal:** 1-2s im lặng tuyệt đối → Impact reveal tăng gấp 10 lần
2. **Sau thông tin nặng:** Cho viewer thời gian process (sau data shock)
3. **Kết thúc phần Problem:** 0.5-1s im lặng trước khi nhạc Solution bắt đầu
4. **Final beat:** Kết thúc voiceover → 1s silence → CTA text xuất hiện

### Silence Types
- **Dead silence:** Hoàn toàn không có âm thanh. Rất mạnh, dùng tiết kiệm.
- **Near-silence:** Chỉ còn ambient nhẹ (tiếng quạt, hơi thở). Tự nhiên hơn.
- **Music drop:** Nhạc đang chơi bỗng dừng. Dramatic shock.

### Quy tắc
- Mỗi video PHẢI có ít nhất 1 silence beat
- Silence > 3s trong video < 60s = quá dài, viewer rời đi
- Silence hoạt động tốt nhất khi CÓ âm thanh dày ĐẶC trước đó (contrast)

---

## Music Arc — Đường cong Nhạc nền

Nhạc nền KHÔNG phải "chọn 1 bài phù hợp". Nhạc nền là một NHÂN VẬT trong phim, có arc riêng.

### Music follows Emotion, not Action
```
Emotion:  [tension][building][peak][release][empowerment][urgency]
Music:    [minor ][rising  ][drop][rebuild][major      ][crescendo]
Visual:   [prob  ][agitate ][sil ][solut  ][features   ][CTA      ]
```

### Music Mapping by Emotion

| Emotional Beat | Genre/Style | Tempo | Key Elements |
|---------------|-------------|-------|-------------|
| Tension, stress | Lo-fi minor, sparse piano | 70-90 BPM | Minor key, sparse, low register |
| Building, escalation | Drums building, synth rise | 100-120 BPM | Percussion layers, rising pitch |
| Shock, impact | Silence → Hit | N/A | Sub bass hit, reverse cymbal |
| Relief, solution | Major key transition, piano | 90-110 BPM | Major chord resolve, breathing space |
| Energy, features | Corporate tech, future bass | 120-140 BPM | Upbeat, synthesized, bright |
| Empowerment | Inspirational orchestral | 100-120 BPM | Strings swell, major key, momentum |
| Urgency, CTA | Rising electronic | 130-150 BPM | Tempo increase, energy build to end |
| Warmth, closure | Acoustic, gentle piano | 80-100 BPM | Warm pads, gentle resolution |

### Music Transition Techniques
- **Crossfade:** Mượt mà, dùng khi mood shift nhẹ
- **Hard cut:** Dramatic, dùng khi mood shift mạnh (problem → solution)
- **Music rise → drop:** Build energy → silence → new section. Rất effective.
- **Tempo shift:** Cùng bài nhưng thay đổi tempo. Subtile nhưng hiệu quả.

---

## SFX Layering — Xếp lớp Hiệu ứng Âm thanh

Mỗi scene nên có 3 lớp âm thanh:

### Layer 1: Ambient (Nền)
Âm thanh không gian luôn hiện diện nhưng không gây chú ý:
- Văn phòng: Tiếng quạt máy tính, keyboard xa xa, hum đèn
- Ngoài trời: Gió, chim, xe cộ xa
- Phòng yên tĩnh: Room tone (tiếng "im lặng" của phòng)

**Volume:** -24dB đến -18dB. Nếu viewer chú ý thấy = quá to.

### Layer 2: Music (Nhạc nền)
Theo music arc ở trên.
**Volume:** -12dB đến -6dB (khi không có VO), -18dB đến -12dB (khi có VO — ducking).

### Layer 3: SFX + Voiceover (Foreground)
Hiệu ứng cụ thể + voiceover:
- UI sounds: Click, swipe, notification
- Impact: Whoosh, hit, pop
- Foley: Gõ bàn phím, đặt cốc, giở trang giấy
- Voiceover: Voice chính

**Volume:** -6dB đến 0dB. Layer rõ nhất.

---

## Audio Ducking — Tự động giảm Volume

Khi voiceover bắt đầu, nhạc nền tự động giảm:

```
Music:    ████████▁▁▁▁▁▁▁▁████████▁▁▁▁████
Voiceover:        ████████         ████
                  ↑ Music ducks    ↑ Music ducks
```

### Ducking Parameters
- **Reduction:** -6dB đến -12dB (nhạc giảm khi có VO)
- **Attack:** 200-500ms (thời gian nhạc giảm xuống)
- **Release:** 500ms-1s (thời gian nhạc trở lại)
- **Threshold:** Bắt đầu duck khi VO > -20dB

### Quy tắc
- VO luôn phải nghe rõ 100%. Nếu phải tăng volume mới nghe rõ = nhạc quá to.
- Giữ nhạc ở level nghe được — đủ để tạo mood, không đủ để che VO.
- Trong silence beats: nhạc có thể trở lại full volume.

---

## SFX Timing Guide

| Moment | SFX | Timing |
|--------|-----|--------|
| Notification pop | Ting / Pop | Chính xác khi notification xuất hiện |
| Button press | Click / Tap | 50ms trước visual feedback |
| Screen transition | Whoosh / Swipe | Bắt đầu 100ms trước visual transition |
| Data appear | Rise / Shimmer | 200ms trước, hold qua animation |
| Impact moment | Sub hit / Boom | Đúng frame impact |
| Text reveal | Subtle pop / Tick | Sync với first character appear |
| Success | Chime / Sparkle | 100ms sau visual confirmation |
| Error/problem | Buzz / Glitch | Sync với visual glitch |

---

## Checklist Âm thanh

- [ ] Mỗi scene có ambient layer?
- [ ] Music arc match emotional arc?
- [ ] Ít nhất 1 silence beat?
- [ ] Audio ducking khi có voiceover?
- [ ] SFX sync chính xác với visual?
- [ ] Không có scene nào "trống" âm thanh (trừ intentional silence)?
- [ ] Volume VO > Volume Music > Volume Ambient?
- [ ] Sound bridge (J-cut hoặc L-cut) giữa ít nhất 2 scenes?
