#!/usr/bin/env python3
"""進捗報告の Markdown が，構成と図の決まりを満たすかを調べる．

使い方: python3 check_report.py report.md
機械で分かることだけを見る．図の色や矢印が説明されているか，書かなくてよいことが残っていないかは，読んで確かめる．
"""
import re
import sys
from pathlib import Path

import check_style

ORDER = ["まとめ", "背景", "進捗", "TODOS", "相談", "付録"]
OPTIONAL = {"TODOS", "相談", "付録"}
PARTS = ["方法", "結果", "考察"]
REQUIRED = {"方法", "結果"}
LIMIT = {1: 3000, 2: 2500, 3: 2000, 4: 1500, 5: 800}  # 省略度ごとの本文の字数


def check(path):
    text = Path(path).read_text(encoding="utf-8")
    m = re.search(r"<!--\s*省略度[:：]\s*([1-5])", text)
    level = int(m.group(1)) if m else 4
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    problems = []

    chunks = re.split(r"^## +(.+)$", text, flags=re.M)
    sections = list(zip([h.strip() for h in chunks[1::2]], chunks[2::2]))

    def kind(head):
        return next((k for k in ORDER if head.startswith(k)), None)

    kinds = [kind(h) for h, _ in sections]
    for (head, _), k in zip(sections, kinds):
        if k is None:
            problems.append(f"型にない節がある: 「{head}」")
    known = [k for k in kinds if k]
    if known != sorted(known, key=ORDER.index):
        problems.append("節の順が違う．正しい順: " + " → ".join(ORDER))
    for k in ORDER:
        if k not in known and k not in OPTIONAL and not (level == 5 and k == "背景"):
            problems.append(f"「{k}」の節がない")

    progress = [(h, b) for (h, b), k in zip(sections, kinds) if k == "進捗"]
    if len(progress) > 3:
        problems.append(f"進捗が {len(progress)} 件ある．3 件までに絞る")
    for i, (head, body) in enumerate(progress, 1):
        m = re.match(r"進捗 ?(\d+)", head)
        if not m or int(m.group(1)) != i:
            problems.append(f"進捗の番号が順になっていない: 「{head}」（{i} のはず）")
        positions = [body.find(f"**{p}") for p in PARTS]
        missing = [p for p, pos in zip(PARTS, positions) if pos < 0 and p in REQUIRED]
        found = [pos for pos in positions if pos >= 0]
        if missing:
            problems.append(f"「{head}」に {'・'.join(missing)} がない")
        elif found != sorted(found):
            problems.append(f"「{head}」の中の順が違う．正しい順: " + " → ".join(PARTS))

    summary = next((b for (h, b), k in zip(sections, kinds) if k == "まとめ"), "")
    listed = len(re.findall(r"^\d+\. ", summary, flags=re.M))
    if progress and listed != len(progress):
        problems.append(f"まとめの進捗は {listed} 件，本文は {len(progress)} 件で，数が合わない")

    lines = text.splitlines()
    captions = []
    for n, line in enumerate(lines):
        # 図は ![図1](a.png)，動画は代表画面から link する [![動画1](a.png)](a.mp4)
        m = re.match(r"\[?!\[(.*?)\]\((.+?)\)(?:\]\((.+?)\))?\s*$", line.strip())
        if not m:
            continue
        src = m.group(2)
        for f in filter(None, m.groups()[1:]):
            if not re.match(r"https?://", f) and not (Path(path).parent / f).exists():
                problems.append(f"ファイルが見つからない: {f}")
        following = next((l.strip() for l in lines[n + 1:] if l.strip()), "")
        c = re.match(r"\*\*(図|動画)(\d+)[　 ]*(.*?)\*\*(.*)", following)
        if not c:
            problems.append(f"画像の直後に caption がない: {src}")
            continue
        if c.group(1) == "図":
            captions.append(int(c.group(2)))
        if len(re.sub(r"\s", "", c.group(3) + c.group(4))) > 150:
            problems.append(f"{c.group(1)}{c.group(2)} の caption が長い（150 字まで）．図を見れば分かる説明を消す")
    if captions != list(range(1, len(captions) + 1)):
        problems.append(f"図の番号が順になっていない: {captions}")
    for num in captions:
        # 番号の直後が数字でないものを数える．caption 自身と alt を除いて 1 回は本文で触れる
        uses = re.sub(r"^\*\*図\d+.*$|^!\[.*$", "", text, flags=re.M)
        if not re.search(rf"図 ?{num}(?!\d)", uses):
            problems.append(f"図{num} に本文で触れていない")

    body = re.split(r"^## +付録", text, flags=re.M)[0]
    for word in re.findall(r"後述|前述|先述|上述|\d+ ?章|第 ?\d+ ?節", body):
        problems.append(f"行き来させる言葉がある: 「{word}」")
    if re.search(r"\{[^}\n]*\}", re.sub(r"\$.*?\$", "", body, flags=re.S)):
        problems.append("ひな型の {…} が残っている")
    for word in sorted(set(re.findall(r"\b[A-Za-z0-9]+_[A-Za-z0-9_]+\b", re.sub(r"\(.*?\)|\$.*?\$", "", body)))):
        problems.append(f"内部の名前が本文にある: {word}")

    prose = re.sub(r"^\*\*(図|動画)\d+.*$", "", body, flags=re.M)  # caption は字数に入れない
    plain = re.sub(r"!\[.*?\]\(.*?\)|\]\(.*?\)|[*#|`\-\s]", "", prose)
    if len(plain) > LIMIT[level]:
        problems.append(f"本文が約 {len(plain)} 字ある．省略度 {level} の目安は {LIMIT[level]:,} 字まで")
    if len(captions) > len(progress) + 1:
        problems.append(f"図が {len(captions)} 枚ある．全体像 1 枚と，進捗ごとに 1 枚までが目安")
    return problems, re.findall(r"【要確認[^】]*】", text), len(plain), level


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    found, unsure, size, level = check(sys.argv[1])
    print(f"省略度 {level}，本文（付録と caption を除く）: 約 {size} 字")
    print(f"直す: {len(found)} 件")
    for p in found:
        print("- " + p)
    print(f"依頼者に伝える: {len(unsure)} 件")
    for u in unsure:
        print("- " + u)
    style = check_style.check(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(f"表記を直す: {len(style)} 件")
    for s in style:
        print("- " + s)
    sys.exit(1 if found or style else 0)
