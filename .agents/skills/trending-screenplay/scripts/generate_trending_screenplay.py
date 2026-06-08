#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tạo kịch bản video trending tự động sử dụng mô hình Gemini qua Google GenAI SDK.
Tuân thủ cấu trúc dữ liệu JSON của HyperFrames.

Usage:
    python .agents/skills/trending-screenplay/scripts/generate_trending_screenplay.py \
        --topic "Đội tuyển Argentina vô địch World Cup 2022" \
        --format loop
"""

import os
import sys
import json
import re
import argparse
from pathlib import Path
from typing import List, Dict, Optional, Literal

# Kiểm tra sự tồn tại của google-genai
try:
    from google import genai
    from google.genai import types
except ImportError:
    print("Error: Thư viện 'google-genai' chưa được cài đặt.")
    print("Vui lòng chạy lệnh: .venv/bin/pip install google-genai")
    sys.exit(1)

try:
    from pydantic import BaseModel, Field
except ImportError:
    print("Error: Thư viện 'pydantic' chưa được cài đặt.")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════
# PYDANTIC SCHEMAS FOR STRUCTURED OUTPUTS (HyperFrames Compatible)
# ═══════════════════════════════════════════════════════════════

class Metadata(BaseModel):
    title: str = Field(description="Tiêu đề làm việc của video.")
    logline: str = Field(description="Tóm tắt nội dung kịch bản trong 1 câu ngắn gọn.")
    target_audience: str = Field(description="Đối tượng mục tiêu của kịch bản.")
    duration_seconds: int = Field(description="Tổng số giây thời lượng video. Phải bằng tổng thời lượng các scene.")
    aspect_ratio: Literal["16:9", "9:16", "1:1", "21:9", "4:5"] = Field(default="9:16", description="Tỷ lệ khung hình. Đối với Shorts/TikTok dùng 9:16.")
    platform: str = Field(description="Nền tảng đăng tải (ví dụ: TikTok / Shorts / Reels).")
    style_and_tone: str = Field(description="Phong cách và giọng điệu chung của kịch bản.")
    genre: Literal["commercial", "narrative", "documentary", "explainer", "report", "testimonial", "event", "tutorial"] = Field(description="Thể loại kịch bản.")
    language: str = Field(default="vi", description="Ngôn ngữ chính sử dụng.")
    emotional_arc: str = Field(description="Cung bậc cảm xúc thay đổi từ đầu đến cuối video.")

class SoundDesign(BaseModel):
    ambient: str = Field(description="Tiếng động nền môi trường kéo dài suốt video.")
    foley_notes: str = Field(description="Các hiệu ứng âm thanh vật lý cụ thể.")
    music_arc: str = Field(description="Cách âm nhạc phát triển để dẫn dắt cảm xúc người xem.")

class MoodBoard(BaseModel):
    color_palette: List[str] = Field(description="Bảng màu gồm 4-6 mã Hex màu chủ đạo của video.")
    reference_style: str = Field(description="Phong cách hình ảnh tham chiếu.")
    typography_style: str = Field(description="Kiểu chữ/Font chữ hiển thị trên màn hình.")
    image_style: str = Field(description="Phong cách của ảnh minh họa (ví dụ: cinematic photorealistic, neon tech).")
    visual_density: Literal["minimal", "minimal_with_punch", "moderate", "high", "extreme"] = Field(description="Mật độ hiển thị chi tiết hình ảnh.")

class ProductionNotes(BaseModel):
    director_vision: str = Field(description="Tầm nhìn chỉ đạo nghệ thuật của đạo diễn.")
    background_music: Dict[str, str] = Field(description="Hướng dẫn nhạc nền theo từng khoảng thời gian (ví dụ: '00:00-00:10': 'piano nhẹ nhàng').")
    color_grading: Dict[str, str] = Field(description="Hướng dẫn màu sắc theo từng khoảng thời gian (ví dụ: '00:00-00:10': 'warm gold').")
    sound_design: SoundDesign
    mood_board: MoodBoard

class Visual(BaseModel):
    description: str = Field(description="Mô tả cực kỳ chi tiết về hình ảnh hiển thị trong cảnh.")
    camera_shot: str = Field(description="Góc máy và chuyển động camera (ví dụ: Close-up slowly zoom in, Whip pan).")
    lighting: str = Field(description="Kiểu ánh sáng và màu sắc ánh sáng.")

class Audio(BaseModel):
    voiceover: Optional[str] = Field(default=None, description="Lời đọc lồng tiếng. Dùng [pause] hoặc [beat] để tạo nhịp ngắt nghỉ. Ghi null nếu không có thoại.")
    voiceover_tone: Optional[str] = Field(default=None, description="Tông giọng đọc thoại hoặc null nếu không có thoại.")
    sfx: str = Field(description="Hiệu ứng âm thanh cụ thể trong cảnh này.")

class OnScreenText(BaseModel):
    content: Optional[str] = Field(default=None, description="Chữ hiển thị trên màn hình (subtitle hoặc headline lớn). Dùng null nếu không hiển thị.")
    style: Optional[str] = Field(default=None, description="Ghi chú phong cách/vị trí chữ hoặc null.")

class TransitionToNext(BaseModel):
    type: Literal["whip_pan", "smash_cut", "dissolve", "fade_to_black", "fade_to_white", "light_leak", "overexposure", "flash_cut", "none"] = Field(description="Loại chuyển cảnh sang scene tiếp theo.")
    motivation: str = Field(description="Lý do nghệ thuật sử dụng chuyển cảnh này.")

class PacingNote(BaseModel):
    rhythm: Literal["FAST", "MODERATE", "SLOW", "VERY_SLOW", "STACCATO"] = Field(description="Nhịp độ diễn biến cảnh.")
    energy_level: int = Field(description="Mức năng lượng từ 1 đến 10.")
    breathing_room_after: Optional[bool] = Field(default=None, description="Có chừa khoảng nghỉ sau scene này hay không.")

class Scene(BaseModel):
    scene_id: str = Field(description="Mã định danh scene, ví dụ: S01, S02, S03...")
    timeframe: str = Field(description="Thời gian bắt đầu - kết thúc, ví dụ: '00:00 - 00:03'. Tổng thời lượng các scene phải khớp metadata.")
    section: str = Field(description="Phần kịch bản (ví dụ: Hook, Problem, Solution, Loop Setup, Outro).")
    dramatic_purpose: str = Field(description="Mục đích kịch tính của cảnh này.")
    emotional_beat: str = Field(description="Cảm xúc chủ đạo của cảnh.")
    visual: Visual
    audio: Audio
    on_screen_text: OnScreenText
    transition_to_next: Optional[TransitionToNext] = Field(default=None, description="Thông tin chuyển cảnh tiếp theo hoặc null nếu là scene cuối.")
    pacing_note: PacingNote

class CinematicStoryboard(BaseModel):
    metadata: Metadata
    production_notes: ProductionNotes
    storyboard: List[Scene]
    narration_script: str = Field(description="Toàn bộ lời thoại ghép lại từ các scene, ngăn cách bằng [pause] hoặc [beat] để tạo nhịp ngắt nghỉ.")
    directors_notes: List[str] = Field(description="Ghi chú tổng quan về giọng đọc (tốc độ đọc, tên voice phù hợp) và phong cách dựng phim.")


# ═══════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════

def remove_vietnamese_accents(text: str) -> str:
    char_map = {
        'à':'a','á':'a','ả':'a','ã':'a','ạ':'a','ă':'a','ằ':'a','ắ':'a','ẳ':'a','ẵ':'a','ặ':'a','â':'a','ầ':'a','ấ':'a','ẩ':'a','ẫ':'a','ậ':'a',
        'đ':'d',
        'è':'e','é':'e','ẻ':'e','ẽ':'e','ẹ':'e','ê':'e','ề':'e','ế':'e','ể':'e','ễ':'e','ệ':'e',
        'ì':'i','í':'i','ỉ':'i','ĩ':'i','ị':'i',
        'ò':'o','ó':'o','ỏ':'o','õ':'o','ọ':'o','ô':'o','ồ':'o','ố':'o','ổ':'o','ỗ':'o','ộ':'o','ơ':'o','ờ':'o','ớ':'o','ở':'o','ỡ':'o','ợ':'o',
        'ù':'u','ú':'u','ủ':'u','ũ':'u','ụ':'u','ư':'u','ừ':'u','ứ':'u','ử':'u','ữ':'u','ự':'u',
        'ỳ':'y','ý':'y','ỷ':'y','ỹ':'y','ỵ':'y',
        'À':'a','Á':'a','Ả':'a','Ã':'a','Ạ':'a','Ă':'a','Ằ':'a','Ắ':'a','Ẳ':'a','Ẵ':'a','Ặ':'a','Â':'a','Ầ':'a','Ấ':'a','Ẩ':'a','Ẫ':'a','Ậ':'a',
        'Đ':'d',
        'È':'e','É':'e','Ẻ':'e','Ẽ':'e','Ẹ':'e','Ê':'e','Ề':'e','Ế':'e','Ể':'e','Ễ':'e','Ệ':'e',
        'Ì':'i','Í':'i','Ỉ':'i','Ĩ':'i','Ị':'i',
        'Ò':'o','Ó':'o','Ỏ':'o','Õ':'o','Ọ':'o','Ô':'o','Ồ':'o','Ố':'o','Ổ':'o','Ỗ':'o','Ộ':'o','Ơ':'o','Ờ':'o','Ớ':'o','Ở':'o','Ỡ':'o','Ợ':'o',
        'Ù':'u','Ú':'u','Ủ':'u','Ũ':'u','Ụ':'u','Ư':'u','Ừ':'u','Ứ':'u','Ử':'u','Ữ':'u','Ự':'u',
        'Ỳ':'y','Ý':'y','Ỷ':'y','Ỹ':'y','Ỵ':'y'
    }
    for k, v in char_map.items():
        text = text.replace(k, v)
    return text

def slugify(text: str) -> str:
    text = remove_vietnamese_accents(text)
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    text = re.sub(r'[\s-]+', '-', text)
    return text.strip('-')


# ═══════════════════════════════════════════════════════════════
# MAIN PROCESS
# ═══════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Tự động tạo kịch bản trending bằng Gemini API và Structured Outputs.")
    parser.add_argument("--topic", "-t", required=True, type=str, help="Chủ đề viết kịch bản.")
    parser.add_argument("--format", "-f", choices=["loop", "pov", "meme"], default="loop", help="Định dạng video trending.")
    parser.add_argument("--output", "-o", type=str, default=None, help="Đường dẫn file kết quả JSON.")
    parser.add_argument("--model", "-m", type=str, default="gemini-2.5-flash", help="Model Gemini sử dụng.")
    args = parser.parse_args()

    # 1. Kiểm tra API Key
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: Không tìm thấy biến môi trường GEMINI_API_KEY.")
        print("Vui lòng export biến môi trường này trước khi chạy script:")
        print("  export GEMINI_API_KEY=\"your_gemini_api_key\"")
        sys.exit(1)

    print(f"[*] Đang khởi tạo kết nối Gemini Client...")
    client = genai.Client(api_key=api_key)

    # Path định vị
    script_dir = Path(__file__).resolve().parent
    skill_dir = script_dir.parent
    skill_file = skill_dir / "SKILL.md"

    # 2. Đọc file kỹ năng SKILL.md làm System Instruction
    system_instruction = ""
    if skill_file.exists():
        print(f"[*] Đọc file hướng dẫn kỹ năng từ: {skill_file.name}")
        system_instruction = skill_file.read_text(encoding="utf-8")
    else:
        print(f"[!] Cảnh báo: Không tìm thấy file {skill_file}. Sử dụng hướng dẫn mặc định.")
        system_instruction = "Bạn là một biên kịch chuyên nghiệp, tạo kịch bản video ngắn cực hay cho TikTok/Shorts."

    # 3. Đọc template kịch bản mẫu làm Few-Shot Prompting
    template_name = f"tiktok-{args.format}-30s.json"
    if args.format == "pov":
        template_name = "pov-asmr-45s.json"
    elif args.format == "meme":
        template_name = "meme-jack-15s.json"
    else:
        template_name = "tiktok-loop-30s.json"

    template_file = skill_dir / "templates" / template_name
    template_content = ""
    if template_file.exists():
        print(f"[*] Đọc kịch bản mẫu template: {template_file.name}")
        template_content = template_file.read_text(encoding="utf-8")
    else:
        print(f"[!] Cảnh báo: Không tìm thấy file template {template_file}.")

    # Xây dựng User Prompt
    user_prompt = f"""
