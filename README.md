# bokduck-cardnews

복덕제작소(@bokduck.studio) 인스타 카드뉴스 이미지 저장소. Buffer가 이 저장소의 raw URL에서 이미지를 가져가므로, **예약된 게시물이 발행되기 전에는 이미지를 지우지 않는다.**

## 폴더
- `templates/` — 카테고리별 카드뉴스 템플릿 (`.dc.html`, 1080×1350). 원본 캔버스: 복덕제작소 인스타 카드뉴스 템플릿
  - ① 공고·청약: `Main` `Summary` `Check` `Schedule` `Outro`
  - ② 정책·제도: `PolicyCover` `PolicyWho`
  - ③ 계약 실무 체크리스트: `ListCover` `ListDetail`
  - ④ 금액대·시세: `MoneyCover` `MoneyDetail` (지역 단위만, 단지 특정 금지)
  - ⑤ 지역 이슈: `LocalCover` `LocalDetail`
  - ⑥ 편 가르기: `VersusCard` (1장 완결)
  - 공통 마지막 장: `CommonOutro` (②~⑤ 뒤에 붙임)
  - Threads 숫자 카드: `ThreadsStat` (흰 바탕 1장, 검증된 숫자 비교·변화를 보여줄 때만. 출처 줄 필수)
- `tools/render.py` — `.dc.html` → PNG 변환 (Playwright + Chrome)
- `tools/make_kinetic_reel.py` — 릴스 기본 형식(2026-12-26~): 풀스크린 큰 글자 + 주제별 직접 그린 배경, spec JSON → mp4 (사용법은 파일 맨 위)
- `fonts/` — Pretendard Variable (SIL Open Font License)
- `YYYY-MM-DD-주제/` — 날짜별 게시 이미지. 파일명 `YYYY-MM-DD-주제-N.png`

## 매일 쓰는 법
1. 템플릿을 작업 폴더에 복사해 글자·숫자만 바꾼다 (레이아웃·색은 그대로). 템플릿 속 값은 모두 예시다.
2. `python3 tools/render.py <작업폴더>/out <작업폴더>/*.dc.html`
3. PNG를 `YYYY-MM-DD-주제/`에 넣고 커밋·푸시
4. raw URL: `https://raw.githubusercontent.com/easyvro/bokduck-cardnews/main/<폴더>/<파일>.png`
