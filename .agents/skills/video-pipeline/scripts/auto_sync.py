#!/usr/bin/env python3
"""Auto-sync: Map voice transcript timestamps → scene timings.

Usage:
    python auto_sync.py \\
        --transcript assets/<project>/transcript.json \\
        --screenplay film_script/<project>.json \\
        --output assets/<project>/scene_timings.json \\
        [--cta-duration 10] [--scene-buffer 0.5]
"""
import json
import argparse
import re
import sys


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def build_sentences(transcript):
    """Group word-level transcript into sentences."""
    sentences = []
    cur = {'text': '', 'start': 0, 'end': 0}
    for word in transcript:
        if not cur['text']:
            cur['start'] = word['start']
        cur['text'] += word['text'] + ' '
        cur['end'] = word['end']
        if any(c in word['text'] for c in '.?!'):
            sentences.append({
                'text': cur['text'].strip(),
                'start': cur['start'],
                'end': cur['end']
            })
            cur = {'text': '', 'start': 0, 'end': 0}
    if cur['text'].strip():
        sentences.append({
            'text': cur['text'].strip(),
            'start': cur['start'],
            'end': cur['end']
        })
    return sentences


def extract_scene_keywords(screenplay):
    """Extract keywords from each scene for matching."""
    scenes = screenplay.get('scenes', [])
    scene_keywords = []
    for scene in scenes:
        keywords = set()
        # From voiceover
        vo = scene.get('voiceover', {})
        if isinstance(vo, dict):
            text = vo.get('text', '')
        else:
            text = str(vo)
        # Extract significant words (>2 chars, Vietnamese)
        words = re.findall(r'[\wÀ-ỹ]{3,}', text.lower())
        keywords.update(words)
        # From on_screen_text
        ost = scene.get('on_screen_text', {})
        if isinstance(ost, dict):
            content = ost.get('content', '')
            words = re.findall(r'[\wÀ-ỹ]{3,}', content.lower())
            keywords.update(words)
        scene_keywords.append({
            'scene_id': scene.get('scene_id', f'SC{len(scene_keywords)+1:02d}'),
            'keywords': keywords,
            'voiceover_text': text
        })
    return scene_keywords


