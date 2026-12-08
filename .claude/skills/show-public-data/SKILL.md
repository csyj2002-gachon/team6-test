---
name: show-public-data
description: 저장해 둔 공공데이터 JSON(data/<이름>.json)만 읽어 표로 보여 주는 index.html 한 장을 만들고, 이 폴더를 로컬 서버(127.0.0.1)로 띄워 Browser 창에서 연다. 화면 아래에 데이터 출처와 받은 날짜를 적는다. 사용자가 /show-public-data를 부르거나 "저장한 JSON을 표로 보여 줘", "index.html 만들어서 열어 줘", "데이터 페이지 만들어 줘"처럼 data/ 폴더의 공공데이터를 화면으로 보려 할 때 쓴다. API를 새로 부르는 일은 fetch-public-data 스킬이 맡는다.
argument-hint: <data/ 안의 JSON 파일 이름>
---

# data/<이름>.json → index.html 표

인자: `$ARGUMENTS` — `data/` 안의 JSON 파일 이름. 없으면 `data/`를 보고, 하나뿐이면 그것을, 여럿이면 사용자에게 묻는다.
파일이 없으면 만들지 말고 fetch-public-data 스킬로 먼저 받자고 안내한다.

## 1. 데이터 살펴보기

- JSON을 읽고 `resultCode`가 `00`인지 확인한다 (`header` 또는 `response.header`).
- 항목 배열을 찾는다: `body.items`, 또는 `body.items.item` (객체 하나면 배열로 감싼다).
- 표에 넣을 열을 고른다: 사람이 알아볼 핵심 필드 위주로, 영문 필드명은 한국어 머리글로 바꾼다.
  긴 글 필드는 줄여 보이거나 펼쳐 보게 한다. HTML 태그가 섞인 값은 글자로만 넣는다(`textContent`).
- `_meta`(dataset, source, fetchedAt)가 있는지 본다.

## 2. index.html 작성 (파일 하나)

- **API를 부르지 않는다.** `fetch("data/<이름>.json")`으로 저장된 파일만 읽는다. 인증키·`.env`는 다루지 않는다.
- CSS·JS는 모두 파일 안에 둔다. 외부 라이브러리 없이 순수 JS로 표를 만든다.
- 읽기 실패 시(예: `file://`로 연 경우) 화면에 원인과 서버 실행 명령을 보여 준다.
- `resultCode`가 `00`이 아니면 표 대신 결과코드와 메시지를 보여 준다.
- 표 위에 전체 건수(`totalCount`)와 표시 건수를 적는다. 항목이 많으면 간단한 검색칸을 둔다.
- **footer**에 반드시:
  - 데이터 출처: `공공데이터포털(data.go.kr)` 과 데이터셋 이름 (`_meta.dataset`, 없으면 사용자에게 받은 이름)
  - 데이터를 받은 날짜: `_meta.fetchedAt`을 `YYYY-MM-DD`로. 없으면 JSON 응답의 `Last-Modified` 헤더 날짜를
    쓰고 "(파일 저장 시각 기준)"이라고 덧붙인다.
- 원본 순서를 지킨다(정렬하지 않은 상태가 첫 화면). 그래야 첫 줄을 원본 첫 항목과 대조할 수 있다.
- 디자인을 신경 써야 하면 frontend-design 스킬을 참고한다.

## 3. 로컬 서버로 띄워 Browser 창에서 열기

저장소 루트를 서비스하면 `.env`도 열리므로 **반드시 127.0.0.1에만** 묶는다.
`.claude/launch.json`이 없으면 만든다(있으면 같은 설정이 있는지 보고 추가):

```json
{
  "version": "0.0.1",
  "configurations": [
    {
      "name": "static",
      "runtimeExecutable": "python3",
      "runtimeArgs": ["-m", "http.server", "8000", "--bind", "127.0.0.1"],
      "port": 8000,
      "url": "http://127.0.0.1:8000"
    }
  ]
}
```

그다음 `preview_start`(name: `static`)로 띄우고 `http://127.0.0.1:8000/index.html`로 이동한다.
Bash로 서버를 직접 띄우지 않는다.

## 4. 검증

- `read_page`/`get_page_text`로 화면을 읽어 확인한다:
  - 표 첫 줄의 값이 원본 JSON 첫 항목의 같은 필드와 일치하는지 대조한다.
  - footer에 출처(공공데이터포털, 데이터셋 이름)와 받은 날짜가 보이는지.
  - 콘솔 오류가 없는지(`read_console_messages`).
- 사용자에게 결과코드, 표시 건수, 첫 줄 대조 결과, 열어 둔 주소를 알린다.
  사람이 직접 열 때의 명령도 함께 알려 준다:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

`git commit`·`git push`는 하지 않는다.