Hãy tạo một kịch bản video ngắn hoàn chỉnh theo định dạng '{args.format}' dựa trên chủ đề sau:
Chủ đề: "{args.topic}"

YÊU CẦU BẮT BUỘC:
1. Đọc và áp dụng nghiêm ngặt các quy tắc giữ chân người xem (Hook, Infinite Loop, nhịp điệu nhanh, text overlays) trong tài liệu kỹ năng.
2. Dưới đây là một kịch bản mẫu chuẩn để tham khảo cấu trúc dữ liệu và văn phong:
---
{template_content}
---

3. Kết quả xuất ra phải là một đối tượng JSON hoàn toàn hợp lệ khớp chính xác với cấu trúc Pydantic Schema.
4. Voiceover đọc thoại bằng tiếng Việt, cô đọng, sắc nét, cuốn hút. Tự động thêm các nhãn ngắt nghỉ [pause] (khoảng 0.5s) hoặc [beat] (khoảng 0.2s) tại các điểm ngắt câu tự nhiên trong `storyboard[].audio.voiceover` và đồng bộ hoàn toàn vào trường `narration_script`.
5. Nếu chọn định dạng 'loop', đảm bảo câu thoại ở scene cuối cùng có thể nối liền cực kỳ mượt mà với scene đầu tiên tạo thành một vòng lặp vô hạn.
6. Thiết lập các ghi chú đạo diễn (directors_notes) thật chi tiết về tốc độ đọc (speech rate), âm thanh (BGM, SFX) và hình ảnh minh họa để sản xuất video.
"""

    print(f"[*] Đang yêu cầu Gemini sinh kịch bản cho chủ đề: '{args.topic}'...")
    print(f"[*] Định dạng yêu cầu: {args.format.upper()} | Model: {args.model}")

    try:
        response = client.models.generate_content(
            model=args.model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=CinematicStoryboard,
                temperature=0.7,
            )
        )

        # Trích xuất dữ liệu JSON từ response
        raw_output = response.text.strip()
        data = json.loads(raw_output)

        # Tính toán đường dẫn lưu file
        if args.output:
            output_file = Path(args.output)
        else:
            # Lưu mặc định trong thư mục film_script/ của dự án
            workspace_dir = Path(__file__).resolve().parents[3]
            output_dir = workspace_dir / "film_script"
            output_dir.mkdir(exist_ok=True)
            slug = slugify(args.topic)
            output_file = output_dir / f"{slug}-{args.format}.json"

        # Ghi file
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print("="*60)
        print(f"[+] TẠO KỊCH BẢN THÀNH CÔNG!")
        print(f"[+] Tiêu đề: {data['metadata']['title']}")
        print(f"[+] Thời lượng: {data['metadata']['duration_seconds']} giây ({len(data['storyboard'])} scenes)")
        print(f"[+] Logline: {data['metadata']['logline']}")
        print(f"[+] File kịch bản JSON lưu tại: {output_file}")
        print("="*60)

    except Exception as e:
        print(f"[!] Đã xảy ra lỗi khi tạo kịch bản: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