def match_sentences_to_scenes(sentences, scene_keywords):
    """Map transcript sentences → scenes using keyword overlap."""
    n_scenes = len(scene_keywords)
    n_sentences = len(sentences)
    
    if n_scenes == 0 or n_sentences == 0:
        return []
    
    # Simple proportional distribution as baseline
    sentences_per_scene = max(1, n_sentences // n_scenes)
    
    scene_timings = []
    sent_idx = 0
    
    for i, sk in enumerate(scene_keywords):
        if sent_idx >= n_sentences:
            # No more sentences, use last timestamp
            last_end = scene_timings[-1]['end'] if scene_timings else 0
            scene_timings.append({
                'scene_id': sk['scene_id'],
                'start': last_end,
                'end': last_end + 2.0,  # 2s minimum
                'sentences': []
            })
            continue
        
        # Determine how many sentences this scene gets
        remaining_scenes = n_scenes - i
        remaining_sents = n_sentences - sent_idx
        alloc = max(1, remaining_sents // remaining_scenes)
        
        # Try keyword matching to adjust allocation
        best_score = 0
        best_alloc = alloc
        for test_alloc in range(max(1, alloc - 2), min(remaining_sents + 1, alloc + 3)):
            score = 0
            for j in range(sent_idx, min(sent_idx + test_alloc, n_sentences)):
                sent_words = set(re.findall(r'[\wÀ-ỹ]{3,}', sentences[j]['text'].lower()))
                score += len(sent_words & sk['keywords'])
            if score > best_score:
                best_score = score
                best_alloc = test_alloc
        
        # Collect sentences for this scene
        scene_sents = []
        scene_start = sentences[sent_idx]['start']
        scene_end = scene_start
        
        for j in range(best_alloc):
            if sent_idx + j >= n_sentences:
                break
            s = sentences[sent_idx + j]
            scene_sents.append(s['text'])
            scene_end = s['end']
        
        scene_timings.append({
            'scene_id': sk['scene_id'],
            'start': scene_start,
            'end': scene_end,
            'sentences': scene_sents,
            'keyword_score': best_score
        })
        
        sent_idx += best_alloc
    
    return scene_timings


def add_buffers_and_cta(scene_timings, voice_duration, cta_duration=10, scene_buffer=0.5):
    """Add transition buffers and CTA scene timing."""
    result = []
    
    for i, st in enumerate(scene_timings):
        # Add buffer before each scene (except first)
        start = st['start']
        if i > 0 and start > 0:
            start = max(start - scene_buffer / 2, result[-1]['end'] if result else 0)
        
        # Add buffer after each scene
        end = st['end'] + scene_buffer / 2
        
        result.append({
            'scene_id': st['scene_id'],
            'start': round(start, 1),
            'end': round(end, 1),
            'duration': round(end - start, 1),
            'sentences': st.get('sentences', [])
        })
    
    # Add CTA scene
    cta_start = round(voice_duration - 5, 1)  # CTA starts ~5s before voice ends
    cta_end = round(cta_start + cta_duration, 1)
    result.append({
        'scene_id': 'CTA',
        'start': cta_start,
        'end': cta_end,
        'duration': cta_duration,
        'sentences': ['CTA Follow']
    })
    
    return result


def main():
    parser = argparse.ArgumentParser(description='Auto-sync voice → scene timings')
    parser.add_argument('--transcript', required=True, help='Path to transcript.json')
    parser.add_argument('--screenplay', required=True, help='Path to screenplay JSON')
    parser.add_argument('--output', required=True, help='Output scene_timings.json')
    parser.add_argument('--cta-duration', type=float, default=10, help='CTA scene duration (s)')
    parser.add_argument('--scene-buffer', type=float, default=0.5, help='Buffer between scenes (s)')
    args = parser.parse_args()
    
    # Load data
    transcript = load_json(args.transcript)
    screenplay = load_json(args.screenplay)
    
    # Build sentences from word-level transcript
    sentences = build_sentences(transcript)
    print(f"[*] Parsed {len(sentences)} sentences from transcript")
    
    # Extract scene keywords
    scene_keywords = extract_scene_keywords(screenplay)
    print(f"[*] Found {len(scene_keywords)} scenes in screenplay")
    
    # Get voice duration from last word
    voice_duration = transcript[-1]['end'] if transcript else 0
    print(f"[*] Voice duration: {voice_duration:.1f}s")
    
    # Match sentences → scenes
    scene_timings = match_sentences_to_scenes(sentences, scene_keywords)
    
    # Add buffers and CTA
    final_timings = add_buffers_and_cta(
        scene_timings, voice_duration,
        cta_duration=args.cta_duration,
        scene_buffer=args.scene_buffer
    )
    
    # Save
    save_json(args.output, {
        'voice_duration': round(voice_duration, 1),
        'total_duration': round(final_timings[-1]['end'], 1),
        'scenes': final_timings
    })
    
    print(f"\n✅ Scene timings generated: {args.output}")
    print(f"   {len(final_timings)} scenes mapped")
    print(f"   Voice: {voice_duration:.1f}s | Total: {final_timings[-1]['end']:.1f}s")
    
    # Print timeline
    print(f"\n{'Scene':<8} {'Start':>6} {'End':>6} {'Dur':>5} | Content")
    print("-" * 70)
    for st in final_timings:
        text = st['sentences'][0][:50] if st['sentences'] else ''
        print(f"{st['scene_id']:<8} {st['start']:>5.1f}s {st['end']:>5.1f}s {st['duration']:>4.1f}s | {text}")


if __name__ == '__main__':
    main()
