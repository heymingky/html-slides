# HTML Slides

발표 자료를 브라우저에서 열리는 단일 HTML 슬라이드로 만드는 Codex 스킬입니다. Codex로 직접 만들거나 Gemini 태스크를 실행하고, 같은 원본으로 만든 결과를 비교할 수 있습니다.

| 스타일 | 쓰는 경우 | 들어가는 기능 |
| --- | --- | --- |
| 키노트 | 청중 앞 발표, 사례 소개 | 큰 제목과 핵심 수치, 낮·밤 전환, 마우스에 따라 움직이는 이미지 레이어, 세부 패널 |
| 브리핑 | 회의, 업무 보고, 고객 미팅 | 소개용 이미지, 업무 지표, 인터랙티브 차트, 디자인 레퍼런스 적용 |

## 설치

Git을 쓸 수 있는 셸에서 개인 스킬 디렉터리에 복제합니다.

```sh
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/heymingky/html-slides.git "$HOME/.agents/skills/html-slides"
```

Codex에서 `$html-slides`를 선택합니다. 스킬 목록에 바로 나타나지 않으면 Codex를 다시 시작합니다. [Codex 스킬 설치 및 검색 경로](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## 사용 예시

```text
$html-slides 첨부한 CSV와 디자인 파일로 브리핑 슬라이드 6장을 만들어줘. 오프라인에서도 열리는 HTML로 저장해줘.
```

```text
$html-slides 같은 자료로 Codex와 Gemini 키노트 슬라이드를 각각 만들고, 낮·밤 전환과 편집 후 저장이 어떻게 다른지 비교해줘.
```

Codex가 기본 제작 도구입니다. Gemini를 지정하면 현재 계정에 제공되는 태스크와 모델로 진행합니다. 첨부 자료는 발표에 사용할 원본과 필요한 디자인 레퍼런스로 준비하면 됩니다.

## 결과 검증

정적 검사는 Python 3 표준 라이브러리로 실행합니다. `--offline`은 일반적인 외부 자산 참조를, `--presentation`은 저장본에 편집 도구가 남았는지 확인합니다. 차트와 화면 전환은 브라우저에서 확인합니다.

```sh
python3 scripts/check_deck.py /path/to/deck.html --slides 6 --offline
```

## 참고

키노트와 브리핑의 원본 프롬프트는 에이커 AI가 공개했습니다. [영상과 원본 프롬프트](references/styles.md)
