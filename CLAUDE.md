# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# 6조 P실무프로젝트: [주제]

안녕하세요, 6조 프로젝트에 오신 것을 환영합니다! 아래 규칙을 지키며 함께 작업해 주세요.

## 이 프로젝트
- 공공데이터포털(data.go.kr) API를 **한 번** 불러 응답을 `data/`에 JSON으로 저장하고,
  `index.html`은 그 저장된 파일만 읽어 화면에 보여 준다. 화면은 API를 직접 부르지 않는다.
- 인증키는 `.env`의 `DATA_GO_KR_KEY` 변수에 있다 (형식은 `.env.example` 참고). `.env`는 `.gitignore`로 제외되어 있다.
- 데이터 받기: `python3 scripts/fetch_tylenol.py` → `data/tylenol.json` (파일이 이미 있으면 다시 부르지 않음, `--force`로만 덮어씀). 표준 라이브러리만 쓰며, python.org판 Python의 인증서 문제 때문에 macOS의 `/etc/ssl/cert.pem`을 쓴다.
- 빌드·린트·테스트 도구는 없다. `index.html`은 `fetch`로 JSON을 읽으므로 `file://`로 열면 막힌다. 로컬 서버로 열되, 저장소 루트를 서비스하면 `.env`도 열리므로 반드시 내 컴퓨터에서만 접속되게 한다 (사람이 직접 실행):
  ```bash
  python3 -m http.server 8000 --bind 127.0.0.1
  ```

## 꼭 지킬 것
- `.env`는 열지 않는다(읽기·출력·cat 모두 금지). 인증키를 코드·화면·JSON·로그에 쓰지 않는다. 키는 실행 시 환경변수로만 읽는다.
- `git commit`, `git push`는 하지 않는다. 커밋·푸시는 사람이 GitHub Desktop에서 한다.
- API 테스트 호출은 **한 번만** 한다. 이후 작업은 `data/`에 저장된 JSON으로 한다. 다시 불러야 하면 먼저 사람에게 묻는다.
- 화면 아래(footer)에 데이터 출처(공공데이터포털, 데이터셋 이름)를 적는다.
- 결과를 검증할 때: 저장된 JSON의 결과코드(`resultCode`)가 `00`인지 확인하고, 화면에 보이는 첫 줄이 원본 JSON의 첫 항목과 일치하는지 대조한다.
