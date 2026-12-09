"""Review aids for the joint editorial review of a long-form video: transcribe the real narration and compare it with
the script. Aids only: a low word error rate does not prove good pronunciation, and nothing here approves anything.

  python -m cimos_control.cinema.review_assist --video V.mp4 --story story.json --out DIR
Writes DIR/transcript.txt (timestamped), DIR/asr_report.json and DIR/asr_report.md; prints the markdown.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
from pathlib import Path

WORD = re.compile(r"[A-Za-z']+|\$?\d[\d,]*(?:\.\d+)?%?")


def tokens(text: str) -> list[str]:
    return [t.lower().strip("'") for t in WORD.findall(text)]


def is_num(t: str) -> bool:
    return any(c.isdigit() for c in t)


def num_key(t: str) -> str:
    """'$806,250' / '806250' / '1.09' -> comparable digits; trailing '.0' dropped."""
    k = re.sub(r"[^\d.]", "", t).rstrip(".")
    return k[:-2] if k.endswith(".0") else k


def compare(script_text: str, heard: list[dict]) -> dict:
    """heard = [{'w': word, 't': seconds}] from the recogniser. Words and numbers are aligned separately because
    the recogniser writes numbers as digits ('$806,250') while the voice reads them aloud."""
    s_all, h_all = tokens(script_text), [(tok, w["t"]) for w in heard for tok in tokens(w["w"])]
    s_words = [t for t in s_all if not is_num(t)]
    h_words = [(t, ts) for t, ts in h_all if not is_num(t)]
    sm = difflib.SequenceMatcher(a=s_words, b=[t for t, _ in h_words], autojunk=False)
    edits, errors = [], 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        errors += max(i2 - i1, j2 - j1)
        at = h_words[j1][1] if j1 < len(h_words) else (h_words[-1][1] if h_words else 0.0)
        edits.append({"t": round(at, 1), "op": op, "script": " ".join(s_words[i1:i2]), "heard": " ".join(t for t, _ in h_words[j1:j2])})
    s_nums = [num_key(t) for t in s_all if is_num(t) and num_key(t)]
    h_nums = [(num_key(t), ts) for t, ts in h_all if is_num(t) and num_key(t)]
    nm = difflib.SequenceMatcher(a=s_nums, b=[n for n, _ in h_nums], autojunk=False)
    num_edits = [{"t": round(h_nums[j1][1], 1) if j1 < len(h_nums) else None, "op": op,
                  "script": s_nums[i1:i2], "heard": [n for n, _ in h_nums[j1:j2]]}
                 for op, i1, i2, j1, j2 in nm.get_opcodes() if op != "equal"]
    matched_nums = sum(b.size for b in nm.get_matching_blocks())
    return {"script_words": len(s_words), "heard_words": len(h_words),
            "word_error_rate": round(errors / max(1, len(s_words)), 4), "word_edits": edits,
            "script_numbers": len(s_nums), "numbers_matched": matched_nums, "number_edits": num_edits}


def report_md(r: dict, top: int = 40) -> str:
    lines = ["### Narration vs script (automatic transcript; an aid, not a substitute for listening)",
             f"- words: script {r['script_words']}, heard {r['heard_words']}, word error rate {r['word_error_rate']:.1%}",
             f"- numbers: {r['numbers_matched']}/{r['script_numbers']} heard exactly as written", "",
             "| time | script | heard |", "|---|---|---|"]
    for e in r["word_edits"][:top]:
        lines.append(f"| {int(e['t'] // 60)}:{int(e['t'] % 60):02d} | {e['script'] or '—'} | {e['heard'] or '—'} |")
    if r["number_edits"]:
        lines += ["", "| time | script numbers | heard numbers |", "|---|---|---|"]
        for e in r["number_edits"][:top]:
            t = e["t"] or 0
            lines.append(f"| {int(t // 60)}:{int(t % 60):02d} | {' '.join(e['script']) or '—'} | {' '.join(e['heard']) or '—'} |")
    return "\n".join(lines)


def transcribe(video: Path) -> list[dict]:  # pragma: no cover - needs the model; exercised in the workflow
    import subprocess

    import numpy as np
    from faster_whisper import WhisperModel
    # Decode with our own ffmpeg (16 kHz mono float32) instead of PyAV: newer PyAV dropped an argument faster-whisper
    # 1.1.1 passes (run 48226874036, TypeError metadata_errors).
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    audio = np.frombuffer(pcm, dtype=np.float32)
    model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, word_timestamps=True, beam_size=5, vad_filter=False)
    return [{"w": w.word.strip(), "t": float(w.start)} for s in segs for w in (s.words or [])]


def main(argv=None) -> int:  # pragma: no cover
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True); ap.add_argument("--story", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    story = json.loads(Path(a.story).read_text())
    script_text = " ".join(s["text"] for s in story["scenes"])
    heard = transcribe(Path(a.video))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    out.joinpath("transcript.txt").write_text("\n".join(f"{int(w['t'] // 60)}:{w['t'] % 60:05.2f} {w['w']}" for w in heard))
    r = compare(script_text, heard)
    out.joinpath("asr_report.json").write_text(json.dumps(r, indent=1))
    md = report_md(r)
    out.joinpath("asr_report.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
