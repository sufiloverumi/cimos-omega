from __future__ import annotations


def chunk_caption(text: str, *, words_per_chunk: int = 4, max_chars: int = 32) -> list[str]:
    """Chunk captions by both word count and source safe-zone width."""
    words = text.split()
    chunks: list[str] = []
    current: list[str] = []
    for word in words:
        candidate = " ".join([*current, word])
        if current and (len(current) >= words_per_chunk or len(candidate) > max_chars):
            chunks.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        chunks.append(" ".join(current))
    return chunks


def fit_headline_layout(text: str) -> dict[str, object]:
    """Return a balanced, max-two-line headline layout for 1080x1920 Shorts."""
    words = str(text).strip().upper().split()
    if not words:
        return {"lines": [""], "font_size": 64}
    joined = " ".join(words)
    if len(joined) <= 22:
        lines = [joined]
    else:
        candidates: list[tuple[int, list[str]]] = []
        for i in range(1, len(words)):
            left = " ".join(words[:i]); right = " ".join(words[i:])
            if len(left) <= 30 and len(right) <= 30:
                candidates.append((abs(len(left)-len(right)), [left,right]))
        lines = min(candidates,key=lambda x:x[0])[1] if candidates else [" ".join(words[:max(1,len(words)//2)])," ".join(words[max(1,len(words)//2):])]
    longest=max(len(line) for line in lines)
    size=64 if longest<=18 else 58 if longest<=22 else 52 if longest<=26 else 44
    return {"lines":lines[:2],"font_size":size}


def caption_style_v2() -> dict[str, int]:
    """Native 1080x1920 caption style; values are real ASS canvas units."""
    return {"font_size":54,"margin_v":300,"outline":4,"max_words_per_chunk":4}


def build_ass_captions_v2(events: list[tuple[str, str, str]]) -> str:
    """Build ASS captions with an explicit 1080x1920 canvas to prevent libass scaling drift."""
    style=caption_style_v2()
    header=(
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
        f"Style: Caption,DejaVu Sans,{style['font_size']},&H00FFFFFF,&H000000FF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,3,{style['outline']},0,2,90,90,{style['margin_v']},1\n\n"
        "[Events]\n"
        "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    lines=[]
    for start,end,text in events:
        clean=str(text).replace("{","(").replace("}",")").replace("\n","\\N")
        lines.append(f"Dialogue: 0,{start},{end},Caption,,0,0,0,,{clean}")
    return header+"\n".join(lines)+"\n"


def validate_voice_tempo_ratio(ratio: float) -> float:
    ratio=float(ratio)
    if not 0.90 <= ratio <= 1.10:
        raise ValueError(f"VOICE_TEMPO_STRETCH_EXCESSIVE: {ratio:.4f}")
    return ratio


def music_note_plan(duration_seconds: float) -> list[tuple[float,float,float,float]]:
    roots=(220.00,246.94,196.00,261.63); intervals=(1.0,1.25,1.5); beat=2.5
    events=[]; t=0.0; idx=0
    while t<duration_seconds:
        root=roots[idx%len(roots)]
        for j,mult in enumerate(intervals):
            start=t+j*0.08; end=min(duration_seconds,t+beat*0.92)
            if start<end: events.append((start,end,root*mult,0.08 if j==0 else 0.045))
        t+=beat; idx+=1
    return events
