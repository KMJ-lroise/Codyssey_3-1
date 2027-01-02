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


def check(value):
    if not value:
        return "입력된 글자가 없어요. 키를 복사한 뒤 Ctrl+V를 누르세요."
    if not value.isascii() or not value.isprintable() or " " in value:
        return "공백이나 특수 입력이 섞였어요. 키 복사 버튼으로 다시 복사하세요."
    if len(value) < 20 or "..." in value:
        return "키가 너무 짧거나 일부만 복사됐어요."
    if any(ch in value for ch in ["'", '"', "="]):
        return "따옴표나 변수 이름 없이 키 값만 붙여 넣으세요."
    return ""


def practice():
    try:
        import tkinter as tk
    except ImportError:
        print("Tkinter가 설치되어 있지 않습니다.")
        return 2
    root = tk.Tk()
    root.title("Gemini 무료 등급 연습")
    tk.Label(root, text="Google AI Studio에서 복사한 키를 아래에 붙여 넣으세요.").pack(padx=22, pady=12)
    field = tk.Entry(root, show="*", width=45, exportselection=False)
    field.pack(padx=22)
    info = tk.Label(root, text="입력 대기 중", wraplength=380)
    info.pack(pady=8)
    result = []

    def update(event=None):
        value = field.get().strip()
        problem = check(value)
        info.config(text=problem or "입력 형식 확인 완료 · 아래 버튼을 누르면 질문을 보냅니다.")
        send.config(state="disabled" if problem else "normal")

    def submit():
        value = field.get().strip()
        if check(value):
            update()
            return
        result.append(value)
        field.delete(0, tk.END)
        root.destroy()

    send = tk.Button(root, text="Gemini에 질문 1회 보내기", command=submit, state="disabled")
    send.pack(pady=12)
    field.bind("<KeyRelease>", update)
    field.bind("<<Paste>>", lambda event: root.after_idle(update))
    field.focus_set()
    root.mainloop()
    if not result:
        print("취소했습니다. 요청을 보내지 않았습니다.")
        return 2
    previous = os.environ.get("AI_API_KEY")
    try:
        os.environ["AI_API_KEY"] = result.pop()
        return main()
    finally:
        if previous is None:
            os.environ.pop("AI_API_KEY", None)
            print("AI_API_KEY cleared")
        else:
            os.environ["AI_API_KEY"] = previous
            print("기존 환경변수를 복원했습니다.")


if __name__ == "__main__":
    sys.exit(practice())
