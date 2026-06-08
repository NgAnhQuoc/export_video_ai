---
name: trending-screenplay
description: Viết kịch bản video ngắn (TikTok, Reels, Shorts) xu hướng, tối ưu hóa tỷ lệ giữ chân người xem (retention) và tạo hiệu ứng viral. Sử dụng các kỹ thuật Hook 3 giây đầu, vòng lặp vô tận (infinite loop), định dạng POV/ASMR, bắt trend meme (meme-jacking), và nhịp điệu thị giác nhanh (visual pacing). Đầu ra tuân thủ cấu trúc JSON storyboard tương thích hoàn toàn với HyperFrames.
---

# Kỹ năng viết Kịch bản Trending & Viral (Short-form Video)

Tài liệu này hướng dẫn cách xây dựng kịch bản video ngắn dưới 60 giây tối ưu hóa cho thuật toán của TikTok, Reels, và YouTube Shorts.

---

## 1. Công thức Giữ chân Người xem (Retention Formulas)

### Hook 3 Giây Đầu (The Hook)
Lượt xem 3 giây đầu quyết định 80% sự thành bại của video ngắn. Tuyệt đối không chào hỏi, không giới thiệu bản thân. Vào thẳng vấn đề bằng 1 trong các dạng Hook sau:

1. **Negative Hook (Nỗi sợ/Sai lầm)**: Đánh vào tâm lý sợ mất mát hoặc làm sai.
   - *Ví dụ*: "Đừng bao giờ làm thế này nếu không muốn mất tiền...", "3 sai lầm ngớ ngẩn nhất khi..."
2. **Curiosity Gap (Khoảng trống tò mò)**: Đặt ra câu hỏi hoặc sự thật trái ngược mà người xem muốn biết câu trả lời.
   - *Ví dụ*: "Đây là cách Messi đánh lừa cả thế giới...", "Sự thật đằng sau..."
3. **Visual Hook (Nhịp điệu thị giác mạnh)**: Mở đầu bằng một hành động đang diễn ra (in medias res), chuyển cảnh nhanh hoặc góc máy cận cảnh (extreme close-up) cực kỳ chi tiết kết hợp tiếng động lớn.
4. **Proof/Result Hook (Kết quả trước, giải thích sau)**: Đưa kết quả ấn tượng hoặc sản phẩm hoàn thiện lên ngay giây đầu tiên.
   - *Ví dụ*: "Tôi đã làm ra video này chỉ trong 5 phút..."

### Vòng lặp Vô tận (Infinite Loop / Seamless Loop)
Tạo hiệu ứng để video tự động lặp lại mà người xem không nhận ra video đã kết thúc, giúp nhân đôi thời lượng xem trung bình (Average View Duration).
- **Kỹ thuật**: Câu cuối cùng của video (ở scene cuối) phải là một nửa câu, và khi ghép với câu đầu tiên của video (ở scene 1) sẽ tạo thành một câu hoàn chỉnh có nghĩa.
- **Ví dụ**:
  - *Câu cuối (Scene cuối)*: "...và bí quyết duy nhất để làm được điều này..."
  - *Câu đầu (Scene 1)*: "...chính là học cách quản lý thời gian hiệu quả..."
  - *Khi lặp*: "...và bí quyết duy nhất để làm được điều này chính là học cách quản lý thời gian hiệu quả..."
- **Visual Loop**: Khung hình cuối cùng và khung hình đầu tiên của video phải giống hệt nhau hoặc có chuyển cảnh mượt mà nối liền (như Whip Pan hoặc Fade qua cùng một màu nền).

---

## 2. Các định dạng phổ biến (Viral Formats)

### Định dạng POV & ASMR (Point of View & Sensory)
- **POV (Góc nhìn)**: Đưa người xem trực tiếp vào trải nghiệm của nhân vật (thường dùng đại từ nhân xưng "Bạn" hoặc đóng vai góc nhìn thứ nhất).
- **ASMR (Âm thanh kích thích giác quan)**: Tận dụng tối đa sound design. Trong kịch bản, phần `audio.sfx` phải cực kỳ chi tiết (ví dụ: `Tiếng bàn phím gõ giòn giã`, `Tiếng thì thầm sát mic [voiceover_tone: "whisper, close to mic"]`, `Tiếng cắt giấy xột xoạt`).

### Định dạng Meme-Jacking (Bắt trend nhanh)
- Chuyển thể các xu hướng, nhạc nền thịnh hành hoặc trò đùa phổ biến sang nội dung chuyên môn của bạn.
- Nhịp độ nhanh, hài hước, sử dụng các chuyển cảnh bất ngờ (`smash_cut`) và hiệu ứng âm thanh cường điệu.

---

## 3. Nhịp điệu và Chuyển cảnh (Visual Pacing & Transitions)

