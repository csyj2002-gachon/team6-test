"""▶ 공공데이터포털 '○○' API를 한 번 호출해 결과를 data/○○.json에 저장한다.

- 인증키는 환경변수 DATA_GO_KR_KEY(없으면 .env의 같은 이름)에서 읽고, 화면·파일 어디에도 쓰지 않는다.
- 결과코드(resultCode)가 00이 아니면 저장하지 않는다.
- 파일이 이미 있으면 다시 부르지 않는다 (--force로만 덮어씀).

실행:        python3 scripts/fetch_○○.py
다시 받기:   python3 scripts/fetch_○○.py --force
"""
import datetime
import json
import os
import pathlib
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent

# ▶ 여기만 채운다 ------------------------------------------------------------
NAME = "○○"                                   # 파일 이름 (영문 소문자·밑줄)
DATASET = "○○"                                # 공공데이터포털 데이터셋 이름 (footer에 표시)
ENDPOINT = "https://apis.data.go.kr/○○/○○"     # 요청 주소
PARAMS = {"type": "json", "numOfRows": 100, "pageNo": 1}   # 요청 변수 (serviceKey 제외)
# --------------------------------------------------------------------------

OUT = ROOT / "data" / f"{NAME}.json"


def load_key():
    key = os.environ.get("DATA_GO_KR_KEY", "").strip()
    if key:
        return key
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            name, sep, value = line.partition("=")
            if sep and name.strip() == "DATA_GO_KR_KEY":
                return value.strip().strip('"').strip("'")
    sys.exit("DATA_GO_KR_KEY가 환경변수나 .env에 없습니다.")


def find_header_body(data):
    """응답 모양이 {header, body}든 {response: {header, body}}든 찾아 준다."""
    root = data.get("response", data) if isinstance(data, dict) else {}
    return root.get("header") or {}, root.get("body") or {}


def items_of(body):
    items = body.get("items") or []
    if isinstance(items, dict):           # {"item": [...]} 또는 {"item": {...}}
        items = items.get("item") or []
    if isinstance(items, dict):
        items = [items]
    return items


def main():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"{OUT.relative_to(ROOT)}이 이미 있어 호출하지 않습니다. (다시 받으려면 --force)")

    key = load_key()
    # 포털의 Encoding 키(%가 들어 있음)는 그대로, Decoding 키는 인코딩해서 붙인다.
    enc_key = key if "%" in key else urllib.parse.quote(key, safe="")
    url = f"{ENDPOINT}?serviceKey={enc_key}&{urllib.parse.urlencode(PARAMS)}"

    # python.org판 Python은 인증서 묶음이 없을 수 있어, 있으면 macOS 시스템 묶음을 쓴다.
    cafile = "/etc/ssl/cert.pem" if pathlib.Path("/etc/ssl/cert.pem").exists() else None
    ctx = ssl.create_default_context(cafile=cafile)

    try:
        with urllib.request.urlopen(url, timeout=30, context=ctx) as resp:
            body_text = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP 오류: {e.code} {e.reason}")   # URL(인증키 포함)은 출력하지 않는다
    except urllib.error.URLError as e:
        sys.exit(f"연결 오류: {e.reason}")

    if key in body_text or enc_key in body_text:
        sys.exit("응답에 인증키가 들어 있어 저장하지 않았습니다.")

    try:
        data = json.loads(body_text)
    except json.JSONDecodeError:
        # 인증 실패 등은 JSON 대신 XML로 오는 경우가 많다.
        sys.exit("JSON이 아닌 응답이라 저장하지 않았습니다 (앞부분):\n" + body_text[:500])

    header, body = find_header_body(data)
    code, msg = str(header.get("resultCode", "")), header.get("resultMsg", "")
    if code != "00":
        sys.exit(f"결과코드가 00이 아니라 저장하지 않았습니다: resultCode={code or '(없음)'} resultMsg={msg}")

    data["_meta"] = {
        "dataset": DATASET,
        "source": "공공데이터포털(data.go.kr)",
        "fetchedAt": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if key in text or enc_key in text:
        sys.exit("저장할 내용에 인증키가 들어 있어 저장하지 않았습니다.")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8")

    print(f"resultCode={code} resultMsg={msg}")
    print(f"totalCount={body.get('totalCount')} 저장 항목 수={len(items_of(body))}")
    print(f"저장: {OUT.relative_to(ROOT)} (키 미포함 확인)")
    print(f"다시 받기: python3 scripts/fetch_{NAME}.py --force")


if __name__ == "__main__":
    main()
