import json
import re
from pathlib import Path

# Paths
script_dir = Path(__file__).resolve().parent
transcript_path = script_dir / "assets/transcript.json"
html_path = script_dir / "index.html"

# Load transcript
with open(transcript_path, "r", encoding="utf-8") as f:
    words = json.load(f)

# Cleaning and mapping words
cleaned_words = []
skip_next = False

for i, w in enumerate(words):
    if skip_next:
        skip_next = False
        continue
        
    text = w.get("text", "").strip()
    text_upper = text.upper()
    
    # 1. Filter out Whisper hallucinations during silences
    if text_upper in ["PAWS", "1S", "BEAT"]:
        continue
        
    # 2. Map misheard technical words
    if text_upper == "EAP":
        text = "ERP"
    elif text_upper == "AISON":
        text = "Agent"
    elif text_upper == "DEFNO":
        text = "dev Ngô"
    elif text_upper == "AAP":
        text = "IP"
    elif text_upper == "NAMED":
        text = "Nameservers"
        # If next word is "servers", skip it because we merged it
        if i + 1 < len(words) and words[i+1].get("text", "").strip().upper() == "SERVERS":
            skip_next = True
            
    # Clean up empty texts
    if not text:
        continue
        
    w["text"] = text
    cleaned_words.append(w)

# Dump to JS string representation
js_transcript = json.dumps(cleaned_words, ensure_ascii=False, indent=2)

# Load HTML
with open(html_path, "r", encoding="utf-8") as f:
    html_content = f.read()

# Replace fetch block with inline TRANSCRIPT
# The target to replace is:
#     fetch("assets/transcript.json")
#       .then(response => response.json())
#       .then(words => {
#         // Clean words based on transcript-guide.md rules
#         ...
#       })
#       .catch(err => { ... })
# We will replace it with:
#     const TRANSCRIPT = [...];
#     (function(words) {
#         // Clean words...
#     })(TRANSCRIPT);

# Let's find the script block that loads captions
pattern = r'fetch\("assets/transcript\.json"\)\s*\.then\(response => response\.json\(\)\)\s*\.then\(words => \{([\s\S]*?)\}\)\s*\.catch\(err => \{[\s\S]*?\}\);'

match = re.search(pattern, html_content)
if match:
    inner_logic = match.group(1)
    # Re-indent the inner logic slightly for cleanliness
    replacement = f"""const TRANSCRIPT = {js_transcript};
    
    (function(words) {{
{inner_logic}
    }})(TRANSCRIPT);"""
    
    html_content = re.sub(pattern, replacement, html_content)
    
    # Also let's fix other lint warnings:
    # 1. Add id="report-video" and data-start="0" to root element
    html_content = html_content.replace(
        '<div data-composition-id="report-video" data-width="1920" data-height="1080">',
        '<div data-composition-id="report-video" id="report-video" data-width="1920" data-height="1080" data-start="0">'
    )
    
    # 2. Change CSS selector from data-composition-id to id in CSS file
    # We will do that in CSS directly or here. Let's do it here or in CSS file directly.
    
    # 3. Remove Google Font link in HTML to avoid google_fonts_import lint warning
    # We will replace Google Fonts <link> with a system font or keep font families but let compiler auto-embed
    html_content = re.sub(r'<link href="https://fonts\.googleapis\.com/css2\?family=[\s\S]*?" rel="stylesheet">', '', html_content)
    html_content = re.sub(r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>', '', html_content)
    html_content = re.sub(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">', '', html_content)
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print("✓ Successfully inlined transcript and resolved HTML lint warnings!")
else:
    print("X Could not find fetch(assets/transcript.json) block in index.html")
