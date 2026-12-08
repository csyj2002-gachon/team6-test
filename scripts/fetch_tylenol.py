"""의약품개요정보(e약은요) API를 한 번 호출해 '타이레놀' 결과를 data/tylenol.json에 저장한다.

- 인증키는 .env의 DATA_GO_KR_KEY에서 읽고, 화면·파일 어디에도 쓰지 않는다.
- data/tylenol.json이 이미 있으면 다시 부르지 않는다 (--force로만 덮어씀).

실행: python3 scripts/fetch_tylenol.py
"""
import json
import pathlib
import ssl
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "tylenol.json"
ENDPOINT = "https://apis.data.go.kr/1471000/DrbEasyDrugInfoService/getDrbEasyDrugList"


def load_key():
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        name, sep, value = line.partition("=")
        if sep and name.strip() == "DATA_GO_KR_KEY":
            return value.strip().strip('"').strip("'")
    sys.exit("DATA_GO_KR_KEY가 .env에 없습니다.")


def main():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"{OUT.relative_to(ROOT)}이 이미 있어 호출하지 않습니다. (다시 부르려면 --force)")

    key = load_key()
    # 포털의 Encoding 키(%가 들어 있음)는 그대로, Decoding 키는 인코딩해서 붙인다.
    enc_key = key if "%" in key else urllib.parse.quote(key, safe="")
    query = urllib.parse.urlencode(
        {"itemName": "타이레놀", "type": "json", "numOfRows": 100, "pageNo": 1}
    )
    url = f"{ENDPOINT}?serviceKey={enc_key}&{query}"

    # python.org판 Python은 인증서 묶음이 없을 수 있어, 있으면 macOS 시스템 묶음을 쓴다.
    cafile = "/etc/ssl/cert.pem" if pathlib.Path("/etc/ssl/cert.pem").exists() else None
    ctx = ssl.create_default_context(cafile=cafile)

    try:
        with urllib.request.urlopen(url, timeout=30, context=ctx) as resp:
            body = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP 오류: {e.code}")  # URL(인증키 포함)은 출력하지 않는다
    except urllib.error.URLError as e:
        sys.exit(f"연결 오류: {e.reason}")

    if key in body or enc_key in body:
        sys.exit("응답에 인증키가 들어 있어 저장하지 않았습니다.")

    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        sys.exit("JSON이 아닌 응답입니다 (앞부분): " + body[:300])

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    header = data.get("header", {})
    items = data.get("body", {}).get("items") or []
    print(f"resultCode={header.get('resultCode')} resultMsg={header.get('resultMsg')}")
    print(f"totalCount={data.get('body', {}).get('totalCount')} 저장 항목 수={len(items)}")
    print(f"저장: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
