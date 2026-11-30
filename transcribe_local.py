#!/usr/bin/env python3
"""리걸타임라인 로컬 음성 변환 도구

음성 파일(통화 녹음, 줌 회의, 인터뷰 등)을 내 컴퓨터 안에서 화자별 텍스트로 바꿉니다.
오디오는 인터넷으로 전송되지 않습니다. (모델 내려받기 때문에 처음 한 번만 인터넷 필요)

결과 파일은 리걸타임라인 '음성 변환' 탭에서 그대로 불러올 수 있는 형식입니다.

    녹취일시: 2024-03-15 16:40
    [00:00:08] 화자1: 안녕하세요.
    [00:00:19] 화자2: 네, 안녕하세요.

사용 예:
    python transcribe_local.py 통화녹음.m4a
    python transcribe_local.py 회의.mp3 --speakers 3 --date "2024-03-15 16:40"
    python transcribe_local.py 회의.wav --model large-v3
    python transcribe_local.py 회의.wav --no-diarize      # 화자 구분 없이 글자만
"""
import argparse
import datetime
import os
import shutil
import subprocess
import sys
import tempfile


def fmt_ts(sec):
    sec = int(max(0, sec))
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def overlap(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def assign_speakers(segments, turns):
    """segments: [(start, end, text)], turns: [(start, end, label)].
    각 문장에 가장 오래 겹치는 화자 라벨을 붙입니다. 겹치는 곳이 없으면 직전 화자를 씁니다."""
    names = {}
    out = []
    last = None
    for s0, s1, text in segments:
        best, best_ov = None, 0.0
        for t0, t1, lab in turns:
            ov = overlap(s0, s1, t0, t1)
            if ov > best_ov:
                best, best_ov = lab, ov
        if best is None:
            best = last
        if best is None:
            best = "UNKNOWN"
        if best not in names:
            names[best] = f"화자{len(names) + 1}"
        last = best
        out.append((s0, names[best], text))
    return out


def merge_same_speaker(rows):
    merged = []
    for t, spk, text in rows:
        if merged and merged[-1][1] == spk:
            merged[-1][2] += " " + text
        else:
            merged.append([t, spk, text])
    return merged


def to_wav(src):
    """pyannote가 안정적으로 읽도록 16kHz 모노 wav로 바꿉니다 (ffmpeg 필요)."""
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg가 필요합니다. 설치 후 다시 실행하세요. (윈도우: winget install ffmpeg / 맥: brew install ffmpeg)")
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "16000", tmp.name], check=True)
    return tmp.name


def transcribe(path, model_name, language):
    from faster_whisper import WhisperModel
    try:
        import torch
        cuda = torch.cuda.is_available()
    except Exception:
        cuda = False
    model = WhisperModel(model_name, device="cuda" if cuda else "cpu", compute_type="float16" if cuda else "int8")
    segs, _ = model.transcribe(path, language=language, vad_filter=True, beam_size=5)
    return [(s.start, s.end, s.text.strip()) for s in segs if s.text.strip()]


def diarize(wav, speakers, token):
    from pyannote.audio import Pipeline
    name = "pyannote/speaker-diarization-3.1"
    try:
        pipe = Pipeline.from_pretrained(name, use_auth_token=token)
    except TypeError:
        pipe = Pipeline.from_pretrained(name, token=token)
    try:
        import torch
        if torch.cuda.is_available():
            pipe.to(torch.device("cuda"))
    except Exception:
        pass
    kwargs = {"num_speakers": speakers} if speakers else {}
    result = pipe(wav, **kwargs)
    ann = getattr(result, "speaker_diarization", result)
    return [(t.start, t.end, lab) for t, _, lab in ann.itertracks(yield_label=True)]


def main():
    ap = argparse.ArgumentParser(description="음성 파일 → 화자별 녹취록(txt)")
    ap.add_argument("audio", help="음성 또는 영상 파일 (mp3, m4a, wav, mp4 등)")
    ap.add_argument("--date", help='녹취일시, 예: "2024-03-15 16:40" (기본값: 파일 수정 시각)')
    ap.add_argument("--speakers", type=int, help="화자 수를 알면 입력하면 더 정확합니다")
    ap.add_argument("--model", default="medium", help="small / medium / large-v3 (클수록 정확하고 느립니다)")
    ap.add_argument("--language", default="ko")
    ap.add_argument("--no-diarize", action="store_true", help="화자 구분 없이 글자만 변환")
    ap.add_argument("--out", help="저장할 파일 이름")
    args = ap.parse_args()

    if not os.path.exists(args.audio):
        sys.exit(f"파일이 없습니다: {args.audio}")
    when = args.date or datetime.datetime.fromtimestamp(os.path.getmtime(args.audio)).strftime("%Y-%m-%d %H:%M")

    print("1/3 글자로 변환 중... (처음에는 모델을 내려받느라 오래 걸릴 수 있습니다)")
    segments = transcribe(args.audio, args.model, args.language)
    if not segments:
        sys.exit("인식된 말이 없습니다.")

    if args.no_diarize:
        rows = [(s0, "화자1", text) for s0, _, text in segments]
    else:
        token = os.environ.get("HF_TOKEN")
        if not token:
            sys.exit("화자 구분에는 Hugging Face 토큰이 필요합니다. README의 '화자 구분 준비'를 따라 한 뒤 HF_TOKEN을 설정하세요.\n"
                     "화자 구분이 필요 없으면 --no-diarize 를 붙이세요.")
        print("2/3 화자 구분 중...")
        wav = to_wav(args.audio)
        try:
            turns = diarize(wav, args.speakers, token)
        finally:
            os.remove(wav)
        rows = assign_speakers(segments, turns)

    print("3/3 저장 중...")
    lines = [f"녹취일시: {when}"]
    for t, spk, text in merge_same_speaker(rows):
        lines.append(f"[{fmt_ts(t)}] {spk}: {text}")
    out = args.out or os.path.splitext(args.audio)[0] + "_녹취록.txt"
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"완료: {out}\n리걸타임라인의 '음성 변환' 탭에서 이 파일을 불러오세요. (화자 이름은 거기서 바꿉니다)")


if __name__ == "__main__":
    main()
