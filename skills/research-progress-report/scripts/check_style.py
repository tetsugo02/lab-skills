#!/usr/bin/env python3
"""本文の表記（references/style.md）を調べる．使い方: python3 check_style.py file.md"""
import re
import sys
from pathlib import Path

TERMS = {
    "デコーダ": "decoder", "エンコーダ": "encoder", "プライア": "prior", "ポステリア": "posterior",
    "トークン": "token", "エンベディング": "embedding", "ベースライン": "baseline", "アブレーション": "ablation",
    "アクション": "action", "チャンク": "chunk", "アクションチャンク": "action chunk", "アクションチャンキング": "action chunking",
    "拡散ポリシー": "diffusion policy", "チャンキング": "chunking", "ロールアウト": "rollout",
    "ファインチューニング": "fine-tuning", "エピソード": "episode", "エポック": "epoch", "シード": "seed",
    "グリッパ": "gripper", "テレオペ": "teleoperation", "オフライン": "offline", "データセット": "dataset",
    "ポリシー": "policy（または方策）", "アテンション": "attention", "トランスフォーマ": "transformer",
    "ロボット": "robot", "カメラ": "camera", "センサ": "sensor", "データ": "data", "データベース": "database",
    "モデル": "model", "世界モデル": "world model", "タスク": "task", "デモ": "demo", "パラメータ": "parameter",
    "ネットワーク": "network", "アルゴリズム": "algorithm", "シミュレーション": "simulation", "シミュレータ": "simulator",
    "ベンチマーク": "benchmark", "ステップ": "step", "フレーム": "frame", "サンプル": "sample", "ノイズ": "noise",
    "ラベル": "label", "クラス": "class", "クラスタ": "cluster", "レイヤ": "layer", "スコア": "score",
    "モータ": "motor", "コントローラ": "controller", "アクチュエータ": "actuator", "アーム": "arm",
    "ディフュージョン": "diffusion", "レイテント": "latent", "バッチ": "batch", "チェックポイント": "checkpoint",
    "リカバリ": "recovery", "フレームワーク": "framework", "パイプライン": "pipeline", "サーベイ": "survey",
    "ワールドモデル": "world model", "デモンストレーション": "demonstration", "ハイパーパラメータ": "hyperparameter",
}
WORDY = {
    r"ことができ|ことが可能": "「〜できる」にする", r"を行[いうっわ]": "「〜する」にする",
    r"という結果": "「〜だった」にする", r"において|に関して|に関する": "「で」「の」にする",
    r"基本的に|まず初めに": "消す",
}


def visible(text):
    """code，リンクの題と URL，「」の引用は，元の表記のままでよいので除く．"""
    text = re.sub(r"```.*?```|<!--.*?-->|\$\$.*?\$\$", "", text, flags=re.S)
    text = re.sub(r"!\[.*?\]\(.*?\)|\[[^\]]*\]\([^)]*\)|`[^`]*`|「[^」]*」|https?://\S+", "", text)
    return text


def check(text):
    out = []
    for n, line in enumerate(visible(text).splitlines(), 1):
        if marks := set(re.findall(r"[、。]", line)):
            out.append(f"{n} 行目: {''.join(sorted(marks))} を ，．にする: {line.strip()[:30]}")
        rest = line
        for jp in sorted(TERMS, key=len, reverse=True):  # 長い語から見て，同じ所を 2 度数えない
            if jp in rest:
                out.append(f"{n} 行目: {jp} → {TERMS[jp]}")
                rest = rest.replace(jp, "")
        for pat, fix in WORDY.items():
            if m := re.search(pat, line):
                out.append(f"{n} 行目: 冗長「{m.group()}」．{fix}")
        if m := re.match(r"#{2,} +(.+)", line):
            head = re.sub(r"^進捗 ?\d+[　 ]*", "", m.group(1)).strip()
            if re.search(r"(だった|である|ない|[たるだ]|ます|です)$", head):
                out.append(f"{n} 行目: 見出しを体言止めにする: {head}")
            if len(head) > 25:
                out.append(f"{n} 行目: 見出しが {len(head)} 字（25 字まで）: {head}")
            continue
        if line.lstrip().startswith("|"):
            continue
        for s in re.split(r"[．。]", re.sub(r"[*#]|^\s*(?:[-*]|\d+\.) ", "", line)):
            size = len(re.sub(r"\s", "", s))
            if size > 60:
                out.append(f"{n} 行目: 一文が {size} 字: {s.strip()[:30]}…")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    found = check(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(f"表記を直す: {len(found)} 件")
    for f in found:
        print("- " + f)
    sys.exit(1 if found else 0)
