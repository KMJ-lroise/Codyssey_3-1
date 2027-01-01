"""무료 등급을 확인한 Gemini 프로젝트에서만 실행한다."""
import json
import os
import sys
from urllib import error, request

MODEL = "gemini-3.1-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
PROMPT = "클라우드가 무엇인지 초등학생에게 한국어 한 문장으로 설명해 주세요."


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None  # 다른 주소로 인증 헤더를 전달하지 않는다.


def main():
    key = os.environ.get("AI_API_KEY", "").strip()
    if not key or not key.isascii() or not key.isprintable() or " " in key:
        print("AI_API_KEY 설정을 확인하세요.", file=sys.stderr)
        return 2
    data = json.dumps({"contents": [{"parts": [{"text": PROMPT}]}]},
                      ensure_ascii=False).encode()
    req = request.Request(URL, data=data, headers={
        "Content-Type": "application/json", "x-goog-api-key": key})
    print("POST", URL)
    print(data.decode())
    try:
        try:
            response = request.build_opener(NoRedirect).open(req, timeout=30)
        except error.HTTPError as exc:
            response = exc
        with response:
            print("HTTP", response.code)
            body = response.read().decode("utf-8", errors="replace")
    except (OSError, error.URLError) as exc:
        print("통신 오류", type(exc).__name__, file=sys.stderr)
        return 1
    if key in body:
        print("키가 포함된 응답을 숨겼습니다.", file=sys.stderr)
        return 1
    print(body)
    return 0 if response.code == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