Video ngắn yêu cầu sự thay đổi thị giác liên tục để giữ mắt người dùng không rời khỏi màn hình.

- **Thời lượng mỗi Scene**: Chỉ nên từ **1.5 đến 3 giây**. Tuyệt đối không để một scene tĩnh kéo dài quá 4 giây.
- **Sử dụng chuyển cảnh có ý đồ**:
  - `whip_pan`: Chuyển cảnh cực nhanh theo chiều ngang/dọc, tạo cảm giác năng động, gấp gáp.
  - `smash_cut`: Cắt đột ngột sang một hình ảnh trái ngược hoàn toàn, tạo tiếng cười hoặc sự bất ngờ.
  - `zoom_in_punch`: Thu phóng nhanh vào tiêu điểm để nhấn mạnh từ ngữ quan trọng.
- **On-Screen Text (Phụ đề/Chữ trên màn hình)**:
  - Chỉ hiện các từ khóa chính, viết hoa, viết đậm (Bold).
  - Sử dụng các màu sắc tương phản mạnh (vàng neon, xanh cyan, trắng viền đen) để nổi bật trên nền video.

---

## 4. Quy chuẩn định dạng JSON Screenplay

Mỗi kịch bản trending được tạo ra phải tuân thủ tuyệt đối cấu trúc JSON dưới đây để đảm bảo tương thích với các công cụ tạo video HyperFrames:

```json
{
  "metadata": {
    "title": "Tên kịch bản ngắn gọn",
    "logline": "Tóm tắt kịch bản trong 1 câu",
    "target_audience": "Đối tượng mục tiêu",
    "duration_seconds": 30,
    "aspect_ratio": "9:16",
    "platform": "TikTok / Shorts / Reels",
    "style_and_tone": "Giọng điệu và phong cách video",
    "genre": "documentary | explainer | narrative | commercial",
    "language": "vi",
    "emotional_arc": "Sự thay đổi cảm xúc qua các scene"
  },
  "production_notes": {
    "director_vision": "Tầm nhìn của đạo diễn đối với video ngắn này",
    "background_music": {
      "00:00-00:30": "Mô tả thể loại nhạc nền, tiết tấu nhanh/chậm"
    },
    "color_grading": {
      "00:00-00:30": "Màu sắc chủ đạo (ví dụ: warm gold, high contrast, vibrant)"
    },
    "sound_design": {
      "ambient": "Tiếng động môi trường nền",
      "foley_notes": "Ghi chú tiếng động vật lý cụ thể",
      "music_arc": "Cách nhạc nền phát triển"
    },
    "mood_board": {
      "color_palette": ["#Hex1", "#Hex2", "#Hex3"],
      "reference_style": "Phong cách hình ảnh tham chiếu",
      "typography_style": "Font chữ sử dụng trên màn hình",
      "image_style": "Kiểu ảnh minh họa (ví dụ: 3d render, cinematic photorealistic)",
      "visual_density": "Mật độ chi tiết thị giác"
    }
  },
  "storyboard": [
    {
      "scene_id": "S01",
      "timeframe": "00:00 - 00:03",
      "section": "Hook",
      "dramatic_purpose": "Mục tiêu kịch tính của scene",
      "emotional_beat": "Cảm xúc chủ đạo",
      "visual": {
        "description": "Mô tả chi tiết hình ảnh diễn ra trong scene",
        "camera_shot": "Góc máy (ví dụ: Close-up, Wide shot, Extreme Close-up)",
        "lighting": "Ánh sáng"
      },
      "audio": {
        "voiceover": "Lời thoại đọc bằng giọng nói (phải cực kỳ ngắn gọn, sắc sảo)",
        "voiceover_tone": "Cách đọc giọng nói (ví dụ: dứt khoát, kịch tính, thì thầm)",
        "sfx": "Tiếng động chi tiết đi kèm"
      },
      "on_screen_text": {
        "content": "Chữ hiển thị trên màn hình (hoặc null)",
        "style": "Kiểu hiển thị (hoặc null)"
      },
      "transition_to_next": {
        "type": "whip_pan | smash_cut | dissolve | fade_to_black | null",
        "motivation": "Lý do chuyển cảnh"
      },
      "pacing_note": {
        "rhythm": "FAST | MODERATE | SLOW",
        "energy_level": 8,
        "breathing_room_after": false
      }
    }
  ],
  "narration_script": "Toàn bộ lời thoại ghép lại từ các scene, ngăn cách bằng [pause] hoặc [beat] để tạo nhịp ngắt nghỉ tự nhiên.",
  "directors_notes": [
    "Ghi chú chi tiết cho việc sản xuất và thiết lập giọng đọc TTS (ví dụ: giọng huu-bang, tốc độ 1.15x)"
  ]
}
```
