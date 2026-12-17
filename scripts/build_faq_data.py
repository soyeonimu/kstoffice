#!/usr/bin/env python3
"""게시글 본문의 '자주 묻는 질문' 섹션(**Q. 질문** + 답변 문단)을 읽어
_data/faq.yml 로 저장합니다. board-post 레이아웃이 이 파일로 FAQPage JSON-LD를 출력합니다.

새 글을 올리거나 FAQ를 고친 뒤 실행:  python3 scripts/build_faq_data.py
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_data", "faq.yml")

FAQ_HEADING = re.compile(r"^(#{2,4})\s+.*(자주\s*(묻는|하는)\s*질문|FAQ)", re.I)
HEADING = re.compile(r"^(#{1,6})\s+")
QUESTION = re.compile(r"^\*\*\s*Q\d*\s*[.:)]\s*(.+?)\s*\*\*\s*$")
ANSWER_MARK = re.compile(r"^A\s*[.:)]")
STOP = re.compile(r"^(!\[|>|---|\*\*\*|<)")


def clean(text):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\*\*|__|`", "", text)
    text = re.sub(r"^\s*[-*]\s+", "", text, flags=re.M)
    text = re.sub(r"^\s*A\s*[.:)]\s*", "", text)
    return re.sub(r"\s+", " ", text).strip()


def extract(body):
    lines = body.splitlines()
    items, in_faq, level = [], False, 0
    q, answer = None, []

    def flush():
        if q and answer:
            items.append({"q": clean(q), "a": clean(" ".join(answer))})

    for line in lines:
        s = line.strip()
        m = FAQ_HEADING.match(s)
        if m:
            in_faq, level = True, len(m.group(1))
            continue
        h = HEADING.match(s)
        if in_faq and h and len(h.group(1)) <= level:
            flush()
            q, answer, in_faq = None, [], False
            continue
        if not in_faq:
            continue
        qm = QUESTION.match(s)
        if qm:
            flush()
            q, answer = qm.group(1), []
        elif q is not None:
            # "A. 답변" 형식은 한 문단만 답변으로 봅니다 (뒤의 마무리 문단이 섞이지 않게).
            a_style = bool(answer) and ANSWER_MARK.match(answer[0])
            if STOP.match(s) or h or (not s and a_style):
                flush()
                q, answer = None, []
            elif s:
                answer.append(s)
    flush()
    return [i for i in items if i["q"] and i["a"]]


def main():
    data = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "_board", "*.md"))):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        parts = text.split("---", 2)
        body = parts[2] if text.startswith("---") and len(parts) == 3 else text
        items = extract(body)
        if items:
            data[os.path.relpath(path, ROOT).replace(os.sep, "/")] = items

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# scripts/build_faq_data.py 가 자동 생성합니다. 직접 고치지 마세요.\n")
        for key, items in data.items():
            f.write(json.dumps(key, ensure_ascii=False) + ":\n")
            for i in items:
                f.write("  - q: " + json.dumps(i["q"], ensure_ascii=False) + "\n")
                f.write("    a: " + json.dumps(i["a"], ensure_ascii=False) + "\n")
    print(f"{len(data)}개 글, 질문 {sum(len(v) for v in data.values())}개 → {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
