#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import re
import unicodedata

def remove_accents(text):
    text = unicodedata.normalize('NFKD', text)
    return ''.join([c for c in text if not unicodedata.combining(c)])

def normalize_word(w):
    w = w.lower()
    w = re.sub(r'[^\w\s]', '', w)
    w = remove_accents(w)
    
    # Common transcript typos mapping to their normalized forms
    translations = {
        'lucel': 'lusail',
        'lusai': 'lusail',
        'hoocmon': 'hormone',
        'cut': 'cup',
        'quoc': 'cup',
        'cong': 'cau',
        'ruc': 'guc',
        'truong': 'chuong',
        'cata': 'qatar',
        'khac': 'khac'
    }
    return translations.get(w, w)

def main():
    transcript_path = 'assets/argentina-wc2022/transcript.json'
    screenplay_path = 'film_script/argentina-worldcup-2022-loop.json'
    
    with open(transcript_path, 'r', encoding='utf-8') as f:
        transcript = json.load(f)
        
    with open(screenplay_path, 'r', encoding='utf-8') as f:
        screenplay = json.load(f)
        
    # Process narration text to get clean words
    raw_narration = screenplay['narration_script']
    # Remove metadata/control tags
    raw_narration = re.sub(r'\[pause\]|\[beat\]|\[silence.*?\]', ' ', raw_narration)
    clean_words = ' '.join(raw_narration.split()).split()
    
    # Preprocess transcript to split numbers like '11' -> 'Mười', 'một'
    preprocessed_transcript = []
    for item in transcript:
        word = item['text'].strip()
        if word == '11':
            mid = (item['start'] + item['end']) / 2
            preprocessed_transcript.append({'text': 'Mười', 'start': item['start'], 'end': mid})
            preprocessed_transcript.append({'text': 'một', 'start': mid, 'end': item['end']})
        elif word == '15':
            mid = (item['start'] + item['end']) / 2
            preprocessed_transcript.append({'text': 'Mười', 'start': item['start'], 'end': mid})
            preprocessed_transcript.append({'text': 'lăm', 'start': mid, 'end': item['end']})
        elif word == '4':
            preprocessed_transcript.append({'text': 'bốn', 'start': item['start'], 'end': item['end']})
        else:
            preprocessed_transcript.append(item)
            
    aligned_transcript = []
    t_idx = 0
    c_idx = 0
    
    while t_idx < len(preprocessed_transcript) and c_idx < len(clean_words):
        t_item = preprocessed_transcript[t_idx]
        t_word = t_item['text']
        c_word = clean_words[c_idx]
        
        t_norm = normalize_word(t_word)
        c_norm = normalize_word(c_word)
        
        # Look ahead up to 5 words in target text to find match
        match_found = False
        for lookahead in range(5):
            if c_idx + lookahead >= len(clean_words):
                break
            c_norm_look = normalize_word(clean_words[c_idx + lookahead])
            
            # Match condition: exact normalized match, or substring match for longer words
            if t_norm == c_norm_look or (len(t_norm) > 2 and len(c_norm_look) > 2 and (t_norm in c_norm_look or c_norm_look in t_norm)):
                c_idx += lookahead
                
                # Back-map phonetic voice words to standard display spelling for subtitles
                display_word = clean_words[c_idx]
                if display_word.lower().startswith('lu-sai'):
                    display_word = display_word.replace('Lu-sai', 'Lusail').replace('lu-sai', 'lusail')
                elif display_word.lower().startswith('hoóc-môn'):
                    display_word = display_word.replace('hoóc-môn', 'hormone').replace('Hoóc-môn', 'Hormone')
                elif display_word.lower().startswith('ca-ta'):
                    display_word = display_word.replace('Ca-ta', 'Qatar').replace('ca-ta', 'qatar')
                
                corrected_item = {
                    'text': display_word,
                    'start': t_item['start'],
                    'end': t_item['end']
                }
                aligned_transcript.append(corrected_item)
                c_idx += 1
                match_found = True
                break
                
        if not match_found:
            print(f"[*] Bỏ qua từ dư thừa/nhiễu: '{t_word}' ({t_item['start']}s -> {t_item['end']}s)")
            
        t_idx += 1
        
    print(f"[+] Hoàn thành căn khớp: {len(aligned_transcript)} / {len(clean_words)} từ mục tiêu.")
    
    # Save the aligned output
    with open(transcript_path, 'w', encoding='utf-8') as f:
        json.dump(aligned_transcript, f, ensure_ascii=False, indent=2)
        
if __name__ == '__main__':
    main()
