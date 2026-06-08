#!/bin/bash
set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ASSETS_DIR="$SCRIPT_DIR/assets"
SCREENPLAY_PATH="$PROJECT_ROOT/film_script/erp-agent-report-60s.json"
TTS_SCRIPT="$PROJECT_ROOT/.agents/skills/omnivoice-tts/scripts/generate_tts.py"

echo "================================================================="
echo "🚀 Starting ERP Agent Weekly Report Video Generation Pipeline"
echo "================================================================="

# Create assets directory if not exists
mkdir -p "$ASSETS_DIR"

# Step 1: Generate timed TTS audio using OmniVoice
echo -e "\n🎙️ Step 1: Generating timed TTS voiceover and BGM via OmniVoice..."
/opt/local/bin/python3.11 "$SCRIPT_DIR/regenerate_voice.py"

# Step 2: Transcribe voiceover for synchronized captions using Whisper
echo -e "\n📝 Step 2: Transcribing voice track with Whisper for dynamic captions..."
npx hyperframes transcribe "$ASSETS_DIR/narration-voice.wav" \
  --model small \
  --language vi

# Check and normalize the output JSON file name to transcript.json
if [ -f "$ASSETS_DIR/narration-voice.json" ]; then
  mv "$ASSETS_DIR/narration-voice.json" "$ASSETS_DIR/transcript.json"
  echo "✓ Renamed narration-voice.json to transcript.json"
elif [ -f "$ASSETS_DIR/transcript.json" ]; then
  echo "✓ transcript.json generated successfully"
else
  # Check if a JSON was generated in root or assets
  echo "Searching for generated transcript JSON..."
  find "$ASSETS_DIR" -maxdepth 1 -name "*.json"
fi

# Step 2.5: Correct common transcription errors in transcript.json
if [ -f "$ASSETS_DIR/transcript.json" ]; then
  echo -e "\n🧹 Step 2.5: Correcting Whisper transcription errors..."
  /opt/local/bin/python3.11 -c '
import json
path = "'"$ASSETS_DIR"'/transcript.json"
try:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    replacements = {
        "EAP": "ERP", "eap": "erp",
        "Aison": "Agent", "aison": "agent",
        "AISAN": "Agent", "aisan": "agent",
        "A-Zần": "Agent", "a-zần": "agent",
        "Defno": "dev", "defno": "dev",
        "AAP": "IP", "aap": "ip",
        "named": "Name"
    }
    modified = False
    for i in range(len(data)):
        item = data[i]
        t = item.get("text", "")
        # Apply standard replacements
        for old, new in replacements.items():
            if old in t:
                item["text"] = t.replace(old, new)
                modified = True
        
        # Context-aware replacements
        t_clean = t.replace(".", "").replace(",", "").strip()
        if t_clean == "IRP":
            next_t = ""
            if i + 1 < len(data):
                next_t = data[i+1].get("text", "").replace(".", "").replace(",", "").strip()
            if next_t == "Firewall":
                item["text"] = t.replace("IRP", "IP")
            else:
                item["text"] = t.replace("IRP", "ERP")
            modified = True
            
        if t_clean == "đậu" and i > 0:
            prev_t = data[i-1].get("text", "").replace(".", "").replace(",", "").strip()
            if prev_t == "tiến":
                item["text"] = t.replace("đậu", "độ")
                modified = True

        if t_clean == "đẹp" and i + 1 < len(data):
            next_t = data[i+1].get("text", "").replace(".", "").replace(",", "").strip()
            if next_t.lower() == "ngô":
                item["text"] = t.replace("đẹp", "dev")
                modified = True

        if t_clean == "phi" and i + 1 < len(data):
            next_t = data[i+1].get("text", "").replace(".", "").replace(",", "").strip()
            if next_t.startswith("uôn") or next_t.startswith("uông"):
                item["text"] = t.replace("phi", "Firewall")
                data[i+1]["text"] = ""
                modified = True

        if t_clean == "phai" and i + 1 < len(data):
            next_t = data[i+1].get("text", "").replace(".", "").replace(",", "").strip()
            if next_t.startswith("úa") or next_t.startswith("uô") or next_t.startswith("uơ") or next_t.startswith("uố"):
                item["text"] = t.replace("phai", "Firewall")
                data[i+1]["text"] = ""
                modified = True

        if (t_clean == "hành" or t_clean == "Hành") and i > 0:
            prev_t = data[i-1].get("text", "").replace(".", "").replace(",", "").strip()
            if prev_t.lower() == "ngô":
                item["text"] = t.replace("hành", "Anh").replace("Hành", "Anh")
                modified = True

        if t_clean == "tìm":
            prev_t = ""
            if i > 0:
                prev_t = data[i-1].get("text", "").replace(".", "").replace(",", "").strip()
            next_t = ""
            if i + 1 < len(data):
                next_t = data[i+1].get("text", "").replace(".", "").replace(",", "").strip()
            if prev_t == "tại" or next_t == "đang":
                item["text"] = t.replace("tìm", "team")
                modified = True
                
    if modified:
        # Filter out empty strings left by removals (like in combined Firewall)
        data = [w for w in data if w.get("text", "").strip()]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("✓ Corrected Whisper transcription typos in transcript.json")
except Exception as e:
    print(f"⚠ Failed to post-process transcript: {e}")
'
fi

# Step 2.6: Align transcript timestamps with timing sections
if [ -f "$ASSETS_DIR/transcript.json" ]; then
  echo -e "\n⏱️ Step 2.6: Aligning word timestamps with narration timing..."
  /opt/local/bin/python3.11 "$SCRIPT_DIR/align_transcript.py"
fi

# Step 3: Run hyperframes validation
echo -e "\n🔍 Step 3: Running HyperFrames Composition Lint & Validation..."
cd "$SCRIPT_DIR"
npx hyperframes lint || true
npx hyperframes validate --no-contrast || true

echo -e "\n================================================================="
echo "✅ Pipeline completed successfully!"
echo "✨ Composition is ready at: $SCRIPT_DIR/index.html"
echo "🔗 Run 'npx hyperframes preview' inside report_video to preview."
echo "🔗 Run 'npx hyperframes render --gpu --output output.mp4' to render video (hardware-accelerated on Apple Silicon M1)."
echo "================================================================="
