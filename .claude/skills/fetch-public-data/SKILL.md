---
name: fetch-public-data
description: 공공데이터포털(data.go.kr) API를 한 번 호출해 결과를 data/<이름>.json으로 저장하는 파이썬 스크립트(scripts/fetch_<이름>.py)를 만들고 한 번 실행한다. 사용자가 /fetch-public-data를 부르거나 "공공데이터 API 불러서 저장해 줘", "data.go.kr 데이터 받는 스크립트 만들어 줘", "○○ API 결과를 JSON으로 저장해 줘"처럼 공공데이터포털 API 응답을 파일로 받아 두려 할 때 쓴다. 저장된 JSON을 화면으로 보여 주는 일은 show-public-data 스킬이 맡는다.
argument-hint: <API/데이터셋 이름> [영문 파일 이름]
---

# 공공데이터포털 API → data/<이름>.json

인자: `$ARGUMENTS` — API(데이터셋) 이름, 그리고 있으면 파일에 쓸 영문 이름.

## 먼저 정할 것

1. **데이터셋과 오퍼레이션**: 사용자가 말한 API 이름으로 요청 주소(`https://apis.data.go.kr/...`)와
   요청 변수(검색어, `numOfRows`, `pageNo`, `type=json` 등)를 정한다. 주소나 필수 변수를 모르면
   지어내지 말고 사용자에게 포털의 "활용신청 상세" 화면에 나온 요청주소·요청변수를 물어본다.
2. **파일 이름**: 영문 소문자·밑줄로 짧게 (`<name>`). 스크립트는 `scripts/fetch_<name>.py`,
   결과는 `data/<name>.json`.

## 스크립트 작성

[template.py](template.py)를 복사해 `scripts/fetch_<name>.py`로 만들고 `▶` 표시된 곳(설명, 파일 이름,
요청 주소, 요청 변수, 데이터셋 이름)만 채운다. 템플릿이 이미 지키는 규칙이니 바꾸지 않는다:

- 인증키는 실행 시 환경변수 `DATA_GO_KR_KEY`, 없으면 스크립트가 `.env`에서 그 줄만 읽는다.
  **Claude는 `.env`를 열거나 출력하지 않는다.**
- 키는 출력·로그·저장 파일 어디에도 쓰지 않는다. 오류 메시지에 요청 URL을 넣지 않는다.
  응답 본문에 키가 들어 있으면 저장하지 않는다.
- 결과코드(`resultCode`)가 `00`이 아니면 **저장하지 않고** 결과코드와 메시지를 보여 준 뒤 끝낸다.
  (응답이 `{"header":…, "body":…}` 형태든 `{"response": {"header":…, "body":…}}` 형태든 찾는다.
  JSON 대신 XML 오류가 오면 앞부분을 보여 준다.)
- 저장 파일에 `_meta`(데이터셋 이름, 출처, 받은 시각 `fetchedAt`)를 덧붙인다. 원본 응답은 그대로 둔다.
- 파일이 이미 있으면 다시 부르지 않는다. `--force`일 때만 덮어쓴다.
- 표준 라이브러리만 쓰고, 인증서는 있으면 `/etc/ssl/cert.pem`을 쓴다.

## 실행 (한 번만)

```bash
python3 scripts/fetch_<name>.py
```

- API는 **한 번만** 부른다. 실패해서 다시 불러야 하면 원인을 설명하고 사람에게 먼저 묻는다.
- `data/<name>.json`이 이미 있으면 `--force`로 덮어쓰기 전에 사람에게 묻는다.

## 검증과 보고

1. 저장된 JSON의 `resultCode`가 `00`인지, 항목 수가 몇 개인지 확인한다.
2. 저장 파일에 키가 없는지 확인한다 — 키 값을 출력하지 않는 방식으로
   (예: 스크립트 출력의 "키 미포함 확인" 줄).
3. 사용자에게 알린다: 결과코드, `totalCount`와 저장된 항목 수, 첫 항목의 대표 필드 한두 개,
   그리고 **나중에 다시 받을 때 실행할 명령 한 줄**:

```bash
python3 scripts/fetch_<name>.py --force
```

`git commit`·`git push`는 하지 않는다.
