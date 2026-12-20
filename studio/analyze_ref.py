#!/usr/bin/env python3
"""Analyse a reference video (screen recording the owner sends) WITH its sound.

Usage:  python3 studio/analyze_ref.py <video> <outdir>
Needs:  ffmpeg, pip install --break-system-packages faster-whisper (model downloads from Hugging Face on first run).

Writes to <outdir>:
  report.md        timeline: hook, cuts, speech (word timestamps), pauses, loudness, music-under-voice estimate
  transcript.txt   full transcript with [mm:ss] stamps
  sheet_hook.jpg   frames 0–10 s every 0.5 s (the hook)
  sheet_all.jpg    whole video, one frame every N s
  audio.wav        16 kHz mono (for re-listening / re-checks)
For analysis only: never copy their text, frames, voice or music into our videos (PLAYBOOK "no copying").
"""
import json, os, re, subprocess, sys

import numpy as np


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def dur(path):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path])
    return float(json.loads(r.stdout)["format"]["duration"])


def mmss(t):
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def main(video, out):
    os.makedirs(out, exist_ok=True)
    D = dur(video)
    wav = os.path.join(out, "audio.wav")
    sh(["ffmpeg", "-y", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", wav])

    # contact sheets
    sh(["ffmpeg", "-y", "-v", "error", "-t", "10", "-i", video, "-vf",
        "fps=2,scale=270:-2,tile=5x4:padding=4:color=white", "-frames:v", "1",
        os.path.join(out, "sheet_hook.jpg")])
    step = max(2, round(D / 40))
    cols = 8
    rows = max(1, int(np.ceil(D / step / cols)))
    sh(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf",
        f"fps=1/{step},scale=200:-2,tile={cols}x{rows}:padding=4:color=white", "-frames:v", "1",
        os.path.join(out, "sheet_all.jpg")])

    # scene cuts
    r = sh(["ffmpeg", "-v", "info", "-i", video, "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"])
    cuts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]

    # loudness
    r = sh(["ffmpeg", "-v", "info", "-i", video, "-af", "ebur128", "-f", "null", "-"])
    I = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r.stderr)
    LRA = re.findall(r"LRA:\s+([0-9.]+) LU", r.stderr)

    # silences (pauses)
    r = sh(["ffmpeg", "-v", "info", "-i", wav, "-af", "silencedetect=n=-38dB:d=0.35", "-f", "null", "-"])
    s_starts = [float(x) for x in re.findall(r"silence_start: (-?[0-9.]+)", r.stderr)]
    s_ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]

    # speech
    from faster_whisper import WhisperModel
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    import wave as _w
    with _w.open(wav) as wf:
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    segs, info = model.transcribe(pcm, word_timestamps=True, vad_filter=False)
    segs = list(segs)
    words = [w for s in segs for w in (s.words or [])]

    # music-under-voice estimate: RMS level in the gaps between spoken words (≥0.25 s)
    import wave
    with wave.open(wav) as wf:
        a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    sr = 16000
    gaps = []
    prev = 0.0
    for w in words:
        if w.start - prev >= 0.25:
            gaps.append((prev + 0.05, w.start - 0.05))
        prev = w.end
    if D - prev >= 0.25:
        gaps.append((prev + 0.05, D))
    def db(x):
        return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    gap_db = [db(a[int(s * sr):int(e * sr)]) for s, e in gaps if e > s]
    speech_db = db(np.concatenate([a[int(w.start * sr):int(w.end * sr)] for w in words])) if words else -99
    gap_med = float(np.median(gap_db)) if gap_db else -99
    if gap_med > -40:
        music = f"likely YES — gaps between words sit at {gap_med:.0f} dBFS (speech {speech_db:.0f}); something plays under the voice"
    elif gap_med > -55:
        music = f"quiet bed or room tone — gaps {gap_med:.0f} dBFS vs speech {speech_db:.0f}"
    else:
        music = f"NO music — gaps are near-silent ({gap_med:.0f} dBFS vs speech {speech_db:.0f})"

    speech_time = sum(w.end - w.start for w in words)
    wpm = len(words) / (D / 60) if D else 0
    first_word = words[0].start if words else None
    long_pauses = [(s, e) for s, e in zip(s_starts, s_ends) if e - s >= 0.6]

    with open(os.path.join(out, "transcript.txt"), "w") as f:
        for s in segs:
            f.write(f"[{mmss(s.start)}] {s.text.strip()}\n")

    L = []
    L.append(f"# Reference analysis: {os.path.basename(video)}\n")
    L.append(f"- Length {mmss(D)} · language {info.language} ({info.language_probability:.2f})")
    L.append(f"- Loudness {I[-1] if I else '?'} LUFS integrated · LRA {LRA[-1] if LRA else '?'} LU")
    L.append(f"- First spoken word at {first_word:.2f} s" if first_word is not None else "- No speech found")
    L.append(f"- Speech rate {wpm:.0f} words/min · speech fills {100 * speech_time / D:.0f}% of the time")
    L.append(f"- Music under voice: {music}")
    L.append(f"- Visual cuts (scene>0.3): {len(cuts)} → one every {D / max(1, len(cuts)):.1f} s; "
             f"first 10 s: {', '.join(f'{c:.1f}' for c in cuts if c < 10) or 'none'}")
    L.append(f"- Pauses ≥0.6 s: {len(long_pauses)} " +
             ", ".join(f"{s:.1f}–{e:.1f}" for s, e in long_pauses[:15]))
    L.append("\n## Hook (first 5 s, spoken)")
    L.append(" ".join(w.word.strip() for w in words if w.start < 5) or "(none)")
    L.append("\n## Timeline (speech segments)")
    for s in segs:
        L.append(f"- [{mmss(s.start)}–{mmss(s.end)}] {s.text.strip()}")
    L.append("\nSheets: sheet_hook.jpg (0–10 s, every 0.5 s), sheet_all.jpg (every %d s)." % step)
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L[:9]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
