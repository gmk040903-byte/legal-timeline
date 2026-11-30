# 리걸타임라인 (GitHub Pages 버전)

`index.html` 한 파일로 동작합니다. 음성 파일을 **브라우저 안에서** 글자로 바꾸고 화자를 나눈 뒤, 자동 마스킹·사건연표까지 이어집니다.
오디오와 텍스트는 외부로 전송되지 않습니다. 인식 모델 파일만 처음 한 번 인터넷(jsDelivr, Hugging Face)에서 내려받아 브라우저에 저장됩니다.

## GitHub에 올리는 방법 (코딩 없이)

1. github.com 로그인 → 오른쪽 위 **+** → **New repository**
2. 이름 예: `legaltimeline`, **Public** 선택 → **Create repository**
   (Pages 무료 사용은 공개 저장소 기준입니다. 코드에는 실제 사건 자료가 들어 있지 않으니 공개해도 됩니다.)
3. **uploading an existing file** 클릭 → 이 폴더의 `index.html`(와 README.md)을 끌어다 놓고 **Commit changes**
4. **Settings → Pages → Build and deployment**
   - Source: **Deploy from a branch**
   - Branch: **main** / **/(root)** → **Save**
5. 1~2분 뒤 `https://내아이디.github.io/legaltimeline/` 주소가 생깁니다.

## 쓰는 방법

1. 위 주소를 최신 **Chrome 또는 Edge**로 엽니다. (https 주소여야 합니다. 파일을 더블클릭해 여는 방식은 안 됩니다.)
2. **음성 변환** 탭 → ‘음성 파일 바로 변환’에서 파일 선택, 모델과 화자 수를 고르고 **변환 시작**
3. 끝나면 화자별 텍스트가 자동으로 들어옵니다. 화자 이름·가명을 적고 **증거로 추가**를 누르면 연표까지 이어집니다.

## 모델 선택

| 모델 | 크기 | 비고 |
|---|---|---|
| base | 약 80MB | 빠르지만 한국어 정확도가 낮음 |
| small | 약 250MB | 기본값. 보통 컴퓨터에서 사용 가능 |
| large-v3-turbo | 약 800MB | 가장 정확. WebGPU(최신 Chrome·Edge + 그래픽 가속)에서만 |

## 한계 (꼭 읽어 주세요)

- 사람 목소리 인식과 화자 구분은 틀릴 수 있습니다. 숫자·이름·금액은 원본 음성과 대조하세요.
- 화자 구분은 문장마다 목소리 특징을 뽑아 화자 수만큼 묶는 방식입니다. 화자 수를 정확히 지정해야 하고, 겹쳐 말하거나 짧은 맞장구가 많으면 섞일 수 있습니다.
- 컴퓨터 성능에 따라 매우 느릴 수 있습니다. 긴 녹음(30분 이상)은 나눠서 올리세요.
- 모델 주소는 Hugging Face의 `onnx-community/whisper-*`, `Xenova/wavlm-base-plus-sv`, 라이브러리는 `@huggingface/transformers@3.8.1`입니다. 변환이 시작되지 않으면 인터넷 연결(회사·학교 망 차단 포함)을 확인하세요.
- 실제 사건 녹음은 소속 기관의 보안·윤리 지침에 맞게 다루고, 연습에는 가상 녹음을 쓰세요.
