# 리걸타임라인 로컬 음성 변환 도구

통화 녹음·줌 회의·인터뷰 같은 음성 파일을 **내 컴퓨터 안에서** 화자별 텍스트로 바꿉니다.
오디오는 어디에도 전송되지 않습니다. 모델을 내려받을 때만 인터넷을 씁니다.

## 1. 한 번만 준비

1. 파이썬 3.10 이상 설치 (python.org)
2. ffmpeg 설치
   - 윈도우: 명령 프롬프트에서 `winget install ffmpeg`
   - 맥: 터미널에서 `brew install ffmpeg`
3. 패키지 설치
   ```
   pip install faster-whisper pyannote.audio
   ```

## 2. 화자 구분 준비 (한 번만)

화자 구분 모델(pyannote)은 무료지만 가입과 동의가 필요합니다.

1. huggingface.co 가입
2. 아래 두 모델 페이지에서 사용 조건에 동의
   - pyannote/speaker-diarization-3.1
   - pyannote/segmentation-3.0
3. Settings → Access Tokens에서 읽기 권한 토큰을 만들고 환경변수로 등록
   - 윈도우(명령 프롬프트): `set HF_TOKEN=만든토큰`
   - 맥/리눅스: `export HF_TOKEN=만든토큰`

토큰 없이 글자만 필요하면 `--no-diarize`를 붙이면 됩니다.

## 3. 변환하기

```
python transcribe_local.py 통화녹음.m4a
python transcribe_local.py 회의.mp3 --speakers 3 --date "2024-03-15 16:40"
python transcribe_local.py 회의.wav --model large-v3
```

- 결과는 `통화녹음_녹취록.txt`로 저장됩니다.
- `--speakers`로 화자 수를 알려 주면 구분이 더 정확해집니다.
- `--model`은 small < medium(기본) < large-v3 순서로 정확하고 느립니다. 그래픽카드가 없으면 medium을 권장합니다.
- 1시간 분량은 컴퓨터에 따라 수십 분 걸릴 수 있습니다.

## 4. 리걸타임라인에서 이어서

1. 리걸타임라인 → **음성 변환** 탭 → 만들어진 txt 파일을 올립니다.
2. 화자1·화자2에 실제 이름과 가명(갑·을)을 적습니다.
3. 자동 마스킹 미리보기를 확인하고 **증거로 추가**를 누르면 사건연표까지 이어집니다.

## 주의

- 사람 목소리 인식과 화자 구분은 틀릴 수 있습니다. 중요한 부분은 반드시 원본 음성과 대조하세요.
- 겹쳐 말하거나 잡음이 많으면 화자가 섞일 수 있습니다.
- 실제 사건 녹음은 소속 기관의 보안·윤리 지침에 맞게 다루고, 연습에는 가상 녹음을 쓰세요.
